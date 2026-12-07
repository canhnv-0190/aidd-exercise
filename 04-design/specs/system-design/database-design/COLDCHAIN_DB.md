---
id: SPEC-SYS-002
title: Thiết kế dữ liệu — Product B Cold Chain WMS
type: system
subtype: database-design
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
system_name: "Product B — Cold Chain WMS"
schema_name: "public"
character_set: "UTF8 (PostgreSQL 16)"
related: [api-list, spec-conventions, error-codes]
---

# Product B — Cold Chain WMS — Database Design

| | |
|---|---|
| System Name | Product B — Cold Chain WMS |
| Schema | `public` |
| CHARACTER SET | UTF8 (PostgreSQL 16, Amazon RDS, vùng Tokyo, Multi-AZ) |
| Updated by | AI draft (Claude) — chờ BrSE/Tech Lead review |
| Note | Một CSDL dùng chung cho mọi feature (`_common/spec-conventions.md` mục 5). Phát triển từ schema prototype LAB-2 (Supabase, `02-prototype/02-source/product-b-prototype/supabase/sql/`). Không dùng schema `auth` của Supabase: người dùng ở `users` + `user_roles`, đăng nhập qua OIDC. Quyền truy cập kiểm ở API (NestJS); CSDL giữ ràng buộc toàn vẹn (CHECK, FK, UNIQUE, EXCLUDE) và quyền ghi tối thiểu (mục 5.2). Giờ lưu `TIMESTAMPTZ` (UTC), hiển thị JST; ngày nghiệp vụ (`DATE`) theo JST. Extension cần: `btree_gist`, `pg_partman`, `pg_cron`. |

---

## 1. Lịch sử sửa đổi

| No | Version | Action | Sheet / Bảng | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | — | Khởi tạo: 36 bảng (14 master, 22 giao dịch) từ schema prototype LAB-2 và danh sách bảng ở `spec-conventions.md` mục 5 | 2026-12-06 | AI draft (Claude) | |

---

## 2. Danh sách bảng

| No | Schema | Category | Tên bảng (logic) | Tên bảng (vật lý) | Mô tả | Note | Status |
|---|---|---|---|---|---|---|---|
| 1 | public | master | Người dùng | [`users`](#41-users) | Một dòng một tài khoản đăng nhập qua IdP công ty (A1) | 30–50 dòng. Thay `profiles` + `auth.users` của prototype | Undecided |
| 2 | public | master | Vai trò người dùng | [`user_roles`](#42-user_roles) | Vai trò RBAC của người dùng, một người nhiều vai trò | 8 vai trò (§2) | Decision (provisional) |
| 3 | public | master | Phiên bản dải nhiệt | [`temperature_band_versions`](#43-temperature_band_versions) | Ngưỡng 3 dải theo ngày hiệu lực (A4, BR-TEMP-01) | Thay `temperature_bands`. Q1 chỉ đổi giá trị seed | Decision (provisional) |
| 4 | public | master | Sản phẩm | [`skus`](#44-skus) | SKU: dải nhiệt, loại hạn, làn truy xuất (A5) | Có ở prototype | Decision (provisional) |
| 5 | public | master | Khách hàng | [`customers`](#45-customers) | Khách hàng (A6) | Có ở prototype | Decision (provisional) |
| 6 | public | master | Điểm giao | [`delivery_points`](#46-delivery_points) | Điểm giao của khách: toạ độ, khung giờ nhận, service time (A6, F4a) | Mới. Vài trăm điểm | Decision (provisional) |
| 7 | public | master | Nhà cung cấp | [`suppliers`](#47-suppliers) | Nhà cung cấp (A6) | Có ở prototype | Decision (provisional) |
| 8 | public | master | Hợp đồng khách – SKU | [`customer_sku_agreements`](#48-customer_sku_agreements) | Điều kiện giao 車上/軒先, quy tắc khung hạn (A10, BR-DELWIN-01) | Có ở prototype. Q2: cấu trúc đã theo khách × SKU nên chứa được mọi câu trả lời | Decision (provisional) |
| 9 | public | master | Vị trí kho | [`warehouse_locations`](#49-warehouse_locations) | Vị trí kệ: khu, dải nhiệt, sức chứa, cách ly, đóng (A3) | Mới; prototype chỉ có cột text `lots.location` | Decision (provisional) |
| 10 | public | master | Thiết bị logger | [`logger_devices`](#410-logger_devices) | Datalogger nhiệt gắn khu, múi giờ, hiệu lực vận hành (E2) | Q4 (hãng / định dạng / tần suất) | Undecided |
| 11 | public | master | Xe | [`vehicles`](#411-vehicles) | Xe giao hàng: biển số, loại, tải trọng (A7) | Mới. Q6 | Undecided |
| 12 | public | master | Khoang xe | [`vehicle_compartments`](#412-vehicle_compartments) | Khoang nhiệt của xe (A7, F4a) | Mới. Q6 (xe nhiều khoang?) | Undecided |
| 13 | public | master | Tài xế | [`drivers`](#413-drivers) | Hồ sơ tài xế tối thiểu (A2, DR-PRIV-01) | Mới. Q11 (tài xế có tài khoản công ty?) | Undecided |
| 14 | public | master | Phiên bản quy tắc giờ lái | [`driving_rule_versions`](#414-driving_rule_versions) | Ngưỡng giờ lái 2024 theo ngày hiệu lực (F1) | Mới | Decision (provisional) |
| 15 | public | transaction | Lịch hẹn nhập | [`inbound_appointments`](#415-inbound_appointments) | Lịch hẹn nhập của nhà cung cấp (B1) | Có ở prototype | Decision (provisional) |
| 16 | public | transaction | Dòng hàng nhập dự kiến | [`inbound_lines`](#416-inbound_lines) | Dòng SKU dự kiến của lịch hẹn | Có ở prototype | Decision (provisional) |
| 17 | public | transaction | Kết quả kiểm hàng nhập | [`inbound_checks`](#417-inbound_checks) | Kết quả kiểm từng dòng nhập (B2) | Có ở prototype. **Chỉ ghi thêm** | Decision (provisional) |
| 18 | public | transaction | Lô hàng | [`lots`](#418-lots) | Lô tạo khi nhận hàng; tồn khả dụng, trạng thái (B2, C1, C4) | Có ở prototype | Decision (provisional) |
| 19 | public | transaction | Sự kiện lô | [`lot_events`](#419-lot_events) | Lịch sử bất biến của lô: nhận, đổi trạng thái, phân bổ, xuất (C4) | Có ở prototype. **Chỉ ghi thêm** | Decision (provisional) |
| 20 | public | transaction | Đơn xuất | [`delivery_orders`](#420-delivery_orders) | Đơn giao của khách, nhập tay hoặc từ ERP (D1, H1) | Có ở prototype. Q7 (API/EDI) | Decision (provisional) |
| 21 | public | transaction | Dòng đơn xuất | [`order_lines`](#421-order_lines) | Dòng SKU × số lượng của đơn | Có ở prototype | Decision (provisional) |
| 22 | public | transaction | Phân bổ lô cho dòng đơn | [`order_line_allocations`](#422-order_line_allocations) | Lô và số lượng phân bổ cho từng dòng đơn (D2) | Mới; thay `order_lines.allocated_lot_id` | Decision (provisional) |
| 23 | public | transaction | Ngoại lệ 日付逆転 | [`date_reversal_exceptions`](#423-date_reversal_exceptions) | Đề xuất / duyệt cho phép giao lô hạn cũ hơn (D4) | Mới. Q3 (ai duyệt, so theo khách hay điểm giao) | Undecided |
| 24 | public | transaction | Kiểm hàng xuất | [`dispatch_checks`](#424-dispatch_checks) | Kết quả kiểm trước xuất: quét lô, nhiệt khoang, seal (D6) | Có ở prototype. **Chỉ ghi thêm** | Decision (provisional) |
| 25 | public | transaction | Lịch sử giao | [`shipment_history`](#425-shipment_history) | Lịch sử giao khách × SKU × hạn, nền của 日付逆転 (D3) | Có ở prototype. **Chỉ ghi thêm**, sửa = dòng đảo. Q3, Q9 | Undecided |
| 26 | public | transaction | File logger đã upload | [`logger_uploads`](#426-logger_uploads) | Mỗi file CSV datalogger, hash SHA-256 (E1) | Có ở prototype. Q4 | Undecided |
| 27 | public | transaction | Bản ghi nhiệt | [`temperature_readings`](#427-temperature_readings) | Từng điểm đo nhiệt; partition theo tháng (E1) | Có ở prototype. **Chỉ ghi thêm**. ~2,5 triệu dòng / 3 năm (NFR-PERF-02). Q4, Q5 | Undecided |
| 28 | public | transaction | Cảnh báo nhiệt | [`alarms`](#428-alarms) | Chuỗi bản ghi ngoài dải gộp thành một cảnh báo (E4) | Có ở prototype | Decision (provisional) |
| 29 | public | transaction | Review cảnh báo | [`alarm_reviews`](#429-alarm_reviews) | Quyết định review của QA (E4) | Mới; tách từ cột `alarms.review_*`. **Chỉ ghi thêm** | Decision (provisional) |
| 30 | public | transaction | Phương án tuyến | [`route_plans`](#430-route_plans) | Phương án tuyến của một ngày giao, có phiên bản (F4c, F7) | Mới. Q6 (nhiều kho xuất phát?) | Undecided |
| 31 | public | transaction | Tuyến | [`routes`](#431-routes) | Một xe × một tài xế trong phương án | Mới. Q6 | Undecided |
| 32 | public | transaction | Điểm dừng | [`route_stops`](#432-route_stops) | Điểm dừng theo thứ tự: depot, giao, nghỉ (F4b, F6) | Mới | Decision (provisional) |
| 33 | public | transaction | Vi phạm ràng buộc tuyến | [`route_violations`](#433-route_violations) | Vi phạm giờ lái / khung giờ kèm khoảng thời gian chính xác (F4b) | Mới | Decision (provisional) |
| 34 | public | transaction | Sự kiện giờ làm tài xế | [`driver_work_events`](#434-driver_work_events) | Bắt đầu / nghỉ / kết thúc ca (F2) | Mới. **Chỉ ghi thêm**. Q10 | Undecided |
| 35 | public | transaction | Sự cố bất khả kháng | [`force_majeure_incidents`](#435-force_majeure_incidents) | Sự cố có bằng chứng, tách khỏi tuân thủ (F8) | Mới | Decision (provisional) |
| 36 | public | transaction | Nhật ký kiểm toán | [`audit_events`](#436-audit_events) | Mọi thao tác ghi: trước / sau, người, giờ, correlation ID (G3) | Mới. **Chỉ ghi thêm**. Partition theo tháng | Decision (provisional) |

> **Cách gán Status.** `Decision (provisional)`: bảng đã chạy ở prototype LAB-2, hoặc bảng mới mà cấu trúc đã chốt theo quyết định thiết kế và không vướng câu hỏi nào trong `qa.md` (ghi "Mới" ở Note — chưa kiểm chứng bằng prototype). `Undecided`: câu trả lời của Q# ghi ở Note có thể đổi cấu trúc bảng (thêm cột, đổi khoá, đổi chỉ mục). Không bảng nào ở `Approved`.
>
> Category: `master` = dữ liệu gốc, đổi ít, có vòng đời duyệt; `transaction` = dữ liệu phát sinh khi vận hành.

---

## 3. ER Diagram

Sơ đồ tách 4 phần theo miền để dễ đọc. Mỗi bảng chỉ khai cột ở **một** sơ đồ (sơ đồ miền của nó); ở sơ đồ khác bảng đó chỉ xuất hiện như một hộp rỗng để vẽ quan hệ. Các cột người thao tác (`*_by`, `actor`, `granted_by`) đều trỏ `users.user_id` — **không vẽ** để sơ đồ đỡ rối; danh sách đầy đủ ở mục Khoá ngoại của từng bảng.

Ảnh PNG xuất bằng `@mermaid-js/mermaid-cli` từ đúng các khối Mermaid bên dưới (bản Mermaid là bản gốc).

### 3.1. Master và kiểm toán

![ER — Master](./assets/COLDCHAIN_ER_MASTER.png)

```mermaid
erDiagram
  users ||--o{ user_roles : "user_id"
  users ||--o{ audit_events : "user_id → actor"
  customers ||--o{ delivery_points : "customer_id"
  customers ||--o{ customer_sku_agreements : "customer_id"
  skus ||--o{ customer_sku_agreements : "sku_id"

  users {
    uuid user_id PK
    varchar idp_subject UK
    varchar email UK
    varchar full_name
    varchar locale "ja | vi"
    boolean is_active
    timestamptz created_at
  }
  user_roles {
    uuid user_id PK, FK
    varchar role PK "ADM WM WS QA DSP DRV CS AUD"
    uuid granted_by FK
    timestamptz granted_at
  }
  temperature_band_versions {
    bigint band_version_id PK
    varchar band "AMBIENT CHILLED FROZEN"
    varchar label_ja
    varchar label_vi
    numeric min_c "NULL = khong co can duoi"
    numeric max_c "NULL = khong co can tren"
    date effective_from
    date effective_to "NULL = con hieu luc"
    uuid approved_by FK
    timestamptz created_at
  }
  skus {
    varchar sku_id PK
    varchar name_ja
    varchar name_vi
    varchar package_unit
    varchar temperature_band
    varchar expiry_type "BEST_BEFORE USE_BY"
    varchar trace_lane "rice beef internal"
    varchar lifecycle_status
    uuid proposed_by FK
    uuid approved_by FK
    timestamptz updated_at
  }
  customers {
    varchar customer_id PK
    varchar name
    varchar lifecycle_status
    uuid proposed_by FK
    uuid approved_by FK
    timestamptz updated_at
  }
  delivery_points {
    bigint point_id PK
    varchar customer_id FK
    varchar name
    varchar address
    numeric lat
    numeric lng
    time receive_from
    time receive_to
    smallint service_minutes
    varchar default_delivery_term "ON_TRUCK AT_DOOR"
    varchar lifecycle_status
    uuid proposed_by FK
    uuid approved_by FK
    timestamptz updated_at
  }
  suppliers {
    varchar supplier_id PK
    varchar name
    varchar lifecycle_status
    uuid proposed_by FK
    uuid approved_by FK
    timestamptz updated_at
  }
  customer_sku_agreements {
    varchar agreement_id PK
    varchar customer_id FK
    varchar sku_id FK
    varchar delivery_term "ON_TRUCK AT_DOOR"
    varchar window_rule "NULL = chua thoa thuan"
    varchar lifecycle_status
    uuid proposed_by FK
    uuid approved_by FK
    timestamptz updated_at
  }
  warehouse_locations {
    varchar location_code PK
    varchar zone
    varchar band
    numeric capacity
    boolean is_quarantine
    boolean is_closed
    varchar lifecycle_status
    uuid proposed_by FK
    uuid approved_by FK
    timestamptz updated_at
  }
  audit_events {
    bigint id PK
    timestamptz occurred_at PK "partition key"
    uuid actor FK
    varchar action
    varchar entity_type
    varchar entity_id
    jsonb before
    jsonb after
    varchar correlation_id
    inet ip
  }
```

### 3.2. Nhập – tồn – xuất

![ER — Nhập tồn xuất](./assets/COLDCHAIN_ER_WAREHOUSE.png)

```mermaid
erDiagram
  suppliers ||--o{ inbound_appointments : "supplier_id"
  inbound_appointments ||--|{ inbound_lines : "appointment_id"
  skus ||--o{ inbound_lines : "sku_id"
  inbound_lines ||--o{ inbound_checks : "line_id"
  lots |o--o{ inbound_checks : "lot_id (NULL khi REJECTED)"
  warehouse_locations |o--o{ inbound_checks : "location_code"
  temperature_band_versions ||--o{ inbound_checks : "band_version_id"
  skus ||--o{ lots : "sku_id"
  suppliers ||--o{ lots : "supplier_id"
  warehouse_locations ||--o{ lots : "location_code"
  temperature_band_versions ||--o{ lots : "band_version_id"
  lots ||--o{ lot_events : "lot_id"
  delivery_orders |o--o{ lot_events : "order_id"
  customers ||--o{ delivery_orders : "customer_id"
  delivery_points ||--o{ delivery_orders : "point_id, customer_id"
  delivery_orders ||--|{ order_lines : "order_id"
  skus ||--o{ order_lines : "sku_id"
  order_lines ||--o{ order_line_allocations : "line_id"
  lots ||--o{ order_line_allocations : "lot_id"
  date_reversal_exceptions |o--o{ order_line_allocations : "id → date_reversal_exception_id"
  delivery_orders ||--o{ date_reversal_exceptions : "order_id"
  lots ||--o{ date_reversal_exceptions : "lot_id"
  delivery_orders ||--o{ dispatch_checks : "order_id"
  vehicle_compartments ||--o{ dispatch_checks : "vehicle_id, compartment_no"
  temperature_band_versions ||--o{ dispatch_checks : "band_version_id"
  customers ||--o{ shipment_history : "customer_id"
  skus ||--o{ shipment_history : "sku_id"
  lots |o--o{ shipment_history : "lot_id (NULL khi OPENING_BALANCE)"
  delivery_orders |o--o{ shipment_history : "order_id"
  dispatch_checks |o--o{ shipment_history : "dispatch_check_id"
  shipment_history |o--o| shipment_history : "id → reverses_id"

  inbound_appointments {
    varchar appointment_id PK
    varchar supplier_id FK
    timestamptz eta
    varchar vehicle_band
    varchar external_ref UK "NULL = nhap tay"
    uuid created_by FK
    timestamptz created_at
  }
  inbound_lines {
    varchar line_id PK
    varchar appointment_id FK
    varchar sku_id FK
    numeric expected_qty
    varchar status "PENDING DONE"
  }
  inbound_checks {
    bigint id PK
    varchar idempotency_key UK
    char request_hash "SHA-256 body"
    varchar line_id FK
    varchar lot_id FK
    numeric qty
    varchar supplier_lot
    date production_date
    date expiry_date
    varchar location_code FK
    varchar rice_origin
    char beef_individual_id
    numeric measured_temp_c
    bigint band_version_id FK
    boolean package_ok
    varchar decision "ACCEPTED QUARANTINED REJECTED"
    text reason
    text note
    text_array photo_s3_keys
    uuid checked_by FK
    timestamptz checked_at
  }
  lots {
    varchar lot_id PK
    varchar sku_id FK
    varchar supplier_id FK
    varchar supplier_lot
    date production_date
    date expiry_date
    timestamptz received_at
    numeric qty_received
    numeric qty_available
    varchar location_code FK
    bigint band_version_id FK "band version used at receipt"
    varchar status "available quarantine scrapped"
    varchar rice_origin
    char beef_individual_id "10 chu so"
    timestamptz updated_at
  }
  lot_events {
    bigint id PK
    varchar lot_id FK
    varchar event_type
    varchar from_status
    varchar to_status
    numeric qty_delta
    varchar order_id FK
    text reason
    uuid actor FK
    timestamptz created_at
  }
  delivery_orders {
    varchar order_id PK
    varchar customer_id FK
    bigint point_id FK
    date requested_date
    varchar external_ref UK "ERP idempotency"
    varchar status "created allocated dispatched cancelled"
    uuid created_by FK
    timestamptz created_at
    timestamptz updated_at
  }
  order_lines {
    varchar line_id PK
    varchar order_id FK
    varchar sku_id FK
    numeric qty
  }
  order_line_allocations {
    bigint allocation_id PK
    varchar idempotency_key
    char request_hash
    varchar line_id FK
    varchar lot_id FK
    numeric qty
    bigint date_reversal_exception_id FK
    uuid allocated_by FK
    timestamptz allocated_at
    timestamptz released_at "NULL = dang hieu luc"
    uuid released_by FK
    text release_reason
  }
  date_reversal_exceptions {
    bigint id PK
    varchar customer_id FK
    varchar sku_id FK
    varchar lot_id FK
    varchar order_id FK
    date lot_expiry
    date last_expiry
    text reason
    uuid requested_by FK
    timestamptz requested_at
    uuid approved_by FK
    timestamptz decided_at
    varchar status "requested approved rejected"
  }
  dispatch_checks {
    bigint id PK
    uuid attempt_id
    varchar order_id FK
    bigint vehicle_id FK
    smallint compartment_no FK
    numeric vehicle_temp_c
    bigint band_version_id FK
    varchar seal_no
    jsonb scanned_lots
    varchar result "PASSED BLOCKED"
    varchar block_reason
    uuid checked_by FK
    timestamptz checked_at
  }
  shipment_history {
    bigint id PK
    varchar event_type "SHIPPED REVERSAL OPENING_BALANCE"
    varchar customer_id FK
    bigint point_id FK
    varchar sku_id FK
    varchar lot_id FK
    date expiry_date
    numeric qty
    varchar order_id FK
    bigint dispatch_check_id FK
    timestamptz completed_at
    uuid recorded_by FK
    bigint reverses_id FK, UK
    uuid approved_by FK
    text reason
  }
```

### 3.3. Nhiệt độ – HACCP

![ER — Nhiệt độ](./assets/COLDCHAIN_ER_TEMPERATURE.png)

```mermaid
erDiagram
  logger_devices ||--o{ temperature_readings : "device_id"
  logger_uploads ||--o{ temperature_readings : "id → upload_id"
  logger_devices ||--o{ alarms : "device_id"
  logger_uploads ||--o{ alarms : "id → upload_id"
  temperature_band_versions ||--o{ alarms : "band_version_id"
  alarms ||--o{ alarm_reviews : "id → alarm_id"

  logger_devices {
    varchar device_id PK
    varchar band
    varchar zone
    varchar timezone
    date active_from
    date active_to
    timestamptz created_at
  }
  logger_uploads {
    bigint id PK
    varchar file_name
    char file_hash UK "SHA-256"
    varchar s3_key
    varchar status "queued processing done failed"
    integer rows_total
    integer rows_rejected
    integer rows_duplicate
    varchar error_message
    jsonb error_detail
    uuid uploaded_by FK
    timestamptz uploaded_at
    timestamptz processed_at
  }
  temperature_readings {
    bigint reading_id PK
    timestamptz recorded_at PK "partition key - thang"
    bigint upload_id FK
    varchar device_id FK
    numeric value_c
  }
  alarms {
    bigint id PK
    bigint upload_id FK
    varchar device_id FK
    varchar band
    bigint band_version_id FK
    timestamptz first_at
    timestamptz last_at
    numeric peak_c
    integer reading_count
    varchar status "open reviewed"
    timestamptz review_due_at
    timestamptz overdue_notified_at
    timestamptz created_at
  }
  alarm_reviews {
    bigint id PK
    bigint alarm_id FK
    varchar decision "NO_IMPACT QUARANTINE_LOTS DEVIATION_CASE"
    text note
    uuid reviewed_by FK
    timestamptz reviewed_at
  }
```

### 3.4. Lập lịch giao

![ER — Lập lịch giao](./assets/COLDCHAIN_ER_SCHEDULING.png)

```mermaid
erDiagram
  vehicles ||--|{ vehicle_compartments : "vehicle_id"
  users ||--o| drivers : "user_id"
  driving_rule_versions ||--o{ route_plans : "rule_version_id"
  route_plans ||--o{ routes : "plan_id"
  vehicles ||--o{ routes : "vehicle_id"
  drivers |o--o{ routes : "driver_id"
  routes ||--|{ route_stops : "route_id"
  delivery_orders |o--o{ route_stops : "order_id"
  delivery_points |o--o{ route_stops : "point_id"
  route_plans ||--o{ route_violations : "plan_id"
  routes |o--o{ route_violations : "route_id"
  drivers |o--o{ route_violations : "driver_id"
  drivers ||--o{ driver_work_events : "driver_id"
  routes |o--o{ driver_work_events : "route_id"
  driver_work_events |o--o| driver_work_events : "id → reverses_id"
  drivers ||--o{ force_majeure_incidents : "driver_id"
  routes |o--o{ force_majeure_incidents : "route_id"

  vehicles {
    bigint vehicle_id PK
    varchar plate_no UK
    varchar vehicle_type
    numeric max_payload_kg
    boolean is_active
  }
  vehicle_compartments {
    bigint vehicle_id PK, FK
    smallint compartment_no PK
    varchar band
    numeric capacity_kg
  }
  drivers {
    bigint driver_id PK
    uuid user_id FK, UK
    varchar employee_code UK
    boolean has_labor_agreement
    timestamptz created_at
  }
  driving_rule_versions {
    bigint rule_version_id PK
    date effective_from
    date effective_to
    jsonb rules "rule_code: warn, hard"
    uuid approved_by FK
    timestamptz created_at
  }
  route_plans {
    bigint plan_id PK
    date delivery_date
    varchar status "draft optimizing ready published superseded failed"
    smallint version_no
    bigint rule_version_id FK
    varchar solver_job_id
    varchar error_message
    jsonb unassigned_orders
    uuid created_by FK
    timestamptz created_at
    uuid published_by FK
    timestamptz published_at
    text edit_reason
    text warning_ack_reason
    timestamptz updated_at
  }
  routes {
    bigint route_id PK
    bigint plan_id FK
    bigint vehicle_id FK
    bigint driver_id FK
    timestamptz depart_at
    timestamptz return_at
    integer total_driving_min
    integer total_binding_min
  }
  route_stops {
    bigint stop_id PK
    bigint route_id FK
    smallint seq
    varchar stop_type "DEPOT DELIVERY BREAK REST"
    varchar order_id FK
    bigint point_id FK
    timestamptz eta
    timestamptz etd
    integer driving_min_from_prev
  }
  route_violations {
    bigint id PK
    bigint plan_id FK
    bigint route_id FK
    bigint driver_id FK
    varchar rule_code
    varchar severity "HARD WARN"
    timestamptz period_from
    timestamptz period_to
    numeric actual_value
    numeric limit_value
    varchar message_id
    timestamptz created_at
  }
  driver_work_events {
    bigint id PK
    bigint driver_id FK
    varchar event_type "SHIFT_START BREAK_START BREAK_END SHIFT_END"
    timestamptz occurred_at
    varchar source "APP MANUAL"
    bigint route_id FK
    uuid recorded_by FK
    timestamptz recorded_at
    bigint reverses_id FK, UK
    text reason
  }
  force_majeure_incidents {
    bigint id PK
    bigint driver_id FK
    bigint route_id FK
    varchar incident_type "ACCIDENT BREAKDOWN DISASTER OTHER"
    timestamptz occurred_at
    text description
    varchar evidence_s3_key
    uuid reported_by FK
    timestamptz reported_at
    uuid approved_by FK
    timestamptz approved_at
    timestamptz excluded_from
    timestamptz excluded_to
  }
```

> Tên bảng và tên cột trong sơ đồ phải **khớp từng ký tự** với mục 4 — lệch tên là sơ đồ nói một đằng, định nghĩa bảng nói một nẻo.
>
> Kiểu `text_array` trong sơ đồ là `TEXT[]` ở mục 4 (Mermaid không nhận dấu ngoặc vuông trong tên kiểu).

---

## 4. Định nghĩa bảng

**Quy ước chung cho mục 4**

- `IDENTITY` = `BIGINT GENERATED ALWAYS AS IDENTITY`. Bảng master kế thừa từ prototype giữ khoá mã nghiệp vụ dạng `VARCHAR` (`sku_id`, `customer_id`…, dữ liệu mẫu `CHI-002`, `CUS-003`); bảng master mới dùng khoá `IDENTITY` + một cột mã tự nhiên `UNIQUE`.
- Dải nhiệt `band` / `temperature_band` / `vehicle_band`: `VARCHAR(10)` với `CHECK (… IN ('AMBIENT','CHILLED','FROZEN'))`, khai một lần bằng domain `temp_band`. Không có FK tới `temperature_band_versions` vì mã dải là miền giá trị cố định; giao dịch cần ngưỡng thì lưu `band_version_id` (FK thật).
- **Khối cột vòng đời master (A9, DR-MST-01)** — 4 cột `lifecycle_status`, `proposed_by`, `approved_by`, `updated_at` ở các bảng master có đánh dấu. `lifecycle_status` ∈ `created` · `review` · `active` · `retired`, mặc định `created`; giao dịch chỉ được tham chiếu bản ghi `active` (API kiểm). `CHECK (approved_by IS NULL OR approved_by <> proposed_by)` — người đề xuất không tự duyệt. Lịch sử thay đổi giá trị nằm ở `audit_events` (before/after). Hai master mà giao dịch phải giữ phiên bản đã dùng (`temperature_band_versions`, `driving_rule_versions`) có phiên bản theo ngày hiệu lực thật.
- Khoảng hiệu lực `effective_from` / `effective_to` của các bảng `*_versions` luôn **nửa mở `[from, to)`**: phiên bản hiệu lực ngày D là dòng có `effective_from <= D AND (effective_to IS NULL OR D < effective_to)`; exclusion constraint dùng `daterange(effective_from, effective_to, '[)')`.
- Số lượng `NUMERIC(12,3)`, nhiệt độ `NUMERIC(5,1)`. Cột người thao tác là `UUID` FK `users.user_id`, `ON DELETE RESTRICT` (người dùng không bị xoá, chỉ `is_active = false`).
- "Tạo bởi / ngày" mọi bảng: AI draft (Claude) / 2026-12-06. "Sửa bởi / ngày": —.

### 4.1. `users`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Người dùng | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `users` | Sửa bởi / ngày | — |
| Overview | Một dòng cho mỗi người được dùng hệ thống. Tạo lần đầu khi đăng nhập OIDC thành công và ADM đã cấp vai trò; không có mật khẩu (xác thực, MFA ở IdP công ty — A1, IF-IDP-01). | Note | Thay `profiles` + `auth.users` của prototype. Undecided vì Q11: nhân viên kho thời vụ / tài xế không có tài khoản công ty thì cần thêm cách định danh khác |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID người dùng | `user_id` | UUID | N/A | Yes | `gen_random_uuid()` | Các cột `*_by` / `actor` trỏ vào đây |
| 2 | UNI | Định danh IdP | `idp_subject` | VARCHAR | 255 | Yes | | Claim `sub` của OIDC — khoá ghép tài khoản, không dùng email để ghép (email có thể đổi) |
| 3 | UNI | Email | `email` | VARCHAR | 255 | Yes | | Lưu chữ thường; dùng gửi mail relay (cảnh báo quá hạn E4) |
| 4 | | Họ tên | `full_name` | VARCHAR | 100 | Yes | | Lấy từ claim IdP. Hồ sơ tối thiểu (DR-PRIV-01) |
| 5 | | Ngôn ngữ | `locale` | VARCHAR | 5 | Yes | `'ja'` | `CHECK IN ('ja','vi')` (NFR ngôn ngữ) |
| 6 | | Đang hoạt động | `is_active` | BOOLEAN | N/A | Yes | `true` | Nghỉ việc → `false`, không xoá dòng (lịch sử trỏ vào) |
| 7 | | Ngày tạo | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `users_pkey` | `user_id` | Yes | Yes | |
| 2 | `uq_users_idp_subject` | `idp_subject` | No | Yes | Tra khi callback OIDC (AUTH-2) |
| 3 | `uq_users_email` | `lower(email)` | No | Yes | Index biểu thức |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| — | N/A | | | | Bảng gốc |

---

### 4.2. `user_roles`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Vai trò người dùng | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `user_roles` | Sửa bởi / ngày | — |
| Overview | Vai trò RBAC (8 mã, `spec-conventions.md` §2). Một người có thể nhiều vai trò. API đọc bảng này để kiểm quyền mỗi request. | Note | Prototype chỉ có `profiles.role` một giá trị (WM/WS/QA). Thu hồi vai trò = xoá dòng + ghi `audit_events` |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI, FK | ID người dùng | `user_id` | UUID | N/A | Yes | | |
| 2 | PRI | Vai trò | `role` | VARCHAR | 3 | Yes | | `CHECK IN ('ADM','WM','WS','QA','DSP','DRV','CS','AUD')` |
| 3 | FK | Người cấp | `granted_by` | UUID | N/A | No | | NULL chỉ cho tài khoản ADM khởi tạo lúc cài đặt. `CHECK (granted_by <> user_id)` — không tự cấp quyền |
| 4 | | Thời điểm cấp | `granted_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `user_roles_pkey` | `user_id`, `role` | Yes | Yes | |
| 2 | `idx_user_roles_role` | `role` | No | No | Lấy danh sách QA/WM nhận mail cảnh báo quá hạn |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_user_roles_user_id` | `user_id` | `users` | `user_id` | `ON DELETE RESTRICT` |
| 2 | `fk_user_roles_granted_by` | `granted_by` | `users` | `user_id` | |

---

### 4.3. `temperature_band_versions`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Phiên bản dải nhiệt | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `temperature_band_versions` | Sửa bởi / ngày | — |
| Overview | Ngưỡng của 3 dải nhiệt theo ngày hiệu lực (A4, BR-TEMP-01). Đổi ngưỡng = đóng phiên bản cũ (`effective_to`) và thêm phiên bản mới; không sửa phiên bản đã dùng. Giao dịch (`lots`, `inbound_checks`, `dispatch_checks`, `alarms`) lưu `band_version_id` đã dùng để đánh giá lại được. | Note | Biên tính là **trong dải** (5.0°C CHILLED đạt; 5.1°C vượt). Q1 chỉ đổi giá trị seed |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID phiên bản | `band_version_id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | | Mã dải | `band` | VARCHAR | 10 | Yes | | Domain `temp_band` |
| 3 | | Tên tiếng Nhật | `label_ja` | VARCHAR | 20 | Yes | | 常温 · 冷蔵 · 冷凍 |
| 4 | | Tên tiếng Việt | `label_vi` | VARCHAR | 30 | Yes | | thường · mát · đông |
| 5 | | Cận dưới (°C) | `min_c` | NUMERIC | 5,1 | No | NULL | NULL = không có cận dưới (FROZEN). `CHECK (min_c IS NULL OR max_c IS NULL OR min_c <= max_c)` |
| 6 | | Cận trên (°C) | `max_c` | NUMERIC | 5,1 | No | NULL | NULL = không có cận trên. `CHECK (min_c IS NOT NULL OR max_c IS NOT NULL)` |
| 7 | | Hiệu lực từ | `effective_from` | DATE | N/A | Yes | | Ngày JST, tính cả ngày này |
| 8 | | Hiệu lực đến | `effective_to` | DATE | N/A | No | NULL | Nửa mở `[effective_from, effective_to)`: **không** tính ngày này; NULL = còn hiệu lực. `CHECK (effective_to IS NULL OR effective_to > effective_from)` |
| 9 | FK | Người duyệt | `approved_by` | UUID | N/A | No | | Bắt buộc với phiên bản thêm qua màn hình (API kiểm, ≠ người đề xuất ghi ở `audit_events`); NULL chỉ cho bản seed khởi tạo |
| 10 | | Ngày tạo | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `temperature_band_versions_pkey` | `band_version_id` | Yes | Yes | |
| 2 | `ex_tbv_band_no_overlap` | `band WITH =`, `daterange(effective_from, effective_to, '[)') WITH &&` | No | — | **Exclusion constraint** (GiST, cần `btree_gist`): hai phiên bản của cùng một dải không được chồng ngày hiệu lực. Khoảng **nửa mở `[effective_from, effective_to)`** — phiên bản sau bắt đầu đúng ngày `effective_to` của phiên bản trước là hợp lệ (không chồng); `effective_to` NULL = vô cực. Đồng thời là index tra "phiên bản hiệu lực ngày D" |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_tbv_approved_by` | `approved_by` | `users` | `user_id` | |

**Seed** (giá trị `spec-conventions.md` §3; `effective_from` = ngày go-live, chưa chốt):

| `band` | `label_ja` | `label_vi` | `min_c` | `max_c` |
|---|---|---|---|---|
| `AMBIENT` | 常温 | thường | 15.0 | 25.0 |
| `CHILLED` | 冷蔵 | mát | 0.0 | 5.0 |
| `FROZEN` | 冷凍 | đông | NULL | -18.0 |

---

### 4.4. `skus`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Sản phẩm | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `skus` | Sửa bởi / ngày | — |
| Overview | Danh mục SKU: dải nhiệt bảo quản, loại hạn 賞味/消費, làn truy xuất gạo / bò / nội bộ (A5, BR-EXP-01). | Note | Giữ nguyên cột prototype; thêm khối cột vòng đời master |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã SKU | `sku_id` | VARCHAR | 20 | Yes | | Mã nghiệp vụ, vd. `CHI-002` |
| 2 | | Tên tiếng Nhật | `name_ja` | VARCHAR | 200 | Yes | | |
| 3 | | Tên tiếng Việt | `name_vi` | VARCHAR | 200 | Yes | | |
| 4 | | Đơn vị đóng gói | `package_unit` | VARCHAR | 20 | Yes | | |
| 5 | | Dải nhiệt | `temperature_band` | VARCHAR | 10 | Yes | | Domain `temp_band`. So với vị trí / nhiệt đo khi nhập, xuất (BR-TEMP-02) |
| 6 | | Loại hạn | `expiry_type` | VARCHAR | 12 | Yes | | `CHECK IN ('BEST_BEFORE','USE_BY')`. `USE_BY` (消費期限) chặn cứng; `BEST_BEFORE` (賞味期限) cảnh báo + khung hạn |
| 7 | | Làn truy xuất | `trace_lane` | VARCHAR | 10 | Yes | | `CHECK IN ('rice','beef','internal')`. `rice` bắt buộc `lots.rice_origin`; `beef` bắt buộc `lots.beef_individual_id` (BR-TRACE-01/02, API kiểm) |
| 8 | | Trạng thái vòng đời | `lifecycle_status` | VARCHAR | 10 | Yes | `'created'` | Khối cột vòng đời master |
| 9 | FK | Người đề xuất | `proposed_by` | UUID | N/A | No | | NULL cho dữ liệu nạp lúc khởi tạo |
| 10 | FK | Người duyệt | `approved_by` | UUID | N/A | No | | `≠ proposed_by` |
| 11 | | Ngày cập nhật | `updated_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `skus_pkey` | `sku_id` | Yes | Yes | |
| 2 | `idx_skus_temperature_band` | `temperature_band` | No | No | Tồn theo dải (DASH-1) |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_skus_proposed_by` | `proposed_by` | `users` | `user_id` | |
| 2 | `fk_skus_approved_by` | `approved_by` | `users` | `user_id` | |

> `temperature_band` không có FK — xem quy ước chung mục 4 (prototype FK tới `temperature_bands.band`; bảng đó nay có nhiều phiên bản mỗi dải nên không làm đích FK theo mã dải được).

---

### 4.5. `customers`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Khách hàng | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `customers` | Sửa bởi / ngày | — |
| Overview | Khách hàng nhận hàng (A6). 日付逆転 so theo khách × SKU, không mượn lịch sử khách khác. | Note | Có ở prototype; thêm khối cột vòng đời |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã khách | `customer_id` | VARCHAR | 20 | Yes | | vd. `CUS-003`; trùng mã khách bên ERP (H1) |
| 2 | | Tên khách | `name` | VARCHAR | 200 | Yes | | |
| 3 | | Trạng thái vòng đời | `lifecycle_status` | VARCHAR | 10 | Yes | `'created'` | Khối cột vòng đời master |
| 4 | FK | Người đề xuất | `proposed_by` | UUID | N/A | No | | |
| 5 | FK | Người duyệt | `approved_by` | UUID | N/A | No | | `≠ proposed_by` |
| 6 | | Ngày cập nhật | `updated_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `customers_pkey` | `customer_id` | Yes | Yes | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_customers_proposed_by` | `proposed_by` | `users` | `user_id` | |
| 2 | `fk_customers_approved_by` | `approved_by` | `users` | `user_id` | |

---

### 4.6. `delivery_points`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Điểm giao | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `delivery_points` | Sửa bởi / ngày | — |
| Overview | Điểm giao của khách: địa chỉ, toạ độ cho ma trận quãng đường (F3), khung giờ nhận hàng và service time cho VRP (F4a), điều kiện giao mặc định cho POD (F9). | Note | Mới. Không lưu tên / số điện thoại người nhận (DR-PRIV-01 — hồ sơ người nhận tối thiểu) |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID điểm giao | `point_id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | FK | Mã khách | `customer_id` | VARCHAR | 20 | Yes | | |
| 3 | | Tên điểm | `name` | VARCHAR | 200 | Yes | | vd. tên cửa hàng / trung tâm phân phối |
| 4 | | Địa chỉ | `address` | VARCHAR | 300 | Yes | | |
| 5 | | Vĩ độ | `lat` | NUMERIC | 9,6 | Yes | | `CHECK (lat BETWEEN -90 AND 90)` |
| 6 | | Kinh độ | `lng` | NUMERIC | 9,6 | Yes | | `CHECK (lng BETWEEN -180 AND 180)` |
| 7 | | Nhận hàng từ | `receive_from` | TIME | N/A | Yes | | Giờ JST. Khung giờ nhận (BR_TIME_WINDOW, M_47) |
| 8 | | Nhận hàng đến | `receive_to` | TIME | N/A | Yes | | `CHECK (receive_to > receive_from)` — khung qua nửa đêm chưa hỗ trợ (DBQ-08) |
| 9 | | Thời gian dỡ hàng (phút) | `service_minutes` | SMALLINT | N/A | Yes | `15` | `CHECK (service_minutes >= 0)` |
| 10 | | Điều kiện giao mặc định | `default_delivery_term` | VARCHAR | 10 | Yes | `'AT_DOOR'` | `CHECK IN ('ON_TRUCK','AT_DOOR')` (車上 / 軒先) |
| 11 | | Trạng thái vòng đời | `lifecycle_status` | VARCHAR | 10 | Yes | `'created'` | Khối cột vòng đời master |
| 12 | FK | Người đề xuất | `proposed_by` | UUID | N/A | No | | |
| 13 | FK | Người duyệt | `approved_by` | UUID | N/A | No | | `≠ proposed_by` |
| 14 | | Ngày cập nhật | `updated_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `delivery_points_pkey` | `point_id` | Yes | Yes | |
| 2 | `uq_delivery_points_point_customer` | `point_id`, `customer_id` | No | Yes | Đích của FK ghép từ `delivery_orders` / `shipment_history` — bảo đảm điểm giao thuộc đúng khách của đơn |
| 3 | `idx_delivery_points_customer_id` | `customer_id` | No | No | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_delivery_points_customer_id` | `customer_id` | `customers` | `customer_id` | `ON DELETE RESTRICT` |
| 2 | `fk_delivery_points_proposed_by` | `proposed_by` | `users` | `user_id` | |
| 3 | `fk_delivery_points_approved_by` | `approved_by` | `users` | `user_id` | |

---

### 4.7. `suppliers`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Nhà cung cấp | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `suppliers` | Sửa bởi / ngày | — |
| Overview | Nhà cung cấp gửi hàng nhập (A6). | Note | Có ở prototype; thêm khối cột vòng đời. A6 ghi "NCC gắn làn truy xuất" — hiện làn truy xuất ở `skus.trace_lane`, chưa thêm cột ở đây (DBQ-07) |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã NCC | `supplier_id` | VARCHAR | 20 | Yes | | |
| 2 | | Tên NCC | `name` | VARCHAR | 200 | Yes | | |
| 3 | | Trạng thái vòng đời | `lifecycle_status` | VARCHAR | 10 | Yes | `'created'` | Khối cột vòng đời master |
| 4 | FK | Người đề xuất | `proposed_by` | UUID | N/A | No | | |
| 5 | FK | Người duyệt | `approved_by` | UUID | N/A | No | | `≠ proposed_by` |
| 6 | | Ngày cập nhật | `updated_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `suppliers_pkey` | `supplier_id` | Yes | Yes | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_suppliers_proposed_by` | `proposed_by` | `users` | `user_id` | |
| 2 | `fk_suppliers_approved_by` | `approved_by` | `users` | `user_id` | |

---

### 4.8. `customer_sku_agreements`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Hợp đồng khách – SKU | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `customer_sku_agreements` | Sửa bởi / ngày | — |
| Overview | Điều kiện giao 車上/軒先 và quy tắc khung hạn giao (納品期限) cho từng khách × SKU (A10, BR-DELWIN-01). Phân bổ (OUT-2/OUT-3) đọc `window_rule` để tính hạn chót giao. | Note | Có ở prototype. `window_rule IS NULL` = **chưa thoả thuận → không phân bổ**, chuyển business review (BR_NO_WINDOW_RULE, M_23) |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã hợp đồng | `agreement_id` | VARCHAR | 20 | Yes | | |
| 2 | FK | Mã khách | `customer_id` | VARCHAR | 20 | Yes | | |
| 3 | FK | Mã SKU | `sku_id` | VARCHAR | 20 | Yes | | |
| 4 | | Điều kiện giao | `delivery_term` | VARCHAR | 10 | Yes | | `CHECK IN ('ON_TRUCK','AT_DOOR')`. Ưu tiên so với `delivery_points.default_delivery_term` chưa chốt (DBQ-04) |
| 5 | | Quy tắc khung hạn | `window_rule` | VARCHAR | 16 | No | NULL | `CHECK IN ('ONE_THIRD','ONE_HALF','LABEL_DATE_ONLY')`. NULL = chưa thoả thuận. Hạn chót = ngày SX + floor((hạn − ngày SX) × 1/3 hoặc 1/2) |
| 6 | | Trạng thái vòng đời | `lifecycle_status` | VARCHAR | 10 | Yes | `'created'` | Khối cột vòng đời master |
| 7 | FK | Người đề xuất | `proposed_by` | UUID | N/A | No | | |
| 8 | FK | Người duyệt | `approved_by` | UUID | N/A | No | | `≠ proposed_by` |
| 9 | | Ngày cập nhật | `updated_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `customer_sku_agreements_pkey` | `agreement_id` | Yes | Yes | |
| 2 | `uq_csa_customer_sku` | `customer_id`, `sku_id` | No | Yes | Một hợp đồng mỗi khách × SKU (giữ từ prototype); đường tra khi phân bổ |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_csa_customer_id` | `customer_id` | `customers` | `customer_id` | |
| 2 | `fk_csa_sku_id` | `sku_id` | `skus` | `sku_id` | |
| 3 | `fk_csa_proposed_by` | `proposed_by` | `users` | `user_id` | |
| 4 | `fk_csa_approved_by` | `approved_by` | `users` | `user_id` | |

---

### 4.9. `warehouse_locations`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Vị trí kho | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `warehouse_locations` | Sửa bởi / ngày | — |
| Overview | Vị trí kệ: khu, dải nhiệt, sức chứa, cờ cách ly (khu `-Q`), cờ đóng (A3, FR-INV-01). Gợi ý cất hàng (B4) chọn vị trí cùng dải, chưa đóng, còn sức chứa. | Note | Mới; prototype lưu text tự do `lots.location` và sinh vị trí cách ly `{chữ đầu dải}-Q-01` |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã vị trí | `location_code` | VARCHAR | 20 | Yes | | vd. `C-A-01`, vị trí cách ly `C-Q-01` |
| 2 | | Khu | `zone` | VARCHAR | 20 | Yes | | Khớp giá trị `logger_devices.zone` (không có bảng khu riêng) |
| 3 | | Dải nhiệt | `band` | VARCHAR | 10 | Yes | | Domain `temp_band`. Lô SKU khác dải → chặn cất (BR_BAND_MISMATCH) |
| 4 | | Sức chứa | `capacity` | NUMERIC | 10,2 | Yes | | `CHECK (capacity >= 0)`. Đơn vị (pallet / kg / ô) chưa chốt — DBQ-06 |
| 5 | | Là vị trí cách ly | `is_quarantine` | BOOLEAN | N/A | Yes | `false` | Lô `quarantine` phải nằm ở vị trí `true` (API kiểm) |
| 6 | | Đã đóng | `is_closed` | BOOLEAN | N/A | Yes | `false` | Đóng → không gợi ý, không cho cất |
| 7 | | Trạng thái vòng đời | `lifecycle_status` | VARCHAR | 10 | Yes | `'created'` | Khối cột vòng đời master |
| 8 | FK | Người đề xuất | `proposed_by` | UUID | N/A | No | | |
| 9 | FK | Người duyệt | `approved_by` | UUID | N/A | No | | `≠ proposed_by` |
| 10 | | Ngày cập nhật | `updated_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `warehouse_locations_pkey` | `location_code` | Yes | Yes | |
| 2 | `idx_wl_band_zone` | `band`, `zone` | No | No | Gợi ý vị trí (B4) |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_wl_proposed_by` | `proposed_by` | `users` | `user_id` | |
| 2 | `fk_wl_approved_by` | `approved_by` | `users` | `user_id` | |

---

### 4.10. `logger_devices`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Thiết bị logger | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `logger_devices` | Sửa bởi / ngày | — |
| Overview | Datalogger nhiệt: khu đặt, dải nhiệt của khu, múi giờ của đồng hồ thiết bị (để đổi giờ trong CSV sang UTC), thời gian vận hành (E2). | Note | Undecided vì Q4 (hãng, định dạng file, tần suất) — có thể cần thêm cột serial / model / hiệu chuẩn |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã thiết bị | `device_id` | VARCHAR | 30 | Yes | | Mã ghi trong file CSV |
| 2 | | Dải nhiệt | `band` | VARCHAR | 10 | Yes | | Domain `temp_band`; dải dùng để đánh giá bản ghi |
| 3 | | Khu | `zone` | VARCHAR | 20 | Yes | | Khớp `warehouse_locations.zone` |
| 4 | | Múi giờ thiết bị | `timezone` | VARCHAR | 40 | Yes | `'Asia/Tokyo'` | Tên IANA. Giờ trong CSV không có offset → diễn giải theo cột này (E1) |
| 5 | | Vận hành từ | `active_from` | DATE | N/A | Yes | | |
| 6 | | Vận hành đến | `active_to` | DATE | N/A | No | NULL | NULL = đang vận hành. `CHECK (active_to IS NULL OR active_to > active_from)`. Bản ghi ngoài khoảng → loại dòng khi import |
| 7 | | Ngày tạo | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `logger_devices_pkey` | `device_id` | Yes | Yes | |
| 2 | `idx_logger_devices_zone` | `zone` | No | No | Biểu đồ nhiệt theo khu (E3) |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| — | N/A | | | | `zone` không có FK vì khu chưa là bảng riêng |

---

### 4.11. `vehicles`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Xe | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `vehicles` | Sửa bởi / ngày | — |
| Overview | Xe giao hàng: biển số, loại xe, tải trọng tối đa (A7, F4a). Khoang nhiệt ở `vehicle_compartments`. | Note | Mới. 10–30 xe/ngày (NFR). Undecided vì Q6 (số xe, xe nhiều khoang, nhiều kho xuất phát → có thể cần `depot`) |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID xe | `vehicle_id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | UNI | Biển số | `plate_no` | VARCHAR | 20 | Yes | | |
| 3 | | Loại xe | `vehicle_type` | VARCHAR | 30 | Yes | | vd. 2t冷凍車, 4t冷蔵車 |
| 4 | | Tải trọng tối đa (kg) | `max_payload_kg` | NUMERIC | 8,1 | Yes | | `CHECK (max_payload_kg > 0)` |
| 5 | | Đang dùng | `is_active` | BOOLEAN | N/A | Yes | `true` | Xe nghỉ / thanh lý → `false`; thay đổi ghi `audit_events` |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `vehicles_pkey` | `vehicle_id` | Yes | Yes | |
| 2 | `uq_vehicles_plate_no` | `plate_no` | No | Yes | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| — | N/A | | | | Bảng gốc |

---

### 4.12. `vehicle_compartments`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Khoang xe | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `vehicle_compartments` | Sửa bởi / ngày | — |
| Overview | Khoang nhiệt của xe; xe một khoang có đúng 1 dòng. VRP chỉ xếp đơn vào xe có khoang đúng dải (BR_COMPARTMENT_BAND, M_48); kiểm xuất (OUT-4) ghi khoang đã đo nhiệt. | Note | Mới. Q6 |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI, FK | ID xe | `vehicle_id` | BIGINT | N/A | Yes | | |
| 2 | PRI | Số khoang | `compartment_no` | SMALLINT | N/A | Yes | | `CHECK (compartment_no >= 1)` |
| 3 | | Dải nhiệt | `band` | VARCHAR | 10 | Yes | | Domain `temp_band` |
| 4 | | Sức chứa (kg) | `capacity_kg` | NUMERIC | 8,1 | Yes | | `CHECK (capacity_kg > 0)`; tổng các khoang ≤ `max_payload_kg` (API kiểm) |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `vehicle_compartments_pkey` | `vehicle_id`, `compartment_no` | Yes | Yes | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_vc_vehicle_id` | `vehicle_id` | `vehicles` | `vehicle_id` | `ON DELETE RESTRICT` |

---

### 4.13. `drivers`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Tài xế | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `drivers` | Sửa bởi / ngày | — |
| Overview | Hồ sơ tài xế tối thiểu (A2, DR-PRIV-01): liên kết tài khoản đăng nhập, mã nhân viên, có thoả thuận lao động hay không (quyết định ngưỡng năm 3.300h/3.400h, tháng 284h/310h — F1). | Note | Mới. Họ tên lấy từ `users.full_name`, không lưu lại. Undecided vì Q11: tài xế không có tài khoản công ty thì `user_id NOT NULL` phải xem lại |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID tài xế | `driver_id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | UNI, FK | ID người dùng | `user_id` | UUID | N/A | Yes | | Một tài khoản – một tài xế; tài khoản phải có vai trò `DRV` (API kiểm). DLV-5/DLV-6 tra theo người đang đăng nhập |
| 3 | UNI | Mã nhân viên | `employee_code` | VARCHAR | 20 | Yes | | Khớp hệ thống chấm công (Q10) |
| 4 | | Có thoả thuận lao động | `has_labor_agreement` | BOOLEAN | N/A | Yes | `false` | `true` → dùng mức "thoả thuận" của `R_ANNUAL_BINDING`, `R_MONTHLY_BINDING` |
| 5 | | Ngày tạo | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `drivers_pkey` | `driver_id` | Yes | Yes | |
| 2 | `uq_drivers_user_id` | `user_id` | No | Yes | |
| 3 | `uq_drivers_employee_code` | `employee_code` | No | Yes | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_drivers_user_id` | `user_id` | `users` | `user_id` | `ON DELETE RESTRICT` |

---

### 4.14. `driving_rule_versions`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Phiên bản quy tắc giờ lái | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `driving_rule_versions` | Sửa bởi / ngày | — |
| Overview | Ngưỡng giờ lái theo 改善基準告示 sửa đổi 2024 (F1, FR-SCH-02), theo ngày hiệu lực. Phương án tuyến lưu `rule_version_id` đã dùng khi kiểm và phát hành (DR-ROUTE-01). | Note | Mới. Đổi luật = thêm phiên bản, không sửa phiên bản đã có tuyến tham chiếu |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID phiên bản | `rule_version_id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | | Hiệu lực từ | `effective_from` | DATE | N/A | Yes | | Bản đầu: 2024-04-01 |
| 3 | | Hiệu lực đến | `effective_to` | DATE | N/A | No | NULL | Nửa mở `[effective_from, effective_to)`: **không** tính ngày `effective_to`; NULL = còn hiệu lực. `CHECK (effective_to IS NULL OR effective_to > effective_from)` |
| 4 | | Bộ quy tắc | `rules` | JSONB | N/A | Yes | | `{ "<rule_code>": { … } }`, khoá ngoài = mã quy tắc §3 (`R_DAILY_BINDING`, `R_CONTINUOUS`…). Khoá trong cho phép: `warn`, `hard` (ngưỡng thường), `warn_agreement`, `hard_agreement` (mức khi `drivers.has_labor_agreement`), `anchor_date` (起算日 của chu kỳ 2 tuần, dạng `YYYY-MM-DD`, dùng cho `R_DRIVING_2WEEK`), `break_min_minutes` (mỗi lần nghỉ tối thiểu), `break_total_minutes` (tổng nghỉ cần có, dùng cho `R_CONTINUOUS`). Ngưỡng tính bằng **phút** (năm/tháng cũng quy ra phút). `CHECK (jsonb_typeof(rules) = 'object')`; cấu trúc chi tiết API kiểm bằng JSON schema |
| 5 | FK | Người duyệt | `approved_by` | UUID | N/A | No | | NULL chỉ cho bản seed; bản thêm qua màn hình bắt buộc, ≠ người đề xuất |
| 6 | | Ngày tạo | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

Ví dụ `rules`: `{"R_DAILY_BINDING": {"warn": 780, "hard": 900}, "R_CONTINUOUS": {"warn": 240, "hard": 240, "break_min_minutes": 10, "break_total_minutes": 30}, "R_MONTHLY_BINDING": {"warn": 17040, "hard": 17040, "warn_agreement": 17040, "hard_agreement": 18600}, "R_DRIVING_2WEEK": {"warn": 2640, "hard": 2640, "anchor_date": "2024-04-01"}}`.

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `driving_rule_versions_pkey` | `rule_version_id` | Yes | Yes | |
| 2 | `ex_drv_no_overlap` | `daterange(effective_from, effective_to, '[)') WITH &&` | No | — | **Exclusion constraint** (GiST): các phiên bản không chồng ngày hiệu lực. Khoảng **nửa mở `[effective_from, effective_to)`**; NULL = vô cực |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_drv_approved_by` | `approved_by` | `users` | `user_id` | |

---

### 4.15. `inbound_appointments`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Lịch hẹn nhập | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `inbound_appointments` | Sửa bởi / ngày | — |
| Overview | Lịch hẹn nhập: nhà cung cấp, ETA, dải nhiệt xe (B1, FR-REC-01). Tạo tay hoặc từ file ERP `inbound` (H1). | Note | Có ở prototype; thêm `external_ref`, `created_by`, `created_at` |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã lịch hẹn | `appointment_id` | VARCHAR | 20 | Yes | | |
| 2 | FK | Mã NCC | `supplier_id` | VARCHAR | 20 | Yes | | |
| 3 | | Giờ đến dự kiến | `eta` | TIMESTAMPTZ | N/A | Yes | | |
| 4 | | Dải nhiệt xe | `vehicle_band` | VARCHAR | 10 | Yes | | Domain `temp_band` |
| 5 | UNI | Mã tham chiếu ngoài | `external_ref` | VARCHAR | 64 | No | NULL | Idempotency key của file ERP; NULL = nhập tay. Trùng mã tham chiếu khi nhập tay chỉ **cảnh báo** (B1) — API kiểm, không phải UNIQUE |
| 6 | FK | Người tạo | `created_by` | UUID | N/A | No | | NULL = batch ERP |
| 7 | | Ngày tạo | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `inbound_appointments_pkey` | `appointment_id` | Yes | Yes | |
| 2 | `uq_inbound_appointments_external_ref` | `external_ref` | No | Yes | NULL không tính trùng |
| 3 | `idx_inbound_appointments_eta` | `eta` | No | No | INB-1 lọc theo ngày |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_ia_supplier_id` | `supplier_id` | `suppliers` | `supplier_id` | |
| 2 | `fk_ia_created_by` | `created_by` | `users` | `user_id` | |

---

### 4.16. `inbound_lines`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Dòng hàng nhập dự kiến | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `inbound_lines` | Sửa bởi / ngày | — |
| Overview | Dòng SKU × số lượng dự kiến của một lịch hẹn; WS kiểm từng dòng ở `INBOUND_CHECK` (INB-1, INB-2). | Note | Giữ nguyên prototype |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã dòng nhập | `line_id` | VARCHAR | 20 | Yes | | |
| 2 | FK | Mã lịch hẹn | `appointment_id` | VARCHAR | 20 | Yes | | |
| 3 | FK | Mã SKU | `sku_id` | VARCHAR | 20 | Yes | | |
| 4 | | Số lượng dự kiến | `expected_qty` | NUMERIC | 12,3 | Yes | | `CHECK (expected_qty > 0)` |
| 5 | | Trạng thái | `status` | VARCHAR | 10 | Yes | `'PENDING'` | `CHECK IN ('PENDING','DONE')`. INB-2 khoá dòng `FOR UPDATE`, chỉ kiểm khi `PENDING` |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `inbound_lines_pkey` | `line_id` | Yes | Yes | |
| 2 | `idx_inbound_lines_appointment_id` | `appointment_id` | No | No | |
| 3 | `idx_inbound_lines_status` | `status` | No | No | INB-1 lọc dòng chờ kiểm |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_inbound_lines_appointment_id` | `appointment_id` | `inbound_appointments` | `appointment_id` | |
| 2 | `fk_inbound_lines_sku_id` | `sku_id` | `skus` | `sku_id` | |

---

### 4.17. `inbound_checks`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Kết quả kiểm hàng nhập | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `inbound_checks` | Sửa bởi / ngày | — |
| Overview | Kết quả kiểm từng dòng nhập: nhiệt đo, bao bì, quyết định nhận / cách ly / từ chối, ảnh (B2, FR-REC-02/03/05). Bao bì hỏng → `REJECTED`, không tạo lô; nhiệt ngoài dải → `QUARANTINED`, lô vào vị trí cách ly. | Note | **Chỉ ghi thêm** (append-only). Có ở prototype; thêm `idempotency_key`, `request_hash`, dữ liệu đã nhập (`qty`, `supplier_lot`, `production_date`, `expiry_date`, `location_code`, `rice_origin`, `beef_individual_id`, `note` — giữ được cả khi từ chối, không có lô), `band_version_id`, `photo_s3_keys` |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | UNI | Idempotency key | `idempotency_key` | VARCHAR | 64 | Yes | | Header `Idempotency-Key` của INB-2 (máy cầm tay retry khi mạng chập chờn). Cùng key + cùng `request_hash` → trả lại kết quả cũ; cùng key khác hash → DUPLICATE |
| 3 | | Hash nội dung request | `request_hash` | CHAR | 64 | Yes | | SHA-256 hex của body đã chuẩn hoá. `CHECK (request_hash ~ '^[0-9a-f]{64}$')` |
| 4 | FK | Mã dòng nhập | `line_id` | VARCHAR | 20 | Yes | | |
| 5 | FK | Mã lô | `lot_id` | VARCHAR | 30 | No | NULL | `CHECK ((decision = 'REJECTED') = (lot_id IS NULL))` — từ chối thì không có lô |
| 6 | | Số lượng kiểm | `qty` | NUMERIC | 12,3 | Yes | | `CHECK (qty > 0)`. Số lượng của lần kiểm này (nhận / cách ly / từ chối) |
| 7 | | Lô NCC | `supplier_lot` | VARCHAR | 50 | Yes | | Giá trị WS nhập — giữ cả khi `REJECTED` (không có dòng `lots`) |
| 8 | | Ngày sản xuất | `production_date` | DATE | N/A | Yes | | |
| 9 | | Hạn dùng | `expiry_date` | DATE | N/A | Yes | | `CHECK (expiry_date >= production_date)` (như `lots`) |
| 10 | FK | Vị trí cất | `location_code` | VARCHAR | 20 | No | NULL | NULL khi `REJECTED`; `QUARANTINED` → vị trí `is_quarantine = true`. `CHECK ((decision = 'REJECTED') = (location_code IS NULL))` |
| 11 | | Nguồn gốc gạo | `rice_origin` | VARCHAR | 200 | No | NULL | Như `lots.rice_origin` (BR-TRACE-01) |
| 12 | | Mã cá thể bò | `beef_individual_id` | CHAR | 10 | No | NULL | `CHECK (beef_individual_id IS NULL OR beef_individual_id ~ '^[0-9]{10}$')` (BR-TRACE-02) |
| 13 | | Nhiệt đo (°C) | `measured_temp_c` | NUMERIC | 5,1 | Yes | | |
| 14 | FK | Phiên bản dải đã dùng | `band_version_id` | BIGINT | N/A | Yes | | Phiên bản của dải SKU hiệu lực lúc kiểm — đánh giá lại được khi ngưỡng đổi |
| 15 | | Bao bì đạt | `package_ok` | BOOLEAN | N/A | Yes | | |
| 16 | | Quyết định | `decision` | VARCHAR | 12 | Yes | | `CHECK IN ('ACCEPTED','QUARANTINED','REJECTED')` |
| 17 | | Lý do | `reason` | TEXT | N/A | No | | Bắt buộc khi khác `ACCEPTED`: `CHECK (decision = 'ACCEPTED' OR reason IS NOT NULL)`. Mã lý do theo `error-codes.md` (BR_PACKAGE_DAMAGED, BR_INBOUND_TEMP_OUT_OF_BAND…) + mô tả |
| 18 | | Ghi chú | `note` | TEXT | N/A | No | NULL | Ghi chú tự do của WS |
| 19 | | Ảnh (khoá S3) | `photo_s3_keys` | TEXT[] | N/A | Yes | `'{}'` | Khoá đối tượng S3, không lưu ảnh trong DB |
| 20 | FK | Người kiểm | `checked_by` | UUID | N/A | Yes | | |
| 21 | | Thời điểm kiểm | `checked_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `inbound_checks_pkey` | `id` | Yes | Yes | |
| 2 | `uq_inbound_checks_idempotency_key` | `idempotency_key` | No | Yes | Retry INB-2 không ghi lần kiểm thứ hai |
| 3 | `idx_inbound_checks_line_id` | `line_id` | No | No | Không UNIQUE: nhận một phần / từ chối một phần theo số lượng (FR-REC-03) có thể sinh nhiều dòng — DBQ-05 |
| 4 | `idx_inbound_checks_lot_id` | `lot_id` | No | No | Truy xuất (E6) |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_inbound_checks_line_id` | `line_id` | `inbound_lines` | `line_id` | |
| 2 | `fk_inbound_checks_lot_id` | `lot_id` | `lots` | `lot_id` | |
| 3 | `fk_inbound_checks_band_version_id` | `band_version_id` | `temperature_band_versions` | `band_version_id` | |
| 4 | `fk_inbound_checks_checked_by` | `checked_by` | `users` | `user_id` | |
| 5 | `fk_inbound_checks_location_code` | `location_code` | `warehouse_locations` | `location_code` | |

---

### 4.18. `lots`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Lô hàng | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `lots` | Sửa bởi / ngày | — |
| Overview | Lô tạo khi nhận hàng (FR-REC-04, DR-LOT-01): lô NCC, ngày SX, hạn, số lượng nhận và khả dụng, vị trí, trạng thái, mã truy xuất gạo / bò. Phân bổ trừ `qty_available`; mọi thay đổi trạng thái / số lượng đi kèm một dòng `lot_events`. | Note | Có ở prototype. `location` (text) → `location_code` (FK); thêm `band_version_id`, `updated_at`. Giữ các CHECK của prototype |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã lô | `lot_id` | VARCHAR | 30 | Yes | | WS nhập / quét khi kiểm nhập; trùng → DUPLICATE (retry không tạo lô thứ hai) |
| 2 | FK | Mã SKU | `sku_id` | VARCHAR | 20 | Yes | | |
| 3 | FK | Mã NCC | `supplier_id` | VARCHAR | 20 | Yes | | |
| 4 | | Lô NCC | `supplier_lot` | VARCHAR | 50 | Yes | | |
| 5 | | Ngày sản xuất | `production_date` | DATE | N/A | Yes | | |
| 6 | | Hạn dùng | `expiry_date` | DATE | N/A | Yes | | `CHECK (expiry_date >= production_date)`. 賞味/消費 theo `skus.expiry_type`. Dùng cho FEFO, 消費期限, khung hạn, 日付逆転 |
| 7 | | Thời điểm nhận | `received_at` | TIMESTAMPTZ | N/A | Yes | `now()` | Cùng hạn → nhận trước xuất trước (BR-FEFO-01) |
| 8 | | Số lượng nhận | `qty_received` | NUMERIC | 12,3 | Yes | | `CHECK (qty_received >= 0)` |
| 9 | | Số lượng khả dụng | `qty_available` | NUMERIC | 12,3 | Yes | | `CHECK (qty_available >= 0)` và `CHECK (qty_available <= qty_received)` — chặn trừ âm khi hai người phân bổ cùng lúc (lớp phòng thủ sau khoá dòng). **Trừ lúc phân bổ (OUT-3)**, kiểm xuất (OUT-4) không trừ lần nữa; huỷ đơn cộng lại. Không có cột `qty_on_hand` — tồn thực tế = `qty_available` + phân bổ chưa xuất (tính từ `order_line_allocations`) |
| 10 | FK | Vị trí | `location_code` | VARCHAR | 20 | Yes | | Lô `quarantine` ở vị trí `is_quarantine = true` |
| 11 | FK | Phiên bản dải lúc nhận | `band_version_id` | BIGINT | N/A | Yes | | **Band version used at receipt** (A4: giao dịch cũ giữ phiên bản đã dùng) |
| 12 | | Trạng thái | `status` | VARCHAR | 12 | Yes | | `CHECK IN ('available','quarantine','scrapped')`. Chuyển hợp lệ: `available ↔ quarantine`, `quarantine → scrapped` (INV-3, BR_INVALID_STATUS_TRANSITION). Lô cách ly không phân bổ, không xuất |
| 13 | | Nguồn gốc gạo | `rice_origin` | VARCHAR | 200 | No | NULL | Bắt buộc khi `skus.trace_lane = 'rice'` (BR-TRACE-01, API kiểm) |
| 14 | | Mã cá thể bò | `beef_individual_id` | CHAR | 10 | No | NULL | `CHECK (beef_individual_id IS NULL OR beef_individual_id ~ '^[0-9]{10}$')` (BR-TRACE-02); bắt buộc khi làn `beef` |
| 15 | | Ngày cập nhật | `updated_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `lots_pkey` | `lot_id` | Yes | Yes | |
| 2 | `idx_lots_sku_status_expiry` | `sku_id`, `status`, `expiry_date`, `received_at` | No | No | Lô ứng viên FEFO (OUT-2). Mở rộng từ `lots_sku_status` của prototype |
| 3 | `idx_lots_location_code` | `location_code` | No | No | Tính sức chứa đã dùng (B4), tra cứu theo vị trí |
| 4 | `idx_lots_expiry_date` | `expiry_date` | No | No | Báo cáo cận hạn (G1), INV-1 `expiry_before` |
| 5 | `idx_lots_supplier_lot` | `supplier_id`, `supplier_lot` | No | No | Truy xuất theo lô NCC (E6) |
| 6 | `idx_lots_beef_individual_id` | `beef_individual_id` | No | No | Partial `WHERE beef_individual_id IS NOT NULL`. Truy xuất mã bò (E6) |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_lots_sku_id` | `sku_id` | `skus` | `sku_id` | |
| 2 | `fk_lots_supplier_id` | `supplier_id` | `suppliers` | `supplier_id` | |
| 3 | `fk_lots_location_code` | `location_code` | `warehouse_locations` | `location_code` | |
| 4 | `fk_lots_band_version_id` | `band_version_id` | `temperature_band_versions` | `band_version_id` | |

---

### 4.19. `lot_events`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Sự kiện lô | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `lot_events` | Sửa bởi / ngày | — |
| Overview | Lịch sử bất biến của lô (FR-INV-05, C4): nhận, đổi trạng thái (bắt buộc lý do), phân bổ, gỡ phân bổ, xuất. INV-2 hiển thị bảng này. | Note | **Chỉ ghi thêm.** Sửa sai = ghi sự kiện mới (vd. đổi trạng thái ngược lại) kèm lý do, không sửa dòng cũ. Có ở prototype; thêm CHECK `event_type`, cột `qty_delta`, `order_id` |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | FK | Mã lô | `lot_id` | VARCHAR | 30 | Yes | | |
| 3 | | Loại sự kiện | `event_type` | VARCHAR | 30 | Yes | | Đủ 5 giá trị: `CHECK IN ('received','status_changed','allocated','allocation_released','dispatched')` — `received` nhận hàng (INB-2); `status_changed` cách ly / giải phóng / huỷ (INV-3); `allocated` phân bổ (OUT-3); `allocation_released` giải phóng phân bổ (huỷ đơn / gỡ phân bổ); `dispatched` xuất (OUT-4) |
| 4 | | Trạng thái trước | `from_status` | VARCHAR | 12 | No | NULL | Có khi `status_changed` |
| 5 | | Trạng thái sau | `to_status` | VARCHAR | 12 | No | NULL | Có khi `received`, `status_changed` |
| 6 | | Thay đổi số lượng | `qty_delta` | NUMERIC | 12,3 | No | NULL | Âm khi `allocated`, dương khi `allocation_released` (thay đổi của `qty_available`). Prototype ghi số lượng trong `reason` |
| 7 | FK | Mã đơn | `order_id` | VARCHAR | 30 | No | NULL | Bắt buộc với sự kiện theo đơn: `CHECK (event_type NOT IN ('allocated','allocation_released','dispatched') OR order_id IS NOT NULL)` |
| 8 | | Lý do | `reason` | TEXT | N/A | No | | `CHECK (event_type <> 'status_changed' OR length(trim(reason)) > 0)` — đổi trạng thái bắt buộc lý do |
| 9 | FK | Người thực hiện | `actor` | UUID | N/A | No | | NULL = tác vụ hệ thống |
| 10 | | Thời điểm | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `lot_events_pkey` | `id` | Yes | Yes | |
| 2 | `idx_lot_events_lot_created` | `lot_id`, `created_at` | No | No | Lịch sử lô (INV-2) |
| 3 | `idx_lot_events_order_id` | `order_id` | No | No | Partial `WHERE order_id IS NOT NULL`. Sự kiện lô theo đơn |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_lot_events_lot_id` | `lot_id` | `lots` | `lot_id` | `ON DELETE RESTRICT` |
| 2 | `fk_lot_events_order_id` | `order_id` | `delivery_orders` | `order_id` | |
| 3 | `fk_lot_events_actor` | `actor` | `users` | `user_id` | |

---

### 4.20. `delivery_orders`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Đơn xuất | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `delivery_orders` | Sửa bởi / ngày | — |
| Overview | Đơn giao: khách, điểm giao, ngày giao yêu cầu, trạng thái (D1, FR-OUT-01). Nhập tay hoặc từ file ERP `orders` (H1). Trạng thái: `created → allocated → dispatched`; `created`/`allocated` có thể `cancelled`. | Note | Có ở prototype; thêm `point_id`, `external_ref`, `cancelled`, cột người tạo. Q7: nếu nhận API/EDI từ chuỗi bán lẻ thì `external_ref` có thể cần thêm cột nguồn |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã đơn | `order_id` | VARCHAR | 30 | Yes | | |
| 2 | FK | Mã khách | `customer_id` | VARCHAR | 20 | Yes | | Khoá so 日付逆転 (cùng `sku_id`) |
| 3 | FK | Điểm giao | `point_id` | BIGINT | N/A | Yes | | FK ghép (`point_id`, `customer_id`) — điểm giao phải thuộc khách của đơn |
| 4 | | Ngày giao yêu cầu | `requested_date` | DATE | N/A | Yes | | So với 消費期限 (lô hạn ≤ ngày này → chặn) và hạn chót khung hạn |
| 5 | UNI | Mã tham chiếu ERP | `external_ref` | VARCHAR | 64 | No | NULL | **ERP idempotency**: file gửi lại cùng mã → DUPLICATE, không tạo đơn thứ hai. NULL = nhập tay |
| 6 | | Trạng thái | `status` | VARCHAR | 12 | Yes | `'created'` | `CHECK IN ('created','allocated','dispatched','cancelled')` |
| 7 | FK | Người tạo | `created_by` | UUID | N/A | No | | NULL = batch ERP |
| 8 | | Ngày tạo | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |
| 9 | | Ngày cập nhật | `updated_at` | TIMESTAMPTZ | N/A | Yes | `now()` | Phát hiện `STALE` khi màn hình gửi lại giá trị cũ |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `delivery_orders_pkey` | `order_id` | Yes | Yes | |
| 2 | `uq_delivery_orders_external_ref` | `external_ref` | No | Yes | NULL không tính trùng |
| 3 | `idx_delivery_orders_date_status` | `requested_date`, `status` | No | No | OUT-1, DASH-1, nguồn đơn cho DLV-1 |
| 4 | `idx_delivery_orders_customer_id` | `customer_id` | No | No | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_delivery_orders_customer_id` | `customer_id` | `customers` | `customer_id` | |
| 2 | `fk_delivery_orders_point` | `point_id`, `customer_id` | `delivery_points` | `point_id`, `customer_id` | FK ghép, đích là `uq_delivery_points_point_customer` |
| 3 | `fk_delivery_orders_created_by` | `created_by` | `users` | `user_id` | |

---

### 4.21. `order_lines`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Dòng đơn xuất | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `order_lines` | Sửa bởi / ngày | — |
| Overview | Dòng SKU × số lượng của đơn. Lô phân bổ nằm ở `order_line_allocations`. | Note | Có ở prototype; **bỏ** `allocated_lot_id` (một dòng có thể lấy từ nhiều lô) |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | Mã dòng đơn | `line_id` | VARCHAR | 30 | Yes | | |
| 2 | FK | Mã đơn | `order_id` | VARCHAR | 30 | Yes | | |
| 3 | FK | Mã SKU | `sku_id` | VARCHAR | 20 | Yes | | |
| 4 | | Số lượng | `qty` | NUMERIC | 12,3 | Yes | | `CHECK (qty > 0)` |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `order_lines_pkey` | `line_id` | Yes | Yes | |
| 2 | `idx_order_lines_order_id` | `order_id` | No | No | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_order_lines_order_id` | `order_id` | `delivery_orders` | `order_id` | |
| 2 | `fk_order_lines_sku_id` | `sku_id` | `skus` | `sku_id` | |

---

### 4.22. `order_line_allocations`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Phân bổ lô cho dòng đơn | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `order_line_allocations` | Sửa bởi / ngày | — |
| Overview | Lô và số lượng đã phân bổ cho từng dòng đơn (D2, OUT-3). Tổng `qty` các dòng **đang hiệu lực** (`released_at IS NULL`) của một dòng đơn = `order_lines.qty` (API kiểm trong cùng transaction). Kiểm xuất (OUT-4) so lô quét với các dòng đang hiệu lực. | Note | Mới; thay `order_lines.allocated_lot_id`. **Giải phóng mềm, không xoá:** huỷ đơn / gỡ phân bổ = ghi `released_at`, `released_by`, `release_reason` + cộng lại `lots.qty_available` + `lot_events` `allocation_released` trong một transaction. Dòng đã giải phóng không sửa lại |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID phân bổ | `allocation_id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | | Idempotency key | `idempotency_key` | VARCHAR | 64 | Yes | | Header `Idempotency-Key` của OUT-3. Một request sinh nhiều dòng cùng key nên **không** UNIQUE riêng cột này; retry: đã có dòng mang key → so `request_hash` (khớp → trả kết quả cũ, lệch → DUPLICATE) |
| 3 | | Hash nội dung request | `request_hash` | CHAR | 64 | Yes | | SHA-256 hex của body đã chuẩn hoá. `CHECK (request_hash ~ '^[0-9a-f]{64}$')` |
| 4 | FK | Mã dòng đơn | `line_id` | VARCHAR | 30 | Yes | | |
| 5 | FK | Mã lô | `lot_id` | VARCHAR | 30 | Yes | | Lô phải `available`, cùng SKU, qua đủ 5 bước loại (§3 thứ tự loại lô) hoặc có ngoại lệ 日付逆転 `approved` |
| 6 | | Số lượng | `qty` | NUMERIC | 12,3 | Yes | | `CHECK (qty > 0)` |
| 7 | FK | Ngoại lệ 日付逆転 đã dùng | `date_reversal_exception_id` | BIGINT | N/A | No | NULL | Có khi lô bị 日付逆転 nhưng được giao nhờ ngoại lệ `approved` khớp đơn × lô (API kiểm). NULL = lô qua kiểm bình thường |
| 8 | FK | Người phân bổ | `allocated_by` | UUID | N/A | Yes | | WM |
| 9 | | Thời điểm phân bổ | `allocated_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |
| 10 | | Thời điểm giải phóng | `released_at` | TIMESTAMPTZ | N/A | No | NULL | NULL = đang hiệu lực. `CHECK ((released_at IS NULL) = (released_by IS NULL))` |
| 11 | FK | Người giải phóng | `released_by` | UUID | N/A | No | NULL | |
| 12 | | Lý do giải phóng | `release_reason` | TEXT | N/A | No | NULL | `CHECK (released_at IS NULL OR length(trim(release_reason)) > 0)` |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `order_line_allocations_pkey` | `allocation_id` | Yes | Yes | |
| 2 | `uq_ola_line_lot` | `line_id`, `lot_id` | No | Yes | Partial `WHERE released_at IS NULL` — một lô chỉ có một phân bổ đang hiệu lực trong một dòng; sau khi giải phóng vẫn phân bổ lại lô đó được (bản ghi cũ giữ làm lịch sử) |
| 3 | `idx_ola_lot_id` | `lot_id` | No | No | Partial `WHERE released_at IS NULL`. Tra lô đang được phân bổ cho đơn nào (khi QA cách ly lô) |
| 4 | `idx_ola_idempotency_key` | `idempotency_key` | No | No | Phát hiện retry OUT-3 |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_ola_line_id` | `line_id` | `order_lines` | `line_id` | `ON DELETE RESTRICT` |
| 2 | `fk_ola_lot_id` | `lot_id` | `lots` | `lot_id` | |
| 3 | `fk_ola_date_reversal_exception_id` | `date_reversal_exception_id` | `date_reversal_exceptions` | `id` | |
| 4 | `fk_ola_allocated_by` | `allocated_by` | `users` | `user_id` | |
| 5 | `fk_ola_released_by` | `released_by` | `users` | `user_id` | |

---

### 4.23. `date_reversal_exceptions`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Ngoại lệ 日付逆転 | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `date_reversal_exceptions` | Sửa bởi / ngày | — |
| Overview | Đề xuất cho phép giao một lô có hạn **nhỏ hơn** hạn lớn nhất đã giao cho cùng khách × SKU (D4, OUT-6). WM đề xuất, WM khác duyệt / từ chối; phân bổ chỉ nhận ngoại lệ `approved` khớp `order_id` + `lot_id`. | Note | Mới. Undecided vì Q3: so theo điểm giao thì thêm `point_id`; người duyệt có thể không phải WM |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | FK | Mã khách | `customer_id` | VARCHAR | 20 | Yes | | = khách của đơn |
| 3 | FK | Mã SKU | `sku_id` | VARCHAR | 20 | Yes | | |
| 4 | FK | Mã lô | `lot_id` | VARCHAR | 30 | Yes | | |
| 5 | FK | Mã đơn | `order_id` | VARCHAR | 30 | Yes | | |
| 6 | | Hạn của lô | `lot_expiry` | DATE | N/A | Yes | | Chụp lại lúc đề xuất. `CHECK (lot_expiry < last_expiry)` — bằng nhau thì không cần ngoại lệ |
| 7 | | Hạn lớn nhất đã giao | `last_expiry` | DATE | N/A | Yes | | Giá trị 日付逆転 lookup lúc đề xuất (từ `shipment_history`) |
| 8 | | Lý do | `reason` | TEXT | N/A | Yes | | `CHECK (length(trim(reason)) > 0)` |
| 9 | FK | Người đề xuất | `requested_by` | UUID | N/A | Yes | | |
| 10 | | Thời điểm đề xuất | `requested_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |
| 11 | FK | Người duyệt / từ chối | `approved_by` | UUID | N/A | No | NULL | Người ra quyết định (cả khi `rejected`). `CHECK (requested_by <> approved_by)` (BR_SELF_APPROVAL) |
| 12 | | Thời điểm quyết định | `decided_at` | TIMESTAMPTZ | N/A | No | NULL | |
| 13 | | Trạng thái | `status` | VARCHAR | 10 | Yes | `'requested'` | `CHECK IN ('requested','approved','rejected')`; `CHECK ((status = 'requested') = (approved_by IS NULL AND decided_at IS NULL))` |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `date_reversal_exceptions_pkey` | `id` | Yes | Yes | |
| 2 | `uq_dre_order_lot_open` | `order_id`, `lot_id` | No | Yes | Partial `WHERE status IN ('requested','approved')` — không có hai đề xuất đang mở cho cùng đơn × lô |
| 3 | `idx_dre_customer_sku` | `customer_id`, `sku_id` | No | No | Báo cáo ngoại lệ theo khách × SKU |
| 4 | `idx_dre_status` | `status` | No | No | Hàng chờ duyệt |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_dre_customer_id` | `customer_id` | `customers` | `customer_id` | |
| 2 | `fk_dre_sku_id` | `sku_id` | `skus` | `sku_id` | |
| 3 | `fk_dre_lot_id` | `lot_id` | `lots` | `lot_id` | |
| 4 | `fk_dre_order_id` | `order_id` | `delivery_orders` | `order_id` | |
| 5 | `fk_dre_requested_by` | `requested_by` | `users` | `user_id` | |
| 6 | `fk_dre_approved_by` | `approved_by` | `users` | `user_id` | |

---

### 4.24. `dispatch_checks`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Kiểm hàng xuất | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `dispatch_checks` | Sửa bởi / ngày | — |
| Overview | Mỗi lần kiểm trước xuất (D6, OUT-4): xe, khoang, nhiệt khoang, seal, lô đã quét, kết quả. `PASSED` → cùng transaction ghi `shipment_history` và đơn sang `dispatched`; `BLOCKED` → chỉ ghi dòng này (lý do chặn), không ghi lịch sử giao. | Note | **Chỉ ghi thêm.** Prototype chỉ ghi khi qua (lỗi thì rollback, mất dấu lần bị chặn); nay ghi cả lần bị chặn. Đơn có hàng nhiều dải → một dòng mỗi khoang, gom bằng `attempt_id` |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | | ID lần kiểm | `attempt_id` | UUID | N/A | Yes | | Gom các dòng của **một** lần kiểm (một lần gọi OUT-4): đơn nhiều dải nhiệt → một dòng / khoang, cùng `attempt_id`. Mọi dòng của một lần cùng `result` |
| 3 | FK | Mã đơn | `order_id` | VARCHAR | 30 | Yes | | |
| 4 | FK | ID xe | `vehicle_id` | BIGINT | N/A | Yes | | FK ghép với `compartment_no` |
| 5 | FK | Số khoang | `compartment_no` | SMALLINT | N/A | Yes | | Dải khoang phải = dải SKU các lô quét (BR_BAND_MISMATCH) |
| 6 | | Nhiệt khoang (°C) | `vehicle_temp_c` | NUMERIC | 5,1 | Yes | | Ngoài dải → `BLOCKED` (BR_VEHICLE_TEMP_OUT_OF_BAND) |
| 7 | FK | Phiên bản dải đã dùng | `band_version_id` | BIGINT | N/A | Yes | | Ngưỡng đã dùng để đánh giá `vehicle_temp_c` |
| 8 | | Số seal | `seal_no` | VARCHAR | 30 | Yes | | Thiếu seal = lỗi nhập (INVALID, M_29), không ghi dòng |
| 9 | | Lô đã quét | `scanned_lots` | JSONB | N/A | Yes | | `[{"line_id","lot_id","qty"}]`. `CHECK (jsonb_typeof(scanned_lots) = 'array')` |
| 10 | | Kết quả | `result` | VARCHAR | 8 | Yes | | `CHECK IN ('PASSED','BLOCKED')` |
| 11 | | Lý do chặn | `block_reason` | VARCHAR | 40 | No | NULL | Mã `reason` ở `error-codes.md` (BR_SCAN_MISMATCH, BR_LOT_NOT_AVAILABLE, BR_DATE_REVERSAL…). `CHECK ((result = 'BLOCKED') = (block_reason IS NOT NULL))` |
| 12 | FK | Người kiểm | `checked_by` | UUID | N/A | Yes | | WS / WM |
| 13 | | Thời điểm kiểm | `checked_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `dispatch_checks_pkey` | `id` | Yes | Yes | |
| 2 | `idx_dispatch_checks_order_checked` | `order_id`, `checked_at` | No | No | Lịch sử kiểm của đơn |
| 3 | `uq_dispatch_checks_passed` | `order_id`, `compartment_no` | No | Yes | Partial `WHERE result = 'PASSED'` — mỗi khoang của đơn chỉ qua kiểm một lần (bấm lại / retry không sinh lịch sử giao trùng) |
| 4 | `uq_dispatch_checks_attempt_compartment` | `attempt_id`, `compartment_no` | No | Yes | Một dòng mỗi khoang trong một lần kiểm |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_dispatch_checks_order_id` | `order_id` | `delivery_orders` | `order_id` | |
| 2 | `fk_dispatch_checks_compartment` | `vehicle_id`, `compartment_no` | `vehicle_compartments` | `vehicle_id`, `compartment_no` | FK ghép |
| 3 | `fk_dispatch_checks_band_version_id` | `band_version_id` | `temperature_band_versions` | `band_version_id` | |
| 4 | `fk_dispatch_checks_checked_by` | `checked_by` | `users` | `user_id` | |

---

### 4.25. `shipment_history`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Lịch sử giao | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `shipment_history` | Sửa bởi / ngày | — |
| Overview | Lịch sử giao bất biến khách × SKU × lô × hạn (D3, DR-HIST-01) — nền của **日付逆転 lookup**: hạn lớn nhất đã giao cho cùng khách × SKU = `MAX(expiry_date)` của các dòng `SHIPPED`/`OPENING_BALANCE` chưa bị đảo. Sửa sai = thêm dòng `REVERSAL` trỏ `reverses_id` vào dòng sai, có người duyệt khác người ghi. | Note | **Chỉ ghi thêm.** Undecided vì Q3 (so theo điểm giao → khoá index thành `point_id`, `sku_id`) và Q9 (dữ liệu nền lúc go-live → dòng `OPENING_BALANCE`) |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | | Loại dòng | `event_type` | VARCHAR | 16 | Yes | `'SHIPPED'` | `CHECK IN ('SHIPPED','REVERSAL','OPENING_BALANCE')`. `OPENING_BALANCE` = hạn đã giao gần nhất nạp từ hệ thống cũ (Q9) |
| 3 | FK | Mã khách | `customer_id` | VARCHAR | 20 | Yes | | |
| 4 | FK | Điểm giao | `point_id` | BIGINT | N/A | No | NULL | Ghi từ đơn; NULL với `OPENING_BALANCE` không rõ điểm. Giữ sẵn cho trường hợp Q3 chốt so theo điểm giao |
| 5 | FK | Mã SKU | `sku_id` | VARCHAR | 20 | Yes | | |
| 6 | FK | Mã lô | `lot_id` | VARCHAR | 30 | No | NULL | Chỉ NULL khi `OPENING_BALANCE` (lô hệ thống cũ không có trong `lots`): `CHECK (event_type = 'OPENING_BALANCE' OR lot_id IS NOT NULL)` |
| 7 | | Hạn dùng | `expiry_date` | DATE | N/A | Yes | | Chụp từ `lots.expiry_date` lúc giao |
| 8 | | Số lượng | `qty` | NUMERIC | 12,3 | Yes | | `CHECK (qty > 0)`; dòng `REVERSAL` mang cùng số lượng với dòng bị đảo (dấu do `event_type`) |
| 9 | FK | Mã đơn | `order_id` | VARCHAR | 30 | No | NULL | `CHECK (event_type <> 'SHIPPED' OR order_id IS NOT NULL)` |
| 10 | FK | Lần kiểm xuất | `dispatch_check_id` | BIGINT | N/A | No | NULL | Dòng `dispatch_checks` `PASSED` sinh ra dòng này |
| 11 | | Thời điểm giao hoàn tất | `completed_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |
| 12 | FK | Người ghi | `recorded_by` | UUID | N/A | No | | NULL = nạp dữ liệu (migration) |
| 13 | UNI, FK | Dòng bị đảo | `reverses_id` | BIGINT | N/A | No | NULL | `CHECK ((event_type = 'REVERSAL') = (reverses_id IS NOT NULL))`. UNIQUE: một dòng chỉ bị đảo một lần |
| 14 | FK | Người duyệt đảo | `approved_by` | UUID | N/A | No | NULL | `CHECK (event_type <> 'REVERSAL' OR (approved_by IS NOT NULL AND approved_by <> recorded_by))` |
| 15 | | Lý do | `reason` | TEXT | N/A | No | | Bắt buộc với `REVERSAL`: `CHECK (event_type <> 'REVERSAL' OR length(trim(reason)) > 0)` |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `shipment_history_pkey` | `id` | Yes | Yes | |
| 2 | `idx_sh_customer_sku_expiry` | `customer_id`, `sku_id`, `expiry_date DESC` | No | No | **日付逆転 lookup** (OUT-2, OUT-3, OUT-4) và OUT-5. Prototype index theo `completed_at desc`; đổi có chủ đích — DBQ-03 (đã chốt) |
| 3 | `uq_sh_reverses_id` | `reverses_id` | No | Yes | NULL không tính trùng. Đồng thời là đường loại dòng đã bị đảo (`NOT EXISTS`) |
| 4 | `idx_sh_lot_id` | `lot_id` | No | No | Truy xuất / thu hồi theo lô (E6, E9) |
| 5 | `idx_sh_order_id` | `order_id` | No | No | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_sh_customer_id` | `customer_id` | `customers` | `customer_id` | |
| 2 | `fk_sh_point` | `point_id`, `customer_id` | `delivery_points` | `point_id`, `customer_id` | FK ghép; `MATCH SIMPLE` nên bỏ qua khi `point_id` NULL |
| 3 | `fk_sh_sku_id` | `sku_id` | `skus` | `sku_id` | |
| 4 | `fk_sh_lot_id` | `lot_id` | `lots` | `lot_id` | |
| 5 | `fk_sh_order_id` | `order_id` | `delivery_orders` | `order_id` | |
| 6 | `fk_sh_dispatch_check_id` | `dispatch_check_id` | `dispatch_checks` | `id` | |
| 7 | `fk_sh_reverses_id` | `reverses_id` | `shipment_history` | `id` | Tự tham chiếu |
| 8 | `fk_sh_recorded_by` | `recorded_by` | `users` | `user_id` | |
| 9 | `fk_sh_approved_by` | `approved_by` | `users` | `user_id` | |

---

### 4.26. `logger_uploads`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | File logger đã upload | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `logger_uploads` | Sửa bởi / ngày | — |
| Overview | Mỗi file CSV datalogger upload qua TMP-1 (E1, FR-TEMP-01, IF-LOG-01). File lưu S3, job nền đọc và ghi `temperature_readings` + `alarms`. Hash SHA-256 trùng → từ chối, không tạo bản ghi (M_36). | Note | Có ở prototype; thêm `s3_key`, `status`, `rows_duplicate`, `error_message`, `error_detail`, `processed_at`; `rows_total`/`rows_rejected` thành nullable vì xử lý bất đồng bộ. Q4 |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | | Tên file | `file_name` | VARCHAR | 255 | Yes | | Tên gốc người dùng chọn |
| 3 | UNI | Hash file | `file_hash` | CHAR | 64 | Yes | | SHA-256 dạng hex. `CHECK (file_hash ~ '^[0-9a-f]{64}$')`. Nguồn hash cho bằng chứng kiểm toán (G4, DR-TEMP-01) |
| 4 | | Khoá S3 | `s3_key` | VARCHAR | 512 | Yes | | File gốc giữ nguyên để tái tạo |
| 5 | | Trạng thái | `status` | VARCHAR | 12 | Yes | `'queued'` | `CHECK IN ('queued','processing','done','failed')` |
| 6 | | Tổng số dòng | `rows_total` | INTEGER | N/A | No | NULL | `CHECK (rows_total >= 0)`; `CHECK (status <> 'done' OR rows_total IS NOT NULL)` |
| 7 | | Số dòng bị loại | `rows_rejected` | INTEGER | N/A | No | NULL | `CHECK (rows_rejected >= 0)` — lỗi định dạng / thiết bị ngoài hiệu lực |
| 8 | | Số dòng trùng | `rows_duplicate` | INTEGER | N/A | No | NULL | `CHECK (rows_duplicate >= 0)` — bản ghi đã có (`uq_tr_device_recorded`), bỏ qua không lỗi |
| 9 | | Thông báo lỗi | `error_message` | VARCHAR | 500 | No | NULL | Lỗi cấp file khi `status = 'failed'` (sai định dạng toàn file, không đọc được S3…). `CHECK (status <> 'failed' OR error_message IS NOT NULL)` |
| 10 | | Chi tiết lỗi | `error_detail` | JSONB | N/A | No | NULL | `[{"row": n, "code", "message"}]` — lỗi định dạng theo số dòng (E1) |
| 11 | FK | Người upload | `uploaded_by` | UUID | N/A | Yes | | QA / WM |
| 12 | | Thời điểm upload | `uploaded_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |
| 13 | | Thời điểm xử lý xong | `processed_at` | TIMESTAMPTZ | N/A | No | NULL | Mốc tính `alarms.review_due_at` (= `processed_at + 15 phút`). `CHECK (status NOT IN ('done','failed') OR processed_at IS NOT NULL)` |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `logger_uploads_pkey` | `id` | Yes | Yes | |
| 2 | `uq_logger_uploads_file_hash` | `file_hash` | No | Yes | Import idempotent: `INSERT … ON CONFLICT (file_hash) DO NOTHING` → DUPLICATE |
| 3 | `idx_logger_uploads_status` | `status` | No | No | Partial `WHERE status IN ('queued','processing')` — job nền lấy việc (`FOR UPDATE SKIP LOCKED`) |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_logger_uploads_uploaded_by` | `uploaded_by` | `users` | `user_id` | |

---

### 4.27. `temperature_readings`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Bản ghi nhiệt | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `temperature_readings` | Sửa bởi / ngày | — |
| Overview | Từng điểm đo nhiệt từ file logger (E1, DR-TEMP-01). **Partition theo tháng** trên `recorded_at` (`PARTITION BY RANGE`, quản lý bằng `pg_partman`); hết hạn lưu → gỡ cả partition thay vì DELETE. | Note | Có ở prototype. Ước lượng ~2,5 triệu dòng / 3 năm (NFR-PERF-02) ≈ 70 nghìn dòng/tháng; nếu cảm biến 1–5 phút (non-function-list) thì cao hơn nhiều — Q4. **Chỉ ghi thêm** (mục 5.2). Q5 (thời gian lưu) |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `reading_id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | PRI | Thời điểm đo | `recorded_at` | TIMESTAMPTZ | N/A | Yes | | **Partition key.** PostgreSQL yêu cầu PK của bảng partition chứa partition key, nên PK = (`reading_id`, `recorded_at`). Đã đổi sang UTC theo `logger_devices.timezone` |
| 3 | FK | File nguồn | `upload_id` | BIGINT | N/A | Yes | | Liên kết hash file (DR-TEMP-01) |
| 4 | FK | Thiết bị | `device_id` | VARCHAR | 30 | Yes | | |
| 5 | | Nhiệt độ (°C) | `value_c` | NUMERIC | 5,1 | Yes | | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `temperature_readings_pkey` | `reading_id`, `recorded_at` | Yes | Yes | |
| 2 | `uq_tr_device_recorded` | `device_id`, `recorded_at` | No | Yes | Hai file khác hash nhưng chồng khoảng thời gian (logger tải dồn) → `ON CONFLICT DO NOTHING`, đếm vào dòng trùng; đồng thời là đường đọc biểu đồ theo thiết bị (E3) |
| 3 | `idx_tr_upload_id` | `upload_id` | No | No | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_tr_upload_id` | `upload_id` | `logger_uploads` | `id` | FK từ bảng partition sang bảng thường — hỗ trợ từ PG 11 |
| 2 | `fk_tr_device_id` | `device_id` | `logger_devices` | `device_id` | |

---

### 4.28. `alarms`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Cảnh báo nhiệt | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `alarms` | Sửa bởi / ngày | — |
| Overview | Các bản ghi ngoài dải liên tiếp của cùng logger gộp thành một cảnh báo: first/last/peak/count (E4, FR-TEMP-02/03). Hạn review lần đầu `review_due_at`; quá hạn → job đánh dấu `overdue_notified_at` và gửi mail relay (M_50). Review ghi ở `alarm_reviews`. | Note | Có ở prototype; thêm `band_version_id`, `overdue_notified_at`, `created_at`; **bỏ** `reviewed_at`, `reviewed_by`, `review_note` (sang `alarm_reviews`) |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | FK | File nguồn | `upload_id` | BIGINT | N/A | Yes | | |
| 3 | FK | Thiết bị | `device_id` | VARCHAR | 30 | Yes | | |
| 4 | | Dải nhiệt | `band` | VARCHAR | 10 | Yes | | Domain `temp_band`; = dải của `band_version_id` (ghi cùng lúc, giữ để lọc nhanh TMP-2) |
| 5 | FK | Phiên bản dải đã dùng | `band_version_id` | BIGINT | N/A | Yes | | Ngưỡng hiệu lực tại `first_at` (FR-TEMP-02: đánh giá theo ngưỡng có phiên bản) |
| 6 | | Bản ghi đầu | `first_at` | TIMESTAMPTZ | N/A | Yes | | |
| 7 | | Bản ghi cuối | `last_at` | TIMESTAMPTZ | N/A | Yes | | `CHECK (last_at >= first_at)`; duration = `last_at − first_at` |
| 8 | | Nhiệt đỉnh (°C) | `peak_c` | NUMERIC | 5,1 | Yes | | |
| 9 | | Số bản ghi | `reading_count` | INTEGER | N/A | Yes | | `CHECK (reading_count > 0)` |
| 10 | | Trạng thái | `status` | VARCHAR | 10 | Yes | `'open'` | `CHECK IN ('open','reviewed')`; sang `reviewed` khi có dòng `alarm_reviews` đầu tiên |
| 11 | | Hạn review | `review_due_at` | TIMESTAMPTZ | N/A | Yes | | = `logger_uploads.processed_at + 15 phút` (thời điểm import xong), **không** phải `first_at + 15 phút`: CSV upload sau ca nên `first_at + 15'` luôn đã qua. Khớp prototype — DBQ-02 (đã chốt) |
| 12 | | Đã báo quá hạn lúc | `overdue_notified_at` | TIMESTAMPTZ | N/A | No | NULL | Job chỉ gửi mail một lần (NULL → gửi → ghi giờ) |
| 13 | | Ngày tạo | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `alarms_pkey` | `id` | Yes | Yes | |
| 2 | `idx_alarms_open_due` | `review_due_at` | No | No | Partial `WHERE status = 'open'` — hàng đợi TMP-2 (`overdue=true`), job quét quá hạn, DASH-1 |
| 3 | `idx_alarms_device_first` | `device_id`, `first_at` | No | No | Biểu đồ khu, tìm lô ảnh hưởng theo khu và khoảng giờ |
| 4 | `idx_alarms_upload_id` | `upload_id` | No | No | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_alarms_upload_id` | `upload_id` | `logger_uploads` | `id` | |
| 2 | `fk_alarms_device_id` | `device_id` | `logger_devices` | `device_id` | |
| 3 | `fk_alarms_band_version_id` | `band_version_id` | `temperature_band_versions` | `band_version_id` | |

---

### 4.29. `alarm_reviews`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Review cảnh báo | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `alarm_reviews` | Sửa bởi / ngày | — |
| Overview | Quyết định của QA khi review cảnh báo (TMP-3): không ảnh hưởng / cách ly lô / mở hồ sơ sai lệch. Ghi chú bắt buộc. `QUARANTINE_LOTS` → API gọi luồng đổi trạng thái lô (INV-3) trong cùng transaction. | Note | Mới. **Chỉ ghi thêm**; review sau (bổ sung) là dòng mới, không sửa dòng cũ |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | FK | Cảnh báo | `alarm_id` | BIGINT | N/A | Yes | | |
| 3 | | Quyết định | `decision` | VARCHAR | 16 | Yes | | `CHECK IN ('NO_IMPACT','QUARANTINE_LOTS','DEVIATION_CASE')` |
| 4 | | Ghi chú | `note` | TEXT | N/A | Yes | | `CHECK (length(trim(note)) > 0)` |
| 5 | FK | Người review | `reviewed_by` | UUID | N/A | Yes | | QA |
| 6 | | Thời điểm review | `reviewed_at` | TIMESTAMPTZ | N/A | Yes | `now()` | So với `alarms.review_due_at` cho báo cáo SLA cảnh báo (G1) |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `alarm_reviews_pkey` | `id` | Yes | Yes | |
| 2 | `idx_alarm_reviews_alarm` | `alarm_id`, `reviewed_at` | No | No | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_alarm_reviews_alarm_id` | `alarm_id` | `alarms` | `id` | |
| 2 | `fk_alarm_reviews_reviewed_by` | `reviewed_by` | `users` | `user_id` | |

---

### 4.30. `route_plans`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Phương án tuyến | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `route_plans` | Sửa bởi / ngày | — |
| Overview | Phương án tuyến cho một ngày giao (DLV-1…DLV-4). Vòng đời `draft → optimizing → ready → published`; sửa sau phát hành = tạo phương án mới `version_no + 1` (bắt buộc `edit_reason`), bản cũ → `superseded` (F7, FR-SCH-04, DR-ROUTE-01). | Note | Mới. Undecided vì Q6 (nhiều kho xuất phát → thêm `depot`; khoá "một bản published mỗi ngày" thành mỗi ngày × kho). `unassigned_orders`, `error_message`, `warning_ack_reason`, `updated_at` là cột bổ sung ngoài danh sách quyết định ban đầu (F4c, F7, khoá lạc quan) |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID phương án | `plan_id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | | Ngày giao | `delivery_date` | DATE | N/A | Yes | | |
| 3 | | Trạng thái | `status` | VARCHAR | 12 | Yes | `'draft'` | `CHECK IN ('draft','optimizing','ready','published','superseded','failed')`; `failed` = job tối ưu lỗi / quá thời gian giải |
| 4 | | Số phiên bản | `version_no` | SMALLINT | N/A | Yes | `1` | `CHECK (version_no >= 1)` |
| 5 | FK | Phiên bản quy tắc | `rule_version_id` | BIGINT | N/A | Yes | | Phiên bản hiệu lực ngày `delivery_date`; giữ nguyên sau phát hành (DR-ROUTE-01) |
| 6 | | Job tối ưu | `solver_job_id` | VARCHAR | 64 | No | NULL | ID job nền của solver (F4c) |
| 7 | | Thông báo lỗi | `error_message` | VARCHAR | 500 | No | NULL | Lỗi job tối ưu. `CHECK (status <> 'failed' OR error_message IS NOT NULL)` |
| 8 | | Đơn chưa xếp | `unassigned_orders` | JSONB | N/A | Yes | `'[]'` | Mảng phần tử `{"order_id", "reason", "detail"}`: `reason` theo `error-codes.md` (BR_TIME_WINDOW, BR_COMPARTMENT_BAND, BR_CAPACITY_EXCEEDED…), `detail` mô tả cụ thể (vd. khung giờ, dải thiếu). `CHECK (jsonb_typeof(unassigned_orders) = 'array')` |
| 9 | FK | Người tạo | `created_by` | UUID | N/A | Yes | | DSP |
| 10 | | Ngày tạo | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |
| 11 | FK | Người phát hành | `published_by` | UUID | N/A | No | NULL | `CHECK (status NOT IN ('published','superseded') OR published_by IS NOT NULL)` — áp cho bản từng phát hành |
| 12 | | Thời điểm phát hành | `published_at` | TIMESTAMPTZ | N/A | No | NULL | Cùng điều kiện với `published_by` |
| 13 | | Lý do sửa | `edit_reason` | TEXT | N/A | No | NULL | `CHECK (version_no = 1 OR edit_reason IS NOT NULL)` — sửa sau phát hành phải nhập lý do |
| 14 | | Lý do chấp nhận cảnh báo | `warning_ack_reason` | TEXT | N/A | No | NULL | Bắt buộc khi phát hành mà còn vi phạm `WARN` (API kiểm ở DLV-4 — điều kiện nằm ở bảng khác nên không CHECK được). Còn `HARD` thì không phát hành được dù có lý do |
| 15 | | Ngày cập nhật | `updated_at` | TIMESTAMPTZ | N/A | Yes | `now()` | **Optimistic lock** cho DLV-3 / DLV-4: client gửi lại giá trị đã đọc, lệch → `STALE` (M_07) |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `route_plans_pkey` | `plan_id` | Yes | Yes | |
| 2 | `uq_route_plans_date_version` | `delivery_date`, `version_no` | No | Yes | |
| 3 | `uq_route_plans_published` | `delivery_date` | No | Yes | Partial `WHERE status = 'published'` — mỗi ngày chỉ một bản đang phát hành; tài xế luôn nhận bản này (DLV-5) |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_route_plans_rule_version_id` | `rule_version_id` | `driving_rule_versions` | `rule_version_id` | |
| 2 | `fk_route_plans_created_by` | `created_by` | `users` | `user_id` | |
| 3 | `fk_route_plans_published_by` | `published_by` | `users` | `user_id` | |

---

### 4.31. `routes`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Tuyến | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `routes` | Sửa bởi / ngày | — |
| Overview | Một tuyến = một xe × một tài xế trong phương án: giờ rời / về depot, tổng giờ lái và thời gian ràng buộc dùng cho kiểm giờ lái (F4b). | Note | Mới. Khi phương án còn `draft`/`ready`, chạy lại tối ưu = xoá và tạo lại tuyến; sau `published` không sửa (sửa = phiên bản mới). Q6 (xe chạy nhiều chuyến / ngày) |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID tuyến | `route_id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | FK | Phương án | `plan_id` | BIGINT | N/A | Yes | | |
| 3 | FK | Xe | `vehicle_id` | BIGINT | N/A | Yes | | |
| 4 | FK | Tài xế | `driver_id` | BIGINT | N/A | No | NULL | Solver có thể chưa gán; **phát hành bắt buộc có** (API kiểm ở DLV-4) |
| 5 | | Giờ rời depot | `depart_at` | TIMESTAMPTZ | N/A | Yes | | |
| 6 | | Giờ về depot | `return_at` | TIMESTAMPTZ | N/A | Yes | | `CHECK (return_at > depart_at)`. Quá 24h → vi phạm `R_ESTIMATE_24H` (không CHECK vì bản nháp vẫn phải lưu được) |
| 7 | | Tổng giờ lái (phút) | `total_driving_min` | INTEGER | N/A | Yes | `0` | `CHECK (total_driving_min >= 0)` |
| 8 | | Tổng ràng buộc (phút) | `total_binding_min` | INTEGER | N/A | Yes | `0` | 拘束時間; `CHECK (total_binding_min >= total_driving_min)` |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `routes_pkey` | `route_id` | Yes | Yes | |
| 2 | `idx_routes_plan_id` | `plan_id` | No | No | |
| 3 | `idx_routes_driver_depart` | `driver_id`, `depart_at` | No | No | Lịch tài xế (DLV-5); cộng dồn giờ 2 ngày / 2 tuần / tháng cho kiểm giờ lái |
| 4 | `idx_routes_vehicle_id` | `vehicle_id` | No | No | Không UNIQUE theo phương án — chờ Q6 |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_routes_plan_id` | `plan_id` | `route_plans` | `plan_id` | `ON DELETE RESTRICT` |
| 2 | `fk_routes_vehicle_id` | `vehicle_id` | `vehicles` | `vehicle_id` | |
| 3 | `fk_routes_driver_id` | `driver_id` | `drivers` | `driver_id` | |

---

### 4.32. `route_stops`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Điểm dừng | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `route_stops` | Sửa bởi / ngày | — |
| Overview | Điểm dừng theo thứ tự trong tuyến: depot, điểm giao, điểm nghỉ (chèn trước 4h lái liên tục — FR-SCH-03), nghỉ dài. DSP kéo thả ở DLV-3 = đổi `seq` / chuyển điểm sang tuyến khác rồi kiểm lại ràng buộc. | Note | Mới |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID điểm dừng | `stop_id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | FK | Tuyến | `route_id` | BIGINT | N/A | Yes | | |
| 3 | | Thứ tự | `seq` | SMALLINT | N/A | Yes | | `CHECK (seq >= 1)` |
| 4 | | Loại điểm | `stop_type` | VARCHAR | 10 | Yes | | `CHECK IN ('DEPOT','DELIVERY','BREAK','REST')` |
| 5 | FK | Đơn | `order_id` | VARCHAR | 30 | No | NULL | `CHECK ((stop_type = 'DELIVERY') = (order_id IS NOT NULL))`. Một đơn chỉ ở một điểm dừng trong một phương án (API kiểm — bảng không có `plan_id`) |
| 6 | FK | Điểm giao | `point_id` | BIGINT | N/A | No | NULL | `CHECK (stop_type <> 'DELIVERY' OR point_id IS NOT NULL)`; = `delivery_orders.point_id` của đơn |
| 7 | | Giờ đến dự kiến | `eta` | TIMESTAMPTZ | N/A | Yes | | So với khung giờ nhận của điểm (M_47) |
| 8 | | Giờ rời dự kiến | `etd` | TIMESTAMPTZ | N/A | Yes | | `CHECK (etd >= eta)` |
| 9 | | Phút lái từ điểm trước | `driving_min_from_prev` | INTEGER | N/A | Yes | `0` | `CHECK (driving_min_from_prev >= 0)`; từ ma trận quãng đường (F3) |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `route_stops_pkey` | `stop_id` | Yes | Yes | |
| 2 | `uq_route_stops_route_seq` | `route_id`, `seq` | No | Yes | `DEFERRABLE INITIALLY DEFERRED` — đổi thứ tự hàng loạt khi kéo thả trong một transaction |
| 3 | `idx_route_stops_order_id` | `order_id` | No | No | Partial `WHERE order_id IS NOT NULL` |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_route_stops_route_id` | `route_id` | `routes` | `route_id` | `ON DELETE CASCADE` — xoá tuyến bản nháp thì xoá điểm dừng |
| 2 | `fk_route_stops_order_id` | `order_id` | `delivery_orders` | `order_id` | |
| 3 | `fk_route_stops_point_id` | `point_id` | `delivery_points` | `point_id` | |

---

### 4.33. `route_violations`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Vi phạm ràng buộc tuyến | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `route_violations` | Sửa bởi / ngày | — |
| Overview | Kết quả kiểm ràng buộc của phương án (VALIDATE_DRIVER_HOURS, F4b): quy tắc, mức, khoảng thời gian chính xác, giá trị thực / ngưỡng, mã thông báo. Còn dòng `HARD` → DLV-4 chặn phát hành. | Note | Mới. Mỗi lần kiểm lại phương án chưa phát hành = xoá và ghi lại toàn bộ vi phạm của phương án; sau phát hành giữ nguyên làm bằng chứng |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | FK | Phương án | `plan_id` | BIGINT | N/A | Yes | | |
| 3 | FK | Tuyến | `route_id` | BIGINT | N/A | No | NULL | NULL khi vi phạm cấp phương án |
| 4 | FK | Tài xế | `driver_id` | BIGINT | N/A | No | NULL | Có với quy tắc giờ lái |
| 5 | | Mã quy tắc | `rule_code` | VARCHAR | 30 | Yes | | Nhận hai nhóm mã: (1) mã quy tắc giờ lái `R_*` — khoá trong `driving_rule_versions.rules` (`R_CONTINUOUS`, `R_REST`, `R_ESTIMATE_24H`…); (2) mã ràng buộc VRP `BR_TIME_WINDOW`, `BR_COMPARTMENT_BAND`, `BR_CAPACITY_EXCEEDED` (`error-codes.md`). `CHECK (rule_code LIKE 'R\_%' OR rule_code IN ('BR_TIME_WINDOW','BR_COMPARTMENT_BAND','BR_CAPACITY_EXCEEDED'))` |
| 6 | | Mức | `severity` | VARCHAR | 4 | Yes | | `CHECK IN ('HARD','WARN')` — `HARD` chặn phát hành; DSP không bỏ qua được |
| 7 | | Từ | `period_from` | TIMESTAMPTZ | N/A | Yes | | Khoảng thời gian vi phạm chính xác (F4b) |
| 8 | | Đến | `period_to` | TIMESTAMPTZ | N/A | Yes | | `CHECK (period_to >= period_from)` |
| 9 | | Giá trị thực | `actual_value` | NUMERIC | 10,2 | Yes | | Đơn vị phút (như `rules`) |
| 10 | | Ngưỡng | `limit_value` | NUMERIC | 10,2 | Yes | | |
| 11 | | Mã thông báo | `message_id` | VARCHAR | 10 | Yes | | `M_40`…`M_48` (`error-codes.md`) |
| 12 | | Ngày tạo | `created_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `route_violations_pkey` | `id` | Yes | Yes | |
| 2 | `idx_rv_plan_severity` | `plan_id`, `severity` | No | No | DLV-4 kiểm còn `HARD` không; DLV-2 hiển thị |
| 3 | `idx_rv_driver_period` | `driver_id`, `period_from` | No | No | Báo cáo giờ lái (G1) |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_rv_plan_id` | `plan_id` | `route_plans` | `plan_id` | |
| 2 | `fk_rv_route_id` | `route_id` | `routes` | `route_id` | `ON DELETE CASCADE` (theo tuyến bản nháp) |
| 3 | `fk_rv_driver_id` | `driver_id` | `drivers` | `driver_id` | |

---

### 4.34. `driver_work_events`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Sự kiện giờ làm tài xế | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `driver_work_events` | Sửa bởi / ngày | — |
| Overview | Bắt đầu ca / bắt đầu nghỉ / kết thúc nghỉ / kết thúc ca (F2, DLV-6). Nguồn tính giờ thực tế cho kiểm giờ lái (nghỉ giữa 2 ca cần giờ kết thúc ca hôm trước). | Note | **Chỉ ghi thêm.** Huỷ sự kiện sai = dòng mới `source = 'MANUAL'`, `reverses_id` trỏ dòng sai, bắt buộc `reason`. `reverses_id`, `reason` là cột bổ sung để áp quy tắc sửa-bằng-sự-kiện-đảo (§5). Undecided vì Q10 (nạp giờ kết thúc ca trước go-live). **Giới hạn:** bảng chỉ có ca / nghỉ, **chưa có giờ lái thực tế**; giờ lái quá khứ (TB 2 ngày / 2 tuần, lái liên tục) lấy từ tuyến đã phát hành (`routes`, `route_stops`) cho tới khi tích hợp デジタコ |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | FK | Tài xế | `driver_id` | BIGINT | N/A | Yes | | |
| 3 | | Loại sự kiện | `event_type` | VARCHAR | 12 | Yes | | `CHECK IN ('SHIFT_START','BREAK_START','BREAK_END','SHIFT_END')` |
| 4 | | Thời điểm xảy ra | `occurred_at` | TIMESTAMPTZ | N/A | Yes | | Giờ trên thiết bị lúc bấm (có thể sớm hơn `recorded_at` khi gửi từ hàng đợi offline) |
| 5 | | Nguồn | `source` | VARCHAR | 6 | Yes | `'APP'` | `CHECK IN ('APP','MANUAL')`; `MANUAL` = DSP nhập thay / sửa |
| 6 | FK | Tuyến | `route_id` | BIGINT | N/A | No | NULL | |
| 7 | FK | Người ghi | `recorded_by` | UUID | N/A | Yes | | Tài xế (APP) hoặc DSP (MANUAL) |
| 8 | | Thời điểm ghi | `recorded_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |
| 9 | UNI, FK | Sự kiện bị huỷ | `reverses_id` | BIGINT | N/A | No | NULL | UNIQUE: một sự kiện chỉ bị huỷ một lần. `CHECK (reverses_id IS NULL OR source = 'MANUAL')` |
| 10 | | Lý do | `reason` | TEXT | N/A | No | NULL | `CHECK (source <> 'MANUAL' OR length(trim(reason)) > 0)` |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `driver_work_events_pkey` | `id` | Yes | Yes | |
| 2 | `uq_dwe_dedup` | `driver_id`, `event_type`, `occurred_at` | No | Yes | Partial `WHERE reverses_id IS NULL`. Đồng bộ lại từ hàng đợi offline không sinh dòng trùng (F9) |
| 3 | `idx_dwe_driver_occurred` | `driver_id`, `occurred_at` | No | No | Kiểm giờ lái theo khoảng thời gian |
| 4 | `uq_dwe_reverses_id` | `reverses_id` | No | Yes | |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_dwe_driver_id` | `driver_id` | `drivers` | `driver_id` | |
| 2 | `fk_dwe_route_id` | `route_id` | `routes` | `route_id` | `ON DELETE RESTRICT` — sự kiện chỉ gắn tuyến đã phát hành |
| 3 | `fk_dwe_recorded_by` | `recorded_by` | `users` | `user_id` | |
| 4 | `fk_dwe_reverses_id` | `reverses_id` | `driver_work_events` | `id` | Tự tham chiếu |

---

### 4.35. `force_majeure_incidents`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Sự cố bất khả kháng | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `force_majeure_incidents` | Sửa bởi / ngày | — |
| Overview | Tai nạn, hỏng xe, thiên tai có bằng chứng (F8, FR-SCH-05). Ghi riêng, **không ghi đè** kết quả kiểm tuân thủ: báo cáo giờ lái hiển thị vi phạm kèm sự cố đã duyệt liên quan, không xoá vi phạm. | Note | Mới. `reported_by`, `reported_at`, `approved_at` là cột bổ sung để áp quy tắc người đề xuất ≠ người duyệt; `excluded_from`/`excluded_to` cho khoảng loại trừ khi tính tuân thủ |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | FK | Tài xế | `driver_id` | BIGINT | N/A | Yes | | |
| 3 | FK | Tuyến | `route_id` | BIGINT | N/A | No | NULL | |
| 4 | | Loại sự cố | `incident_type` | VARCHAR | 12 | Yes | | `CHECK IN ('ACCIDENT','BREAKDOWN','DISASTER','OTHER')` |
| 5 | | Thời điểm xảy ra | `occurred_at` | TIMESTAMPTZ | N/A | Yes | | |
| 6 | | Mô tả | `description` | TEXT | N/A | Yes | | |
| 7 | | Bằng chứng (khoá S3) | `evidence_s3_key` | VARCHAR | 512 | No | NULL | Có thể bổ sung sau; `CHECK (approved_by IS NULL OR evidence_s3_key IS NOT NULL)` — không duyệt khi thiếu bằng chứng |
| 8 | FK | Người báo | `reported_by` | UUID | N/A | Yes | | DRV / DSP |
| 9 | | Thời điểm báo | `reported_at` | TIMESTAMPTZ | N/A | Yes | `now()` | |
| 10 | FK | Người duyệt | `approved_by` | UUID | N/A | No | NULL | `CHECK (approved_by <> reported_by)` |
| 11 | | Thời điểm duyệt | `approved_at` | TIMESTAMPTZ | N/A | No | NULL | `CHECK ((approved_by IS NULL) = (approved_at IS NULL))` |
| 12 | | Loại trừ từ | `excluded_from` | TIMESTAMPTZ | N/A | No | NULL | Khoảng thời gian được loại trừ khi tính tuân thủ, **chỉ có hiệu lực sau khi duyệt**: `CHECK (excluded_from IS NULL OR approved_by IS NOT NULL)`. Báo cáo giờ lái hiển thị cả kết quả thô lẫn kết quả sau loại trừ; **không sửa** `route_violations` |
| 13 | | Loại trừ đến | `excluded_to` | TIMESTAMPTZ | N/A | No | NULL | `CHECK ((excluded_from IS NULL) = (excluded_to IS NULL))`, `CHECK (excluded_to IS NULL OR excluded_to > excluded_from)` |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `force_majeure_incidents_pkey` | `id` | Yes | Yes | |
| 2 | `idx_fmi_driver_occurred` | `driver_id`, `occurred_at` | No | No | Ghép với vi phạm trong báo cáo giờ lái |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_fmi_driver_id` | `driver_id` | `drivers` | `driver_id` | |
| 2 | `fk_fmi_route_id` | `route_id` | `routes` | `route_id` | |
| 3 | `fk_fmi_reported_by` | `reported_by` | `users` | `user_id` | |
| 4 | `fk_fmi_approved_by` | `approved_by` | `users` | `user_id` | |

---

### 4.36. `audit_events`

| | | | |
|---|---|---|---|
| Tên bảng (logic) | Nhật ký kiểm toán | Tạo bởi / ngày | AI draft (Claude) / 2026-12-06 |
| Tên bảng (vật lý) | `audit_events` | Sửa bởi / ngày | — |
| Overview | Mọi thao tác ghi qua API, thay đổi master, phê duyệt, export, đăng nhập (G3, NFR-AUD-01): người, hành động, đối tượng, trạng thái trước / sau, correlation ID (NFR-OPS-01). Ghi trong **cùng transaction** với thao tác nghiệp vụ. | Note | Mới. **Chỉ ghi thêm.** Partition theo tháng trên `occurred_at` (đề xuất, để xoá theo thời hạn lưu mà không cần DELETE). Không ghi token, cookie, secret; dữ liệu cá nhân chỉ ở mức cần cho kiểm toán |

**Định nghĩa cột**

| No. | Key | Tên logic | Tên vật lý | Data Type | Size | Not Null | Default | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | PRI | ID | `id` | BIGINT | N/A | Yes | IDENTITY | |
| 2 | PRI | Thời điểm | `occurred_at` | TIMESTAMPTZ | N/A | Yes | `now()` | Partition key (vì vậy nằm trong PK) |
| 3 | FK | Người thực hiện | `actor` | UUID | N/A | No | NULL | NULL = batch / job hệ thống, hoặc đăng nhập thất bại chưa xác định người |
| 4 | | Hành động | `action` | VARCHAR | 50 | Yes | | vd. `lot.status_changed`, `order.allocated`, `master.approved`, `export.evidence`, `auth.login` |
| 5 | | Loại đối tượng | `entity_type` | VARCHAR | 50 | Yes | | Tên bảng vật lý (vd. `lots`) |
| 6 | | ID đối tượng | `entity_id` | VARCHAR | 64 | Yes | | Khoá chính dạng chuỗi; khoá ghép nối bằng `:` |
| 7 | | Trước | `before` | JSONB | N/A | No | NULL | NULL khi tạo mới |
| 8 | | Sau | `after` | JSONB | N/A | No | NULL | NULL khi xoá |
| 9 | | Correlation ID | `correlation_id` | VARCHAR | 64 | Yes | | Cùng ID với log / trace của request |
| 10 | | Địa chỉ IP | `ip` | INET | N/A | No | NULL | NULL với job nền |

**Index**

| No. | Tên index | Cột | Primary key | Unique | Note |
|---|---|---|---|---|---|
| 1 | `audit_events_pkey` | `id`, `occurred_at` | Yes | Yes | |
| 2 | `idx_ae_entity` | `entity_type`, `entity_id`, `occurred_at` | No | No | Lịch sử một đối tượng (G4) |
| 3 | `idx_ae_actor_occurred` | `actor`, `occurred_at` | No | No | Kiểm toán theo người |
| 4 | `idx_ae_correlation_id` | `correlation_id` | No | No | Ghép với log ứng dụng |

**Khoá ngoại**

| No. | Tên khoá ngoại | Cột | Bảng đích | Cột đích | Note |
|---|---|---|---|---|---|
| 1 | `fk_ae_actor` | `actor` | `users` | `user_id` | |

> `entity_id` không có FK vì trỏ tới nhiều bảng khác nhau (đa hình) và phải tồn tại lâu hơn bản ghi gốc.

---

## 5. Ghi chú thiết kế dữ liệu

> *Mục này do dự án bổ sung — biểu mẫu BM-2-901-50 không có. Ghi các quyết định cắt ngang nhiều bảng mà mục 4 không chứa được.*

### 5.1. Thay đổi so với schema prototype (LAB-2)

| Prototype | Thiết kế này | Lý do |
|---|---|---|
| `profiles` (FK `auth.users`, `role` một giá trị WM/WS/QA) | `users` + `user_roles` | Không còn Supabase Auth; OIDC với IdP công ty (A1); 8 vai trò, một người nhiều vai trò |
| `temperature_bands` (khoá theo mã dải, một ngưỡng mỗi dải) | `temperature_band_versions` + `band_version_id` ở `lots`, `inbound_checks`, `dispatch_checks`, `alarms` | Ngưỡng có phiên bản theo ngày hiệu lực; giao dịch cũ giữ phiên bản đã dùng (A4) |
| FK `skus.temperature_band`, `logger_devices.band`, `alarms.band`, `inbound_appointments.vehicle_band` → `temperature_bands` | Domain `temp_band` (CHECK) | Mã dải không còn là khoá duy nhất của bảng ngưỡng |
| `lots.location` (text tự do) | `lots.location_code` → `warehouse_locations` | Vị trí có dải, sức chứa, cờ cách ly, cờ đóng (A3, B4) |
| `order_lines.allocated_lot_id` (một lô mỗi dòng) | `order_line_allocations` (idempotency, ngoại lệ 日付逆転 đã dùng, giải phóng mềm) | Một dòng có thể lấy từ nhiều lô; tách người / giờ phân bổ; giữ lịch sử gỡ phân bổ |
| `delivery_orders` (không điểm giao, 3 trạng thái) | + `point_id`, `external_ref`, `cancelled`, `created_by`, `updated_at` | Lập tuyến cần điểm giao; idempotency file ERP (H1) |
| `shipment_history` (chỉ dòng giao) | + `event_type`, `point_id`, `dispatch_check_id`, `recorded_by`, `reverses_id`, `approved_by`, `reason`; index theo `expiry_date desc` | Sửa bằng dòng đảo có người duyệt (DR-HIST-01); dữ liệu nền go-live (Q9); lookup theo hạn lớn nhất |
| `dispatch_checks` (chỉ ghi khi qua) | + `attempt_id`, `vehicle_id`, `compartment_no`, `band_version_id`, `scanned_lots`, `result`, `block_reason` | Ghi cả lần bị chặn; gắn xe / khoang |
| `alarms.reviewed_at/by`, `review_note` | `alarm_reviews` (thêm `decision`) | Review là sự kiện chỉ ghi thêm, có quyết định xử lý |
| `logger_uploads` (xử lý đồng bộ) | + `s3_key`, `status`, `rows_duplicate`, `error_message`, `error_detail`, `processed_at` | Import chạy job nền, file gốc giữ ở S3 |
| `temperature_readings` (bảng thường) | Partition theo tháng + UNIQUE (`device_id`, `recorded_at`) | Thời hạn lưu theo năm, xoá theo partition; chống trùng giữa các file chồng giờ |
| `logger_devices` | + `timezone`, `active_from`, `active_to` | E1 (timezone thiết bị), E2 (hiệu lực vận hành) |
| `inbound_checks` | + `idempotency_key`, `request_hash`, `qty`, `supplier_lot`, `production_date`, `expiry_date`, `location_code`, `rice_origin`, `beef_individual_id`, `note`, `band_version_id`, `photo_s3_keys` | Idempotency INB-2; lưu đủ dữ liệu đã nhập kể cả khi từ chối (B2, B3); A4 |
| Master không có vòng đời | Khối cột vòng đời ở 6 master | A9, DR-MST-01 |
| — | Mới: `delivery_points`, `warehouse_locations`, `date_reversal_exceptions`, `vehicles`, `vehicle_compartments`, `drivers`, `driving_rule_versions`, `route_plans`, `routes`, `route_stops`, `route_violations`, `driver_work_events`, `force_majeure_incidents`, `audit_events` | Phạm vi LAB-4 (D4, F1–F8, G3) |
| Hàm `SECURITY DEFINER` (`receive_inbound`, `allocate_order`, `dispatch_order`, `change_lot_status`, `review_alarm`, `import_logger_file`) + RLS | Logic chuyển vào service NestJS (transaction + khoá dòng); DB giữ CHECK / FK / UNIQUE / EXCLUDE và trigger chặn sửa bảng chỉ ghi thêm | Xem 5.2 |

### 5.2. Quyền truy cập, bảng chỉ ghi thêm, vì sao không dùng RLS

**Vì sao prototype cần RLS mà hệ thống thật không.** Ở prototype, trình duyệt gọi thẳng PostgREST của Supabase bằng anon key — bảng lộ ra Internet, nên RLS (`read_staff`) và hàm `SECURITY DEFINER` là lớp chặn duy nhất. Ở hệ thống thật, trình duyệt **không bao giờ** kết nối CSDL: RDS nằm trong subnet riêng, chỉ NestJS kết nối bằng một tài khoản ứng dụng qua connection pool. Phân quyền theo vai trò (§2, kể cả "người đề xuất ≠ người duyệt") kiểm ở guard / service của API — một chỗ, cùng mã lỗi `FORBIDDEN`. RLS khi đó phải truyền người dùng vào từng phiên (`SET app.user_id`) qua connection pool — dễ rò ngữ cảnh giữa các request mà không thêm bảo vệ nào so với kiểm ở API. Vì vậy **không dùng RLS**. CSDL vẫn giữ các quy tắc toàn vẹn không phụ thuộc vai trò (CHECK, FK, UNIQUE, exclusion, người duyệt ≠ người đề xuất) và quyền ghi tối thiểu dưới đây.

**Tài khoản CSDL**

| Role | Dùng cho | Quyền |
|---|---|---|
| `coldchain_owner` | Chạy migration (DDL) | Chủ sở hữu mọi bảng. Không dùng ở runtime |
| `coldchain_app` | NestJS API + job nền | Xem bảng dưới |
| `coldchain_readonly` | Báo cáo, xuất bằng chứng (G1, G4), điều tra | `SELECT` mọi bảng |
| `coldchain_maint` | `pg_partman` (tạo / gỡ partition), job thời hạn lưu | Quyền trên partition của `temperature_readings`, `audit_events` |

**Bảng chỉ ghi thêm** — `coldchain_app` chỉ có `SELECT, INSERT`, **không có `UPDATE`, `DELETE`, `TRUNCATE`**:

`lot_events`, `shipment_history`, `inbound_checks`, `dispatch_checks`, `alarm_reviews`, `driver_work_events`, `audit_events` (danh sách ở `spec-conventions.md` §5) và `temperature_readings` (bằng chứng nhiệt, DR-TEMP-01 — đã chốt đưa vào nhóm này).

```sql
REVOKE ALL ON lot_events, shipment_history, inbound_checks, dispatch_checks,
              alarm_reviews, driver_work_events, audit_events, temperature_readings FROM coldchain_app;
GRANT SELECT, INSERT ON lot_events, shipment_history, inbound_checks, dispatch_checks,
              alarm_reviews, driver_work_events, audit_events, temperature_readings TO coldchain_app;
-- Lớp thứ hai (chặn cả owner khi lỡ tay): trigger BEFORE UPDATE OR DELETE (FOR EACH ROW)
-- và BEFORE TRUNCATE (FOR EACH STATEMENT) gọi forbid_append_only_change() → RAISE EXCEPTION.
```

Bảng khác: `coldchain_app` có `SELECT, INSERT, UPDATE`; `DELETE` **chỉ** cấp cho `user_roles` (thu hồi vai trò), `routes`, `route_stops`, `route_violations` (làm lại bản nháp tuyến). `order_line_allocations` không xoá (giải phóng mềm bằng `released_at`). Master không xoá — dùng `lifecycle_status = 'retired'` / `is_active = false`. Mọi thao tác ghi kèm một dòng `audit_events`.

### 5.3. Partition và thời hạn lưu

| Bảng | Partition | Giữ trực tuyến (đề xuất) | Cách xoá |
|---|---|---|---|
| `temperature_readings` | `RANGE (recorded_at)` theo tháng, `pg_partman` (`p_interval = '1 month'`, tạo trước 3 tháng, có partition default), bảo trì bằng `pg_cron` hằng ngày | 36 tháng | Xuất partition ra S3 (CSV + checksum, phục vụ G4) rồi `DETACH` + `DROP` partition — không DELETE, không đụng quyền chỉ ghi thêm |
| `audit_events` | `RANGE (occurred_at)` theo tháng, như trên | 36 tháng | Như trên |
| `shipment_history`, `lots`, `lot_events`, `inbound_checks`, `dispatch_checks`, `alarms`, `alarm_reviews` | Không (khối lượng nhỏ: ~300.000 dòng giao / 3 năm theo NFR-PERF-02) | 36 tháng | Job `coldchain_owner` có kiểm soát, ghi `audit_events`. **Ngoại lệ:** `shipment_history` luôn giữ dòng có hạn lớn nhất của mỗi khách × SKU — mất dòng này là mất mốc 日付逆転 |
| Bảng tuyến, giờ làm tài xế | Không | 36 tháng (giờ năm cần 12 tháng gần nhất) | Như trên |

**Mâu thuẫn thời hạn lưu trong đầu vào (câu hỏi mở DBQ-01):** non-function-list ghi sổ HACCP và lịch sử nhiệt "≥ 2 năm (giả định)"; rfp-coverage DR-RET-01 ghi "3 năm / 1 năm, legal hold"; function-list E8 ghi bản ghi HACCP hằng ngày "lưu 1 năm"; NFR-PERF-02 yêu cầu truy vết **3 năm**. Thiết kế tạm lấy **36 tháng** (giá trị lớn nhất, khớp yêu cầu truy vết) cho mọi dữ liệu truy vết; 1 năm có thể áp cho nhật ký vệ sinh / ra vào (E8 — ngoài phạm vi bảng của tài liệu này). Legal hold: chưa có cơ chế; nếu cần thì thêm cờ chặn job xoá theo partition / theo lô. Chốt cùng Q5.

### 5.4. Đồng thời (concurrency)

Mức cô lập mặc định `READ COMMITTED`, khoá dòng tường minh. **Thứ tự khoá chung toàn hệ thống (bắt buộc mọi thao tác, tránh deadlock):**

1. `delivery_orders` `FOR UPDATE` — nhiều đơn thì theo `order_id` tăng dần;
2. khoá tư vấn khách × SKU `pg_advisory_xact_lock(hashtext(customer_id || ':' || sku_id))` — nhiều cặp thì theo giá trị hash tăng dần;
3. `lots` `FOR UPDATE` theo `lot_id` tăng dần.

Thao tác không cần một bước thì bỏ bước đó nhưng không đảo thứ tự (vd. INV-3 chỉ khoá `lots`). Hết khoá trong thời gian chờ (`lock_timeout` 5s) → trả `STALE` (M_07).

| Thao tác | Khoá | Chống lỗi gì |
|---|---|---|
| INB-2 kiểm nhập | `uq_inbound_checks_idempotency_key` (retry cùng key → trả kết quả cũ); `inbound_lines` dòng đang kiểm `FOR UPDATE` (chỉ khi `PENDING`); PK `lots.lot_id` | Hai máy kiểm cùng dòng; retry tạo lô / lần kiểm trùng |
| OUT-3 phân bổ | Idempotency key (retry → kết quả cũ) → `delivery_orders` `FOR UPDATE` (phải `created`) → khoá tư vấn khách × SKU của các dòng → các `lots` được chọn `FOR UPDATE` theo `lot_id` → kiểm lại `status`, `qty_available`, 5 bước loại → `INSERT order_line_allocations`, `UPDATE lots SET qty_available = qty_available - …`, `lot_events`, `audit_events`, đơn sang `allocated` | Hai WM phân bổ cùng tồn (CHECK `qty_available >= 0` là lớp chặn cuối) |
| Huỷ đơn / gỡ phân bổ | Như OUT-3; ghi `released_at`/`released_by`/`release_reason` (không xoá), cộng lại tồn, `lot_events` `allocation_released` | Giải phóng hai lần (chỉ dòng `released_at IS NULL` được giải phóng) |
| INV-3 đổi trạng thái lô | `lots` `FOR UPDATE` | QA cách ly lô đúng lúc lô đang được phân bổ / xuất — một trong hai chờ, bên sau thấy trạng thái mới |
| OUT-4 kiểm xuất | `delivery_orders` `FOR UPDATE` (phải `allocated`) → khoá tư vấn khách × SKU (**trước** khi ghi `shipment_history`) → `lots` đã phân bổ `FOR UPDATE` theo `lot_id` → kiểm lại trạng thái lô và 日付逆転 trên `shipment_history` → ghi `dispatch_checks`, `shipment_history`, `lot_events` | Hai đơn của cùng khách × SKU xuất cùng lúc đều qua kiểm 日付逆転 với mốc cũ (khoá tư vấn tuần tự hoá); lô bị cách ly giữa lúc xuất; partial unique `uq_dispatch_checks_passed` chặn bấm hai lần |
| OUT-6 duyệt ngoại lệ | `date_reversal_exceptions` `FOR UPDATE WHERE status = 'requested'` | Hai người duyệt cùng lúc |
| TMP-1 import logger | `INSERT logger_uploads … ON CONFLICT (file_hash) DO NOTHING`; job nền `SELECT … FOR UPDATE SKIP LOCKED` lấy file `queued`; bản ghi `ON CONFLICT (device_id, recorded_at) DO NOTHING` | Upload trùng; hai worker xử lý cùng file |
| TMP-3 review | `alarms` `FOR UPDATE`; dòng đầu tiên đổi `status` sang `reviewed` | Hai QA review cùng cảnh báo — cả hai được ghi, chỉ một lần đổi trạng thái |
| Job quá hạn cảnh báo | `UPDATE alarms SET overdue_notified_at = now() WHERE status = 'open' AND review_due_at < now() AND overdue_notified_at IS NULL RETURNING …` | Gửi mail hai lần |
| DLV-3 chỉnh tay / DLV-4 phát hành | `route_plans` `FOR UPDATE`; phát hành: bản `published` cũ → `superseded`, bản này → `published` trong một transaction; `uq_route_plans_published` là lớp chặn cuối | Hai DSP sửa / phát hành cùng ngày |
| DLV-6 ghi giờ làm | `uq_dwe_dedup` + `ON CONFLICT DO NOTHING` | Đồng bộ lại hàng đợi offline |

### 5.5. Chuyển đổi từ prototype và dữ liệu go-live

**Prototype → hệ thống thật.** Prototype chỉ có dữ liệu mẫu (`05-seed-mock-data.sql`), không có dữ liệu thật cần giữ. Không nâng cấp tại chỗ CSDL Supabase; dựng schema mới trên RDS bằng công cụ migration của backend (chốt ở system design), mỗi thay đổi một file migration có version. Seed lại dữ liệu mẫu theo ánh xạ:

| Dữ liệu prototype | Đích |
|---|---|
| `profiles` | `users` (sinh `idp_subject` giả cho môi trường dev) + `user_roles` |
| `temperature_bands` | `temperature_band_versions` (3 dòng seed mục 4.3) |
| Giá trị khác nhau của `lots.location` | `warehouse_locations` (vị trí `*-Q-01` → `is_quarantine = true`) |
| `skus`, `customers`, `suppliers`, `customer_sku_agreements` | Giữ nguyên, `lifecycle_status = 'active'` |
| `delivery_orders` | Thêm một `delivery_points` mặc định mỗi khách để có `point_id` |
| `order_lines.allocated_lot_id` | Một dòng `order_line_allocations` (`qty` = `order_lines.qty`) |
| `alarms.reviewed_*` | Một dòng `alarm_reviews`, `decision = 'NO_IMPACT'` (dữ liệu mẫu, không cần chính xác) |
| `shipment_history` | `event_type = 'SHIPPED'` |

**Dữ liệu go-live từ hệ thống / Excel hiện tại của khách** (Q8, DR-MIG-01, ACC-MIG-01) — ngoài phạm vi tài liệu này, ghi trước các điểm chạm CSDL:

- Master nạp qua A8 (CSV, báo lỗi từng dòng), `lifecycle_status = 'active'`, `proposed_by` NULL.
- Tồn đầu kỳ → `lots` + `lot_events` `received` với lý do "số dư đầu kỳ".
- Mốc 日付逆転 → `shipment_history` `event_type = 'OPENING_BALANCE'` (Q9; nếu khách không cung cấp được thì cần quy tắc cho lần giao đầu).
- Giờ kết thúc ca trước go-live → `driver_work_events` `source = 'MANUAL'` (Q10).
- Lineage chuyển đổi (file, dòng, biến đổi, kết quả — DR-MIG-01) chưa có bảng; cần quyết định có lưu trong CSDL hay chỉ trong báo cáo migration.

### 5.6. Câu hỏi mở của thiết kế dữ liệu

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Trạng thái |
|---|---|---|---|---|
| DBQ-01 | Thời hạn lưu: 1 năm (E8) · ≥ 2 năm (NFR giả định) · 3 năm / 1 năm (DR-RET-01) · truy vết 3 năm (NFR-PERF-02) — chốt giá trị cho từng loại dữ liệu và legal hold. Tạm dùng 36 tháng | 5.3, cấu hình `pg_partman` | Khách (cùng Q5) | open |
| DBQ-02 | `alarms.review_due_at` = import xong (`logger_uploads.processed_at`) + 15 phút, vì CSV upload sau ca; coordinator sửa `spec-conventions.md` §3 cho khớp | `alarms`, `spec-conventions.md` §3 | Coordinator | đã chốt |
| DBQ-03 | Mốc 日付逆転 = `MAX(expiry_date)` các dòng `SHIPPED`/`OPENING_BALANCE` chưa bị đảo, theo quy ước §3. **Khác prototype có chủ đích** (`app_last_delivered_expiry` lấy hạn của lần giao gần nhất theo `completed_at`) | `shipment_history` index, OUT-2/3/4 | Coordinator | đã chốt |
| DBQ-04 | Điều kiện giao 車上/軒先 lấy từ hợp đồng khách – SKU (`customer_sku_agreements.delivery_term`) hay từ điểm giao (`delivery_points.default_delivery_term`)? Đơn có nhiều SKU khác điều kiện thì sao? | POD (F9), hai bảng trên | Khách | open |
| DBQ-05 | Kiểm nhập một phần (nhận / giữ / từ chối theo số lượng, FR-REC-03): một dòng nhập sinh nhiều `inbound_checks` và nhiều lô? Hiện cho phép nhiều dòng, `inbound_lines.status` chỉ `PENDING/DONE` | `inbound_checks`, `inbound_lines` | BrSE | open |
| DBQ-06 | Đơn vị sức chứa vị trí (pallet / kg / ô) | `warehouse_locations.capacity`, B4 | Khách | open |
| DBQ-07 | Vòng đời master đầy đủ (A9: lưu từng phiên bản theo `effective_from/to` cho mọi master) hay chỉ trạng thái + lịch sử ở `audit_events` như hiện tại? NCC có cần cột làn truy xuất (A6)? | 6 master có khối cột vòng đời | BrSE / Tech Lead | open |
| DBQ-08 | Điểm giao có khung giờ nhận qua nửa đêm không (vd. 22:00–04:00)? | `delivery_points` CHECK | Khách (cùng Q6) | open |
