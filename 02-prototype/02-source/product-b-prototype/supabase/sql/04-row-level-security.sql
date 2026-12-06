-- Only staff accounts (a row in profiles) may read; nobody may write tables directly. Writes only via the functions.
-- A user who signs up through Supabase Auth on their own has no profile, so every read returns zero rows.
do $$
declare t text;
begin
  foreach t in array array['profiles', 'temperature_bands', 'skus', 'customers', 'suppliers', 'customer_sku_agreements',
    'inbound_appointments', 'inbound_lines', 'lots', 'lot_events', 'inbound_checks', 'delivery_orders', 'order_lines',
    'shipment_history', 'dispatch_checks', 'logger_devices', 'logger_uploads', 'temperature_readings', 'alarms'] loop
    execute format('alter table %I enable row level security', t);
    execute format('drop policy if exists read_signed_in on %I', t);
    execute format('drop policy if exists read_staff on %I', t);
    execute format('create policy read_staff on %I for select to authenticated using (app_is_staff())', t);
    execute format('revoke all on %I from anon, authenticated', t);
    execute format('grant select on %I to authenticated', t);
  end loop;
end $$;

-- Internal helpers: only the write functions (running as owner) and RLS may use them.
revoke execute on function app_require_role, app_in_band, app_last_delivered_expiry, app_delivery_deadline
  from public, anon, authenticated;
revoke execute on function app_is_staff from public, anon;
grant execute on function app_is_staff to authenticated;

revoke execute on function receive_inbound, change_lot_status, review_alarm, allocate_order, dispatch_order,
  import_logger_file from public, anon;
grant execute on function receive_inbound, change_lot_status, review_alarm, allocate_order, dispatch_order,
  import_logger_file to authenticated;
