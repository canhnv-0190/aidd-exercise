---
id: SPEC-OUT-007
title: API kiểm xuất — quét lô, nhiệt khoang xe, seal → ghi lịch sử giao
type: system
subtype: api-design
api_id: OUT-4
endpoint: /api/v1/orders/{orderId}/dispatch-checks
method: POST
media_type: application/json
feature: outbound
screen_id: [OUTBOUND_DISPATCH]
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-OUT-005, SPEC-OUT-006, D6]
---

# OUT-4 — POST /api/v1/orders/{orderId}/dispatch-checks

> Biểu mẫu: **BM-2-901-52 v01** — API Design · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | Khởi tạo; thay `POST /api/orders/[orderId]/dispatch` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. 内容 / Description

Ghi một lần kiểm xuất (D6) cho đơn đã phân bổ: các lô đã quét, xe, khoang và nhiệt khoang theo từng dải, số seal. Gọi từ màn hình `OUTBOUND_DISPATCH` khi WS bấm "Xác nhận xuất kho". Máy chủ kiểm lại mọi quy tắc trong một transaction có khoá dòng (chi tiết: [`DISPATCH_ORDER_TECH.md`](../../../outbound/technical-design/DISPATCH_ORDER_TECH.md)).

Đạt → `201`, đơn chuyển `dispatched`, ghi `dispatch_checks` (PASSED) và `shipment_history`. Bị chặn → `409 BLOCKED`, **vẫn ghi** `dispatch_checks` (BLOCKED) làm bằng chứng, không ghi `shipment_history`, đơn giữ `allocated`.

**Xác thực:** Session cookie HttpOnly (sau OIDC) + header CSRF theo quy ước chung. Vai trò: `WS`, `WM`.

---

## 3. Request Params

| No. | Param Type | Key | Data Type | Values | Description | Note |
|---|---|---|---|---|---|---|
| 1 | Path Parameters | `orderId` | string | `ORD-1005` | Mã đơn xuất, 1–30 ký tự | |
| 2 | Header Parameters | `Idempotency-Key` | string | `6f1c2a7e-3b4d-4e8f-9a10-2b3c4d5e6f70` | UUID v4 do client sinh một lần cho mỗi lần kiểm; gửi lại cùng key khi retry do mạng. Lưu 24 giờ theo người gọi | |
| 3 | Body Parameters | `vehicle_id` | string | `TRK-03` | Mã xe trong `vehicles`, 1–20 ký tự, phải đang hoạt động | |
| 4 | Body Parameters | `seal_no` | string | `SL-240118` | Số seal, máy chủ `trim`. 0–20 ký tự, chỉ `A–Z a–z 0–9 -`. Rỗng **không** trả 400 mà ghi kiểm tra `BR_SEAL_MISSING` (bản ghi BLOCKED) | |
| 5 | Body Parameters | `compartments` | array | `[{"band":"CHILLED","compartment_no":1,"vehicle_temp_c":3.8}]` | Mỗi dải nhiệt có trong đơn **đúng một** phần tử; không trùng `band`, không trùng `compartment_no` | |
| 6 | Body Parameters | `compartments[].band` | string | `CHILLED` | `AMBIENT` · `CHILLED` · `FROZEN` | |
| 7 | Body Parameters | `compartments[].compartment_no` | Integer | `1` | Số khoang thuộc `vehicle_id`, 1–9 | |
| 8 | Body Parameters | `compartments[].vehicle_temp_c` | number | `3.8` | Nhiệt khoang đo được, °C, -40.0…40.0, làm tròn 1 chữ số thập phân | |
| 9 | Body Parameters | `scans` | array | `[{"allocation_id":9001,"scanned_lot_id":"LOT-CHI001-A","qty":8}]` | Một phần tử / allocation của đơn; không trùng `allocation_id` | |
| 10 | Body Parameters | `scans[].allocation_id` | Integer | `9001` | `order_line_allocations.allocation_id` | |
| 11 | Body Parameters | `scans[].scanned_lot_id` | string | `LOT-CHI001-A` | Mã lô đọc từ máy quét, 1–40 ký tự | |
| 12 | Body Parameters | `scans[].qty` | Integer | `8` | Số lượng đếm được, ≥ 1 | |

---

## 4. Responses

Định dạng lỗi theo [`_common/error-codes.md`](../../../_common/error-codes.md): `{ "error": { "code", "reason", "message_id", "details" } }`.

| No. | Status Code | Description | Example response | Note |
|---|---|---|---|---|
| 1 | 201 | Kiểm đạt, đã xuất kho | <pre>{<br>  "order_id": "ORD-1005",<br>  "result": "PASSED",<br>  "order_status": "dispatched",<br>  "checked_at": "2026-12-06T07:42:10+09:00",<br>  "dispatch_checks": [<br>    { "id": 42, "compartment_no": 1, "band": "CHILLED", "vehicle_temp_c": 5.0, "band_version_id": 3 },<br>    { "id": 43, "compartment_no": 2, "band": "AMBIENT", "vehicle_temp_c": 18.4, "band_version_id": 1 }<br>  ],<br>  "shipment_history_count": 2<br>}</pre> | `dispatch_checks[]`: một phần tử / khoang, cùng `checked_at`. Gửi lại cùng key → cùng body, header `Idempotent-Replayed: true` |
| 2 | 400 | Request sai hình thức | <pre>{<br>  "error": {<br>    "code": "INVALID",<br>    "reason": null,<br>    "message_id": "M_03",<br>    "details": { "field": "compartments[0].vehicle_temp_c", "min": -40, "max": 40 }<br>  }<br>}</pre> | Thiếu / sai kiểu (M_01, M_02, M_03); thiếu `Idempotency-Key`; `compartments` không phủ đúng tập dải của đơn (M_01). **Không** ghi `dispatch_checks` |
| 3 | 401 | Chưa đăng nhập / phiên hết hạn | <pre>{<br>  "error": { "code": "UNAUTHENTICATED", "reason": null, "message_id": "M_04", "details": {} }<br>}</pre> | |
| 4 | 403 | Vai trò không phải WS / WM | <pre>{<br>  "error": { "code": "FORBIDDEN", "reason": null, "message_id": "M_05", "details": {} }<br>}</pre> | |
| 5 | 404 | Không có đơn / xe / khoang | <pre>{<br>  "error": { "code": "NOT_FOUND", "reason": null, "message_id": "M_06", "details": { "field": "vehicle_id" } }<br>}</pre> | `details.field` = `orderId` · `vehicle_id` · `compartments[i].compartment_no` |
| 6 | 409 | Bị chặn bởi quy tắc nghiệp vụ — **đã ghi** bản ghi BLOCKED | <pre>{<br>  "error": {<br>    "code": "BLOCKED",<br>    "reason": "BR_LOT_NOT_AVAILABLE",<br>    "message_id": "M_24",<br>    "details": {<br>      "result": "BLOCKED",<br>      "checked_at": "2026-12-06T07:31:05+09:00",<br>      "dispatch_check_ids": [40, 41],<br>      "failures": [<br>        { "reason": "BR_LOT_NOT_AVAILABLE", "message_id": "M_24", "params": { "lot": "LOT-CHI001-B", "status": "quarantine" } }<br>      ]<br>    }<br>  }<br>}</pre> | `reason` = lỗi đầu tiên theo thứ tự kiểm (quét → lô → 日付逆転 → khoang → nhiệt → seal). `failures[]` liệt kê **mọi** lỗi. Reason có thể: `BR_SCAN_MISMATCH` (M_27), `BR_QTY_MISMATCH` (M_39), `BR_LOT_NOT_AVAILABLE` (M_24), `BR_DATE_REVERSAL` (M_21), `BR_COMPARTMENT_BAND` (M_48), `BR_BAND_MISMATCH` (M_25), `BR_VEHICLE_TEMP_OUT_OF_BAND` (M_28), `BR_SEAL_MISSING` (M_29) |
| 7 | 409 | Đơn không còn ở `allocated` / phân bổ đã đổi / chờ khoá quá 5 giây | <pre>{<br>  "error": { "code": "STALE", "reason": null, "message_id": "M_07", "details": { "order_status": "dispatched" } }<br>}</pre> | Không ghi `dispatch_checks` |
| 8 | 409 | `Idempotency-Key` đang được xử lý, hoặc đã dùng với body khác | <pre>{<br>  "error": { "code": "DUPLICATE", "reason": null, "message_id": "M_12", "details": { "field": "Idempotency-Key" } }<br>}</pre> | |
| 9 | 500 | Lỗi không lường trước | <pre>{<br>  "error": { "code": "INTERNAL", "reason": null, "message_id": "M_08", "details": { "correlation_id": "c0a8012e-7f3d" } }<br>}</pre> | Transaction rollback, không ghi gì |

---

## 5. Other Notes

- **Tác dụng phụ:** PASSED → `dispatch_checks` (n khoang), `shipment_history` (n allocation), `lot_events 'dispatched'`, `delivery_orders.status = 'dispatched'`, `audit_events`. BLOCKED → `dispatch_checks` + `audit_events` (transaction commit dù HTTP 409). Các bảng sự kiện chỉ ghi thêm.
- **Số lượng lô không đổi** ở API này — đã trừ ở `OUT-3` (giữ hàng). Xem `DISPATCH_ORDER_TECH.md` §5.
- **Biên dải tính là đạt** (5.0°C với CHILLED đạt; 5.1°C vượt) — theo bản ngưỡng `temperature_band_versions` hiệu lực tại thời điểm kiểm; id bản dùng lưu ở `dispatch_checks.band_version_id`.
- **Khác prototype LAB-2:** prototype nhận `{vehicle_temp, seal_no, scans[{line_id, lot_id}]}` (một nhiệt cho cả đơn, một lô / dòng) và trả lỗi chuỗi; bản này theo khoang × dải, nhiều lô / dòng, lưu bản ghi BLOCKED.
- **Hiệu năng:** ghi p95 ≤ 3s (NFR-PERF-01); đơn điển hình ≤ 50 allocation.
- **Câu hỏi mở / TBD:**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | `409 BLOCKED` trong khi đã ghi bản ghi — client phải đọc `details.dispatch_check_ids`. Tech Lead xác nhận giữ 409 (đúng quy ước `error-codes.md`) thay vì `201 result=BLOCKED` | Tech Lead | 2026-12-13 | open |
| Q2 | Có nhận thêm nhiệt **hàng** (FR-OUT-05) trong `compartments[]` không? | BrSE → khách | 2026-12-13 | open |
| Q3 | Thông báo riêng cho lệch số lượng quét (hiện dùng `BR_SCAN_MISMATCH`/M_27) → **Đã giải quyết:** `BR_QTY_MISMATCH` / M_39 trong `error-codes.md` | BrSE | 2026-12-13 | resolved |
