---
id: SPEC-TMP-004
title: API review cảnh báo nhiệt
type: system
subtype: api-design
api_id: TMP-3
endpoint: /api/v1/alarms/{alarmId}/reviews
method: POST
media_type: application/json
feature: temperature
screen_id: [ALARM_QUEUE]
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-TMP-001, SPEC-TMP-002, E4, E7]
---

# TMP-3 — POST /api/v1/alarms/{alarmId}/reviews

> Biểu mẫu: **BM-2-901-52 v01** — API Design · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | Khởi tạo; thay `POST /api/alarms/[alarmId]/review` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. 内容 / Description

QA ghi quyết định review lần đầu cho một cảnh báo nhiệt đang mở (E4): `NO_IMPACT`, `QUARANTINE_LOTS` hoặc `DEVIATION_CASE`, kèm ghi chú bắt buộc. Gọi từ modal review của `ALARM_QUEUE`. Thành công: thêm một dòng `alarm_reviews` (chỉ ghi thêm) và chuyển `alarms.status` sang `reviewed`. Quyết định **chỉ được ghi lại** — việc cách ly lô (`INV-3`) và hồ sơ sai lệch (E7) là thao tác riêng.

**Xác thực:** Session cookie HttpOnly (sau OIDC) + header CSRF theo quy ước chung. Vai trò: `QA`.

---

## 3. Request Params

| No. | Param Type | Key | Data Type | Values | Description | Note |
|---|---|---|---|---|---|---|
| 1 | Path Parameters | `alarmId` | Integer | `501` | `alarms.id` | |
| 2 | Body Parameters | `decision` | string | `QUARANTINE_LOTS` | `NO_IMPACT` · `QUARANTINE_LOTS` · `DEVIATION_CASE` | |
| 3 | Body Parameters | `note` | string | `Cửa kho C mở lâu khi nhập hàng sáng 12/05; cách ly 3 lô CHI tại C-01.` | Máy chủ `trim`; 1–1000 ký tự sau trim | |

---

## 4. Responses

Định dạng lỗi theo [`_common/error-codes.md`](../../../_common/error-codes.md).

| No. | Status Code | Description | Example response | Note |
|---|---|---|---|---|
| 1 | 201 | Đã ghi review | <pre>{<br>  "review_id": 77,<br>  "alarm_id": 501,<br>  "decision": "QUARANTINE_LOTS",<br>  "alarm_status": "reviewed",<br>  "reviewed_at": "2026-12-06T09:31:40+09:00",<br>  "reviewed_by": { "user_id": "u-qa-01", "name": "Suzuki" },<br>  "was_overdue": true<br>}</pre> | `was_overdue` = `reviewed_at > review_due_at` (để báo cáo tuân thủ 15 phút) |
| 2 | 400 | Thiếu / sai trường | <pre>{<br>  "error": {<br>    "code": "INVALID",<br>    "reason": null,<br>    "message_id": "M_01",<br>    "details": { "field": "note" }<br>  }<br>}</pre> | `note` rỗng sau trim → M_01; > 1000 → M_03; `decision` ngoài tập → M_02 |
| 3 | 401 | Chưa đăng nhập / phiên hết hạn | <pre>{<br>  "error": { "code": "UNAUTHENTICATED", "reason": null, "message_id": "M_04", "details": {} }<br>}</pre> | |
| 4 | 403 | Vai trò không phải QA | <pre>{<br>  "error": { "code": "FORBIDDEN", "reason": null, "message_id": "M_05", "details": {} }<br>}</pre> | WM xem hàng đợi nhưng không review |
| 5 | 404 | Không có cảnh báo | <pre>{<br>  "error": { "code": "NOT_FOUND", "reason": null, "message_id": "M_06", "details": {} }<br>}</pre> | |
| 6 | 409 | Cảnh báo đã được review (bởi người khác hoặc lần bấm trước) | <pre>{<br>  "error": {<br>    "code": "STALE",<br>    "reason": null,<br>    "message_id": "M_07",<br>    "details": { "alarm_status": "reviewed", "review_id": 76 }<br>  }<br>}</pre> | Không ghi thêm `alarm_reviews` — chống review hai lần |
| 7 | 500 | Lỗi không lường trước | <pre>{<br>  "error": { "code": "INTERNAL", "reason": null, "message_id": "M_08", "details": { "correlation_id": "a91c03d2-5e10" } }<br>}</pre> | Transaction rollback |

---

## 5. Other Notes

- **Xử lý phía máy chủ** (`AlarmReviewService`, một transaction; chưa tách BM-53 riêng vì chỉ một bước ghi):
  1. `SELECT … FROM alarms WHERE id = $1 FOR UPDATE` — không có → 404; `status ≠ 'open'` → 409 `STALE`. Khoá này tuần tự hoá với worker đang nối dài cảnh báo (`IMPORT_LOGGER_FILE_TECH.md` §4.5); cảnh báo đã review không bao giờ được nối dài — chuỗi ngoài dải tiếp theo tạo cảnh báo mới.
  2. `INSERT alarm_reviews (alarm_id, decision, note, reviewed_by, reviewed_at = now())`.
  3. `UPDATE alarms SET status = 'reviewed' WHERE id = $1`.
  4. `INSERT audit_events (action = 'TMP-3', entity = alarm_id, details = {decision})`; `COMMIT`.
- **Không hoàn tác:** `alarm_reviews` chỉ ghi thêm (spec-conventions §5); sửa quyết định = ghi review mới có người duyệt — chưa có trong phạm vi (Q2).
- **Review khi đã quá hạn vẫn được phép**; mail nhắc đã gửi không bị thu hồi.
- **Khác prototype LAB-2:** prototype chỉ nhận `note` và cập nhật thẳng cột `review_note` trên `alarms`; bản này thêm `decision` và tách bảng `alarm_reviews` bất biến.
- **Câu hỏi mở / TBD:**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | `QUARANTINE_LOTS` có cần API tự cách ly các lô đang ở khu của logger, hay QA cách ly từng lô qua `INV-3` (bản này)? | BrSE → khách | 2026-12-13 | open |
| Q2 | Có cần luồng sửa / review lại (review thứ hai có người duyệt)? | BrSE | 2026-12-13 | open |
| Q3 | `DEVIATION_CASE` có tự tạo hồ sơ E7 không? E7 chưa có spec trong LAB-4 | BrSE | 2026-12-13 | open |
