---
id: SPEC-INV-004
title: API đổi trạng thái lô (cách ly / giải phóng / huỷ)
type: system
subtype: api-design
api_id: INV-3
endpoint: /api/v1/lots/{lotId}/status-changes
method: POST
media_type: application/json
feature: inventory
screen_id: [LOT_DETAIL]
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-INV-002, SPEC-INV-003]
---

# INV-3 — POST /api/v1/lots/{lotId}/status-changes

> Biểu mẫu: **BM-2-901-52 v01** — API Design · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | Khởi tạo; tiến hoá từ `POST /api/inventory/[lotId]/status` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. 内容 / Description

Chuyển trạng thái một lô: cách ly (`available → quarantine`, QA hoặc WM), giải phóng (`quarantine → available`, QA), huỷ (`quarantine → scrapped`, QA). Lý do bắt buộc. Gọi từ màn `LOT_DETAIL` khi người dùng xác nhận hộp thoại G. Thành công trả trạng thái mới, mã sự kiện đã ghi vào `lot_events`, và danh sách phân bổ mở bị ảnh hưởng (giữ nguyên khi cách ly, đã trả khi huỷ). Xử lý bên trong: [`CHANGE_LOT_STATUS_TECH.md`](../../../inventory/technical-design/CHANGE_LOT_STATUS_TECH.md).

**Xác thực:** Session cookie HttpOnly sau đăng nhập OIDC (`api-list.md`). Vai trò: `QA`, `WM` (chi tiết theo loại chuyển ở mục 5).

---

## 3. Request Params

| No. | Param Type | Key | Data Type | Values | Description | Note |
|---|---|---|---|---|---|---|
| 1 | Path Parameters | `lotId` | string | `LOT-AMB001-A` | Mã lô. 1–40 ký tự `[A-Z0-9-]` | |
| 2 | Body Parameters | `to_status` | string | `quarantine` | Trạng thái đích: `available` · `quarantine` · `scrapped` | |
| 3 | Body Parameters | `reason` | string | `Cảnh báo nhiệt DL-A01 khu A, đỉnh 27.3°C` | Lý do; máy chủ `trim`, 1–500 ký tự sau `trim`. Lưu nguyên văn vào `lot_events.reason` | |
| 4 | Body Parameters | `expected_status` | string | `available` | Trạng thái lô client đang thấy. Khác trạng thái hiện tại → `409 STALE` (chống ghi đè khi hai người cùng thao tác) | |

---

## 4. Responses

| No. | Status Code | Description | Example response | Note |
|---|---|---|---|---|
| 1 | 200 | Đổi trạng thái thành công | <pre>{<br>  "lot_id": "LOT-AMB001-A",<br>  "from_status": "available",<br>  "to_status": "quarantine",<br>  "event_id": 5012,<br>  "changed_at": "2026-12-06T08:05:12+09:00",<br>  "open_allocations": [<br>    { "order_id": "ORD-1002", "line_id": "OL-1002-1", "qty": 40 }<br>  ],<br>  "released_allocations": []<br>}</pre> | `open_allocations`: phân bổ của đơn chưa xuất vẫn giữ (cách ly / giải phóng). `released_allocations`: phân bổ đã trả khi huỷ lô (cùng cấu trúc); đơn liên quan đã về `created`. Một trong hai mảng luôn rỗng |
| 2 | 400 | Body sai | <pre>{<br>  "error": {<br>    "code": "INVALID",<br>    "message_id": "M_01",<br>    "details": { "field": "reason" }<br>  }<br>}</pre> | M_01 thiếu / rỗng; M_02 sai giá trị enum (`to_status`, `expected_status`); M_03 `reason` > 500 (`details.min`, `details.max`) |
| 3 | 401 | Chưa đăng nhập / phiên hết hạn | <pre>{<br>  "error": { "code": "UNAUTHENTICATED", "message_id": "M_04" }<br>}</pre> | |
| 4 | 403 | Vai trò không được làm chuyển này | <pre>{<br>  "error": {<br>    "code": "FORBIDDEN",<br>    "message_id": "M_05",<br>    "details": { "from": "quarantine", "to": "available" }<br>  }<br>}</pre> | WS, AUD… với mọi chuyển; WM với giải phóng / huỷ |
| 5 | 404 | Không có lô | <pre>{<br>  "error": { "code": "NOT_FOUND", "message_id": "M_06" }<br>}</pre> | |
| 6 | 409 | Chuyển trạng thái không hợp lệ | <pre>{<br>  "error": {<br>    "code": "BLOCKED",<br>    "reason": "BR_INVALID_STATUS_TRANSITION",<br>    "message_id": "M_34",<br>    "details": { "from": "scrapped", "to": "available" }<br>  }<br>}</pre> | Gồm chuyển sang chính nó, `available → scrapped`, mọi chuyển từ `scrapped` |
| 7 | 409 | Trạng thái đã đổi từ lúc mở màn hình | <pre>{<br>  "error": {<br>    "code": "STALE",<br>    "message_id": "M_07",<br>    "details": { "expected_status": "quarantine", "current_status": "scrapped" }<br>  }<br>}</pre> | Client hiện dialog M_07, tải lại `INV-2` |
| 8 | 500 | Lỗi không lường trước | <pre>{<br>  "error": {<br>    "code": "INTERNAL",<br>    "message_id": "M_08",<br>    "details": { "correlation_id": "c0a8012e-7f3d-4b1e-9a51-2d6f0e1b9c44" }<br>  }<br>}</pre> | Rollback toàn bộ; correlation ID có trong log |

> - Định dạng lỗi theo [`_common/error-codes.md`](../../../_common/error-codes.md) §1 (`error.code`, `reason`, `message_id`, `details`) — không dùng mảng `errors[]` của ví dụ trong khuôn mẫu.
> - Không có dòng `DUPLICATE`: thao tác tự chống lặp nhờ `expected_status` (gửi lại lần hai → `STALE`), không cần `Idempotency-Key`.

---

## 5. Other Notes

- **Ma trận chuyển và vai trò** (C4, FR-INV-05; `role-list.md`): `available → quarantine` QA, WM · `quarantine → available` QA · `quarantine → scrapped` QA. Thứ tự kiểm phía máy chủ: tồn tại lô (404) → `expected_status` (409 STALE) → ma trận (409 BLOCKED) → vai trò theo chuyển (403).
- **Phân bổ mở:** cách ly giữ phân bổ (kiểm xuất `OUT-4` chặn với `BR_LOT_NOT_AVAILABLE`); huỷ lô trả phân bổ trong cùng giao dịch. Quyết định và lý do ở `CHANGE_LOT_STATUS_TECH.md` §5.
- **Tác dụng phụ:** một dòng `lot_events` (`status_changed`), một dòng `audit_events` (`lot.status_changed`); khi huỷ có phân bổ: thêm `lot_events` `allocation_released`, `audit_events` `order.allocation_released`, `delivery_orders.status` về `created`.
- **Khác prototype:** prototype chỉ cho QA, trả `400` cho chuyển sai và không có `expected_status`; body prototype `{ to_status, reason }` vẫn tương thích trừ trường mới bắt buộc `expected_status`.
- **Quy ước chung:** [`_common/api-conventions.md`](../../../_common/api-conventions.md) (CSRF, idempotency, định dạng lỗi); status code lấy theo `error-codes.md` §1.
- **Câu hỏi mở / TBD:**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | Có cần trường `reason_code` (mã lý do chuẩn) và `deviation_case_id` (E7) ngay phase 1 không? Hiện chỉ có `reason` dạng chữ | BrSE | 2026-12-13 | open |
| Q2 | Request ghi có cần header CSRF riêng ngoài cookie `SameSite`? Chưa có quy ước chung → **Đã giải quyết:** `_common/api-conventions.md` bắt buộc `X-CSRF-Token` cho thao tác ghi | Tech Lead | 2026-12-13 | resolved |
