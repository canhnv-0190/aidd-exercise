---
id: SPEC-OUT-006
title: Chi tiết xử lý — Kiểm xuất và ghi lịch sử giao
type: system
subtype: detail-design
design_id: DISPATCH_ORDER
function: dispatchOrder
endpoint: POST /api/v1/orders/{orderId}/dispatch-checks
component: DispatchService
feature: outbound
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-OUT-005, SPEC-OUT-007, D6, FR-OUT-04, FR-OUT-05, BR-TEMP-02]
---

# DISPATCH_ORDER — Chi tiết xử lý kiểm xuất và ghi lịch sử giao

> Biểu mẫu: **BM-2-901-53 v01** — Detail Design (Chart + Description) · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Mục / Bước | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | — | Khởi tạo từ D6 và hàm `dispatch_order` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Sequence diagram

Ảnh PNG `./assets/DISPATCH_ORDER_sequence.png`: **chưa xuất** — bản Mermaid dưới đây là nguồn duy nhất của sơ đồ cho tới khi Tech Lead chốt công cụ xuất ảnh (mục 5, Q4).

**File nguồn của sơ đồ:** khối Mermaid trong file này.

> - Tên thành phần trên sơ đồ khớp từng ký tự với `component` ở frontmatter (`DispatchService`).
> - Mọi nhánh lỗi trên sơ đồ có một dòng trong bảng `Error` của bước tương ứng ở mục 4, và ngược lại.

<details open>
<summary>Bản Mermaid</summary>

```mermaid
sequenceDiagram
    autonumber
    actor WS as WS (máy cầm tay)
    participant FE as Next.js OUTBOUND_DISPATCH
    participant API as DispatchController
    participant SVC as DispatchService
    participant RD as Redis
    participant DB as PostgreSQL

    WS->>FE: Bấm "Xác nhận xuất kho" (C-8)
    FE->>API: POST /api/v1/orders/{orderId}/dispatch-checks + Idempotency-Key
    API->>API: Kiểm phiên, vai trò WS/WM, schema body
    alt Thiếu phiên / sai vai trò / body sai
        API-->>FE: 401 / 403 / 400
    end
    API->>SVC: dispatch(orderId, cmd, actor, key)
    SVC->>RD: SET idem:OUT-4:{actor}:{key} "processing" NX EX 86400
    alt Key đã có kết quả
        RD-->>SVC: response đã lưu
        SVC-->>API: trả lại response cũ (Idempotent-Replayed)
    else Key đang processing
        SVC-->>API: 409 DUPLICATE
    end
    SVC->>DB: BEGIN; SET LOCAL lock_timeout = '5s'
    SVC->>DB: SELECT delivery_orders WHERE order_id FOR UPDATE
    alt Không có đơn
        SVC-->>API: 404 NOT_FOUND
    else status ≠ allocated
        SVC-->>API: 409 STALE
    end
    SVC->>DB: SELECT order_line_allocations + order_lines + skus FOR UPDATE OF a
    SVC->>DB: pg_advisory_xact_lock(customer × SKU) theo thứ tự
    SVC->>DB: SELECT lots WHERE lot_id IN (...) ORDER BY lot_id FOR UPDATE
    SVC->>DB: SELECT vehicles, vehicle_compartments, temperature_band_versions hiệu lực now()
    SVC->>SVC: Đánh giá 7 kiểm tra (bảng quyết định §4.3), gom mọi lỗi
    alt Mọi kiểm tra đạt
        SVC->>DB: INSERT dispatch_checks (PASSED) mỗi khoang
        SVC->>DB: INSERT shipment_history mỗi allocation
        SVC->>DB: INSERT lot_events 'dispatched'; UPDATE delivery_orders → dispatched
        SVC->>DB: INSERT audit_events; COMMIT
        SVC->>RD: SET idem:... = 201 + body
        SVC-->>API: 201 PASSED
    else Có ít nhất một lỗi nghiệp vụ
        SVC->>DB: INSERT dispatch_checks (BLOCKED, block_reason) mỗi khoang
        SVC->>DB: INSERT audit_events; COMMIT
        SVC->>RD: SET idem:... = 409 + body
        SVC-->>API: 409 BLOCKED + failures[]
    end
    alt Hết lock_timeout / lỗi DB
        SVC->>DB: ROLLBACK
        SVC->>RD: DEL idem:...
        SVC-->>API: 409 STALE / 500 INTERNAL
    end
    API-->>FE: response
    FE-->>WS: Bước D: PASSED / BLOCKED
```

Ký hiệu: `->>` gọi đồng bộ · `-->>` trả về · `alt/else` nhánh điều kiện · `autonumber` để đối chiếu mục 4.

</details>

---

## 3. Description

Ghi kết quả kiểm cuối trước khi hàng rời kho (D6) cho một đơn đã phân bổ. `DispatchController` gọi `DispatchService.dispatch` khi nhận `OUT-4` từ màn hình `OUTBOUND_DISPATCH`. Mọi quy tắc nghiệp vụ chạy trong **một transaction PostgreSQL** với khoá dòng; ràng buộc DB là lớp chặn cuối.

Chạy xong, hệ thống ở **một trong hai** trạng thái:

| Kết quả | `dispatch_checks` | `shipment_history` | `lot_events` | `delivery_orders.status` | HTTP |
|---|---|---|---|---|---|
| `PASSED` | 1 dòng / khoang, `result = PASSED` | 1 dòng / allocation | `dispatched` / allocation | `allocated` → `dispatched` | 201 |
| `BLOCKED` | 1 dòng / khoang, `result = BLOCKED`, `block_reason` | **không ghi** | không ghi | giữ `allocated` | 409 `BLOCKED` |

Lỗi kỹ thuật / dữ liệu cũ (`400`, `401`, `403`, `404`, `409 STALE`, `409 DUPLICATE`, `500`) **không** ghi `dispatch_checks` — transaction rollback hoặc chưa mở.

**Đã chứng minh ở prototype LAB-2** (`supabase/sql/03-order-and-logger-functions.sql`, hàm `dispatch_order`): khoá đơn + dòng + lô `FOR UPDATE`; lô bị cách ly sau khi phân bổ bị chặn khi xuất; quét sai lô bị chặn; nhiệt xe ngoài dải bị chặn; `shipment_history` chỉ ghi khi đạt. Bản này **khác** prototype ở: (1) nhiều lô cho một dòng (`order_line_allocations`); (2) khoang theo dải thay vì một nhiệt cho cả đơn; (3) gom mọi lỗi thay vì dừng ở lỗi đầu; (4) lưu bản ghi `BLOCKED` (prototype raise exception nên không lưu gì); (5) kiểm lại 日付逆転; (6) idempotency key.

---

## 4. Detail function

### 4.1. Kiểm request, quyền và idempotency

| Trường | Giá trị |
|---|---|
| Input | `DispatchRequest`: path `orderId`; header `Idempotency-Key`; body `vehicle_id`, `seal_no`, `compartments[] {band, compartment_no, vehicle_temp_c}`, `scans[] {allocation_id, scanned_lot_id, qty}`; `actor` từ phiên |
| Output | `DispatchCommand` đã chuẩn hoá (`seal_no` trim, mã chữ hoa) → bước 4.2 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Không có phiên | Dừng (guard chung) | 401 `UNAUTHENTICATED` |
| Vai trò không thuộc {WS, WM} | Ghi `audit_events` (denied), dừng | 403 `FORBIDDEN` (M_05) |
| Thiếu `Idempotency-Key` hoặc không phải UUID | Dừng | 400 `INVALID` (M_01 / M_02) |
| Thiếu `vehicle_id`, `compartments`, `scans`; `vehicle_temp_c` không phải số hoặc ngoài -40.0…40.0; `qty` không nguyên dương; `seal_no` có nhưng sai ký tự hoặc > 20 | Dừng, `details.field` chỉ trường lỗi | 400 `INVALID` (M_01 / M_02 / M_03) |
| `compartments` có hai phần tử cùng `band` hoặc cùng `compartment_no`; `scans` trùng `allocation_id` | Dừng | 400 `INVALID` (M_02) |
| Key đã có response lưu, cùng hash body | **Trả lại nguyên response đã lưu**, header `Idempotent-Replayed: true`; không chạm DB | *như response gốc* (201 / 409) |
| Key đã có, khác hash body | Dừng | 409 `DUPLICATE` (M_12) |
| Key đang `processing` (request song song) | Dừng | 409 `DUPLICATE` (M_12) |
| Redis không kết nối được | Ghi log WARN, **đi tiếp không idempotency** — lớp DB (khoá đơn + trạng thái) vẫn chặn xuất 2 lần | *không đổi* |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Validate body bằng DTO (class-validator). `seal_no` rỗng / toàn khoảng trắng **không** lỗi ở bước này — để bước 4.3 ghi thành `BR_SEAL_MISSING` (bằng chứng D6) |
| 2 | Tính `body_hash = SHA-256(JSON chuẩn hoá của body)` |
| 3 | `SET idem:OUT-4:{actor_id}:{key} '{"state":"processing","hash":...}' NX EX 86400`. Key tồn tại → đọc và xử lý theo bảng Error |

### 4.2. Khoá đơn, phân bổ, lô và nạp dữ liệu tham chiếu

| Trường | Giá trị |
|---|---|
| Input | `DispatchCommand` từ 4.1 |
| Output | `DispatchContext` (đơn, danh sách allocation kèm lô + SKU, xe + khoang, bản ngưỡng theo dải, hạn lớn nhất đã giao theo khách × SKU) → bước 4.3 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Không có `delivery_orders.order_id` | ROLLBACK, xoá key Redis, dừng | 404 `NOT_FOUND` (M_06) |
| `status ≠ 'allocated'` (đã xuất, huỷ, hoặc chưa phân bổ) | ROLLBACK, xoá key, dừng. **Không** ghi `dispatch_checks` | 409 `STALE` (M_07) |
| Có `order_lines` mà tổng `order_line_allocations.qty` ≠ `order_lines.qty` | ROLLBACK, xoá key, dừng — phân bổ đã bị sửa / huỷ một phần | 409 `STALE` (M_07) |
| `vehicle_id` không có hoặc xe không hoạt động; `compartment_no` không thuộc xe | ROLLBACK, xoá key, dừng | 404 `NOT_FOUND` (M_06) |
| `compartments[].band` không phủ đúng tập dải của đơn (thiếu hoặc thừa dải) | ROLLBACK, xoá key, dừng | 400 `INVALID` (M_01) |
| Không có `temperature_band_versions` hiệu lực tại `now()` cho một dải | ROLLBACK, xoá key, log ERROR (lỗi master) | 500 `INTERNAL` |
| Quá `lock_timeout` 5 giây khi chờ khoá | ROLLBACK, xoá key | 409 `STALE` (M_07) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `BEGIN` (READ COMMITTED); `SET LOCAL lock_timeout = '5s'` |
| 2 | `SELECT * FROM delivery_orders WHERE order_id = $1 FOR UPDATE` — khoá đơn trước tiên, mọi luồng ghi đơn (OUT-3, OUT-4, huỷ đơn) cùng thứ tự khoá này |
| 3 | `SELECT a.allocation_id, a.line_id, a.lot_id, a.qty, l.sku_id, s.temperature_band, s.expiry_type FROM order_line_allocations a JOIN order_lines l USING (line_id) JOIN skus s USING (sku_id) WHERE l.order_id = $1 AND a.released_at IS NULL FOR UPDATE OF a` — chỉ phân bổ đang hiệu lực |
| 4 | Với từng cặp (`customer_id`, `sku_id`) của đơn, theo thứ tự `sku_id`: `pg_advisory_xact_lock(hashtextextended('date-reversal:' \|\| customer_id \|\| ':' \|\| sku_id, 0))` — **cùng khoá** với `ALLOCATE_ORDER` 4.2 #3 — tuần tự hoá hai đơn cùng khách × SKU xuất song song, để mốc 日付逆転 không bị đọc lệch |
| 5 | `SELECT lot_id, sku_id, status, expiry_date, qty_available FROM lots WHERE lot_id = ANY($lots) ORDER BY lot_id FOR UPDATE` — thứ tự khoá chung (`spec-conventions.md` §3): `delivery_orders` → advisory lock khách × SKU → `lots` theo `lot_id` tăng dần, giống `CHANGE_LOT_STATUS` (INV-3) và `ALLOCATE_ORDER` (OUT-3) để tránh deadlock |
| 6 | Mốc 日付逆転 cho từng cặp: `SELECT max(sh.expiry_date) FROM shipment_history sh WHERE sh.customer_id = $c AND sh.sku_id = $s AND sh.event_type IN ('SHIPPED','OPENING_BALANCE') AND NOT EXISTS (SELECT 1 FROM shipment_history r WHERE r.reverses_id = sh.id)` — chỉ dòng `SHIPPED` / `OPENING_BALANCE` chưa bị đảo (`spec-conventions.md` §3, giống `ALLOCATE_ORDER`) |
| 7 | Nạp `vehicles` + `vehicle_compartments` của `vehicle_id`; nạp `temperature_band_versions` có `effective_from ≤ now() < coalesce(effective_to, 'infinity')` cho từng dải của đơn |

### 4.3. Đánh giá các kiểm tra (bảng quyết định)

| Trường | Giá trị |
|---|---|
| Input | `DispatchContext` từ 4.2 |
| Output | `failures[]` (rỗng = đạt) → bước 4.4 nếu rỗng, 4.5 nếu không |

**Error**

`N/A — bước này không trả lỗi; mỗi kiểm tra không đạt được thêm vào failures[] và luồng đi tiếp tới kiểm tra sau, để WS thấy mọi lý do trong một lần.`

**Detail** — chạy **đủ cả 7 kiểm tra theo đúng thứ tự**; `block_reason` của bản ghi = reason của lỗi đầu tiên theo thứ tự này.

| No | Kiểm tra | Điều kiện đạt | Không đạt → reason / message | Tham số message |
|---|---|---|---|---|
| 1 | Quét đủ và khớp | Mỗi allocation có đúng một `scan`; `scanned_lot_id = allocation.lot_id` và `qty = allocation.qty`; không có `scan` với `allocation_id` lạ | Sai / thiếu lô → `BR_SCAN_MISMATCH` / M_27; đúng lô nhưng lệch số lượng → `BR_QTY_MISMATCH` / M_39 — một failure cho mỗi allocation sai | M_27: `{scanned}` = mã quét (hoặc "(chưa quét)"), `{expected}` = lô phân bổ · M_39: `{scanned}` = SL quét, `{expected}` = SL phân bổ, `{lot}` |
| 2 | Lô còn khả dụng (kiểm lại dưới khoá) | `lots.status = 'available'` | `BR_LOT_NOT_AVAILABLE` / M_24 | `{lot}`, `{status}` = "Cách ly" / "Đã huỷ" |
| 3 | Không 日付逆転 | `lot.expiry_date ≥ max_expiry(customer, sku)` hoặc chưa có lịch sử, **hoặc** có `date_reversal_exceptions` đã duyệt cho (đơn, lô) | `BR_DATE_REVERSAL` / M_21 | `{lot}`, `{expiry}`, `{customer}`, `{last_expiry}` |
| 4 | Xe có khoang cho dải | Với mỗi dải của đơn, xe có ít nhất một `vehicle_compartments.band` = dải | `BR_COMPARTMENT_BAND` / M_48 | `{vehicle}`, `{band}` |
| 5 | Khoang đã chọn đúng dải | `vehicle_compartments(vehicle_id, compartment_no).band = compartments[].band` = `skus.temperature_band` của mọi lô xếp vào | `BR_BAND_MISMATCH` / M_25 | `{band}` = dải cần |
| 6 | Nhiệt khoang trong dải | `(min_c IS NULL OR t ≥ min_c) AND (max_c IS NULL OR t ≤ max_c)` theo bản ngưỡng hiệu lực tại `now()` — **biên tính là đạt** | `BR_VEHICLE_TEMP_OUT_OF_BAND` / M_28 | `{temp}` (1 chữ số thập phân), `{band}` |
| 7 | Có số seal | `trim(seal_no) ≠ ''` | `BR_SEAL_MISSING` / M_29 | — |

Bảng quyết định tóm tắt (✓ đạt, ✗ không đạt, – không quan tâm):

| Ca | K1 quét | K2 lô | K3 逆転 | K4–5 khoang | K6 nhiệt | K7 seal | Kết quả | `block_reason` |
|---|---|---|---|---|---|---|---|---|
| R1 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | `PASSED` | — |
| R2 | ✗ | – | – | – | – | – | `BLOCKED` | `BR_SCAN_MISMATCH` hoặc `BR_QTY_MISMATCH` |
| R3 | ✓ | ✗ | – | – | – | – | `BLOCKED` | `BR_LOT_NOT_AVAILABLE` |
| R4 | ✓ | ✓ | ✗ | – | – | – | `BLOCKED` | `BR_DATE_REVERSAL` |
| R5 | ✓ | ✓ | ✓ | ✗ | – | – | `BLOCKED` | `BR_COMPARTMENT_BAND` hoặc `BR_BAND_MISMATCH` |
| R6 | ✓ | ✓ | ✓ | ✓ | ✗ | – | `BLOCKED` | `BR_VEHICLE_TEMP_OUT_OF_BAND` |
| R7 | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | `BLOCKED` | `BR_SEAL_MISSING` |

`–` nghĩa là vẫn chạy và vẫn thêm failure nếu sai, nhưng không đổi `block_reason`. Không kiểm lại 消費期限: hạn của lô không đổi sau phân bổ và `ALLOCATE_ORDER` đã so với ngày giao yêu cầu; kiểm xuất xảy ra trước ngày giao.

### 4.4. Ghi kết quả PASSED

| Trường | Giá trị |
|---|---|
| Input | `DispatchContext`, `failures[] = []` |
| Output | `DispatchResult` (`result = PASSED`, id các `dispatch_checks`, `checked_at`) → bước 4.6 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Vi phạm unique `shipment_history (order_id, lot_id)` hoặc check constraint (lớp chặn cuối, chỉ xảy ra khi có lỗi logic) | ROLLBACK, xoá key Redis, log ERROR kèm correlation ID | 500 `INTERNAL` |
| Lỗi kết nối DB khi COMMIT | ROLLBACK, xoá key Redis | 500 `INTERNAL` |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Với mỗi phần tử `compartments`: `INSERT dispatch_checks (attempt_id, order_id, vehicle_id, compartment_no, vehicle_temp_c, band_version_id, seal_no, scanned_lots, result, block_reason, checked_by, checked_at) VALUES (…, 'PASSED', NULL, actor, now())`. `scanned_lots` = mảng `{allocation_id, lot_id, qty}` của các lô xếp vào khoang đó. Mọi dòng của một lần kiểm có **cùng `attempt_id`** (= `Idempotency-Key`) và cùng `checked_at` — `attempt_id` là khoá nhóm (`COLDCHAIN_DB.md` §4.24) |
| 2 | Với mỗi allocation: `INSERT shipment_history (event_type, customer_id, point_id, sku_id, lot_id, expiry_date, qty, order_id, dispatch_check_id, completed_at, recorded_by) VALUES ('SHIPPED', …, now(), actor)`, `reverses_id = NULL` |
| 3 | Với mỗi allocation: `INSERT lot_events (lot_id, event_type = 'dispatched', reason = 'Đơn {order_id}', actor)` |
| 4 | **Không** cập nhật `lots.qty_available` — số lượng đã trừ lúc phân bổ (xem mục 5 "Số lượng trừ ở đâu") |
| 5 | `UPDATE delivery_orders SET status = 'dispatched' WHERE order_id = $1 AND status = 'allocated'`; số dòng cập nhật ≠ 1 → ROLLBACK, 409 `STALE` |
| 6 | `INSERT audit_events (action = 'OUT-4', entity = order_id, result = 'PASSED', actor, details = {vehicle_id, seal_no, dispatch_check_ids})`; `COMMIT` |

### 4.5. Ghi kết quả BLOCKED

| Trường | Giá trị |
|---|---|
| Input | `DispatchContext`, `failures[]` (≥ 1) |
| Output | `DispatchResult` (`result = BLOCKED`, `failures[]`, id các `dispatch_checks`) → bước 4.6 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Lỗi DB khi INSERT / COMMIT | ROLLBACK, xoá key Redis, log ERROR. Bản ghi BLOCKED mất — client thấy 500 và có thể kiểm lại | 500 `INTERNAL` |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Với mỗi phần tử `compartments`: `INSERT dispatch_checks (…, result = 'BLOCKED', block_reason = failures[0].reason, …)`. `band_version_id` lấy như 4.4 nếu đã nạp được. `seal_no` lưu nguyên giá trị đã trim (có thể rỗng) |
| 2 | **Không** ghi `shipment_history`, `lot_events`; **không** đổi `delivery_orders.status`; không đổi số lượng lô |
| 3 | `INSERT audit_events (action = 'OUT-4', result = 'BLOCKED', details = {failures})`; `COMMIT` — transaction **được commit** dù HTTP trả 409, vì bản ghi kiểm bị chặn là bằng chứng HACCP |

### 4.6. Trả response và lưu idempotency

| Trường | Giá trị |
|---|---|
| Input | `DispatchResult` từ 4.4 hoặc 4.5 |
| Output | HTTP response theo [`OUT_4_API.md`](../../system-design/api-design/outbound/OUT_4_API.md) |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Không ghi được response vào Redis | Log WARN, **vẫn trả kết quả** — DB đã commit; lần gửi lại cùng key sẽ nhận 409 `STALE` (PASSED) hoặc chạy lại kiểm tra (BLOCKED) | *không đổi* |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Dựng body: `PASSED` → 201 `{order_id, result, order_status, checked_at, dispatch_checks[]}`; `BLOCKED` → 409 `{error: {code: "BLOCKED", reason: failures[0].reason, message_id, details: {result, checked_at, dispatch_check_ids, failures[]}}}` |
| 2 | `SET idem:OUT-4:{actor}:{key} '{"state":"done","status":…,"body":…,"hash":…}' EX 86400` |
| 3 | Log INFO `dispatch.check` với `order_id`, `result`, `block_reason`, thời gian xử lý (ms) — không log nội dung seal đầy đủ ngoài DB |

---

## 5. Other Notes

**Số lượng trừ ở đâu (quyết định)**

| Thời điểm | Thao tác trên `lots.qty_available` | Lý do |
|---|---|---|
| `ALLOCATE_ORDER` (OUT-3) | **Trừ** số lượng phân bổ (giữ hàng) | Như prototype `allocate_order`: hai đơn không thể lấy cùng tồn khả dụng |
| `DISPATCH_ORDER` PASSED | **Không đổi** — chỉ ghi `lot_events 'dispatched'` + `shipment_history` | Hàng đã được giữ; xuất là xác nhận vật lý rời kho |
| `DISPATCH_ORDER` BLOCKED | Không đổi; phân bổ vẫn giữ | WM phân bổ lại / huỷ phân bổ ở luồng `ALLOCATE_ORDER` (trả lại `qty_available`) — ngoài phạm vi file này |

`COLDCHAIN_DB.md` không tách tồn vật lý khỏi tồn khả dụng (Q1 đã giải quyết) — bước 4.4 không trừ thêm số lượng.

**Ràng buộc DB làm lớp chặn cuối (đề xuất cho `COLDCHAIN_DB.md`)**

- `dispatch_checks`: `CHECK (result IN ('PASSED','BLOCKED'))`, `CHECK ((result = 'BLOCKED') = (block_reason IS NOT NULL))`; chỉ cấp quyền `INSERT, SELECT` cho role ứng dụng (append-only).
- `shipment_history`: unique `(order_id, lot_id) WHERE reverses_id IS NULL` — chặn ghi lịch sử giao hai lần cho cùng đơn × lô; chỉ `INSERT, SELECT`.
- `delivery_orders.status`: `CHECK` tập trạng thái; chuyển `dispatched` chỉ từ `allocated` (điều kiện `WHERE status = 'allocated'` ở 4.4 bước 5).

**Idempotency**

- Hai lớp: (1) Redis key 24 giờ theo `actor + Idempotency-Key` → bấm lại do mạng lỗi nhận **cùng** response, không ghi thêm `dispatch_checks`; (2) DB: khoá đơn `FOR UPDATE` + trạng thái `allocated` → dù mất Redis, đơn không thể xuất hai lần (lần sau nhận `409 STALE`).
- Sau `BLOCKED`, client sửa dữ liệu và **sinh key mới** → lần kiểm mới, bản ghi mới.

**Ví dụ chạy (dữ liệu seed prototype, ngày 2026-12-06)**

Đơn `ORD-1005` (CUS-004, giao 2026-12-06): dòng `OL-1005-1` CHI-001 × 12 phân bổ `LOT-CHI001-A` × 8 + `LOT-CHI001-B` × 4; dòng `OL-1005-2` AMB-003 × 10 phân bổ `LOT-AMB003-A` × 10. Xe `TRK-03` (mock): khoang 1 冷蔵, khoang 2 常温. Bản ngưỡng: CHILLED 0–5°C, AMBIENT 15–25°C.

| Lần | Dữ liệu gửi | K1 | K2 | K3 | K4–5 | K6 | K7 | Kết quả |
|---|---|---|---|---|---|---|---|---|
| 1 | Quét đủ 3 lô; khoang 1 = 6.2°C, khoang 2 = 18.4°C; seal `SL-240118` | ✓ | ✓ | ✓ | ✓ | ✗ khoang 1 | ✓ | 409 `BLOCKED`, reason `BR_VEHICLE_TEMP_OUT_OF_BAND`, M_28 "Nhiệt khoang xe 6.2°C ngoài dải CHILLED". 2 dòng `dispatch_checks` BLOCKED |
| 2 | Trong lúc đó QA cách ly `LOT-CHI001-B` (INV-3). WS gửi lại, khoang 1 = 3.8°C, key mới | ✓ | ✗ | ✓ | ✓ | ✓ | ✓ | 409 `BLOCKED`, `BR_LOT_NOT_AVAILABLE`, M_24 "Lô LOT-CHI001-B đang Cách ly, không thể xuất." |
| 3 | WM phân bổ lại dòng CHI-001 = `LOT-CHI001-A` × 12; WS quét lại, khoang 1 = 5.0°C (biên), key mới | ✓ | ✓ | ✓ | ✓ | ✓ (5.0 tính là đạt) | ✓ | 201 `PASSED`; 2 dòng `dispatch_checks` PASSED cùng `checked_at`; 2 dòng `shipment_history` (CHI-001/LOT-CHI001-A × 12, AMB-003/LOT-AMB003-A × 10); đơn → `dispatched` |
| 4 | Máy cầm tay mất mạng sau lần 3, gửi lại cùng key | — | — | — | — | — | — | 201, body như lần 3, header `Idempotent-Replayed: true`; không ghi thêm |

**Function này KHÔNG làm gì**

- Không phân bổ / phân bổ lại / huỷ phân bổ (thuộc `ALLOCATE_ORDER`).
- Không cách ly / giải phóng lô (thuộc `CHANGE_LOT_STATUS`).
- Không duyệt ngoại lệ 日付逆転 — chỉ đọc `date_reversal_exceptions` đã duyệt (`OUT-6`).
- Không in phiếu giao, không gửi POD.

**Tích hợp ngoài:** chỉ Redis (idempotency, không bắt buộc cho tính đúng) và PostgreSQL. Không gọi dịch vụ ngoài.

**Quy ước log:** chung của dự án. Không log toàn bộ `scanned_lots` ở mức INFO (đã có trong DB).

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | `COLDCHAIN_DB.md` có tách tồn vật lý (`qty_on_hand`) khỏi tồn khả dụng không? Nếu có, PASSED phải trừ `qty_on_hand` → **Đã giải quyết:** `COLDCHAIN_DB.md` §4.18 không tách (`lots` chỉ có `qty_received`, `qty_available`) — PASSED không trừ thêm | Tech Lead / người viết DB | 2026-12-13 | resolved |
| Q2 | Kiểm lại 日付逆転 lúc xuất (K3) là bổ sung so với D6 — lý do: lịch sử giao có thể đổi giữa lúc phân bổ và lúc xuất. BrSE xác nhận đưa vào phạm vi → **Đã giải quyết:** `spec-conventions.md` §3 chốt kiểm ở cả phân bổ (OUT-3) và kiểm xuất (OUT-4) | BrSE | 2026-12-13 | resolved |
| Q3 | `dispatch_checks` chưa có cột nhóm một lần kiểm; đang dùng (`order_id`, `checked_at`). Có thêm `attempt_id uuid` (= Idempotency-Key) để nhóm và để idempotency không phụ thuộc Redis? → **Đã giải quyết:** `COLDCHAIN_DB.md` §4.24 có `attempt_id` + unique (`attempt_id`, `compartment_no`) | Tech Lead | 2026-12-13 | resolved |
| Q4 | Công cụ xuất PNG cho sơ đồ trình tự (mermaid-cli trong CI?) | Tech Lead | 2026-12-13 | open |
