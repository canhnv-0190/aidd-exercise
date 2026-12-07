---
id: SPEC-OUT-004
title: API xác nhận phân bổ lô cho đơn xuất
type: system
subtype: api-design
api_id: OUT-3
endpoint: /api/v1/orders/{orderId}/allocations
method: POST
media_type: application/json
feature: outbound
screen_id: [ORDER_ALLOCATION]
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-OUT-001, SPEC-OUT-002, SPEC-OUT-003]
---

# OUT-3 — POST /api/v1/orders/{orderId}/allocations

> Biểu mẫu: **BM-2-901-52 v01** — API Design · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | Khởi tạo; tiến hoá từ `POST /api/orders/[orderId]/allocation` + hàm `allocate_order` của prototype LAB-2 (thêm chia lô, `STALE`, idempotency) | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. 内容 / Description

Ghi phân bổ lô cho **toàn bộ phần còn thiếu** của một đơn xuất `created`; mỗi dòng có thể chia qua nhiều lô. Máy chủ khoá đơn và các lô (`SELECT … FOR UPDATE`), đánh giá lại mọi quy tắc D2 trên dữ liệu đã khoá, rồi ghi nguyên tử: hoặc mọi dòng được phân bổ và đơn chuyển `allocated`, hoặc không có gì thay đổi. Gọi từ màn `ORDER_ALLOCATION` khi WM xác nhận E-3. Xử lý bên trong: [`ALLOCATE_ORDER_TECH.md`](../../../outbound/technical-design/ALLOCATE_ORDER_TECH.md).

**Xác thực:** Session cookie HttpOnly sau đăng nhập OIDC (`api-list.md`). Vai trò: `WM`.

---

## 3. Request Params

| No. | Param Type | Key | Data Type | Values | Description | Note |
|---|---|---|---|---|---|---|
| 1 | Path Parameters | `orderId` | string | `ORD-1001` | Mã đơn xuất, 1–40 ký tự `[A-Z0-9-]` | |
| 2 | Header Parameters | `Idempotency-Key` | string | `7b0e8c62-3f1a-4d6e-9b2c-5a4f3e2d1c0b` | UUID do client sinh, một giá trị cho một lần "xác nhận" của phiên màn hình. Gửi lại cùng key + cùng body → trả lại kết quả lần trước; cùng key + body khác → `409 DUPLICATE` | |
| 3 | Body Parameters | `lines` | array | `[ { "line_id": "OL-1001-1", "allocations": [ … ] } ]` | Mỗi dòng đơn có `remaining_qty > 0` xuất hiện **đúng một lần**; dòng `remaining_qty = 0` không được gửi. 1–50 phần tử | |
| 4 | Body Parameters | `lines[].line_id` | string | `OL-1001-1` | Dòng thuộc `orderId` | |
| 5 | Body Parameters | `lines[].allocations` | array | `[ { "lot_id": "LOT-CHI002-B", "qty": 20, "expected_qty_available": 60 } ]` | 1–20 phần tử; không lặp `lot_id` trong một dòng. Tổng `qty` = `remaining_qty` của dòng | |
| 6 | Body Parameters | `lines[].allocations[].lot_id` | string | `LOT-CHI002-B` | Lô cùng SKU với dòng | |
| 7 | Body Parameters | `lines[].allocations[].qty` | Integer | `20` | Số nguyên ≥ 1 | |
| 8 | Body Parameters | `lines[].allocations[].expected_qty_available` | Integer | `60` | `qty_available` của lô lúc client tải `OUT-2`. Khác giá trị hiện tại → `409 STALE`. Cùng lô ở nhiều dòng thì gửi cùng một giá trị | |

---

## 4. Responses

| No. | Status Code | Description | Example response | Note |
|---|---|---|---|---|
| 1 | 201 | Phân bổ thành công | <pre>{<br>  "order_id": "ORD-1001",<br>  "status": "allocated",<br>  "allocated_at": "2026-12-06T10:18:44+09:00",<br>  "replayed": false,<br>  "allocations": [<br>    { "allocation_id": 9001, "line_id": "OL-1001-1", "lot_id": "LOT-CHI002-B", "qty": 20 }<br>  ]<br>}</pre> | `LOT-CHI002-B.qty_available` 60 → 40; một `lot_events` `allocated` cho mỗi (lô, dòng); một `audit_events` `order.allocated` |
| 2 | 200 | Gửi lại cùng `Idempotency-Key` và cùng body | <pre>{<br>  "order_id": "ORD-1001",<br>  "status": "allocated",<br>  "allocated_at": "2026-12-06T10:18:44+09:00",<br>  "replayed": true,<br>  "allocations": [<br>    { "allocation_id": 9001, "line_id": "OL-1001-1", "lot_id": "LOT-CHI002-B", "qty": 20 }<br>  ]<br>}</pre> | Không ghi gì thêm, tồn không trừ lần hai |
| 3 | 400 | Request sai | <pre>{<br>  "error": {<br>    "code": "INVALID",<br>    "message_id": "M_03",<br>    "details": { "field": "lines[0].allocations", "line_id": "OL-1001-1", "need": 20, "sent": 25 }<br>  }<br>}</pre> | M_01 thiếu trường / `Idempotency-Key`; M_02 sai định dạng, `line_id` không thuộc đơn, `lot_id` khác SKU hoặc không tồn tại, thiếu / thừa dòng; M_03 tổng `qty` ≠ `remaining_qty`, vượt số phần tử |
| 4 | 401 | Chưa đăng nhập / phiên hết hạn | <pre>{<br>  "error": { "code": "UNAUTHENTICATED", "message_id": "M_04" }<br>}</pre> | |
| 5 | 403 | Vai trò không phải WM | <pre>{<br>  "error": { "code": "FORBIDDEN", "message_id": "M_05" }<br>}</pre> | |
| 6 | 404 | Không có đơn | <pre>{<br>  "error": { "code": "NOT_FOUND", "message_id": "M_06" }<br>}</pre> | |
| 7 | 409 | Vi phạm quy tắc 日付逆転 | <pre>{<br>  "error": {<br>    "code": "BLOCKED",<br>    "reason": "BR_DATE_REVERSAL",<br>    "message_id": "M_21",<br>    "details": {<br>      "line_id": "OL-1001-1",<br>      "lot": "LOT-CHI002-A",<br>      "expiry": "2026-12-19",<br>      "customer": "Cửa hàng Hikari (mock)",<br>      "last_expiry": "2026-12-21"<br>    }<br>  }<br>}</pre> | Trả **lý do đầu tiên theo thứ tự D2** của lô vi phạm đầu tiên (duyệt dòng theo `line_id`, lô theo `lot_id`) |
| 8 | 409 | Vi phạm quy tắc khác | <pre>{<br>  "error": {<br>    "code": "BLOCKED",<br>    "reason": "BR_DELIVERY_WINDOW",<br>    "message_id": "M_22",<br>    "details": { "line_id": "OL-1001-1", "lot": "LOT-CHI002-C", "rule": "ONE_HALF", "deadline": "2026-11-30" }<br>  }<br>}</pre> | `reason` có thể là: `BR_USE_BY_EXPIRED` (M_20: `lot`, `expiry`, `date`) · `BR_BAND_MISMATCH` (M_25: `band`) · `BR_LOT_NOT_AVAILABLE` (M_24: `lot`, `status`) · `BR_DELIVERY_WINDOW` (M_22) · `BR_NO_WINDOW_RULE` (M_23: `customer`, `sku`) · `BR_DATE_REVERSAL` (M_21) · `BR_INSUFFICIENT_QTY` (M_26: `need`, `available`) |
| 9 | 409 | Dữ liệu đã đổi từ lúc mở màn hình | <pre>{<br>  "error": {<br>    "code": "STALE",<br>    "message_id": "M_07",<br>    "details": { "lot_id": "LOT-CHI002-B", "expected": 60, "current": 35 }<br>  }<br>}</pre> | Tồn lô khác `expected_qty_available`, hoặc đơn không còn `created` (`details` = `{ "order_status": "allocated" }`). Không có gì được ghi |
| 10 | 409 | `Idempotency-Key` đã dùng với nội dung khác | <pre>{<br>  "error": {<br>    "code": "DUPLICATE",<br>    "message_id": "M_12",<br>    "details": { "field": "Idempotency-Key" }<br>  }<br>}</pre> | Lỗi phía client; sinh key mới rồi gửi lại |
| 11 | 500 | Lỗi không lường trước (gồm vi phạm ràng buộc DB lớp cuối) | <pre>{<br>  "error": {<br>    "code": "INTERNAL",<br>    "message_id": "M_08",<br>    "details": { "correlation_id": "9d2c4b6a-1e3f-4a5b-8c7d-0e9f8a7b6c5d" }<br>  }<br>}</pre> | Rollback toàn bộ |

> - Định dạng lỗi theo [`_common/error-codes.md`](../../../_common/error-codes.md) §1. Mọi lỗi 4xx/5xx đều rollback — không có phân bổ một phần.

---

## 5. Other Notes

- **Thứ tự kiểm phía máy chủ:** schema + vai trò (400/403) → khoá đơn (404) → idempotency (200 replay / 409 DUPLICATE) → trạng thái đơn (409 STALE) → khớp dòng và tổng SL (400) → hợp đồng (409 `BR_NO_WINDOW_RULE`) → khoá lô theo `lot_id` → `expected_qty_available` (409 STALE) → quy tắc D2 (409 BLOCKED) → tổng SL theo lô (409 `BR_INSUFFICIENT_QTY`) → ghi.
- **Chống phân bổ trùng (D2 "không phân bổ trùng", giả thuyết H2):** hai WM xác nhận cùng lô cùng lúc → giao dịch sau chờ khoá, đọc tồn mới, nhận `STALE`. Đã chứng minh nguyên lý `FOR UPDATE` ở prototype; bản thật bắt buộc integration test hai kết nối song song.
- **Ngoại lệ 日付逆転:** lô có `date_reversal_exceptions` `approved` khớp `order_id` × `lot_id` × khách × SKU được bỏ qua **chỉ** quy tắc ⑤; các quy tắc khác vẫn áp dụng. `OUT-6` tạo / duyệt ngoại lệ, API này chỉ đọc.
- **Không có endpoint huỷ phân bổ** trong `api-list.md`. Phân bổ chỉ được trả tự động khi QA huỷ lô (`INV-3`), khi đó `remaining_qty` của dòng > 0 và đơn về `created`.
- **Tương thích prototype:** body prototype `{ allocations: [{ line_id, lot_id }] }` (một lô / dòng, không số lượng) **không** tương thích — đây là API mới của kiến trúc đích.
- **Quy ước chung:** [`_common/api-conventions.md`](../../../_common/api-conventions.md); status code theo `error-codes.md` §1. `201` / `200` (replay) là quy ước của file này, cần đưa vào quy ước chung.
- **Câu hỏi mở / TBD:**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | Có trả **mọi** vi phạm (danh sách) thay vì vi phạm đầu tiên không? Màn hình hiện chỉ cần một và tải lại `OUT-2` để thấy đủ | Tech Lead | 2026-12-13 | open |
| Q2 | Thời hạn giữ `Idempotency-Key` — hiện lưu cùng dòng phân bổ (vĩnh viễn theo đơn). Có cần bảng idempotency chung cho mọi API ghi (`INB-2`, `OUT-4`, `TMP-1`) không? → **Đã giải quyết:** `_common/api-conventions.md` — key lưu 24h ở Redis, ràng buộc unique ở bảng nghiệp vụ (`order_line_allocations.idempotency_key`) là lớp chặn cuối | Tech Lead | 2026-12-13 | resolved |
