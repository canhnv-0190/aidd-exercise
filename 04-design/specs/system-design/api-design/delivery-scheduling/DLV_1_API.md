---
id: SPEC-DLV-005
title: API tạo phương án tuyến (chạy job tối ưu)
type: system
subtype: api-design
api_id: DLV-1
endpoint: /api/v1/route-plans
method: POST
media_type: application/json
feature: delivery-scheduling
screen_id: [ROUTE_PLANNING]
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-DLV-001, SPEC-DLV-003, SPEC-DLV-004, SPEC-DLV-006]
---

# DLV-1 — POST /api/v1/route-plans

> Biểu mẫu: **BM-2-901-52 v01** — API Design · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | Khởi tạo (F4c — API, chạy nền, giới hạn thời gian giải) | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. 内容 / Description

Tạo một phương án tuyến mới (`route_plans`, `version_no` = lớn nhất của ngày + 1) cho một ngày giao và đẩy job tối ưu nền (BullMQ → OptimizerService OR-Tools). Được gọi từ `ROUTE_PLANNING` khi `DSP` bấm "Tạo phương án". API trả ngay `202 Accepted` với `plan_id`; client theo dõi tiến trình bằng `DLV-2` cho tới khi `status = ready` hoặc job lỗi (tối đa ~5 phút). Tạo phương án mới **không** ảnh hưởng bản đã phát hành của ngày đó. Luồng xử lý chi tiết: [OPTIMIZE_ROUTES_TECH](../../../delivery-scheduling/technical-design/OPTIMIZE_ROUTES_TECH.md) §4.1.

**Xác thực:** Session cookie HttpOnly (sau OIDC) + CSRF token; vai trò `DSP`.

---

## 3. Request Params

| No. | Param Type | Key | Data Type | Values | Description | Note |
|---|---|---|---|---|---|---|
| 1 | Header Parameters | `Idempotency-Key` | string | `7b0d2c1e-5f3a-4c8e-9a51-2f0f6d3b9e10` | UUID do client sinh mỗi lần bấm. Gửi lại cùng key + cùng body trong 24h → nhận lại kết quả cũ, không tạo plan mới | |
| 2 | Header Parameters | `X-CSRF-Token` | string | `<csrf-token>` | Token chống CSRF của phiên | |
| 3 | Body Parameters | `delivery_date` | string | `2026-12-08` | Ngày giao `YYYY-MM-DD` (JST). Từ hôm nay tới hôm nay + 14 ngày (giả định — Q1) | |
| 4 | Body Parameters | `assignments` | array | `[{"vehicle_id": 1, "driver_id": 12}]` | Cặp xe × tài xế khả dụng trong ngày. 1–50 phần tử; mỗi `vehicle_id` và mỗi `driver_id` xuất hiện tối đa 1 lần; xe và tài xế phải active | |
| 5 | Body Parameters | `assignments[].vehicle_id` | Integer | `1` | ID xe (`vehicles.vehicle_id`, BIGINT) | |
| 6 | Body Parameters | `assignments[].driver_id` | Integer | `12` | ID tài xế (`drivers.driver_id`, BIGINT) — không phải `employee_code` | |
| 7 | Body Parameters | `time_limit_sec` | Integer | `180` | Giới hạn thời gian giải, 30–180 giây. Mặc định 180 | `[optional]` |

---

## 4. Responses

| No. | Status Code | Description | Example response | Note |
|---|---|---|---|---|
| 1 | 202 | Đã tạo phương án, job tối ưu đã vào hàng đợi | <pre>{<br>  "plan_id": 2031,<br>  "delivery_date": "2026-12-08",<br>  "version_no": 3,<br>  "status": "optimizing",<br>  "rule_version_id": 3,<br>  "solver_job_id": "opt:2031",<br>  "order_count": 168,<br>  "vehicle_count": 12,<br>  "created_at": "2026-12-07T18:02:11+09:00"<br>}</pre> | Header `Location: /api/v1/route-plans/{plan_id}` (DLV-2). `order_count` = số đơn đủ điều kiện đưa vào tối ưu. Gọi lại cùng `Idempotency-Key` + cùng body → trả lại đúng response này |
| 2 | 400 | Thiếu / sai tham số | <pre>{<br>  "error": {<br>    "code": "INVALID",<br>    "message_id": "M_03",<br>    "details": { "field": "delivery_date", "min": "2026-12-07", "max": "2026-12-21" }<br>  }<br>}</pre> | `M_01` thiếu trường · `M_02` sai định dạng / xe hoặc tài xế không tồn tại, không active · `M_03` ngoài khoảng · `M_12` xe/tài xế lặp trong `assignments` (`details.field`, `details.value`) |
| 3 | 400 | Không có đơn đủ điều kiện cho ngày | <pre>{<br>  "error": {<br>    "code": "INVALID",<br>    "message_id": "M_06",<br>    "details": { "field": "delivery_date", "order_count": 0 }<br>  }<br>}</pre> | Không tạo plan |
| 4 | 401 | Chưa đăng nhập / phiên hết hạn | <pre>{<br>  "error": { "code": "UNAUTHENTICATED", "message_id": "M_04" }<br>}</pre> | |
| 5 | 403 | Vai trò không phải `DSP` hoặc CSRF sai | <pre>{<br>  "error": { "code": "FORBIDDEN", "message_id": "M_05" }<br>}</pre> | |
| 6 | 409 | Ngày này đang có phương án `optimizing` | <pre>{<br>  "error": {<br>    "code": "DUPLICATE",<br>    "message_id": "M_12",<br>    "details": { "field": "delivery_date", "existing_plan_id": 2030 }<br>  }<br>}</pre> | Client chuyển sang theo dõi `existing_plan_id` |
| 7 | 409 | `Idempotency-Key` đã dùng với body khác | <pre>{<br>  "error": {<br>    "code": "DUPLICATE",<br>    "message_id": "M_12",<br>    "details": { "field": "Idempotency-Key" }<br>  }<br>}</pre> | |
| 8 | 500 | Lỗi không lường trước (gồm: không có phiên bản quy tắc giờ lái hiệu lực cho ngày) | <pre>{<br>  "error": { "code": "INTERNAL", "message_id": "M_08", "details": { "correlation_id": "c-20261207-180211-7f3a" } }<br>}</pre> | Thiếu phiên bản quy tắc là lỗi cấu hình master (F1) — cảnh báo vận hành |
| 9 | 502 | Không đẩy được job (Redis/BullMQ lỗi) | <pre>{<br>  "error": { "code": "EXTERNAL_UNAVAILABLE", "message_id": "M_09", "details": { "service": "job queue" } }<br>}</pre> | Plan không được tạo (rollback) |

> - Định dạng lỗi và mã: [`_common/error-codes.md`](../../../_common/error-codes.md). Lỗi của **job** (bản đồ, optimizer, quá 5 phút) **không** trả ở đây mà ở `DLV-2` (`job.state = failed`, `job.error`).

---

## 5. Other Notes

- **Bất đồng bộ:** 202 nghĩa là "đã nhận", không phải "đã có tuyến". Kết quả, đơn chưa xếp và vi phạm chỉ có ở `DLV-2` sau khi `status = ready`.
- **Một ngày tối đa một job đang chạy.** Kiểm bằng advisory lock theo ngày trong transaction tạo plan.
- **Giới hạn thời gian:** job dừng cứng ở 300 giây (NFR < 5 phút). DSP huỷ sớm bằng `DLV-7`.
- **Phiên bản quy tắc:** plan ghi `rule_version_id` hiệu lực tại `delivery_date` lúc tạo; DLV-4 chọn lại lúc phát hành.
- **Tác dụng phụ:** INSERT `route_plans`; job BullMQ `route-optimization` (`jobId = plan_id`); `audit_events` (`route_plan.create`, người gọi, ngày, số cặp xe × tài xế).
- **Không dán dữ liệu thật** vào ví dụ: mã xe/tài xế là dữ liệu mẫu.
- **Câu hỏi mở / TBD:**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | Khoảng ngày được lập trước (giả định 14 ngày) | BrSE | 2026-12-13 | open |
| Q2 | "Không có đơn" và "plan đang chạy" đang mượn `M_06` / `M_12` — có cần thông báo riêng không? | Tech Lead (chủ error-codes) | 2026-12-13 | open |
| Q3 | `assignments` chưa có bảng lưu (chỉ nằm trong payload job) — cần lưu bền để tái hiện phương án / kiểm toán? | DB designer | 2026-12-13 | open |
| Q4 | Nhiều kho xuất phát → cần thêm `depot_id` (qa.md #6) | Khách hàng | 2026-12-20 | open |
