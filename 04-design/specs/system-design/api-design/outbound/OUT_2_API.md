---
id: SPEC-OUT-003
title: API lô ứng viên phân bổ cho đơn xuất
type: system
subtype: api-design
api_id: OUT-2
endpoint: /api/v1/orders/{orderId}/allocation-candidates
method: GET
media_type: application/json
feature: outbound
screen_id: [ORDER_ALLOCATION]
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-OUT-001, SPEC-OUT-002, SPEC-OUT-004]
---

# OUT-2 — GET /api/v1/orders/{orderId}/allocation-candidates

> Biểu mẫu: **BM-2-901-52 v01** — API Design · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | Khởi tạo; tiến hoá từ `GET /api/orders/[orderId]` + `load-order-allocation-evaluation.ts` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. 内容 / Description

Trả về đơn xuất và, với **mỗi dòng**, danh sách lô ứng viên được phép giao (xếp FEFO, kèm số lượng gợi ý), danh sách lô bị loại kèm **mọi lý do theo thứ tự D2** (消費期限 → dải nhiệt → cách ly → khung hạn → 日付逆転), mốc hạn lớn nhất đã giao cho khách × SKU, và phân bổ hiện có. Màn `ORDER_ALLOCATION` gọi khi mở và sau mỗi thao tác ghi. API chỉ đọc, không khoá; kết quả có thể cũ đi — `OUT-3` đánh giá lại dưới khoá. Thuật toán: [`ALLOCATE_ORDER_TECH.md`](../../../outbound/technical-design/ALLOCATE_ORDER_TECH.md) §4.4, §4.7.

**Xác thực:** Session cookie HttpOnly sau đăng nhập OIDC (`api-list.md`). Vai trò: `WM`; `WS` chỉ đọc phân bổ đã xác nhận (kiểm xuất); `QA`, `AUD` chỉ đọc (theo `api-list.md`).

---

## 3. Request Params

| No. | Param Type | Key | Data Type | Values | Description | Note |
|---|---|---|---|---|---|---|
| 1 | Path Parameters | `orderId` | string | `ORD-1001` | Mã đơn xuất (`delivery_orders.order_id`), 1–40 ký tự `[A-Z0-9-]` | |

---

## 4. Responses

| No. | Status Code | Description | Example response | Note |
|---|---|---|---|---|
| 1 | 200 | Đơn `created`, có ứng viên và lô bị loại (ca R-06, seed ngày 2026-12-06) | <pre>{<br>  "evaluated_at": "2026-12-06T10:15:03+09:00",<br>  "order": {<br>    "order_id": "ORD-1001",<br>    "status": "created",<br>    "requested_date": "2026-12-07",<br>    "external_ref": "ERP-20261205-0012",<br>    "customer": { "customer_id": "CUS-003", "name": "Cửa hàng Hikari (mock)" },<br>    "delivery_point": { "point_id": 301, "name": "Cửa hàng chính (mock)" }<br>  },<br>  "lines": [<br>    {<br>      "line_id": "OL-1001-1",<br>      "sku": {<br>        "sku_id": "CHI-002",<br>        "name_vi": "Sữa chua không đường 400g",<br>        "name_ja": "プレーンヨーグルト400g",<br>        "temperature_band": "CHILLED",<br>        "expiry_type": "BEST_BEFORE",<br>        "unit": "cup"<br>      },<br>      "qty": 20,<br>      "allocated_qty": 0,<br>      "remaining_qty": 20,<br>      "agreement_id": "AGR-007",<br>      "delivery_term": "AT_DOOR",<br>      "window_rule": "ONE_HALF",<br>      "line_block": null,<br>      "last_delivered": {<br>        "expiry_date": "2026-12-21",<br>        "lot_id": "LOT-CHI002-0",<br>        "completed_at": "2026-12-03T14:20:00+09:00"<br>      },<br>      "candidates": [<br>        {<br>          "lot_id": "LOT-CHI002-B",<br>          "production_date": "2026-12-04",<br>          "expiry_date": "2026-12-26",<br>          "delivery_deadline": "2026-12-15",<br>          "received_at": "2026-12-05T09:10:00+09:00",<br>          "location_code": "C-02-02",<br>          "qty_available": 60,<br>          "fefo_rank": 1,<br>          "suggested_qty": 20,<br>          "exception": null<br>        }<br>      ],<br>      "excluded": [<br>        {<br>          "lot_id": "LOT-CHI002-A",<br>          "production_date": "2026-11-28",<br>          "expiry_date": "2026-12-19",<br>          "delivery_deadline": "2026-12-08",<br>          "received_at": "2026-11-30T08:40:00+09:00",<br>          "location_code": "C-02-01",<br>          "qty_available": 60,<br>          "status": "available",<br>          "reasons": [<br>            {<br>              "reason": "BR_DATE_REVERSAL",<br>              "message_id": "M_21",<br>              "params": {<br>                "lot": "LOT-CHI002-A",<br>                "expiry": "2026-12-19",<br>                "customer": "Cửa hàng Hikari (mock)",<br>                "last_expiry": "2026-12-21"<br>              }<br>            }<br>          ],<br>          "exception_eligible": true,<br>          "exception": null<br>        }<br>      ],<br>      "shortfall_qty": 0,<br>      "current_allocations": []<br>    }<br>  ]<br>}</pre> | `candidates` xếp theo `expiry_date`, rồi `received_at`, rồi `lot_id` (BR-FEFO-01). `suggested_qty` = 0 nếu lô không nằm trong gợi ý. `excluded` sắp theo lý do đầu tiên (thứ tự D2) rồi FEFO; `reasons` luôn theo thứ tự D2, phần tử 0 là lý do hiển thị chính. `exception_eligible` = true chỉ khi `reasons` chỉ có `BR_DATE_REVERSAL`. `exception` = `{ "exception_id", "status": "requested" \| "approved" \| "rejected" }` của đề xuất mới nhất cho lô × đơn. Lô `approved` nằm trong `candidates`. `last_delivered` = `null` khi chưa giao lần nào. `delivery_deadline` = hạn chót theo `window_rule` (A10). `delivery_term` (`ON_TRUCK` 車上渡し / `AT_DOOR` 軒先渡し) lấy từ hợp đồng khách – SKU nên nằm theo dòng |
| 2 | 200 | Dòng bị chặn vì hợp đồng chưa có quy tắc khung hạn (`ORD-1004`) | <pre>{<br>  "evaluated_at": "2026-12-06T10:16:40+09:00",<br>  "order": {<br>    "order_id": "ORD-1004",<br>    "status": "created",<br>    "requested_date": "2026-12-07",<br>    "external_ref": null,<br>    "customer": { "customer_id": "CUS-003", "name": "Cửa hàng Hikari (mock)" },<br>    "delivery_point": { "point_id": 301, "name": "Cửa hàng chính (mock)" }<br>  },<br>  "lines": [<br>    {<br>      "line_id": "OL-1004-1",<br>      "sku": {<br>        "sku_id": "CHI-004",<br>        "name_vi": "Salad cắt sẵn 150g",<br>        "name_ja": "カットサラダ150g",<br>        "temperature_band": "CHILLED",<br>        "expiry_type": "USE_BY",<br>        "unit": "bag"<br>      },<br>      "qty": 10,<br>      "allocated_qty": 0,<br>      "remaining_qty": 10,<br>      "agreement_id": "AGR-008",<br>      "delivery_term": "AT_DOOR",<br>      "window_rule": null,<br>      "line_block": {<br>        "reason": "BR_NO_WINDOW_RULE",<br>        "message_id": "M_23",<br>        "params": { "customer": "Cửa hàng Hikari (mock)", "sku": "CHI-004" }<br>      },<br>      "last_delivered": null,<br>      "candidates": [],<br>      "excluded": [],<br>      "shortfall_qty": 10,<br>      "current_allocations": []<br>    }<br>  ]<br>}</pre> | `line_block` khác `null` → không đánh giá lô, `candidates` và `excluded` rỗng (R-04: chuyển business review) |
| 3 | 200 | Đơn `allocated` có lô đã bị cách ly sau khi phân bổ (`ORD-1002`) | <pre>{<br>  "evaluated_at": "2026-12-06T10:20:00+09:00",<br>  "order": {<br>    "order_id": "ORD-1002",<br>    "status": "allocated",<br>    "requested_date": "2026-12-07",<br>    "external_ref": null,<br>    "customer": { "customer_id": "CUS-001", "name": "Siêu thị Sakura (mock)" },<br>    "delivery_point": { "point_id": 101, "name": "Kho trung tâm Sakura (mock)" }<br>  },<br>  "lines": [<br>    {<br>      "line_id": "OL-1002-1",<br>      "sku": {<br>        "sku_id": "AMB-001",<br>        "name_vi": "Gạo Niigata 5kg",<br>        "name_ja": "新潟県産包装精米5kg",<br>        "temperature_band": "AMBIENT",<br>        "expiry_type": "BEST_BEFORE",<br>        "unit": "bag"<br>      },<br>      "qty": 40,<br>      "allocated_qty": 40,<br>      "remaining_qty": 0,<br>      "agreement_id": "AGR-001",<br>      "delivery_term": "AT_DOOR",<br>      "window_rule": "ONE_THIRD",<br>      "line_block": null,<br>      "last_delivered": {<br>        "expiry_date": "2027-05-15",<br>        "lot_id": "LOT-AMB001-A",<br>        "completed_at": "2026-11-26T14:30:00+09:00"<br>      },<br>      "candidates": [],<br>      "excluded": [],<br>      "shortfall_qty": 0,<br>      "current_allocations": [<br>        {<br>          "allocation_id": 8807,<br>          "lot_id": "LOT-AMB001-A",<br>          "qty": 40,<br>          "lot_status": "quarantine",<br>          "allocated_by": "Suzuki Ken",<br>          "allocated_at": "2026-12-05T16:20:00+09:00"<br>        }<br>      ]<br>    }<br>  ]<br>}</pre> | Đơn không còn `created` → `candidates`, `excluded` rỗng (không đánh giá), chỉ trả `current_allocations`. `lot_status ≠ available` → màn hình hiện E-7 |
| 4 | 401 | Chưa đăng nhập / phiên hết hạn | <pre>{<br>  "error": { "code": "UNAUTHENTICATED", "message_id": "M_04" }<br>}</pre> | |
| 5 | 403 | Vai trò không thuộc WM / WS / QA / AUD | <pre>{<br>  "error": { "code": "FORBIDDEN", "message_id": "M_05" }<br>}</pre> | DSP xem được `OUT-1` nhưng không gọi được `OUT-2` |
| 6 | 404 | Không có đơn | <pre>{<br>  "error": { "code": "NOT_FOUND", "message_id": "M_06" }<br>}</pre> | |
| 7 | 500 | Lỗi không lường trước | <pre>{<br>  "error": {<br>    "code": "INTERNAL",<br>    "message_id": "M_08",<br>    "details": { "correlation_id": "4e1f9a2b-0c3d-4f5e-8a7b-6c5d4e3f2a1b" }<br>  }<br>}</pre> | |

> - Định dạng lỗi theo [`_common/error-codes.md`](../../../_common/error-codes.md) §1.
> - Không có `400`: API không nhận tham số ngoài `orderId`; `orderId` sai định dạng trả `404` (không lộ sự tồn tại).

---

## 5. Other Notes

- **Một nơi cài quy tắc:** cùng `AllocationRuleEvaluator` với `OUT-3`. Client không tự tính quy tắc, chỉ hiển thị kết quả này.
- **Lô đưa vào đánh giá:** cùng `sku_id`, `status ≠ scrapped`, `qty_available > 0`. Lô tồn 0 (vd. `LOT-CHI002-0`) không xuất hiện.
- **Mốc 日付逆転:** `max(expiry_date)` trong `shipment_history` cùng khách × SKU, bỏ dòng đã bị đảo và dòng đảo (DR-HIST-01). Không mượn lịch sử khách khác. Khác prototype (lấy lần giao **mới nhất**).
- **Gợi ý FEFO nhiều dòng:** gợi ý không vượt tồn khi cùng một lô phục vụ nhiều dòng của đơn (giữ chỗ theo thứ tự `line_id`); lô có ngoại lệ đã duyệt chỉ được gợi ý sau các lô bình thường.
- **Hiệu năng:** NFR-PERF-01 p95 đọc ≤ 2s. Đơn thường ≤ 20 dòng; truy vấn lô theo chỉ mục `lots (sku_id, status, expiry_date)`; mốc 日付逆転 theo chỉ mục `shipment_history (customer_id, sku_id, expiry_date DESC)`.
- **Quy ước chung:** [`_common/api-conventions.md`](../../../_common/api-conventions.md); status code theo `error-codes.md` §1.
- **Câu hỏi mở / TBD:**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | QA / AUD có cần xem kết quả đánh giá (chỉ đọc) để giải trình khi kiểm toán không? `api-list.md` hiện chỉ cho WM → **Đã giải quyết:** `api-list.md` cho QA, AUD chỉ đọc `OUT-2` | BrSE | 2026-12-13 | resolved |
