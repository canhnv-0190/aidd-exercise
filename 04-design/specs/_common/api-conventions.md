# Quy ước API chung — Product B

> File dùng chung mà template BM-2-901-52 trỏ tới (`_common/api-conventions.md`). Tạo cho LAB-4 sau khi các agent viết spec báo thiếu.
> API Design từng endpoint chỉ ghi phần riêng; phần dưới đây áp dụng cho mọi endpoint `/api/v1`.

| Mục | Quy ước |
|---|---|
| Base path | `/api/v1`, JSON UTF-8. Upload file / ảnh: `multipart/form-data` (phần `payload` là JSON) |
| Xác thực | Session cookie HttpOnly sau OIDC (AUTH-1/2). Chưa có phiên → 401 `UNAUTHENTICATED` |
| Phân quyền | Guard vai trò ở NestJS theo cột "Vai trò được gọi" của [api-list.md](./api-list.md); sai vai trò → 403 `FORBIDDEN` |
| CSRF | Thao tác ghi (POST / PATCH / DELETE) bắt buộc header `X-CSRF-Token` khớp cookie phiên |
| Idempotency | Thao tác ghi tạo dữ liệu nghiệp vụ (INB-2, INV-3, OUT-3, OUT-4, OUT-7, TMP-1, TMP-3, DLV-1, DLV-4, DLV-6) bắt buộc header `Idempotency-Key` (UUID). Cùng key + cùng nội dung → trả lại kết quả cũ (200); cùng key + khác nội dung → 409 `DUPLICATE`. Lưu key 24h ở Redis, kèm ràng buộc unique ở bảng nghiệp vụ làm lớp chặn cuối |
| Phát hiện dữ liệu cũ | Request ghi gửi kèm giá trị đã thấy (`expected_qty_available`, `expected_status`, `version_no`); lệch → 409 `STALE` |
| Lỗi | Một dạng duy nhất: `{ "error": { "code", "reason", "message_id", "details" } }` theo [error-codes.md](./error-codes.md) §1. **Không** dùng mảng `errors[]` như ví dụ trong template |
| Lỗi validate nhiều trường | `code = INVALID`, `details.fields = [{ "field", "message_id" }]` |
| Phân trang | `page` (từ 1), `page_size` (mặc định 50, tối đa 200); response có `total` |
| Thời gian | ISO-8601 có múi giờ (`2026-12-06T09:30:00+09:00`); ngày thuần `YYYY-MM-DD` |
| Số | Nhiệt độ số thập phân 1 chữ số; số lượng là số (không phải chuỗi) |
| Correlation ID | Response có header `X-Correlation-Id`; lỗi 5xx hiển thị mã này cho người dùng |
| Audit | Mọi thao tác ghi ghi `audit_events` (actor, action, entity, before / after, correlation_id) |
| Giới hạn tần suất | 60 request / phút / người dùng cho thao tác ghi; vượt → 429 (dùng M_08) |
