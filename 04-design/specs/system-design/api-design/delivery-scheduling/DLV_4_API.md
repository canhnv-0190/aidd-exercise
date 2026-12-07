---
id: SPEC-DLV-006
title: API phát hành phương án tuyến có phiên bản
type: system
subtype: api-design
api_id: DLV-4
endpoint: /api/v1/route-plans/{planId}/publish
method: POST
media_type: application/json
feature: delivery-scheduling
screen_id: [ROUTE_PLANNING, DRIVER_SCHEDULE]
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-DLV-001, SPEC-DLV-002, SPEC-DLV-003, SPEC-DLV-005]
---

# DLV-4 — POST /api/v1/route-plans/{planId}/publish

> Biểu mẫu: **BM-2-901-52 v01** — API Design · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | Khởi tạo (F7 — phát hành tuyến có phiên bản; DR-ROUTE-01) | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. 内容 / Description

Phát hành một phương án `ready` thành bản chính thức của ngày giao. Trong cùng transaction, máy chủ **chạy lại** `VALIDATE_DRIVER_HOURS` (mode `PUBLISH`) với phiên bản quy tắc hiệu lực và dữ liệu ca thực tế mới nhất — không tin kết quả kiểm tra cũ hay kết quả solver. Còn vi phạm cứng (`HARD`) → từ chối, không có cách bỏ qua. Cảnh báo (`WARN`) được phép nếu có lý do. Ngày đã có bản phát hành → bắt buộc `edit_reason`; bản cũ chuyển `superseded`, tài xế có tuyến thay đổi nhận bản mới qua `DLV-5`. Gọi từ `ROUTE_PLANNING` (hộp thoại phát hành).

**Xác thực:** Session cookie HttpOnly (sau OIDC) + CSRF token; vai trò `DSP`.

---

## 3. Request Params

| No. | Param Type | Key | Data Type | Values | Description | Note |
|---|---|---|---|---|---|---|
| 1 | Header Parameters | `X-CSRF-Token` | string | `<csrf-token>` | Token chống CSRF của phiên | |
| 2 | Path Parameters | `planId` | Integer | `2031` | `route_plans.plan_id` (BIGINT) cần phát hành; `status` phải là `ready` | |
| 3 | Body Parameters | `expected_updated_at` | string | `2026-12-07T18:19:42.118+09:00` | Mốc `updated_at` của phương án lúc client tải (DLV-2/DLV-3 trả về). Khác hiện tại → `409 STALE` (khoá lạc quan) | |
| 4 | Body Parameters | `edit_reason` | string | `Thêm ORD-2033 (Tsubaki 鶴見) theo yêu cầu khách lúc 17:50.` | Lý do sửa sau phát hành. **Bắt buộc** khi ngày đã có bản `published`; 1–500 ký tự sau `trim`. Lưu `route_plans.edit_reason` | `[optional]` khi phát hành lần đầu (bỏ qua nếu gửi) |
| 5 | Body Parameters | `warning_ack_reason` | string | `Khách Aoba đổi giờ nhận; tài xế đã đồng ý.` | Lý do chấp nhận phát hành kèm cảnh báo. **Bắt buộc** khi kết quả kiểm tra lại có ≥ 1 `WARN`; 1–500 ký tự | `[optional]` khi không có WARN |

---

## 4. Responses

| No. | Status Code | Description | Example response | Note |
|---|---|---|---|---|
| 1 | 200 | Phát hành thành công | <pre>{<br>  "plan_id": 2031,<br>  "delivery_date": "2026-12-08",<br>  "version_no": 3,<br>  "status": "published",<br>  "rule_version_id": 3,<br>  "published_by": "0b6f1a52-3c1e-4f7a-9d2e-5a8b7c6d4e31",<br>  "published_at": "2026-12-07T18:31:05+09:00",<br>  "edit_reason": "Thêm ORD-2033 (Tsubaki 鶴見) theo yêu cầu khách lúc 17:50.",<br>  "superseded_plan_id": 2027,<br>  "warnings": [<br>    { "rule_code": "R_DAILY_BINDING", "driver_id": 21, "actual_value": 820, "limit_value": 780, "message_id": "M_41" }<br>  ],<br>  "notified_driver_ids": [12, 7]<br>}</pre> | `superseded_plan_id` = `null` khi phát hành lần đầu. `warnings` = các WARN đã được phát hành kèm `warning_ack_reason`. `notified_driver_ids` = tài xế có tuyến thêm/bớt/đổi điểm dừng hoặc giờ so với bản cũ (lần đầu: mọi tài xế có tuyến) |
| 2 | 400 | Thiếu lý do bắt buộc / sai định dạng | <pre>{<br>  "error": {<br>    "code": "INVALID",<br>    "message_id": "M_01",<br>    "details": { "field": "edit_reason" }<br>  }<br>}</pre> | `field` = `edit_reason` hoặc `warning_ack_reason` (`M_01` rỗng, `M_03` quá 500 ký tự) hoặc `expected_updated_at` (`M_02`). Trường hợp thiếu `warning_ack_reason` mà kiểm tra lại mới phát sinh WARN: `details.warnings[]` liệt kê WARN để client hiện lại hộp thoại |
| 3 | 401 | Chưa đăng nhập / phiên hết hạn | <pre>{<br>  "error": { "code": "UNAUTHENTICATED", "message_id": "M_04" }<br>}</pre> | |
| 4 | 403 | Vai trò không phải `DSP` hoặc CSRF sai | <pre>{<br>  "error": { "code": "FORBIDDEN", "message_id": "M_05" }<br>}</pre> | Không có quyền nào bỏ qua vi phạm cứng |
| 5 | 404 | Không có phương án | <pre>{<br>  "error": { "code": "NOT_FOUND", "message_id": "M_06" }<br>}</pre> | |
| 6 | 409 | Còn vi phạm cứng giờ lái / khung giờ / khoang nhiệt | <pre>{<br>  "error": {<br>    "code": "BLOCKED",<br>    "reason": "BR_DRIVER_CONTINUOUS",<br>    "message_id": "M_40",<br>    "details": {<br>      "hard_count": 1,<br>      "violations": [<br>        {<br>          "rule_code": "R_CONTINUOUS",<br>          "severity": "HARD",<br>          "route_id": 5402,<br>          "driver_id": 7,<br>          "period_from": "2026-12-08T07:10:00+09:00",<br>          "period_to": "2026-12-08T12:20:00+09:00",<br>          "actual_value": 250,<br>          "limit_value": 240,<br>          "message_id": "M_40"<br>        }<br>      ]<br>    }<br>  }<br>}</pre> | `reason`/`message_id` = của vi phạm cứng đầu tiên (theo `period_from`). Ánh xạ: `R_CONTINUOUS`→`BR_DRIVER_CONTINUOUS`/`M_40` · `R_DAILY_BINDING`→`BR_DRIVER_DAILY_BINDING`/`M_41` · `R_REST`→`BR_DRIVER_REST`/`M_42` · `R_DRIVING_2DAY`→`BR_DRIVER_DRIVING_2DAY`/`M_43` · `R_DRIVING_2WEEK`→`BR_DRIVER_DRIVING_2WEEK`/`M_44` · `R_MONTHLY_BINDING`→`BR_DRIVER_MONTHLY_BINDING`/`M_45` · `BR_TIME_WINDOW`/`M_47` · `BR_COMPARTMENT_BAND`/`M_48`. `route_violations` của plan đã được cập nhật theo lần kiểm tra này (transaction kiểm tra được commit riêng, phát hành thì không) |
| 7 | 409 | Có tuyến ước tính quá 24h (F3) | <pre>{<br>  "error": {<br>    "code": "BLOCKED",<br>    "reason": "BR_ROUTE_ESTIMATE_OVER_24H",<br>    "message_id": "M_46",<br>    "details": { "route_id": 5405, "vehicle_id": 5, "actual_value": 1490, "limit_value": 1440 }<br>  }<br>}</pre> | Ưu tiên trả lỗi này trước các vi phạm cứng khác |
| 8 | 409 | Dữ liệu đã đổi | <pre>{<br>  "error": {<br>    "code": "STALE",<br>    "message_id": "M_07",<br>    "details": { "current_updated_at": "2026-12-07T18:24:03.551+09:00", "latest_published_version_no": 4 }<br>  }<br>}</pre> | Một trong: `expected_updated_at` lệch (vừa có chỉnh tay khác); `status ≠ ready` (đang tối ưu lại, đã phát hành, đã superseded); đã có bản phát hành `version_no` **lớn hơn** plan này cho cùng ngày |
| 9 | 500 | Lỗi không lường trước (gồm: không có phiên bản quy tắc hiệu lực) | <pre>{<br>  "error": { "code": "INTERNAL", "message_id": "M_08", "details": { "correlation_id": "c-20261207-183105-91bc" } }<br>}</pre> | Không phát hành khi chưa kiểm được |

> - Định dạng lỗi, mã, `reason`: [`_common/error-codes.md`](../../../_common/error-codes.md). Cách tính từng quy tắc: [VALIDATE_DRIVER_HOURS_TECH](../../../delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md).

---

## 5. Other Notes

- **Thứ tự xử lý (một transaction, mức cô lập READ COMMITTED + khoá hàng):**
  1. `SELECT … FROM route_plans WHERE plan_id = $1 FOR UPDATE`; khoá advisory theo `delivery_date` (chặn 2 bản cùng ngày phát hành song song).
  2. Kiểm `status = ready`, `updated_at = expected_updated_at`, không có bản published `version_no` lớn hơn → nếu không, `409 STALE`.
  3. Chọn lại `rule_version_id` hiệu lực tại `delivery_date`; chạy `DriverHoursValidator.validate(planId, PUBLISH)` → ghi lại `route_violations`.
  4. Có `R_ESTIMATE_24H` → `409 BLOCKED BR_ROUTE_ESTIMATE_OVER_24H`; còn `HARD` khác → `409 BLOCKED` (mục 4 dòng 6). Kết quả kiểm tra được giữ (commit phần `route_violations`) để màn hình hiện đúng lý do; trạng thái plan không đổi.
  5. Có `WARN` mà thiếu `warning_ack_reason`, hoặc ngày đã có bản published mà thiếu `edit_reason` → `400 INVALID`.
  6. Bản published cũ (nếu có) → `superseded`; plan này → `published`, ghi `published_by`, `published_at`, `rule_version_id`, `edit_reason`.
  7. Ghi `audit_events` (`route_plan.publish`): plan, bản bị thay, `rule_version_id`, số HARD/WARN, `warning_ack_reason`, `edit_reason`.
  8. Sau commit: phát sự kiện `route_plan.published` (WebSocket/Web Push) cho `notified_driver_ids` — bất đồng bộ, lỗi gửi không làm hỏng phát hành; tài xế vẫn nhận bản mới khi `DLV-5` tự làm mới (5 phút).
- **Bất biến sau phát hành (DR-ROUTE-01):** plan `published` không bị sửa tại chỗ. Chỉnh tay trên bản đã phát hành (DLV-3) tạo plan mới `version_no + 1` rồi phát hành lại qua API này với `edit_reason`.
- **Tài xế đã bắt đầu ca theo bản cũ:** vẫn cho phát hành; validator dùng `SHIFT_START` thực tế cho ca đang chạy (VALIDATE_DRIVER_HOURS §4.2 bước 5). Tài xế thấy banner bản mới trên `DRIVER_SCHEDULE`.
- **Sự cố bất khả kháng (F8)** không ảnh hưởng quyết định phát hành và không xoá vi phạm.
- **`warning_ack_reason` chưa có cột riêng** trong `route_plans` — v0.1 lưu trong `audit_events` (Q1).
- **Câu hỏi mở / TBD:**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | Thêm cột `route_plans.warning_ack_reason` (hoặc bảng xác nhận theo từng vi phạm) thay vì chỉ lưu ở `audit_events`? | DB designer | 2026-12-13 | open |
| Q2 | Có cần người phát hành khác người lập phương án (tách người lập / người duyệt như A1) không? Yêu cầu hiện tại không nói | BrSE | 2026-12-20 | open |
| Q3 | Có cần chặn phát hành lại khi tài xế đã kết thúc ca của ngày đó (tuyến đã chạy xong) không? | BrSE | 2026-12-20 | open |
| Q4 | `COLDCHAIN_DB.md` §4.30 hiện **không có** `route_plans.updated_at` — API cần cột này (hoặc một cột `revision`) cho khoá lạc quan `expected_updated_at` | DB designer | 2026-12-13 | open |
