-- Product B prototype schema. Business events (lot_events, shipment_history, inbound_checks) are append-only.
create table if not exists profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  email text not null,
  full_name text not null,
  role text not null check (role in ('WM', 'WS', 'QA'))
);

create table if not exists temperature_bands (
  band text primary key check (band in ('AMBIENT', 'CHILLED', 'FROZEN')),
  label text not null,
  min_c numeric,            -- null = no lower bound
  max_c numeric             -- null = no upper bound
);

create table if not exists skus (
  sku_id text primary key,
  name_ja text not null,
  name_vi text not null,
  package_unit text not null,
  temperature_band text not null references temperature_bands (band),
  expiry_type text not null check (expiry_type in ('BEST_BEFORE', 'USE_BY')),
  trace_lane text not null check (trace_lane in ('rice', 'beef', 'internal'))
);

create table if not exists customers (customer_id text primary key, name text not null);
create table if not exists suppliers (supplier_id text primary key, name text not null);

create table if not exists customer_sku_agreements (
  agreement_id text primary key,
  customer_id text not null references customers (customer_id),
  sku_id text not null references skus (sku_id),
  delivery_term text not null check (delivery_term in ('ON_TRUCK', 'AT_DOOR')),
  window_rule text check (window_rule in ('ONE_THIRD', 'ONE_HALF', 'LABEL_DATE_ONLY')), -- null = not agreed yet
  unique (customer_id, sku_id)
);

create table if not exists inbound_appointments (
  appointment_id text primary key,
  supplier_id text not null references suppliers (supplier_id),
  eta timestamptz not null,
  vehicle_band text not null references temperature_bands (band)
);

create table if not exists inbound_lines (
  line_id text primary key,
  appointment_id text not null references inbound_appointments (appointment_id),
  sku_id text not null references skus (sku_id),
  expected_qty numeric not null check (expected_qty > 0),
  status text not null default 'PENDING' check (status in ('PENDING', 'DONE'))
);

create table if not exists lots (
  lot_id text primary key,
  sku_id text not null references skus (sku_id),
  supplier_id text not null references suppliers (supplier_id),
  supplier_lot text not null,
  production_date date not null,
  expiry_date date not null check (expiry_date >= production_date),
  received_at timestamptz not null default now(),
  qty_received numeric not null check (qty_received >= 0),
  qty_available numeric not null check (qty_available >= 0),
  location text not null,
  status text not null check (status in ('available', 'quarantine', 'scrapped')),
  rice_origin text,
  beef_individual_id text check (beef_individual_id is null or beef_individual_id ~ '^[0-9]{10}$')
);

create table if not exists lot_events (
  id bigserial primary key,
  lot_id text not null references lots (lot_id),
  event_type text not null,
  from_status text,
  to_status text,
  reason text,
  actor uuid references auth.users (id),
  created_at timestamptz not null default now()
);

create table if not exists inbound_checks (
  id bigserial primary key,
  line_id text not null references inbound_lines (line_id),
  lot_id text references lots (lot_id),
  measured_temp_c numeric not null,
  package_ok boolean not null,
  decision text not null check (decision in ('ACCEPTED', 'QUARANTINED', 'REJECTED')),
  reason text,
  checked_by uuid references auth.users (id),
  checked_at timestamptz not null default now()
);

create table if not exists delivery_orders (
  order_id text primary key,
  customer_id text not null references customers (customer_id),
  requested_date date not null,
  status text not null default 'created' check (status in ('created', 'allocated', 'dispatched'))
);

create table if not exists order_lines (
  line_id text primary key,
  order_id text not null references delivery_orders (order_id),
  sku_id text not null references skus (sku_id),
  qty numeric not null check (qty > 0),
  allocated_lot_id text references lots (lot_id)
);

create table if not exists shipment_history (
  id bigserial primary key,
  customer_id text not null references customers (customer_id),
  sku_id text not null references skus (sku_id),
  lot_id text not null references lots (lot_id),
  expiry_date date not null,
  qty numeric not null,
  order_id text references delivery_orders (order_id),
  completed_at timestamptz not null default now()
);

create table if not exists dispatch_checks (
  id bigserial primary key,
  order_id text not null references delivery_orders (order_id),
  vehicle_temp_c numeric not null,
  seal_no text not null,
  checked_by uuid references auth.users (id),
  checked_at timestamptz not null default now()
);

create table if not exists logger_devices (
  device_id text primary key,
  band text not null references temperature_bands (band),
  zone text not null
);

create table if not exists logger_uploads (
  id bigserial primary key,
  file_name text not null,
  file_hash text not null unique,      -- same file twice = rejected (idempotent import)
  rows_total int not null,
  rows_rejected int not null,
  uploaded_by uuid references auth.users (id),
  uploaded_at timestamptz not null default now()
);

create table if not exists temperature_readings (
  id bigserial primary key,
  upload_id bigint not null references logger_uploads (id),
  device_id text not null references logger_devices (device_id),
  recorded_at timestamptz not null,
  value_c numeric not null
);

create table if not exists alarms (
  id bigserial primary key,
  upload_id bigint not null references logger_uploads (id),
  device_id text not null references logger_devices (device_id),
  band text not null references temperature_bands (band),
  first_at timestamptz not null,
  last_at timestamptz not null,
  peak_c numeric not null,
  reading_count int not null,
  status text not null default 'open' check (status in ('open', 'reviewed')),
  review_due_at timestamptz not null,
  reviewed_at timestamptz,
  reviewed_by uuid references auth.users (id),
  review_note text
);

create index if not exists shipment_history_customer_sku on shipment_history (customer_id, sku_id, completed_at desc);
create index if not exists lots_sku_status on lots (sku_id, status, expiry_date);
