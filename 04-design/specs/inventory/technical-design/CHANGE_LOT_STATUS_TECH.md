---
id: SPEC-INV-003
title: Chi tiết xử lý — Đổi trạng thái lô (cách ly / giải phóng / huỷ)
type: system
subtype: detail-design
design_id: CHANGE_LOT_STATUS
function: changeLotStatus
endpoint: POST /api/v1/lots/{lotId}/status-changes
component: LotStatusService
feature: inventory
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-INV-002, SPEC-INV-004, SPEC-OUT-002]
---

# CHANGE_LOT_STATUS — Chi tiết xử lý đổi trạng thái lô

> Biểu mẫu: **BM-2-901-53 v01** — Detail Design (Chart + Description) · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Mục / Bước | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | — | Khởi tạo từ C4, FR-INV-05; tiến hoá từ hàm `change_lot_status` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Sequence diagram

Ảnh PNG: N/A — giai đoạn LAB-4 chưa xuất ảnh; **bản Mermaid dưới đây là nguồn duy nhất** của sơ đồ. Khi xuất PNG lưu `./assets/CHANGE_LOT_STATUS_sequence.png` và giữ hai bản cùng nội dung.

**File nguồn của sơ đồ:** khối Mermaid trong file này.

<details open>
<summary>Bản Mermaid</summary>

```mermaid
sequenceDiagram
    autonumber
    actor U as QA / WM
    participant FE as Frontend
    participant API as LotStatusController
    participant SVC as LotStatusService
    participant DB as PostgreSQL

    U->>FE: Nhập lý do, bấm xác nhận (G-5)
    FE->>API: POST /api/v1/lots/{lotId}/status-changes
    API->>API: Kiểm phiên, vai trò ∈ {QA, WM}, schema body
    alt Vai trò khác / body sai
        API-->>FE: 403 FORBIDDEN (M_05) / 400 INVALID (M_01, M_03)
    end
    API->>SVC: changeStatus(lotId, to, reason, expected, actor)
    SVC->>DB: BEGIN
    SVC->>DB: Đọc đơn đang giữ phân bổ của lô (không khoá)
    SVC->>DB: SELECT … FROM delivery_orders WHERE order_id = ANY(?) ORDER BY order_id FOR UPDATE
    SVC->>DB: SELECT … FROM lots WHERE lot_id = ? FOR UPDATE
    alt Không có lô
        SVC-->>API: 404 NOT_FOUND (M_06)
    else status ≠ expected_status
        SVC-->>API: 409 STALE (M_07)
    else Chuyển không hợp lệ
        SVC-->>API: 409 BLOCKED BR_INVALID_STATUS_TRANSITION (M_34)
    else Vai trò không được làm chuyển này
        SVC-->>API: 403 FORBIDDEN (M_05)
    end
    SVC->>DB: UPDATE lots SET status = ?
    SVC->>DB: INSERT lot_events (status_changed), INSERT audit_events
    opt quarantine → scrapped và còn phân bổ mở
        SVC->>DB: UPDATE order_line_allocations SET released_at (đơn created / allocated)
        SVC->>DB: UPDATE lots SET qty_available = qty_available + ?
        SVC->>DB: INSERT lot_events (allocation_released)
        SVC->>DB: UPDATE delivery_orders SET status = 'created'
    end
    SVC->>DB: COMMIT
    SVC-->>API: Kết quả
    API-->>FE: 200 OK
    FE-->>U: Toast M_10, tải lại INV-2
```

Ký hiệu: `->>` gọi đồng bộ · `-->>` trả về · `alt/else` nhánh điều kiện · `opt` nhánh tuỳ chọn. Mọi nhánh lỗi rollback.

</details>

---

## 3. Description

`LotStatusService.changeStatus` chuyển trạng thái một lô theo ma trận hợp lệ của C4 (FR-INV-05): `available → quarantine` (QA, WM), `quarantine → available` (QA), `quarantine → scrapped` (QA). Được gọi từ màn `LOT_DETAIL` qua `INV-3`. Lý do là bắt buộc và được ghi vào `lot_events` (chỉ ghi thêm) cùng người làm, thời điểm.

Function xử lý luôn hệ quả lên **phân bổ đang mở** của lô theo quyết định của bộ spec: cách ly thì **giữ** phân bổ (kiểm xuất sẽ chặn), huỷ lô thì **trả** phân bổ trong cùng giao dịch để đơn quay về chờ phân bổ.

Chạy xong: ① thành công — `lots.status` mới, một `lot_events` `status_changed`, một `audit_events`; nếu huỷ lô có phân bổ mở thì thêm các dòng `allocation_released`, phân bổ đã xoá và đơn liên quan về `created`; ② thất bại — không thay đổi gì.

---

## 4. Detail function

### 4.1. Kiểm tra request và quyền cơ bản

| Trường | Giá trị |
|---|---|
| Input | `ChangeLotStatusRequest`: path `lotId`; body `to_status`, `reason`, `expected_status`; `actor` (id + vai trò) từ phiên |
| Output | `ChangeLotStatusCommand` (`reason` đã `trim`) → bước 4.2 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Phiên không hợp lệ | Guard xác thực, dừng | 401 `UNAUTHENTICATED` (M_04) |
| Vai trò không có `QA` hay `WM` | Log WARN, dừng | 403 `FORBIDDEN` (M_05) |
| `to_status` / `expected_status` thiếu hoặc ngoài `available`, `quarantine`, `scrapped` | Dừng | 400 `INVALID` (M_02, `field`) |
| `reason` thiếu hoặc rỗng sau `trim` | Dừng | 400 `INVALID` (M_01, `field=reason`) |
| `reason` > 500 ký tự | Dừng | 400 `INVALID` (M_03, `field=reason`, `min=1`, `max=500`) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `RolesGuard('QA', 'WM')` — chặn sớm vai trò không bao giờ được đổi trạng thái (WS, AUD, …) |
| 2 | `class-validator` kiểm DTO; `trim` `reason` (giữ nguyên xuống dòng bên trong) |
| 3 | Mở giao dịch `READ COMMITTED`; bước 4.2 – 4.4 chạy trong giao dịch này |

### 4.2. Khoá theo thứ tự và kiểm chuyển trạng thái

| Trường | Giá trị |
|---|---|
| Input | `ChangeLotStatusCommand` từ 4.1 |
| Output | `LockedLot` (`lot`, `open_allocations[]` đã khoá đơn) → bước 4.3 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Không có lô `lotId` | Rollback, dừng | 404 `NOT_FOUND` (M_06) |
| `lots.status ≠ expected_status` | Rollback, dừng | 409 `STALE` (M_07, `details.current_status`) |
| `(status, to_status)` không thuộc ma trận hợp lệ (gồm chuyển sang chính nó, `available → scrapped`, mọi chuyển từ `scrapped`) | Rollback, dừng | 409 `BLOCKED` `BR_INVALID_STATUS_TRANSITION` (M_34, `from`, `to`) |
| Chuyển hợp lệ nhưng vai trò không được làm (WM giải phóng / huỷ) | Rollback, log WARN, dừng | 403 `FORBIDDEN` (M_05) |
| Sau khi khoá lô xuất hiện đơn mới giữ phân bổ mà không khoá được ngay (`NOWAIT` thất bại) | Rollback, dừng | 409 `STALE` (M_07) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | **Thứ tự khoá toàn hệ thống: `delivery_orders` (theo `order_id`) → khoá advisory khách × SKU → `lots` (theo `lot_id`).** `ALLOCATE_ORDER` và kiểm xuất đều khoá đơn trước lô; function này phải theo cùng thứ tự để không deadlock |
| 2 | Đọc (không khoá) đơn đang giữ phân bổ: `SELECT DISTINCT o.order_id FROM order_line_allocations a JOIN order_lines ol ON ol.line_id = a.line_id JOIN delivery_orders o ON o.order_id = ol.order_id WHERE a.lot_id = $1 AND a.released_at IS NULL AND o.status IN ('created', 'allocated')` |
| 3 | `SELECT order_id, status FROM delivery_orders WHERE order_id = ANY($1) ORDER BY order_id FOR UPDATE` |
| 4 | `SELECT lot_id, sku_id, status, qty_available, location_code FROM lots WHERE lot_id = $1 FOR UPDATE` |
| 5 | Đọc lại phân bổ mở (như #2, lấy `allocation_id`, `line_id`, `qty`, `order_id`, `customer_id`, `requested_date`). Có đơn chưa khoá ở #3 → `SELECT … FOR UPDATE NOWAIT` đơn đó; đơn đã chuyển `dispatched` ở giữa → không còn là phân bổ mở |
| 6 | Kiểm `status = expected_status` |
| 7 | Kiểm ma trận (bảng 4.2-A), rồi kiểm vai trò theo chuyển |

**Bảng 4.2-A — ma trận chuyển trạng thái và vai trò**

| Từ | Đến | Vai trò | Ghi chú |
|---|---|---|---|
| `available` | `quarantine` | QA, WM | Cảnh báo nhiệt, nghi vấn chất lượng, khiếu nại |
| `quarantine` | `available` | QA | Giải phóng — WS không bao giờ được làm (role-list) |
| `quarantine` | `scrapped` | QA | Trạng thái cuối |
| khác | khác | — | `BR_INVALID_STATUS_TRANSITION` |

### 4.3. Ghi trạng thái và sự kiện

| Trường | Giá trị |
|---|---|
| Input | `LockedLot` từ 4.2 |
| Output | `event_id`, `changed_at` → bước 4.4 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Vi phạm `CHECK lots.status IN (…)` hoặc trigger chuyển trạng thái ở DB | Rollback, log ERROR — lớp chặn cuối, chỉ xảy ra khi 4.2 sai | 500 `INTERNAL` |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `UPDATE lots SET status = $2, updated_at = now() WHERE lot_id = $1`; huỷ lô thì đặt thêm `qty_available = 0` (sau bước 4.4 #3) |
| 2 | `INSERT INTO lot_events (lot_id, event_type, from_status, to_status, qty_delta, reason, actor) VALUES ($1, 'status_changed', $from, $to, $qty, $reason, $actor) RETURNING id AS event_id, created_at` — cách ly / giải phóng: `qty_delta = 0`; huỷ lô: `qty_delta = −qty_available` (số bị loại khỏi tồn) và chạy **sau** bước 4.4 #3 để tính cả phần phân bổ vừa trả |
| 3 | `INSERT INTO audit_events (actor, action, entity_type, entity_id, before, after, correlation_id)` với `action = 'lot.status_changed'`, `before`/`after` = trạng thái |
| 4 | **Không** đổi `location_code`. Di chuyển hàng sang khu cách ly `-Q` là thao tác vật lý ghi qua chuyển vị trí (C2); trạng thái lô là thứ chặn phân bổ / xuất |

### 4.4. Xử lý phân bổ mở

| Trường | Giá trị |
|---|---|
| Input | `open_allocations[]`, chuyển `(from, to)` |
| Output | `released_allocations[]` (khi huỷ) hoặc `open_allocations[]` (khi cách ly / giải phóng) → bước 4.5 |

**Error**

`N/A — các dòng cần sửa đã được khoá ở 4.2; lỗi DB ở đây là lỗi hạ tầng → rollback, 500 INTERNAL.`

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `available → quarantine`: **giữ nguyên** phân bổ. Không sửa gì; trả `open_allocations[]` để màn hình cảnh báo. Kiểm xuất (`OUT-4`) chặn lô không `available` với `BR_LOT_NOT_AVAILABLE` (M_24) — đã chứng minh ở prototype (test "dispatch refuses a lot quarantined after allocation") |
| 2 | `quarantine → available`: giữ nguyên phân bổ; đơn kiểm xuất lại bình thường |
| 3 | `quarantine → scrapped`, có phân bổ mở: với mỗi phân bổ của đơn `created` / `allocated` — `UPDATE order_line_allocations SET released_at = now(), released_by = $actor, release_reason = 'Huỷ lô: ' || $reason WHERE allocation_id = $1 AND released_at IS NULL` (giải phóng mềm theo `COLDCHAIN_DB.md` §4.22, không xoá dòng); cộng tổng `qty` trả lại: `UPDATE lots SET qty_available = qty_available + $sum WHERE lot_id = $1`; `INSERT INTO lot_events (lot_id, event_type, qty_delta, order_id, reason, actor) VALUES (…, 'allocation_released', +qty, …, 'Huỷ lô: ' || $reason, …)` |
| 4 | `UPDATE delivery_orders SET status = 'created' WHERE order_id = ANY($affected) AND status = 'allocated'`; ghi `audit_events` `order.allocation_released` cho từng đơn. WM phân bổ phần còn thiếu qua `ALLOCATE_ORDER` (tính `remaining_qty`) |
| 5 | `COMMIT` |

### 4.5. Trả kết quả

| Trường | Giá trị |
|---|---|
| Input | Kết quả 4.3, 4.4 |
| Output | `200 OK` — body ở [`INV_3_API.md`](../../system-design/api-design/inventory/INV_3_API.md) |

**Error**

`N/A — giao dịch đã commit; bước này chỉ dựng JSON.`

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Body: `lot_id`, `from_status`, `to_status`, `event_id`, `changed_at`, `open_allocations[]`, `released_allocations[]` |
| 2 | Log INFO `lot.status_changed` (`lot_id`, `from`, `to`, số phân bổ trả) — không ghi nội dung `reason` ở log ứng dụng (đã có trong `lot_events`) |

---

## 5. Other Notes

**Quyết định: lô cách ly đang được phân bổ** (yêu cầu của brief: "trả phân bổ hoặc chặn ở kiểm xuất — chọn và ghi lại")

| Phương án | Ưu | Nhược | Chọn |
|---|---|---|---|
| A. Cách ly → tự trả phân bổ ngay | WM thấy ngay đơn thiếu lô, phân bổ lô khác | Cách ly thường tạm thời (chờ QA kết luận vài giờ); trả rồi phân bổ lại gây xáo trộn kế hoạch xe; QA thao tác lại ảnh hưởng đơn của WM | |
| B. Cách ly → giữ phân bổ, chặn ở kiểm xuất; huỷ lô → trả phân bổ | Không mất kế hoạch khi QA giải phóng; an toàn thực phẩm vẫn đảm bảo vì lô không ra khỏi kho; prototype đã chứng minh phần chặn | Đơn có thể "kẹt" nếu QA chậm kết luận | ✅ |

Rủi ro "kẹt" của B được giảm bằng: cảnh báo E-7 ở `ORDER_ALLOCATION`, D-3 ở `LOT_DETAIL`, và câu hỏi mở Q1 (thêm thao tác trả phân bổ thủ công).

**Ví dụ chạy với seed** (kịch bản `LOT_DETAIL`): `LOT-AMB001-A` (AMB-001 gạo, nhận 120, đã giao 30, phân bổ 40 cho `ORD-1002`, khả dụng 50).

| Bước | Thao tác | Kết quả |
|---|---|---|
| 1 | QA Sato: `available → quarantine`, lý do "Cảnh báo nhiệt DL-A01 khu A, đỉnh 27.3°C", `expected_status = available` | 200; `open_allocations = [ORD-1002, 40]`; phân bổ giữ nguyên |
| 2 | WS kiểm xuất `ORD-1002` | `OUT-4` 409 `BLOCKED` `BR_LOT_NOT_AVAILABLE` (M_24) |
| 3 | WM Suzuki: `quarantine → available` | 403 `FORBIDDEN` (M_05) — chỉ QA giải phóng |
| 4 | QA Sato: `quarantine → scrapped`, lý do "Kiểm tra cảm quan không đạt (DEV-2026-031)" | 200; xoá phân bổ 40 của `ORD-1002`, `qty_available` 50 → 90 rồi ghi `status_changed` với `qty_delta = −90`, `qty_available` về 0; `ORD-1002` về `created`; `released_allocations = [ORD-1002, 40]` |
| 5 | QA bấm lại Giải phóng từ tab cũ (`expected_status = quarantine`) | 409 `STALE` (M_07) — lô đã `scrapped` |
| 6 | Gọi API `scrapped → available`, `expected_status = scrapped` | 409 `BLOCKED` `BR_INVALID_STATUS_TRANSITION` (M_34) |

**Ca biên phải có test** (integration trên PostgreSQL thật — khu vực an toàn thực phẩm và phân quyền)

| Ca | Kỳ vọng |
|---|---|
| WS / AUD gọi bất kỳ chuyển nào | 403 |
| WM `available → quarantine` | 200 |
| WM `quarantine → available` / `→ scrapped` | 403 |
| `available → scrapped`, `available → available` | 409 `BR_INVALID_STATUS_TRANSITION` |
| `reason` = "   " | 400 M_01 |
| Cách ly đồng thời với kiểm xuất cùng đơn | Một bên chờ khoá đơn; nếu xuất commit trước → phân bổ không còn mở, cách ly vẫn thành công; nếu cách ly trước → xuất bị chặn M_24 |
| Huỷ lô có phân bổ ở 2 đơn | Cả 2 đơn về `created`, `remaining_qty` đúng bằng SL trả |

**Đã chứng minh ở prototype và khác biệt**

| Hạng mục | Prototype (`change_lot_status`) | Bản đích |
|---|---|---|
| Vai trò | Chỉ QA (cả cách ly) | QA + WM được cách ly; giải phóng / huỷ chỉ QA |
| Lỗi chuyển sai | `INVALID` (400) | `BLOCKED` `BR_INVALID_STATUS_TRANSITION` (409) theo `error-codes.md` |
| Ghi đè đồng thời | Không phát hiện | `expected_status` → `STALE` |
| Phân bổ mở khi huỷ | Không xử lý (đơn kẹt với lô đã huỷ) | Trả phân bổ, đơn về `created` |
| Lý do | Bắt buộc, không giới hạn | Bắt buộc, 1–500 ký tự |

**Phụ thuộc sang tài liệu khác**

- `COLDCHAIN_DB.md`: `lot_events` đã có cột `order_id` (nullable) và giá trị `event_type` `allocation_released` (§4.19); đề xuất trigger DB chặn chuyển trạng thái ngoài ma trận làm lớp chặn cuối.
- `DISPATCH_ORDER`: phải kiểm `lots.status = 'available'` dưới khoá (như prototype) và khoá đơn trước lô.

**Function này KHÔNG làm gì**

- Không di chuyển vị trí lô, không tạo hồ sơ sai lệch (E7), không gửi thông báo.
- Không cách ly tự động khi nhận hàng ngoài dải (việc của `RECEIVE_INBOUND`).

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | Cần thao tác "trả phân bổ" thủ công cho WM khi lô cách ly lâu (API mới, chưa có trong `api-list.md`)? → **Đã giải quyết:** `OUT-7` (WM, bắt buộc lý do) | BrSE → khách | 2026-12-13 | resolved |
| Q2 | Trả phân bổ khi huỷ lô đang **xoá** dòng `order_line_allocations` (dấu vết nằm ở `lot_events`). Tech Lead có muốn giữ dòng với `released_at` (soft release) để truy vết theo đơn dễ hơn không? → **Đã giải quyết:** `COLDCHAIN_DB.md` §4.22 dùng giải phóng mềm (`released_at`, `released_by`, `release_reason`); bước 4.4 #3 đã sửa theo | Tech Lead | 2026-12-13 | resolved |
