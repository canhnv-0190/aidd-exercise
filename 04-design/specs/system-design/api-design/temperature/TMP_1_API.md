---
id: SPEC-TMP-003
title: API upload CSV datalogger
type: system
subtype: api-design
api_id: TMP-1
endpoint: /api/v1/logger-uploads
method: POST
media_type: multipart/form-data
feature: temperature
screen_id: [ALARM_QUEUE]
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-TMP-001, SPEC-TMP-002, E1, E4, IF-LOG-01]
---

# TMP-1 — POST /api/v1/logger-uploads

> Biểu mẫu: **BM-2-901-52 v01** — API Design · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | Khởi tạo; thay `POST /api/alarms/import` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. 内容 / Description

Nhận một file CSV datalogger (E1, IF-LOG-01), kiểm hình thức, băm SHA-256 để từ chối file đã import, lưu file gốc lên S3 và xếp job nền phân tích + đánh giá ngưỡng + gộp cảnh báo. Gọi từ màn hình `ALARM_QUEUE` (nút "Import CSV"). API chờ job tối đa 20 giây: xong thì trả kết quả đầy đủ (`201`), chưa xong thì trả `202` và job tiếp tục chạy. Xử lý chi tiết: [`IMPORT_LOGGER_FILE_TECH.md`](../../../temperature/technical-design/IMPORT_LOGGER_FILE_TECH.md).

**Xác thực:** Session cookie HttpOnly (sau OIDC) + header CSRF theo quy ước chung. Vai trò: `QA`, `WM`.

---

## 3. Request Params

| No. | Param Type | Key | Data Type | Values | Description | Note |
|---|---|---|---|---|---|---|
| 1 | Form Parameters | `file` | file | `logger-chilled-excursion.csv` | CSV UTF-8 (có/không BOM, LF hoặc CRLF), đuôi `.csv`, 1 byte – 10 MB. Dòng 1 đúng `device_id,recorded_at,value_c`. `recorded_at`: ISO 8601 có offset/`Z`, hoặc giờ địa phương không offset (`YYYY-MM-DD HH:mm[:ss]`, `YYYY/MM/DD HH:mm[:ss]`) hiểu theo múi giờ của thiết bị. `value_c`: số, dấu `.` thập phân | |

---

## 4. Responses

Định dạng lỗi theo [`_common/error-codes.md`](../../../_common/error-codes.md).

| No. | Status Code | Description | Example response | Note |
|---|---|---|---|---|
| 1 | 201 | Import xong trong thời gian chờ | <pre>{<br>  "upload_id": 118,<br>  "file_name": "logger-frozen-normal-with-bad-rows.csv",<br>  "file_hash": "9b0e…(64 hex)",<br>  "status": "done",<br>  "rows_total": 9,<br>  "rows_accepted": 6,<br>  "rows_duplicate": 0,<br>  "rows_rejected": 3,<br>  "rejected_rows": [<br>    { "line": 8, "code": "UNKNOWN_DEVICE", "reason": "Thiết bị không đăng ký: DL-F09" },<br>    { "line": 9, "code": "BAD_TIMESTAMP", "reason": "Thời điểm không hợp lệ: 2026-13-40T99:00:00Z" },<br>    { "line": 10, "code": "BAD_VALUE", "reason": "Nhiệt độ không phải số: N/A" }<br>  ],<br>  "alarms_created": 0,<br>  "alarms_extended": 0,<br>  "message_id": "M_37"<br>}</pre> | `line` tính cả dòng tiêu đề (= dòng 1). `rows_duplicate`: bản ghi hợp lệ đã có trong DB (file tải chồng) — bỏ qua, không phải lỗi. `rejected_rows` trả tối đa 500 phần tử. Client hiển thị M_37 với `{rows}` = `rows_accepted`, `{rejected}` = `rows_rejected` |
| 2 | 202 | Đã nhận, đang xử lý nền | <pre>{<br>  "upload_id": 119,<br>  "file_name": "dl-c01-2026-12-06.csv",<br>  "status": "processing"<br>}</pre> | `status` = `queued` · `processing`. Client đọc kết quả qua `TMP-4`; cảnh báo xuất hiện ở `TMP-2` khi job xong |
| 3 | 400 | File sai hình thức | <pre>{<br>  "error": {<br>    "code": "INVALID",<br>    "reason": null,<br>    "message_id": "M_02",<br>    "details": { "field": "header", "expected_header": "device_id,recorded_at,value_c" }<br>  }<br>}</pre> | `details.field`: `file` (thiếu / rỗng → M_01; quá 10 MB → M_03; sai đuôi → M_02) · `encoding` (không phải UTF-8 → M_02) · `header` (M_02). Không tạo bản ghi |
| 4 | 401 | Chưa đăng nhập / phiên hết hạn | <pre>{<br>  "error": { "code": "UNAUTHENTICATED", "reason": null, "message_id": "M_04", "details": {} }<br>}</pre> | |
| 5 | 403 | Vai trò không phải QA / WM | <pre>{<br>  "error": { "code": "FORBIDDEN", "reason": null, "message_id": "M_05", "details": {} }<br>}</pre> | |
| 6 | 409 | File đã import (trùng SHA-256) | <pre>{<br>  "error": {<br>    "code": "DUPLICATE",<br>    "reason": null,<br>    "message_id": "M_36",<br>    "details": { "upload_id": 117, "uploaded_at": "2026-12-06T09:12:04+09:00" }<br>  }<br>}</pre> | Không ghi S3, không tạo bản ghi. Áp dụng cả khi hai người upload cùng file cùng lúc |
| 7 | 500 | Lỗi không lường trước (S3, DB) | <pre>{<br>  "error": { "code": "INTERNAL", "reason": null, "message_id": "M_08", "details": { "correlation_id": "4f2e9a01-77bc" } }<br>}</pre> | Không tạo bản ghi `logger_uploads` |

---

## 5. Other Notes

- **Tác dụng phụ:** S3 object `logger-uploads/{yyyy}/{mm}/{file_hash}.csv`; `logger_uploads` (`queued` → `processing` → `done` / `failed`); `audit_events`. Job nền ghi `temperature_readings`, `alarms` (xem TECH §4.5).
- **Idempotent:** file trùng hash → 409, không ghi gì. Bản ghi trùng (`device_id`, `recorded_at`) giữa các file khác hash → bỏ qua ở mức bản ghi.
- **Không có giới hạn tần suất riêng**; giới hạn kích thước 10 MB ở tầng ứng dụng (Multer) và ALB.
- **Khác prototype LAB-2:** prototype phân tích đồng bộ trong route Next.js, trả `{alarms, readings, rejected[]}`; bản này xếp job nền, trả thêm `rows_duplicate`, `alarms_extended`, mã lý do từng dòng.
- **Câu hỏi mở / TBD:**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | Ca `202` không có API đọc lại kết quả upload (danh sách dòng bị loại) — đề xuất `GET /api/v1/logger-uploads/{id}` trong `api-list.md` → **Đã giải quyết:** `TMP-4` | Tech Lead | 2026-12-13 | resolved |
| Q2 | Có cần nhận Shift_JIS (file xuất từ phần mềm logger Nhật)? | BrSE → khách | 2026-12-13 | open |
| Q3 | Mã lý do từng dòng (`code`) chưa có trong `error-codes.md` → **Đã giải quyết:** `error-codes.md` §4 | Tech Lead | 2026-12-13 | resolved |
