---
id: SPEC-INB-002
title: Chi tiết xử lý — Ghi kết quả kiểm hàng nhập (INB-2)
type: system
subtype: detail-design
design_id: RECEIVE_INBOUND
function: receiveInbound
endpoint: POST /api/v1/inbound/checks
component: InboundCheckService
feature: inbound
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-INB-001, SPEC-INB-003]
---

# RECEIVE_INBOUND — Chi tiết xử lý ghi kết quả kiểm hàng nhập

> Biểu mẫu: **BM-2-901-53 v01** — Detail Design (Chart + Description) · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Mục / Bước | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | — | Khởi tạo từ B2, B3, B4, A4 và hàm `receive_inbound()` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Sequence diagram

Bản này chưa xuất ảnh PNG: sơ đồ nguồn là Mermaid ngay dưới đây (render được trên GitHub / GitLab). Khi chốt thiết kế, xuất `./assets/RECEIVE_INBOUND_sequence.png` từ đúng khối này; hai bản phải cùng nội dung.

**File nguồn của sơ đồ:** khối Mermaid trong file này.

```mermaid
sequenceDiagram
    autonumber
    actor WS as WS / WM (mobile)
    participant FE as Next.js INBOUND_CHECK
    participant API as InboundCheckController
    participant SVC as InboundCheckService
    participant S3 as S3 (ảnh kiểm nhập)
    participant DB as PostgreSQL

    WS->>FE: Bấm "Ghi kết quả kiểm" (D-15)
    FE->>API: POST /api/v1/inbound/checks (multipart, Idempotency-Key)
    API->>API: Phiên + vai trò WS/WM, parse + validate định dạng
    alt Thiếu / sai định dạng
        API-->>FE: 400 INVALID (M_01/M_02/M_03)
    end
    API->>SVC: receiveInbound(cmd, actor, correlationId)
    SVC->>DB: SELECT inbound_checks WHERE idempotency_key = ?
    alt Đã có, cùng request_hash
        SVC-->>API: Kết quả cũ (replay)
        API-->>FE: 200 + kết quả cũ
    else Đã có, khác request_hash
        SVC-->>API: 409 DUPLICATE (Idempotency-Key)
    end
    opt Có ảnh
        SVC->>S3: PUT inbound-checks/{yyyy}/{mm}/{uuid}.jpg
        alt S3 lỗi / quá 10s
            SVC-->>API: 502 EXTERNAL_UNAVAILABLE (M_09)
        end
    end
    SVC->>DB: BEGIN
    SVC->>DB: SELECT inbound_lines … FOR UPDATE (lock_timeout 3s)
    alt Không có dòng
        SVC-->>API: 404 NOT_FOUND (M_06)
    else status = DONE hoặc hết lock_timeout
        SVC-->>API: 409 STALE (M_07)
    end
    SVC->>DB: SELECT skus, inbound_appointments
    SVC->>DB: SELECT temperature_band_versions hiệu lực ngày kiểm (JST)
    SVC->>SVC: Kiểm làn truy xuất (gạo / bò) — chỉ khi bao bì đạt
    alt Thiếu nguồn gốc gạo / mã bò sai
        SVC-->>API: 409 BLOCKED BR_TRACE_* (M_32/M_33)
    end
    SVC->>SVC: Quyết định REJECTED / QUARANTINED / ACCEPTED
    opt ACCEPTED
        SVC->>DB: SELECT warehouse_locations … FOR SHARE (vị trí người dùng chọn)
        alt Sai dải
            SVC-->>API: 409 BLOCKED BR_BAND_MISMATCH (M_25)
        end
    end
    opt QUARANTINED
        SVC->>DB: SELECT vị trí cách ly cùng dải … FOR SHARE
    end
    opt ACCEPTED hoặc QUARANTINED
        SVC->>DB: INSERT lots (unique lot_id)
        alt Trùng lot_id
            SVC-->>API: 409 DUPLICATE lot_id (M_12)
        end
        SVC->>DB: INSERT lot_events (RECEIVED)
    end
    SVC->>DB: INSERT inbound_checks
    SVC->>DB: UPDATE inbound_lines SET status = DONE
    SVC->>DB: INSERT audit_events
    SVC->>DB: COMMIT
    SVC-->>API: InboundCheckResult
    API-->>FE: 201 {decision, reason, message_id, lot_id, …}
    FE-->>WS: Panel E-1 / E-2 / E-3
    Note over SVC,S3: Mọi nhánh lỗi sau khi đã PUT ảnh: ROLLBACK + xoá ảnh (best effort)
```

Ký hiệu: `->>` gọi đồng bộ · `-->>` trả về · `alt/else` nhánh điều kiện · `opt` nhánh tuỳ chọn. `autonumber` đánh số để đối chiếu mục 4.

**Lưu đồ quyết định** (bước 4.5)

```mermaid
flowchart TD
    A[Dòng PENDING đã khoá] --> B{package_ok?}
    B -- false --> R[REJECTED<br/>reason BR_PACKAGE_DAMAGED · M_31<br/>không tạo lô]
    B -- true --> T{trace_lane}
    T -- rice --> TR{rice_origin trim ≠ rỗng?}
    TR -- không --> X1[409 BLOCKED BR_TRACE_RICE_MISSING · M_32]
    T -- beef --> TB{beef_individual_id ~ ^0-9 10 số?}
    TB -- không --> X2[409 BLOCKED BR_TRACE_BEEF_FORMAT · M_33]
    T -- internal --> IB
    TR -- có --> IB
    TB -- có --> IB
    IB{min_c ≤ t ≤ max_c<br/>theo band version hiệu lực<br/>biên tính trong dải}
    IB -- ngoài dải --> Q[QUARANTINED<br/>reason BR_INBOUND_TEMP_OUT_OF_BAND · M_30<br/>lô quarantine tại vị trí cách ly cùng dải]
    IB -- trong dải --> L{Vị trí chọn: tồn tại, mở,<br/>không phải -Q, cùng dải SKU?}
    L -- sai dải --> X3[409 BLOCKED BR_BAND_MISMATCH · M_25]
    L -- không tồn tại / đóng / -Q --> X4[400 INVALID · M_02]
    L -- hợp lệ --> OK[ACCEPTED · M_10<br/>lô available tại vị trí chọn]
    Q --> D{lot_id đã có?}
    OK --> D
    D -- có --> X5[409 DUPLICATE lot_id · M_12]
    D -- chưa --> W[Ghi lots, lot_events, inbound_checks,<br/>inbound_lines DONE, audit_events · COMMIT]
    R --> W2[Ghi inbound_checks, inbound_lines DONE,<br/>audit_events · COMMIT]
```

---

## 3. Description

Ghi nhận kết quả kiểm **một** dòng hàng nhập (`inbound_lines`) do WS / WM gửi từ màn hình `INBOUND_CHECK`, rồi tự quyết định nhận / cách ly / từ chối. Được `InboundCheckController` gọi khi nhận `POST /api/v1/inbound/checks` ([`INB_2_API.md`](../../system-design/api-design/inbound/INB_2_API.md)).

Chạy xong (COMMIT), hệ thống ở đúng một trong ba trạng thái — và trong cả ba, dòng nhập đã `DONE`, có đúng một bản ghi `inbound_checks` và một `audit_events`:

**Bảng quyết định** (đánh giá theo thứ tự cột; `—` = không xét)

| # | `package_ok` | Làn truy xuất hợp lệ | Nhiệt trong dải (phiên bản hiệu lực) | Vị trí chọn hợp lệ | Kết quả | `reason` / `message_id` | `lots` | `lot_events` | Vị trí lô |
|---|---|---|---|---|---|---|---|---|---|
| 1 | false | — | — | — | `REJECTED` (201) | `BR_PACKAGE_DAMAGED` / `M_31` | Không tạo | Không | — |
| 2 | true | Không (gạo thiếu nguồn gốc) | — | — | Lỗi 409 `BLOCKED` | `BR_TRACE_RICE_MISSING` / `M_32` | Rollback | Rollback | — |
| 3 | true | Không (bò ≠ 10 chữ số) | — | — | Lỗi 409 `BLOCKED` | `BR_TRACE_BEEF_FORMAT` / `M_33` | Rollback | Rollback | — |
| 4 | true | Có | Không | — (bỏ qua vị trí chọn) | `QUARANTINED` (201) | `BR_INBOUND_TEMP_OUT_OF_BAND` / `M_30` | Tạo, `status = quarantine` | `RECEIVED` → `quarantine` | Vị trí cách ly cùng dải do hệ thống chọn |
| 5 | true | Có | Có | Không — sai dải | Lỗi 409 `BLOCKED` | `BR_BAND_MISMATCH` / `M_25` | Rollback | Rollback | — |
| 6 | true | Có | Có | Không — không tồn tại / đóng / khu cách ly | Lỗi 400 `INVALID` | — / `M_02` | Rollback | Rollback | — |
| 7 | true | Có | Có | Có | `ACCEPTED` (201) | — / `M_10` | Tạo, `status = available` | `RECEIVED` → `available` | Vị trí người dùng chọn |

Ví dụ biên với 冷蔵 (0–5°C): 5.0°C → dòng 7; 5.1°C → dòng 4; -0.1°C → dòng 4. 冷凍 (≤ -18°C, không có cận dưới): -25.0°C → dòng 7; -17.9°C → dòng 4.

**Đã chứng minh ở prototype LAB-2** (`supabase/sql/02-write-functions.sql`, hàm `receive_inbound`): khoá dòng `FOR UPDATE`, kiểm trùng lô, kiểm gạo / bò, thứ tự REJECTED → QUARANTINED → ACCEPTED, đổi vị trí sang `{dải}-Q-01` khi cách ly, ghi `lots` + `lot_events` + `inbound_checks` + `DONE` trong một giao dịch. Bản thật chuyển logic này lên NestJS (`InboundCheckService`) trong một transaction PostgreSQL và **khác** prototype ở: (a) ngưỡng lấy theo phiên bản ngày hiệu lực thay vì bảng `temperature_bands` cố định; (b) kiểm vị trí với `warehouse_locations`; (c) bao bì hỏng thì không bắt buộc trường truy xuất (prototype vẫn bắt); (d) idempotency key; (e) ảnh; (f) `audit_events`.

---

## 4. Detail function

### 4.1. Xác thực, phân quyền, kiểm định dạng request

| Trường | Giá trị |
|---|---|
| Input | HTTP request multipart: phần `payload` (JSON), phần `photos` (0–3 file), header `Idempotency-Key`, cookie phiên |
| Output | `ReceiveInboundCommand` (trường đã chuẩn hoá) + `actor` (`user_id`, `roles`) + `correlationId` → bước 4.2 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Không có phiên / phiên hết hạn | Dừng, `UNAUTHENTICATED` (`M_04`) | 401 |
| Vai trò không có WS hoặc WM | Dừng, `FORBIDDEN` (`M_05`), ghi log WARN | 403 |
| Thiếu `Idempotency-Key` hoặc không phải UUID | Dừng, `INVALID` (`M_01` / `M_02`, `details.field = Idempotency-Key`) | 400 |
| `payload` không parse được JSON | Dừng, `INVALID` (`M_02`) | 400 |
| Trường thiếu / sai kiểu / sai khoảng (bảng ràng buộc ở INB_2_API mục 3) | Dừng, `INVALID` với `message_id` `M_01` / `M_02` / `M_03`, `details.field`; liệt kê **mọi** trường lỗi trong `details.fields[]` | 400 |
| Ảnh > 3 tệp, khác JPEG/PNG (kiểm magic bytes, không tin `Content-Type`), > 5 MB | Dừng, `INVALID` (`M_02`, field `photos`) | 400 |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Guard phiên (cookie HttpOnly) → nạp `user_id`, `roles` từ `user_roles`; yêu cầu `WS` hoặc `WM` |
| 2 | Sinh / nhận `correlationId` (header `X-Correlation-Id`, không có thì tạo UUID), gắn vào mọi log của request |
| 3 | `trim` mọi chuỗi; `lot_id` chuyển chữ hoa; `measured_temp_c` làm tròn 1 chữ số thập phân (half-up) |
| 4 | Kiểm định dạng theo bảng ràng buộc: kiểu, độ dài, mẫu (`lot_id`, `beef_individual_id`), khoảng (`qty` 1–99999, `measured_temp_c` -60.0–60.0), ngày (`production_date` ≤ hôm nay JST, `production_date` ≤ `expiry_date` ≤ `production_date` + 1825 ngày) |
| 5 | Ràng buộc có điều kiện **không phụ thuộc DB**: `package_ok = true` → bắt buộc `lot_id`, `location_code`. Ràng buộc theo làn truy xuất cần SKU nên để ở bước 4.4 |
| 6 | Tính `request_hash` = SHA-256 của `payload` đã chuẩn hoá (khoá sắp xếp) + SHA-256 từng ảnh → dùng ở bước 4.2 |

### 4.2. Kiểm idempotency và lưu ảnh

| Trường | Giá trị |
|---|---|
| Input | `ReceiveInboundCommand`, `request_hash`, ảnh |
| Output | Kết quả cũ (replay — kết thúc) hoặc `photo_urls[]` → bước 4.3 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Đã có `inbound_checks.idempotency_key` = key, **cùng** `request_hash` | **Đi tiếp không lỗi:** dựng lại response từ bản ghi cũ, không ghi gì thêm, dừng xử lý | 200 |
| Đã có key, **khác** `request_hash` | Dừng, `DUPLICATE` (`M_12`, `details.field = Idempotency-Key`) | 409 |
| S3 lỗi / quá 10 giây (1 lần thử lại sau 500 ms) | Xoá các ảnh đã PUT thành công (best effort), dừng, `EXTERNAL_UNAVAILABLE` (`M_09`, `{service}` = "lưu ảnh") | 502 |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `SELECT id AS check_id, request_hash, … FROM inbound_checks WHERE idempotency_key = $1` (đọc thường, ngoài transaction — ràng buộc unique ở bước 4.6 là chốt chặn cuối cho request song song) |
| 2 | Có ảnh: PUT từng ảnh lên bucket ảnh kiểm nhập, key `inbound-checks/{yyyy}/{mm}/{uuid}.{jpg/png}`, mã hoá SSE-KMS, metadata `sha256`. Ảnh lưu **trước** transaction để không giữ khoá dòng trong lúc upload |
| 3 | Ghi `photo_urls[]` (lưu vào cột `inbound_checks.photo_s3_keys`) = danh sách key S3 (không phải URL ký sẵn; URL đọc được ký khi hiển thị) |

### 4.3. Mở transaction, khoá dòng nhập, nạp dữ liệu gốc

| Trường | Giá trị |
|---|---|
| Input | `line_id`, ngày kiểm `check_date` = ngày JST của `now()` |
| Output | `line`, `sku` (`temperature_band`, `expiry_type`, `trace_lane`), `appointment` (`supplier_id`), `bandVersion` (`band_version_id`, `min_c`, `max_c`) → bước 4.4 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Không có `inbound_lines.line_id` | ROLLBACK, xoá ảnh, dừng, `NOT_FOUND` (`M_06`) | 404 |
| `line.status ≠ PENDING` | ROLLBACK, xoá ảnh, dừng, `STALE` (`M_07`) | 409 |
| Chờ khoá quá `lock_timeout` 3 giây (người khác đang ghi cùng dòng) | ROLLBACK, xoá ảnh, dừng, `STALE` (`M_07`) | 409 |
| Không có phiên bản ngưỡng hiệu lực cho dải của SKU tại `check_date` | ROLLBACK, xoá ảnh, log ERROR "thiếu band version", dừng, `INTERNAL` | 500 |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `BEGIN` (READ COMMITTED), `SET LOCAL lock_timeout = '3s'`, `SET LOCAL statement_timeout = '5s'` |
| 2 | `SELECT * FROM inbound_lines WHERE line_id = $1 FOR UPDATE` — khoá đầu tiên, luôn cùng thứ tự (dòng → vị trí → lô) để tránh deadlock |
| 3 | `SELECT … FROM skus WHERE sku_id = line.sku_id`; `SELECT supplier_id FROM inbound_appointments WHERE appointment_id = line.appointment_id` |
| 4 | `SELECT band_version_id, min_c, max_c FROM temperature_band_versions WHERE band = sku.temperature_band AND effective_from <= $check_date AND (effective_to IS NULL OR $check_date < effective_to)` — giả định khoảng hiệu lực nửa mở `[effective_from, effective_to)`; theo định nghĩa chốt ở `COLDCHAIN_DB.md` |

### 4.4. Kiểm làn truy xuất (B3)

| Trường | Giá trị |
|---|---|
| Input | `sku.trace_lane`, `package_ok`, `rice_origin`, `beef_individual_id` |
| Output | `rice_origin` / `beef_individual_id` đã chuẩn hoá (hoặc `NULL`) → bước 4.5 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| `trace_lane = rice`, `package_ok = true`, `rice_origin` rỗng sau `trim` | ROLLBACK, xoá ảnh, dừng, `BLOCKED` `BR_TRACE_RICE_MISSING` (`M_32`) | 409 |
| `trace_lane = beef`, `package_ok = true`, `beef_individual_id` không khớp `^[0-9]{10}$` | ROLLBACK, xoá ảnh, dừng, `BLOCKED` `BR_TRACE_BEEF_FORMAT` (`M_33`) | 409 |
| `trace_lane = beef`, `package_ok = false`, `beef_individual_id` có giá trị nhưng sai mẫu | Như dòng trên (đã nhập thì phải đúng) | 409 |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `rice`: giữ `rice_origin`; bỏ `beef_individual_id` (gán `NULL`) |
| 2 | `beef`: giữ `beef_individual_id`; bỏ `rice_origin` |
| 3 | `internal`: gán `NULL` cho cả hai (không lưu dữ liệu làn không áp dụng) |
| 4 | `package_ok = false`: không bắt buộc trường làn (không tạo lô); nếu có thì vẫn lưu vào `inbound_checks` làm bằng chứng |

### 4.5. Quyết định kết quả và xác định vị trí

| Trường | Giá trị |
|---|---|
| Input | `package_ok`, `measured_temp_c`, `bandVersion`, `sku.temperature_band`, `location_code` |
| Output | `decision`, `reason`, `message_id`, `lot_status`, `final_location_code` → bước 4.6 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| ACCEPTED, `location_code` không có trong `warehouse_locations`, hoặc `is_closed = true`, hoặc `is_quarantine = true` | ROLLBACK, xoá ảnh, dừng, `BLOCKED` `BR_LOCATION_INVALID` (`M_38`, `{location}`, `{cause}`; field `location_code`) | 409 |
| ACCEPTED, `location.band ≠ sku.temperature_band` | ROLLBACK, xoá ảnh, dừng, `BLOCKED` `BR_BAND_MISMATCH` (`M_25`, `{band}` = dải SKU) | 409 |
| QUARANTINED, không có vị trí cách ly mở nào cùng dải | ROLLBACK, xoá ảnh, log ERROR "thiếu khu cách ly {band}", dừng, `INTERNAL` | 500 |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `package_ok = false` → `decision = REJECTED`, `reason = BR_PACKAGE_DAMAGED`, `message_id = M_31`, không có lô, không xét nhiệt / vị trí. Bỏ qua bước 4.6 phần lô |
| 2 | `in_band = (min_c IS NULL OR t >= min_c) AND (max_c IS NULL OR t <= max_c)` — biên tính trong dải (quy ước §3). So sánh số thập phân (`numeric`), không dùng float |
| 3 | `in_band = false` → `decision = QUARANTINED`, `reason = BR_INBOUND_TEMP_OUT_OF_BAND`, `message_id = M_30` (tham số `{temp}`, `{band}`), `lot_status = quarantine`. Chọn vị trí: `SELECT location_code FROM warehouse_locations WHERE band = sku.temperature_band AND is_quarantine AND NOT is_closed ORDER BY location_code LIMIT 1 FOR SHARE`. Vị trí người dùng chọn bị bỏ qua (không lỗi) |
| 4 | `in_band = true` → `decision = ACCEPTED`, `message_id = M_10`, `lot_status = available`. `SELECT band, is_quarantine, is_closed FROM warehouse_locations WHERE location_code = $1 FOR SHARE` rồi kiểm theo bảng Error |
| 5 | **Không** kiểm sức chứa ở bước này (sức chứa chỉ dùng để gợi ý ở `INB-1`) — xem Q2 mục 5 |

### 4.6. Ghi dữ liệu và đóng dòng nhập

| Trường | Giá trị |
|---|---|
| Input | Toàn bộ kết quả bước 4.1–4.5, `actor`, `correlationId`, `photo_urls[]`, `request_hash` |
| Output | `InboundCheckResult` (`check_id`, `decision`, `reason`, `message_id`, `lot_id`, `lot_status`, `location_code`, …) → bước 4.7 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| `lot_id` đã tồn tại (SELECT trước) hoặc vi phạm unique `lots.lot_id` khi INSERT (request song song) | ROLLBACK, xoá ảnh, dừng, `DUPLICATE` (`M_12`, `details.field = lot_id`) | 409 |
| Vi phạm unique `inbound_checks.idempotency_key` (2 request cùng key chạy song song) | ROLLBACK, xoá ảnh; đọc lại bản ghi thắng và xử lý như bước 4.2 (cùng hash → 200 replay, khác → 409 `DUPLICATE`) | 200 / 409 |
| `UPDATE inbound_lines … WHERE status = 'PENDING'` ảnh hưởng 0 dòng | ROLLBACK, xoá ảnh, dừng, `STALE` (`M_07`) — không xảy ra nếu khoá bước 4.3 đúng, giữ làm chốt chặn | 409 |
| Vi phạm CHECK của DB (`expiry_date >= production_date`, `qty > 0`, mẫu mã bò…) | ROLLBACK, xoá ảnh, log ERROR (validation bước 4.1 bị lọt), dừng, `INTERNAL` | 500 |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Chỉ khi ACCEPTED / QUARANTINED: `SELECT 1 FROM lots WHERE lot_id = $1` → có thì lỗi `DUPLICATE` |
| 2 | Chỉ khi ACCEPTED / QUARANTINED: `INSERT INTO lots (lot_id, sku_id, supplier_id, supplier_lot, production_date, expiry_date, received_at, qty_received, qty_available, location_code, status, band_version_id, rice_origin, beef_individual_id)` với `qty_received = qty_available = qty`, `received_at = now()`, `band_version_id` = phiên bản bước 4.3 (lưu phiên bản đã dùng — A4) |
| 3 | Chỉ khi ACCEPTED / QUARANTINED: `INSERT INTO lot_events (lot_id, event_type, from_status, to_status, reason, actor, created_at)` = (`lot_id`, `RECEIVED`, `NULL`, `lot_status`, `reason` hoặc `NULL`, `user_id`, `now()`) |
| 4 | Luôn: `INSERT INTO inbound_checks (line_id, lot_id, qty, supplier_lot, production_date, expiry_date, measured_temp_c, package_ok, decision, reason, band_version_id, location_code, rice_origin, beef_individual_id, photo_s3_keys, note, idempotency_key, request_hash, checked_by, checked_at)`; `lot_id = NULL` khi REJECTED. Bảng chỉ ghi thêm |
| 5 | Luôn: `UPDATE inbound_lines SET status = 'DONE' WHERE line_id = $1 AND status = 'PENDING'` — kiểm số dòng = 1 |
| 6 | Luôn: `INSERT INTO audit_events (actor, action, entity_type, entity_id, before, after, correlation_id, occurred_at)` = (`user_id`, `INBOUND_CHECK_RECORDED`, `inbound_line`, `line_id`, `{"status":"PENDING"}`, `{"status":"DONE","decision":…,"check_id":…,"lot_id":…,"lot_status":…,"location_code":…,"band_version_id":…}`, `correlationId`, `now()`) |
| 7 | `COMMIT`. Lỗi COMMIT (mất kết nối) → coi như `INTERNAL` 500, xoá ảnh **không** làm (không biết đã commit chưa) — client gửi lại cùng key sẽ nhận replay nếu đã ghi |

### 4.7. Dựng response và ghi log

| Trường | Giá trị |
|---|---|
| Input | `InboundCheckResult` |
| Output | HTTP 201 + JSON (định dạng ở INB_2_API mục 4) |

**Error**

`N/A — dữ liệu đã COMMIT; bước này chỉ định dạng dữ liệu đã có trong bộ nhớ, không gọi DB / dịch vụ ngoài.`

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Điền `message_id` + tham số hiển thị (`temp`, `band`) cho client dựng câu `M_30` / `M_31` / `M_10` theo ngôn ngữ |
| 2 | Log INFO `inbound_check_recorded` gồm `correlation_id`, `line_id`, `decision`, `lot_id`, `duration_ms`. **Không** log nội dung ảnh, ghi chú tự do |
| 3 | Đếm metric `inbound_check_total{decision}` (theo dõi tỉ lệ cách ly / từ chối — NFR-OPS-01) |

---

## 5. Other Notes

**Tiền đề trước khi gọi**

- Master đã có: `skus` (`temperature_band`, `expiry_type`, `trace_lane`), `temperature_band_versions` phủ ngày kiểm cho cả 3 dải, mỗi dải có ít nhất một `warehouse_locations` `is_quarantine = true` đang mở (prototype: `A-Q-01`, `C-Q-01`, `F-Q-01`).
- `inbound_lines` đã được tạo từ lịch hẹn (B1 / H1) với `status = PENDING`.
- Ngưỡng dải là dữ liệu master có phiên bản; code **không** hard-code 15/25, 0/5, -18.

**Function này KHÔNG làm gì**

- Không giải phóng / huỷ lô cách ly (thuộc `CHANGE_LOT_STATUS`, chỉ QA).
- Không kiểm hạn dùng so với ngày giao, 日付逆転, khung hạn — những quy tắc đó ở phân bổ (`ALLOCATE_ORDER`).
- Không gửi mail cho QA khi cách ly (chưa có yêu cầu — Q4).
- Không nhận / từ chối một phần số lượng của dòng (Q1 của `INBOUND_CHECK_SPEC`).
- Không kiểm sức chứa vị trí (Q2).

**Khoá và nhất quán**

| Đối tượng | Cách bảo vệ |
|---|---|
| Hai người cùng kiểm một dòng | `SELECT … FOR UPDATE` trên `inbound_lines` + `lock_timeout` 3 giây → người sau nhận `STALE` |
| Gửi lại sau mất mạng | `inbound_checks.idempotency_key` unique + `request_hash` → replay 200, không tạo lô trùng (FR-REC-04) |
| Hai dòng khác nhau dùng cùng `lot_id` | Unique `lots.lot_id` → `DUPLICATE` |
| Vị trí bị đóng / đổi dải trong lúc ghi | `FOR SHARE` trên `warehouse_locations` giữ tới COMMIT |
| Sửa / xoá sự kiện | `inbound_checks`, `lot_events`, `audit_events` chỉ ghi thêm (quy ước §5); quyền `UPDATE` / `DELETE` thu hồi ở DB role của ứng dụng |

**Tích hợp ngoài:** S3 (ảnh) — timeout 10 giây, thử lại 1 lần, lỗi thì **dừng** (502) trước khi mở transaction. Ảnh mồ côi (đã PUT nhưng transaction rollback mà xoá best-effort thất bại) dọn bằng job đối chiếu `photo_urls` hằng ngày.

**Phụ thuộc DB design** (`COLDCHAIN_DB.md`, đang viết song song) — cột mà thiết kế này cần, ngoài danh sách key column đã thống nhất: `inbound_checks.idempotency_key` (unique), `inbound_checks.request_hash`, `inbound_checks.qty`, `inbound_checks.supplier_lot`, `inbound_checks.production_date`, `inbound_checks.expiry_date`, `inbound_checks.location_code`, `inbound_checks.rice_origin`, `inbound_checks.beef_individual_id`, `inbound_checks.note`.

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | `effective_to` của `temperature_band_versions` là ngày cuối còn hiệu lực (đóng) hay ngày bắt đầu hết hiệu lực (mở)? Bước 4.3 giả định nửa mở | DB designer / Tech Lead | 2026-12-11 | open |
| Q2 | B4 "theo sức chứa": có chặn ghi khi vị trí đã đầy không? Đơn vị sức chứa (pallet / thùng)? | Khách (qua BrSE) | 2026-12-18 | open |
| Q3 | Cần reason code riêng cho vị trí không tồn tại / đóng / khu cách ly (đang tạm dùng `INVALID` + `M_02`) → **Đã giải quyết:** `BR_LOCATION_INVALID` / M_38 (409 `BLOCKED`) | Tech Lead (sửa `error-codes.md`) | 2026-12-11 | resolved |
| Q4 | Lô cách ly lúc nhập có cần thông báo QA (mail relay) không? | Khách | 2026-12-18 | open |
| Q5 | Chọn vị trí cách ly theo `location_code` nhỏ nhất có đủ không, hay cần cân theo sức chứa? | Khách / WM | 2026-12-18 | open |
