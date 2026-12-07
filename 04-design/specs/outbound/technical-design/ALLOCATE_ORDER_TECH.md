---
id: SPEC-OUT-002
title: Chi tiết xử lý — Phân bổ lô cho đơn xuất
type: system
subtype: detail-design
design_id: ALLOCATE_ORDER
function: allocateOrder
endpoint: POST /api/v1/orders/{orderId}/allocations
component: AllocationService
feature: outbound
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-OUT-001, SPEC-OUT-003, SPEC-OUT-004, SPEC-INV-003]
---

# ALLOCATE_ORDER — Chi tiết xử lý phân bổ lô cho đơn xuất

> Biểu mẫu: **BM-2-901-53 v01** — Detail Design (Chart + Description) · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Mục / Bước | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | — | Khởi tạo từ D2, D3, D4, C3, A10; tiến hoá từ hàm `allocate_order` và `allocation-rules.ts` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Sequence diagram

Ảnh PNG: N/A — giai đoạn LAB-4 chưa xuất ảnh; **bản Mermaid dưới đây là nguồn duy nhất** của sơ đồ (Git diff đọc được). Khi xuất PNG phải lưu `./assets/ALLOCATE_ORDER_sequence.png` và giữ hai bản cùng nội dung.

**File nguồn của sơ đồ:** khối Mermaid trong file này.

<details open>
<summary>Bản Mermaid</summary>

```mermaid
sequenceDiagram
    autonumber
    actor U as WM
    participant FE as Frontend
    participant API as AllocationController
    participant SVC as AllocationService
    participant RULE as AllocationRuleEvaluator
    participant DB as PostgreSQL

    U->>FE: Bấm "Xác nhận phân bổ" (E-3)
    FE->>API: POST /api/v1/orders/{orderId}/allocations + Idempotency-Key
    API->>API: Kiểm phiên, vai trò WM, schema body
    alt Không phải WM
        API-->>FE: 403 FORBIDDEN (M_05)
    else Body sai
        API-->>FE: 400 INVALID (M_02/M_03)
    end
    API->>SVC: allocate(orderId, lines, key, actor)
    SVC->>DB: BEGIN
    SVC->>DB: SELECT … FROM delivery_orders WHERE order_id = ? FOR UPDATE
    alt Không có đơn
        SVC-->>API: 404 NOT_FOUND (M_06)
    end
    SVC->>DB: SELECT … FROM order_line_allocations a JOIN order_lines l USING (line_id) WHERE l.order_id = ? AND a.idempotency_key = ?
    alt Cùng key, cùng request_hash
        SVC->>DB: ROLLBACK
        SVC-->>API: 200 (trả lại kết quả lần trước)
    else Cùng key, khác request_hash
        SVC-->>API: 409 DUPLICATE (M_12)
    end
    alt status ≠ created
        SVC-->>API: 409 STALE (M_07)
    end
    SVC->>DB: Đọc order_lines, customer_sku_agreements, pg_advisory_xact_lock(khách × SKU)
    SVC->>DB: SELECT max(expiry_date) FROM shipment_history (bỏ dòng bị đảo)
    SVC->>DB: SELECT … FROM lots JOIN warehouse_locations WHERE lot_id = ANY(?) ORDER BY lot_id FOR UPDATE OF lots
    SVC->>DB: SELECT … FROM date_reversal_exceptions WHERE status = 'approved'
    alt qty_available ≠ expected_qty_available
        SVC-->>API: 409 STALE (M_07)
    end
    SVC->>RULE: evaluate(lot, context) cho từng lô được chọn
    RULE-->>SVC: reasons[] theo thứ tự D2
    alt Có lý do loại
        SVC->>DB: ROLLBACK
        SVC-->>API: 409 BLOCKED + reason (M_20/M_25/M_24/M_22/M_23/M_21)
    else Tổng SL theo lô > qty_available
        SVC-->>API: 409 BLOCKED BR_INSUFFICIENT_QTY (M_26)
    end
    SVC->>DB: INSERT order_line_allocations
    SVC->>DB: UPDATE lots SET qty_available = qty_available − ?
    SVC->>DB: INSERT lot_events (allocated), INSERT audit_events
    SVC->>DB: UPDATE delivery_orders SET status = 'allocated'
    SVC->>DB: COMMIT
    SVC-->>API: Kết quả phân bổ
    API-->>FE: 201 Created
    FE-->>U: E-6 M_10, tải lại OUT-2
```

Ký hiệu: `->>` gọi đồng bộ · `-->>` trả về · `alt/else` nhánh điều kiện. `autonumber` đánh số để đối chiếu mục 4. Mọi nhánh lỗi dừng giao dịch bằng `ROLLBACK` (Nest interceptor bọc transaction).

</details>

---

## 3. Description

`AllocationService.allocate` ghi kết quả phân bổ lô cho **toàn bộ phần còn thiếu** của một đơn xuất `created`, do WM gọi từ màn `ORDER_ALLOCATION` qua `OUT-3`. Mọi quy tắc D2 được **đánh giá lại bên trong một giao dịch**, trên dữ liệu đã khoá (`SELECT … FOR UPDATE` trên `delivery_orders` và `lots`), nên màn hình cũ hoặc request tự chế không thể giao lô bị chặn và hai người xác nhận cùng lúc không thể phân bổ trùng tồn.

Cùng bộ quy tắc (`AllocationRuleEvaluator`, hàm thuần không I/O) phục vụ `OUT-2` để liệt kê lô ứng viên, lô bị loại và gợi ý FEFO (bước 4.7) — một nơi cài quy tắc, hai nơi dùng.

Chạy xong, hệ thống ở một trong hai trạng thái: ① thành công — các dòng `order_line_allocations` mới, `lots.qty_available` đã trừ, `lot_events` `allocated` cho mỗi lô, `audit_events`, đơn `allocated`; ② thất bại — **không có thay đổi nào** (rollback toàn bộ), client nhận mã lỗi theo `error-codes.md`.

---

## 4. Detail function

### 4.1. Kiểm tra request và quyền

| Trường | Giá trị |
|---|---|
| Input | `AllocateOrderRequest`: path `orderId`; header `Idempotency-Key`; body `lines[]` (`line_id`, `allocations[]` (`lot_id`, `qty`, `expected_qty_available`)); `actor` từ phiên |
| Output | `AllocateCommand` (đã chuẩn hoá, kèm `request_hash` = SHA-256 của body đã sắp xếp theo `line_id`, `lot_id`) → bước 4.2 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Phiên không hợp lệ | Guard xác thực trả lỗi, dừng | 401 `UNAUTHENTICATED` (M_04) |
| Vai trò không có `WM` | Ghi log WARN, dừng | 403 `FORBIDDEN` (M_05) |
| Thiếu / sai định dạng `Idempotency-Key` (không phải UUID) | Dừng | 400 `INVALID` (M_02, `field=Idempotency-Key`) |
| `lines` rỗng; `line_id` lặp; `allocations` rỗng; `lot_id` lặp trong một dòng; `qty` không phải số nguyên ≥ 1; `expected_qty_available` thiếu hoặc < 0 | Dừng | 400 `INVALID` (M_01 / M_02 / M_03, `details.field`) |
| Quá 50 dòng hoặc quá 20 lô / dòng | Dừng (chặn payload bất thường) | 400 `INVALID` (M_03) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `class-validator` kiểm schema DTO; `RolesGuard('WM')` kiểm vai trò |
| 2 | Chuẩn hoá: `trim` mã, sắp `lines` theo `line_id`, `allocations` theo `lot_id`; tính `request_hash` |
| 3 | Mở giao dịch `READ COMMITTED` qua `DataSource.transaction`; mọi bước 4.2 – 4.6 chạy trong giao dịch này |

### 4.2. Khoá đơn, idempotency, trạng thái đơn

| Trường | Giá trị |
|---|---|
| Input | `AllocateCommand` từ 4.1 |
| Output | `OrderContext` (`order`, `lines` kèm `remaining_qty`) → bước 4.3; hoặc kết quả lần trước (replay) → bước 4.6 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Không có đơn `orderId` | Rollback, dừng | 404 `NOT_FOUND` (M_06) |
| Đã có allocation với cùng `idempotency_key` nhưng `request_hash` khác | Rollback, dừng | 409 `DUPLICATE` (M_12, `field=Idempotency-Key`) |
| `status ≠ created` (người khác vừa phân bổ, đơn bị huỷ / đã xuất) | Rollback, dừng | 409 `STALE` (M_07, `details.order_status`) |
| `line_id` trong request không thuộc đơn | Rollback, dừng | 400 `INVALID` (M_02, `field=line_id`) |
| Dòng có `remaining_qty > 0` nhưng không có trong request, hoặc dòng `remaining_qty = 0` lại có trong request | Rollback, dừng | 400 `INVALID` (M_02, `field=lines`) |
| Tổng `qty` của một dòng ≠ `remaining_qty` | Rollback, dừng | 400 `INVALID` (M_03, `details` = `line_id`, `need`, `sent`) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `SELECT order_id, customer_id, point_id, requested_date, status FROM delivery_orders WHERE order_id = $1 FOR UPDATE` — khoá đơn, tuần tự hoá mọi lần phân bổ của cùng đơn |
| 2 | `SELECT a.allocation_id, a.line_id, a.lot_id, a.qty, a.request_hash FROM order_line_allocations a JOIN order_lines l USING (line_id) WHERE l.order_id = $1 AND a.idempotency_key = $2`. Có dòng và `request_hash` khớp → **replay**: rollback, trả kết quả đó với 200. Kiểm idempotency **trước** trạng thái, vì sau lần thành công đầu đơn đã `allocated` |
| 3 | Kiểm `status = created` |
| 4 | `SELECT ol.line_id, ol.sku_id, ol.qty, ol.qty − COALESCE(SUM(a.qty), 0) AS remaining_qty FROM order_lines ol LEFT JOIN order_line_allocations a ON a.line_id = ol.line_id AND a.released_at IS NULL WHERE ol.order_id = $1 GROUP BY ol.line_id` — `remaining_qty` < `qty` chỉ khi đơn đã được trả phân bổ một phần do huỷ lô (`CHANGE_LOT_STATUS_TECH.md` §4.4) |
| 5 | Đối chiếu request với `remaining_qty` theo bảng lỗi |

### 4.3. Nạp ngữ cảnh quy tắc theo dòng

| Trường | Giá trị |
|---|---|
| Input | `OrderContext` từ 4.2 |
| Output | `LineRuleContext[]` (`requested_date`, `sku`, `window_rule`, `last_delivered_expiry`, `approved_exceptions`) → bước 4.4 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Dòng không có hợp đồng hiệu lực hoặc `window_rule IS NULL` | Rollback, dừng | 409 `BLOCKED` `BR_NO_WINDOW_RULE` (M_23, `customer`, `sku`) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `SELECT sku_id, temperature_band, expiry_type FROM skus WHERE sku_id = ANY($1)` |
| 2 | Hợp đồng hiệu lực tại ngày giao: `SELECT agreement_id, delivery_term, window_rule FROM customer_sku_agreements WHERE customer_id = $1 AND sku_id = $2 AND lifecycle_status = 'active'` (DR-MST-01: giao dịch chỉ tham chiếu bản ghi `active`) |
| 3 | Với mỗi cặp khách × SKU **theo thứ tự `sku_id`**: `SELECT pg_advisory_xact_lock(hashtextextended('date-reversal:' || customer_id || ':' || sku_id, 0))`. Khoá này tuần tự hoá phân bổ với kiểm xuất cùng khách × SKU (`DISPATCH_ORDER` ghi `shipment_history` phải lấy cùng khoá — xem mục 5) |
| 4 | Mốc 日付逆転 (D3, DR-HIST-01): `SELECT sh.expiry_date, sh.lot_id, sh.completed_at FROM shipment_history sh WHERE sh.customer_id = $1 AND sh.sku_id = $2 AND sh.event_type IN ('SHIPPED', 'OPENING_BALANCE') AND NOT EXISTS (SELECT 1 FROM shipment_history r WHERE r.event_type = 'REVERSAL' AND r.reverses_id = sh.id) ORDER BY sh.expiry_date DESC, sh.completed_at DESC LIMIT 1` → `last_delivered_expiry` = `max(expiry_date)` của dòng còn hiệu lực; không có dòng → `null` (không chặn). Dòng `OPENING_BALANCE` là hạn đã giao nạp từ hệ thống cũ lúc go-live (qa.md #9) — có thì được tính như lần giao thật |
| 5 | `SELECT lot_id, id AS exception_id FROM date_reversal_exceptions WHERE order_id = $1 AND customer_id = $2 AND sku_id = $3 AND status = 'approved'` |

### 4.4. Khoá lô và đánh giá quy tắc D2

| Trường | Giá trị |
|---|---|
| Input | `LineRuleContext[]`, danh sách `lot_id` + `expected_qty_available` từ request |
| Output | `ValidatedAllocation[]` (`line_id`, `lot_id`, `qty`, `exception_id?`) → bước 4.5 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| `lot_id` không tồn tại hoặc `lots.sku_id ≠ order_lines.sku_id` | Rollback, dừng | 400 `INVALID` (M_02, `field=lot_id`) |
| `lots.qty_available ≠ expected_qty_available` | Rollback, dừng | 409 `STALE` (M_07, `details` = `lot_id`, `expected`, `current`) |
| `evaluate()` trả `reasons[]` khác rỗng | Rollback, dừng với **lý do đầu tiên** | 409 `BLOCKED` + `reasons[0]` (bảng 4.4-B) |
| Tổng `qty` của cùng lô trên mọi dòng > `qty_available` | Rollback, dừng | 409 `BLOCKED` `BR_INSUFFICIENT_QTY` (M_26, `need`, `available`) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `SELECT l.lot_id, l.sku_id, l.production_date, l.expiry_date, l.received_at, l.qty_available, l.status, l.location_code, wl.band AS location_band, wl.is_quarantine FROM lots l JOIN warehouse_locations wl ON wl.location_code = l.location_code WHERE l.lot_id = ANY($1) ORDER BY l.lot_id FOR UPDATE OF l` — khoá theo thứ tự `lot_id` cố định để hai giao dịch không deadlock |
| 2 | Giao dịch đến sau phải chờ khoá; khi được khoá, PostgreSQL (`READ COMMITTED`) đọc lại **bản đã commit mới nhất** của dòng — đây là cơ chế chống phân bổ trùng (H2) |
| 3 | So `qty_available` với `expected_qty_available` → `STALE` nếu khác (kể cả khi vẫn đủ tồn: người dùng phải thấy số mới trước khi quyết) |
| 4 | Gọi `AllocationRuleEvaluator.evaluate(lot, ctx)` (bảng 4.4-A). Lô có ngoại lệ `approved` khớp `order_id` × `lot_id` → bỏ qua **chỉ** lý do ⑤ |
| 5 | Cộng `qty` theo `lot_id` trên mọi dòng, so `qty_available` |

**Bảng 4.4-A — `AllocationRuleEvaluator.evaluate(lot, ctx)`** (thu **mọi** lý do, trả theo đúng thứ tự D2; ngày là `date` không giờ, JST)

| # | Lý do | Công thức loại | Reason | Tham số message |
|---|---|---|---|---|
| ① | 消費期限 | `sku.expiry_type = 'USE_BY' AND lot.expiry_date <= ctx.requested_date` | `BR_USE_BY_EXPIRED` | `lot`, `expiry`, `date` |
| ② | Dải nhiệt | `lot.location_band <> sku.temperature_band` | `BR_BAND_MISMATCH` | `band` = dải SKU |
| ③ | Cách ly | `lot.status <> 'available' OR lot.is_quarantine` | `BR_LOT_NOT_AVAILABLE` | `lot`, `status` |
| ④ | Khung hạn | `ctx.requested_date > deadline(lot, rule)` (xem dưới) | `BR_DELIVERY_WINDOW` | `lot`, `rule`, `deadline` |
| ⑤ | 日付逆転 | `ctx.last_delivered_expiry IS NOT NULL AND lot.expiry_date < ctx.last_delivered_expiry AND NOT approved_exception(lot)` — **bằng thì cho phép** | `BR_DATE_REVERSAL` | `lot`, `expiry`, `customer`, `last_expiry` |

Hạn chót giao (A10, BR-DELWIN-01), `shelf_life_days = expiry_date − production_date` (số ngày nguyên):

| `window_rule` | `deadline` |
|---|---|
| `ONE_THIRD` | `production_date + floor(shelf_life_days / 3)` |
| `ONE_HALF` | `production_date + floor(shelf_life_days / 2)` |
| `LABEL_DATE_ONLY` | `expiry_date` (chỉ cần chưa quá hạn ghi nhãn; giao **đúng** ngày hết hạn vẫn được) |

- Dùng **chia nguyên** (`Math.floor(shelf / 3)`, SQL `(expiry_date - production_date) / 3` với kiểu `integer`), không nhân với `1/3` dạng số thực như `allocation-rules.ts` của prototype — tránh sai số dấu phẩy động ở biên.
- `production_date IS NULL` với `ONE_THIRD` / `ONE_HALF` → coi như quá khung (④, `deadline = null`); `shelf_life_days ≤ 0` (dữ liệu sai) → `deadline = production_date`, nên cũng bị loại.
- `requested_date = deadline` → **cho phép** (prototype test "allows delivery on the deadline and blocks the day after").

**Bảng 4.4-B — reason → message**

| Reason | Message | Ví dụ `details` |
|---|---|---|
| `BR_USE_BY_EXPIRED` | M_20 | `{ "lot": "LOT-CHI001-B", "expiry": "2026-12-07", "date": "2026-12-07" }` |
| `BR_BAND_MISMATCH` | M_25 | `{ "lot": "LOT-CHI002-M", "band": "CHILLED", "location_band": "AMBIENT" }` |
| `BR_LOT_NOT_AVAILABLE` | M_24 | `{ "lot": "LOT-CHI002-Q", "status": "quarantine" }` |
| `BR_DELIVERY_WINDOW` | M_22 | `{ "lot": "LOT-CHI002-C", "rule": "ONE_HALF", "deadline": "2026-11-30" }` |
| `BR_DATE_REVERSAL` | M_21 | `{ "lot": "LOT-CHI002-A", "expiry": "2026-12-19", "customer": "Cửa hàng Hikari (mock)", "last_expiry": "2026-12-21" }` |
| `BR_INSUFFICIENT_QTY` | M_26 | `{ "lot": "LOT-CHI002-B", "need": 70, "available": 60 }` |

### 4.5. Ghi phân bổ

| Trường | Giá trị |
|---|---|
| Input | `ValidatedAllocation[]` từ 4.4 |
| Output | `AllocationResult` (`order_id`, `status`, `allocations[]`, `allocated_at`) → bước 4.6 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Vi phạm ràng buộc DB (`CHECK lots.qty_available >= 0`, unique `(line_id, lot_id)`, trigger chặn lô không `available`) | Rollback, log ERROR kèm correlation ID — đây là **lớp chặn cuối**, đi tới đây nghĩa là bước 4.4 có lỗi | 500 `INTERNAL` |
| Unique `(order_id, idempotency_key, line_id, lot_id)` vi phạm do hai request cùng key chạy song song | Không xảy ra vì khoá đơn ở 4.2 tuần tự hoá; nếu có → rollback | 409 `DUPLICATE` (M_12) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `INSERT INTO order_line_allocations (line_id, lot_id, qty, allocated_by, allocated_at, idempotency_key, request_hash, date_reversal_exception_id) VALUES …` — một dòng cho mỗi (dòng đơn, lô) |
| 2 | Với mỗi lô: `UPDATE lots SET qty_available = qty_available - $2 WHERE lot_id = $1` (đã khoá ở 4.4) |
| 3 | Với mỗi (lô, dòng): `INSERT INTO lot_events (lot_id, event_type, qty_delta, order_id, reason, actor) VALUES ($1, 'allocated', -$2, $3, 'Đơn ' || $3 || ', dòng ' || $4, $5)` — chỉ ghi thêm (`order_id` là cột đề xuất bổ sung, xem mục 5) |
| 4 | `UPDATE delivery_orders SET status = 'allocated' WHERE order_id = $1` (request phủ đủ `remaining_qty` mọi dòng nên đơn luôn đủ) |
| 5 | `INSERT INTO audit_events (actor, action, entity_type, entity_id, after, correlation_id)` với `action = 'order.allocated'`, `entity_type = 'delivery_orders'`, `after` = danh sách phân bổ + `idempotency_key` |
| 6 | `COMMIT` |

### 4.6. Trả kết quả

| Trường | Giá trị |
|---|---|
| Input | `AllocationResult` từ 4.5, hoặc kết quả replay từ 4.2 |
| Output | `201 Created` (lần đầu) / `200 OK` (replay) — body ở [`OUT_3_API.md`](../../system-design/api-design/outbound/OUT_3_API.md) |

**Error**

`N/A — giao dịch đã commit (hoặc là replay chỉ đọc); bước này chỉ dựng JSON.`

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Dựng body: `order_id`, `status`, `allocated_at`, `allocations[]` (`allocation_id`, `line_id`, `lot_id`, `qty`), `replayed` (true khi replay) |
| 2 | Log INFO `allocation.committed` với `order_id`, số lô, `idempotency_key`, thời gian xử lý (không ghi dữ liệu cá nhân) |

### 4.7. Đánh giá ứng viên cho `OUT-2` (đọc, không khoá)

| Trường | Giá trị |
|---|---|
| Input | `orderId`, `actor` (WM) |
| Output | `AllocationCandidatesView` — schema ở [`OUT_2_API.md`](../../system-design/api-design/outbound/OUT_2_API.md) |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Không có đơn | Dừng | 404 `NOT_FOUND` (M_06) |
| Vai trò không phải WM | Dừng | 403 `FORBIDDEN` (M_05) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Nạp đơn, dòng, `remaining_qty`, hợp đồng, `last_delivered`, ngoại lệ như 4.2 #4 và 4.3 #1, #2, #4, #5 — **không** `FOR UPDATE`, không advisory lock (đọc snapshot) |
| 2 | Dòng không có `window_rule` → `line_block = BR_NO_WINDOW_RULE` (M_23), không truy vấn lô |
| 3 | Truy vấn ứng viên: `SELECT l.lot_id, l.production_date, l.expiry_date, l.received_at, l.qty_available, l.status, l.location_code, wl.band AS location_band, wl.is_quarantine FROM lots l JOIN warehouse_locations wl ON wl.location_code = l.location_code WHERE l.sku_id = $1 AND l.status <> 'scrapped' AND l.qty_available > 0 ORDER BY l.expiry_date, l.received_at, l.lot_id` (chỉ mục `lots (sku_id, status, expiry_date)`) |
| 4 | `evaluate()` từng lô → `reasons[]` rỗng vào `candidates`, khác rỗng vào `excluded`. `excluded` sắp theo chỉ số của `reasons[0]` (① → ⑤) rồi FEFO |
| 5 | `exception_eligible = (reasons = [BR_DATE_REVERSAL])`; kèm trạng thái đề xuất mới nhất (`requested` / `rejected`) nếu có |
| 6 | Gợi ý FEFO, duyệt dòng theo `line_id`: giữ `reserved[lot]` = SL đã gợi ý cho dòng trước; lượt 1 duyệt `candidates` không dùng ngoại lệ theo FEFO, `suggested_qty = min(qty_available − reserved, còn thiếu)`; lượt 2 mới dùng lô có ngoại lệ `approved`. `shortfall_qty` = phần còn thiếu sau hai lượt |
| 7 | Đơn `allocated` có lô `status ≠ available` trong `current_allocations` → kèm `lot_status` để màn hình hiện E-7 |

---

## 5. Other Notes

**Bảng quyết định (một lô × một dòng)** — `Y` = điều kiện đúng, `-` = không quan tâm

| Ca | USE_BY & hạn ≤ ngày giao | Dải vị trí ≠ dải SKU | Lô không `available` | Ngày giao > hạn chót | Hạn < mốc đã giao | Ngoại lệ đã duyệt | Kết quả | `reasons[0]` |
|---|---|---|---|---|---|---|---|---|
| 1 | Y | - | - | - | - | - | Loại | `BR_USE_BY_EXPIRED` |
| 2 | N | Y | - | - | - | - | Loại | `BR_BAND_MISMATCH` |
| 3 | N | N | Y | - | - | - | Loại | `BR_LOT_NOT_AVAILABLE` |
| 4 | N | N | N | Y | - | - | Loại | `BR_DELIVERY_WINDOW` |
| 5 | N | N | N | N | Y | N | Loại, được đề xuất ngoại lệ | `BR_DATE_REVERSAL` |
| 6 | N | N | N | N | Y | Y | **Cho phép** (lượt 2 của gợi ý) | — |
| 7 | N | N | N | N | N (kể cả **bằng**) | - | **Cho phép**, xếp FEFO | — |
| 8 | Hợp đồng chưa có `window_rule` | | | | | | Chặn cả dòng | `BR_NO_WINDOW_RULE` |

**Ví dụ chạy với seed (ca R-06)** — mốc `today = 2026-12-06`, đơn `ORD-1001`: CUS-003, giao `2026-12-07`, dòng `OL-1001-1` CHI-002 (冷蔵, `BEST_BEFORE`) × 20, hợp đồng AGR-007 `ONE_HALF`.

`shipment_history`: CUS-003 × CHI-002 đã nhận `LOT-CHI002-0` hạn `2026-12-21` (= today + 15) lúc 2026-12-03 → `last_delivered_expiry = 2026-12-21`.

| Lô | SX | Hạn | Shelf | Hạn chót 1/2 | Vị trí (dải) | Trạng thái | ① | ② | ③ | ④ | ⑤ | Kết quả |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `LOT-CHI002-0` | 11-30 | 12-21 | — | — | C-02-09 | available, tồn 0 | | | | | | Không vào danh sách (`qty_available = 0`) |
| `LOT-CHI002-A` | 11-28 | 12-19 (+13) | 21 | 11-28 + 10 = **12-08** | C-02-01 (冷蔵) | available | – | – | – | 12-07 ≤ 12-08 ✓ | **12-19 < 12-21 ✗** | Loại `BR_DATE_REVERSAL` (M_21), `exception_eligible = true` |
| `LOT-CHI002-B` | 12-04 | 12-26 (+20) | 22 | 12-04 + 11 = **12-15** | C-02-02 (冷蔵) | available | – | – | – | ✓ | 12-26 ≥ 12-21 ✓ | **Cho phép**, FEFO #1, `suggested_qty = 20` |

Lô minh hoạ trên wireframe (không có trong seed): `LOT-CHI002-M` vị trí A-01-05 (常温) → ②; `LOT-CHI002-Q` cách ly → ③; `LOT-CHI002-C` SX 11-20, hạn 12-10, shelf 20, hạn chót 11-20 + 10 = 11-30 < 12-07 → ④ (và ⑤ phụ vì 12-10 < 12-21).

Xác nhận: request `{ line_id: OL-1001-1, allocations: [{ lot_id: LOT-CHI002-B, qty: 20, expected_qty_available: 60 }] }` → 201; `LOT-CHI002-B` 60 → 40; `lot_events` `allocated` 20; đơn `allocated`. Gửi `LOT-CHI002-A` thay vào → 409 `BLOCKED` `BR_DATE_REVERSAL`. Khớp test SQL prototype "CUS-003 blocked from CHI002-A" và "CHI002-B allocates, stock 60→40".

**Ca biên phải có test (unit trên `AllocationRuleEvaluator`, integration trên PostgreSQL thật)**

| Ca | Kỳ vọng |
|---|---|
| Hạn lô **bằng** mốc đã giao (12-21 vs 12-21) | Cho phép |
| Hạn lô sớm hơn mốc 1 ngày | `BR_DATE_REVERSAL` |
| Khách khác (CUS-005) có lịch sử CHI-002 hạn muộn hơn | Không ảnh hưởng CUS-003 (không mượn lịch sử) |
| Dòng lịch sử hạn lớn nhất đã bị **đảo** (có dòng `REVERSAL` trỏ `reverses_id`) | Mốc lùi về dòng hiệu lực lớn kế tiếp |
| Chỉ có dòng `OPENING_BALANCE` hạn 12-21 | Tính như đã giao: lô hạn 12-19 bị `BR_DATE_REVERSAL` |
| USE_BY hạn = ngày giao / ngày giao + 1 | Loại / cho phép |
| Ngày giao = hạn chót 1/3 / hạn chót + 1 | Cho phép / loại |
| `LABEL_DATE_ONLY`, ngày giao = hạn nhãn | Cho phép |
| Lô vừa bị loại ④ vừa ⑤ | `reasons = [BR_DELIVERY_WINDOW, BR_DATE_REVERSAL]`, không được đề xuất ngoại lệ |
| **Hai giao dịch song song** cùng `LOT-CHI002-B` (60), mỗi bên 40, `expected = 60` | Một bên 201; bên kia chờ khoá rồi nhận 409 `STALE` (tồn 20 ≠ 60); tổng phân bổ ≤ 60 |
| Gửi lại cùng `Idempotency-Key` + cùng body sau khi thành công | 200 `replayed = true`, tồn không trừ lần hai |
| Cùng key, khác body | 409 `DUPLICATE` |

**Đã chứng minh ở prototype và khác biệt khi lên kiến trúc đích**

| Hạng mục | Prototype LAB-2 | Bản đích (file này) |
|---|---|---|
| Nơi cài quy tắc | Hàm PL/pgSQL `allocate_order` + `allocation-rules.ts` (hai bản) | `AllocationRuleEvaluator` (TypeScript, NestJS) dùng cho cả `OUT-2` và `OUT-3`; DB chỉ giữ ràng buộc cuối |
| Thứ tự kiểm | trạng thái → tồn → 消費期限 → 日付逆転 → khung hạn | Đúng D2: ① → ② → ③ → ④ → ⑤ (H1: giải thích theo đúng thứ tự nghiệp vụ) |
| Dải nhiệt vị trí | Không kiểm | ② mới |
| Mốc 日付逆転 | Hạn của lần giao **mới nhất** (`ORDER BY completed_at DESC LIMIT 1`) | `max(expiry_date)` của dòng **còn hiệu lực**. Khác nhau khi có giao theo ngoại lệ: cách cũ làm mốc tụt xuống, mở đường cho đảo ngày tiếp theo |
| Một dòng nhiều lô | Không (`order_lines.allocated_lot_id`) | Có (`order_line_allocations`) |
| Chống trùng (H2) | `FOR UPDATE` trên đơn và lô; test PGlite một kết nối | Như cũ + thứ tự khoá cố định + `expected_qty_available` → `STALE` + idempotency key; bắt buộc integration test hai kết nối |

**Phụ thuộc sang tài liệu khác (cần khớp)**

- `COLDCHAIN_DB.md`: `order_line_allocations` cần thêm `idempotency_key uuid`, `request_hash text`, `date_reversal_exception_id` (nullable), unique `(line_id, lot_id)`; `lots` cần `CHECK (qty_available >= 0)`; `lot_events` thêm cột `order_id` (nullable, FK `delivery_orders`) để truy vết phân bổ / xuất theo đơn mà không phải phân tích chuỗi `reason`; đề xuất trigger `BEFORE INSERT` trên `order_line_allocations` từ chối lô `status <> 'available'` làm lớp chặn cuối.
- `DISPATCH_ORDER` (kiểm xuất): phải lấy **cùng advisory lock** khách × SKU trước khi ghi `shipment_history`, và kiểm lại 日付逆転 lúc xuất — vì hai đơn đã phân bổ của cùng khách × SKU có thể xuất theo thứ tự ngược (đơn hạn muộn xuất trước làm đơn hạn sớm thành đảo ngày).
- Lô cách ly sau khi phân bổ: phân bổ **giữ nguyên**, chặn ở kiểm xuất (`BR_LOT_NOT_AVAILABLE`); huỷ lô thì trả phân bổ — `CHANGE_LOT_STATUS_TECH.md` §4.4.

**Function này KHÔNG làm gì**

- Không tạo / duyệt ngoại lệ 日付逆転 (`OUT-6`); chỉ đọc ngoại lệ đã duyệt.
- Không ghi `shipment_history` (việc của kiểm xuất `OUT-4`).
- Không trả phân bổ / phân bổ lại đơn `allocated`.

**Quy ước log:** không ghi tên khách hay dữ liệu cá nhân ở mức INFO; dùng mã (`customer_id`).

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | 日付逆転 theo khách × SKU hay khách × điểm giao × SKU (qa.md #3)? Đổi thì khoá advisory và truy vấn mốc thêm `point_id` | BrSE → khách | 2026-12-13 | open |
| Q2 | Có cần tính các **phân bổ chưa xuất** của cùng khách × SKU vào mốc 日付逆転 (chặn sớm ở phân bổ thay vì đợi kiểm xuất)? `spec-conventions.md` chỉ nói `shipment_history` | BrSE / Tech Lead | 2026-12-13 | open |
| Q3 | Lô `BEST_BEFORE` đã quá hạn nhãn với hợp đồng `ONE_THIRD` luôn bị ④ chặn — có cần thêm cảnh báo riêng 賞味期限 (không chặn) như `spec-conventions.md` "chỉ cảnh báo" gợi ý không? | BrSE | 2026-12-13 | open |
