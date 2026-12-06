-- All writes go through these SECURITY DEFINER functions. Each checks the caller's role (auth.uid())
-- and re-checks hard rules in the database, so the API cannot be bypassed with a crafted request.

create or replace function app_require_role(p_roles text[]) returns uuid
language plpgsql security definer set search_path = public as $$
declare v_role text;
begin
  select role into v_role from profiles where id = auth.uid();
  if v_role is null or not (v_role = any (p_roles)) then
    raise exception 'FORBIDDEN: vai trò % không được làm thao tác này', coalesce(v_role, 'khách');
  end if;
  return auth.uid();
end $$;

create or replace function app_in_band(p_band text, p_value numeric) returns boolean
language sql stable set search_path = public as $$
  select (b.min_c is null or p_value >= b.min_c) and (b.max_c is null or p_value <= b.max_c)
  from temperature_bands b where b.band = p_band
$$;

-- True only for staff accounts (a row in profiles). Used by RLS so a self-signed-up Auth user reads nothing.
create or replace function app_is_staff() returns boolean
language sql stable security definer set search_path = public as $$
  select exists (select 1 from profiles where id = auth.uid())
$$;

-- Last day a lot may reach the customer under the agreed 納品期限 rule. Same formula as allocation-rules.ts.
create or replace function app_delivery_deadline(p_rule text, p_production date, p_expiry date) returns date
language sql immutable as $$
  select case p_rule
    when 'LABEL_DATE_ONLY' then p_expiry
    when 'ONE_THIRD' then p_production + floor((p_expiry - p_production) / 3.0)::int
    when 'ONE_HALF' then p_production + floor((p_expiry - p_production) / 2.0)::int
  end
$$;

-- Latest accepted delivery expiry for one customer x SKU (日付逆転 baseline, BR-DATE-01).
create or replace function app_last_delivered_expiry(p_customer text, p_sku text) returns date
language sql stable set search_path = public as $$
  select expiry_date from shipment_history
  where customer_id = p_customer and sku_id = p_sku
  order by completed_at desc, id desc limit 1
$$;

create or replace function receive_inbound(
  p_line_id text, p_lot_id text, p_supplier_lot text, p_production_date date, p_expiry_date date,
  p_qty numeric, p_measured_temp numeric, p_package_ok boolean, p_location text,
  p_rice_origin text default null, p_beef_id text default null
) returns jsonb language plpgsql security definer set search_path = public as $$
declare
  v_actor uuid := app_require_role(array['WM', 'WS']);
  v_line inbound_lines; v_sku skus; v_appt inbound_appointments;
  v_decision text; v_reason text; v_status text; v_location text := p_location;
begin
  select * into v_line from inbound_lines where line_id = p_line_id for update;
  if v_line is null or v_line.status <> 'PENDING' then raise exception 'INVALID: dòng nhập không tồn tại hoặc đã kiểm'; end if;
  select * into v_sku from skus where sku_id = v_line.sku_id;
  select * into v_appt from inbound_appointments where appointment_id = v_line.appointment_id;
  if p_qty is null or p_qty <= 0 then raise exception 'INVALID: số lượng phải lớn hơn 0'; end if;
  if exists (select 1 from lots where lot_id = p_lot_id) then raise exception 'DUPLICATE: mã lô % đã tồn tại', p_lot_id; end if;
  if v_sku.trace_lane = 'rice' and coalesce(trim(p_rice_origin), '') = '' then
    raise exception 'INVALID: gạo bắt buộc nhập nguồn gốc (BR-TRACE-01)'; end if;
  if v_sku.trace_lane = 'beef' and coalesce(p_beef_id, '') !~ '^[0-9]{10}$' then
    raise exception 'INVALID: mã cá thể bò phải đúng 10 chữ số (BR-TRACE-02)'; end if;

  if not p_package_ok then
    v_decision := 'REJECTED'; v_reason := 'Bao bì hư hỏng';
  elsif not app_in_band(v_sku.temperature_band, p_measured_temp) then
    v_decision := 'QUARANTINED'; v_reason := format('Nhiệt %s°C ngoài dải %s', p_measured_temp, v_sku.temperature_band);
    v_status := 'quarantine'; v_location := left(v_sku.temperature_band, 1) || '-Q-01';
  else
    v_decision := 'ACCEPTED'; v_status := 'available';
  end if;

  if v_decision <> 'REJECTED' then
    insert into lots (lot_id, sku_id, supplier_id, supplier_lot, production_date, expiry_date, qty_received,
                      qty_available, location, status, rice_origin, beef_individual_id)
    values (p_lot_id, v_sku.sku_id, v_appt.supplier_id, p_supplier_lot, p_production_date, p_expiry_date, p_qty,
            p_qty, v_location, v_status, nullif(trim(p_rice_origin), ''), nullif(p_beef_id, ''));
    insert into lot_events (lot_id, event_type, to_status, reason, actor) values (p_lot_id, 'received', v_status, v_reason, v_actor);
  end if;
  insert into inbound_checks (line_id, lot_id, measured_temp_c, package_ok, decision, reason, checked_by)
  values (p_line_id, case when v_decision = 'REJECTED' then null else p_lot_id end, p_measured_temp, p_package_ok, v_decision, v_reason, v_actor);
  update inbound_lines set status = 'DONE' where line_id = p_line_id;
  return jsonb_build_object('decision', v_decision, 'reason', v_reason, 'lot_id', p_lot_id);
end $$;

create or replace function change_lot_status(p_lot_id text, p_to_status text, p_reason text) returns void
language plpgsql security definer set search_path = public as $$
declare v_actor uuid := app_require_role(array['QA']); v_from text;
begin
  if coalesce(trim(p_reason), '') = '' then raise exception 'INVALID: phải nhập lý do'; end if;
  select status into v_from from lots where lot_id = p_lot_id for update;
  if v_from is null then raise exception 'INVALID: không tìm thấy lô %', p_lot_id; end if;
  if not ((v_from = 'quarantine' and p_to_status in ('available', 'scrapped')) or (v_from = 'available' and p_to_status = 'quarantine')) then
    raise exception 'INVALID: không cho chuyển % → %', v_from, p_to_status;
  end if;
  update lots set status = p_to_status where lot_id = p_lot_id;
  insert into lot_events (lot_id, event_type, from_status, to_status, reason, actor)
  values (p_lot_id, 'status_changed', v_from, p_to_status, p_reason, v_actor);
end $$;

create or replace function review_alarm(p_alarm_id bigint, p_note text) returns void
language plpgsql security definer set search_path = public as $$
declare v_actor uuid := app_require_role(array['QA']);
begin
  if coalesce(trim(p_note), '') = '' then raise exception 'INVALID: phải ghi nhận xét khi review'; end if;
  update alarms set status = 'reviewed', reviewed_at = now(), reviewed_by = v_actor, review_note = p_note
  where id = p_alarm_id and status = 'open';
  if not found then raise exception 'INVALID: cảnh báo không tồn tại hoặc đã review'; end if;
end $$;
