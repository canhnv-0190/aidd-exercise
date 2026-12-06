-- Allocation, dispatch and logger import. Lots are locked FOR UPDATE so two users cannot allocate the same stock.

create or replace function allocate_order(p_order_id text, p_allocations jsonb) returns void
language plpgsql security definer set search_path = public as $$
declare
  v_actor uuid := app_require_role(array['WM']);
  v_order delivery_orders; v_item jsonb; v_line order_lines; v_lot lots; v_sku skus; v_last date;
  v_agreement customer_sku_agreements; v_deadline date;
begin
  select * into v_order from delivery_orders where order_id = p_order_id for update;
  if v_order is null or v_order.status <> 'created' then raise exception 'INVALID: đơn không ở trạng thái chờ phân bổ'; end if;
  if p_allocations is null or jsonb_typeof(p_allocations) <> 'array'
     or (select count(*) from order_lines where order_id = p_order_id) <> jsonb_array_length(p_allocations)
     or (select count(distinct x->>'line_id') from jsonb_array_elements(p_allocations) x) <> jsonb_array_length(p_allocations) then
    raise exception 'INVALID: phải chọn đúng một lô cho mỗi dòng đơn'; end if;

  for v_item in select * from jsonb_array_elements(p_allocations) loop
    select * into v_line from order_lines where line_id = v_item->>'line_id' and order_id = p_order_id;
    if v_line is null then raise exception 'INVALID: dòng đơn % không thuộc đơn này', v_item->>'line_id'; end if;
    select * into v_lot from lots where lot_id = v_item->>'lot_id' for update;
    select * into v_sku from skus where sku_id = v_line.sku_id;
    if v_lot is null or v_lot.sku_id <> v_line.sku_id then raise exception 'INVALID: lô không đúng sản phẩm'; end if;
    if v_lot.status <> 'available' then raise exception 'BLOCKED: lô % đang %', v_lot.lot_id, v_lot.status; end if;
    if v_lot.qty_available < v_line.qty then raise exception 'BLOCKED: lô % không đủ tồn (còn %)', v_lot.lot_id, v_lot.qty_available; end if;
    if v_sku.expiry_type = 'USE_BY' and v_lot.expiry_date <= v_order.requested_date then
      raise exception 'BLOCKED: lô % đã đến 消費期限', v_lot.lot_id; end if;
    v_last := app_last_delivered_expiry(v_order.customer_id, v_line.sku_id);
    if v_last is not null and v_lot.expiry_date < v_last then
      raise exception 'BLOCKED: 日付逆転 — lô % hạn % cũ hơn lô đã giao (%)', v_lot.lot_id, v_lot.expiry_date, v_last; end if;
    select * into v_agreement from customer_sku_agreements where customer_id = v_order.customer_id and sku_id = v_line.sku_id;
    if v_agreement is null or v_agreement.window_rule is null then
      raise exception 'BLOCKED: chưa có thoả thuận 納品期限 với khách cho %', v_line.sku_id; end if;
    v_deadline := app_delivery_deadline(v_agreement.window_rule, v_lot.production_date, v_lot.expiry_date);
    if v_order.requested_date > v_deadline then
      raise exception 'BLOCKED: lô % quá 納品期限 (giao muộn nhất %)', v_lot.lot_id, v_deadline; end if;

    update lots set qty_available = qty_available - v_line.qty where lot_id = v_lot.lot_id;
    update order_lines set allocated_lot_id = v_lot.lot_id where line_id = v_line.line_id;
    insert into lot_events (lot_id, event_type, reason, actor)
    values (v_lot.lot_id, 'allocated', format('Đơn %s, %s', p_order_id, v_line.qty), v_actor);
  end loop;
  update delivery_orders set status = 'allocated' where order_id = p_order_id;
end $$;

create or replace function dispatch_order(p_order_id text, p_vehicle_temp numeric, p_seal_no text, p_scans jsonb)
returns void language plpgsql security definer set search_path = public as $$
declare
  v_actor uuid := app_require_role(array['WM', 'WS']);
  v_order delivery_orders; v_line record; v_scanned text;
begin
  select * into v_order from delivery_orders where order_id = p_order_id for update;
  if v_order is null or v_order.status <> 'allocated' then raise exception 'INVALID: đơn chưa phân bổ hoặc đã xuất'; end if;
  if coalesce(trim(p_seal_no), '') = '' then raise exception 'INVALID: phải nhập số seal'; end if;

  if exists (select 1 from order_lines where order_id = p_order_id and allocated_lot_id is null) then
    raise exception 'INVALID: đơn còn dòng chưa được phân bổ lô'; end if;
  -- Lock the lines and their lots, so QA cannot quarantine a lot while it is being dispatched.
  for v_line in select ol.*, s.temperature_band, l.expiry_date, l.status as lot_status from order_lines ol
    join skus s on s.sku_id = ol.sku_id join lots l on l.lot_id = ol.allocated_lot_id
    where ol.order_id = p_order_id for update of ol, l loop
    -- A lot quarantined (or scrapped) after allocation must not leave the warehouse.
    if v_line.lot_status <> 'available' then
      raise exception 'BLOCKED: lô % đang %, không được xuất', v_line.allocated_lot_id,
        case v_line.lot_status when 'quarantine' then 'cách ly' else 'huỷ' end; end if;
    select x->>'lot_id' into v_scanned from jsonb_array_elements(p_scans) x where x->>'line_id' = v_line.line_id;
    if v_scanned is distinct from v_line.allocated_lot_id then
      raise exception 'BLOCKED: dòng % quét lô %, phải là %', v_line.line_id, coalesce(v_scanned, '(trống)'), v_line.allocated_lot_id; end if;
    if not app_in_band(v_line.temperature_band, p_vehicle_temp) then
      raise exception 'BLOCKED: nhiệt xe %°C ngoài dải %', p_vehicle_temp, v_line.temperature_band; end if;
    insert into shipment_history (customer_id, sku_id, lot_id, expiry_date, qty, order_id)
    values (v_order.customer_id, v_line.sku_id, v_line.allocated_lot_id, v_line.expiry_date, v_line.qty, p_order_id);
    insert into lot_events (lot_id, event_type, reason, actor) values (v_line.allocated_lot_id, 'dispatched', 'Đơn ' || p_order_id, v_actor);
  end loop;
  insert into dispatch_checks (order_id, vehicle_temp_c, seal_no, checked_by) values (p_order_id, p_vehicle_temp, trim(p_seal_no), v_actor);
  update delivery_orders set status = 'dispatched' where order_id = p_order_id;
end $$;

-- p_readings: [{device_id, recorded_at, value_c}], p_alarms: [{device_id, band, first_at, last_at, peak_c, reading_count}]
create or replace function import_logger_file(p_file_name text, p_file_hash text, p_rows_total int, p_rows_rejected int,
  p_readings jsonb, p_alarms jsonb) returns jsonb
language plpgsql security definer set search_path = public as $$
declare v_actor uuid := app_require_role(array['WM', 'QA']); v_upload bigint;
begin
  if exists (select 1 from logger_uploads where file_hash = p_file_hash) then
    raise exception 'DUPLICATE: file này đã được import (cùng hash SHA-256)'; end if;
  insert into logger_uploads (file_name, file_hash, rows_total, rows_rejected, uploaded_by)
  values (p_file_name, p_file_hash, p_rows_total, p_rows_rejected, v_actor) returning id into v_upload;
  insert into temperature_readings (upload_id, device_id, recorded_at, value_c)
  select v_upload, r->>'device_id', (r->>'recorded_at')::timestamptz, (r->>'value_c')::numeric from jsonb_array_elements(p_readings) r;
  insert into alarms (upload_id, device_id, band, first_at, last_at, peak_c, reading_count, review_due_at)
  select v_upload, a->>'device_id', a->>'band', (a->>'first_at')::timestamptz, (a->>'last_at')::timestamptz,
         (a->>'peak_c')::numeric, (a->>'reading_count')::int, now() + interval '15 minutes'
  from jsonb_array_elements(p_alarms) a;
  return jsonb_build_object('upload_id', v_upload, 'alarms', jsonb_array_length(p_alarms));
end $$;
