# ADR-007 — Xác thực OIDC qua Cognito, RBAC 8 vai trò kiểm ở API, không dùng RLS

| | |
|---|---|
| Trạng thái | Đề xuất (Proposed) — chờ Tech Lead / khách xác nhận |
| Ngày | 2026-12-06 |
| Người viết | AI draft (Claude) — chờ review |
| Liên quan | COLDCHAIN_DESIGN §7, LOGIN_SPEC |

## Bối cảnh

RFP A1: SSO OIDC với IdP công ty, MFA cho vai trò đặc quyền, 8 vai trò, tách người lập / duyệt, máy dùng chung khoá phiên. Prototype dùng email/mật khẩu Supabase và RLS; review LAB-2 phát hiện RLS `using (true)` + cho tự đăng ký làm lộ dữ liệu.

## Quyết định

- Đăng nhập OIDC (PKCE) qua Cognito tới IdP công ty; MFA cho ADM, QA, DSP. Không tự đăng ký; người dùng phải có trong `users` + `user_roles` do ADM cấp.
- Session cookie HttpOnly; WS máy dùng chung khoá sau 5 phút; tài xế dùng thiết bị đăng ký.
- **Kiểm quyền ở NestJS** (guard vai trò + điều kiện nghiệp vụ). DB không mở ra ngoài nên không cần RLS; app user DB quyền tối thiểu.

## Phương án đã cân nhắc

| Phương án | Ưu | Nhược | Kết luận |
|---|---|---|---|
| Email/mật khẩu riêng (như prototype) | Không phụ thuộc IdP | Trái RFP; thêm việc quản lý mật khẩu | Loại |
| RLS trong PostgreSQL | Chặn ở tầng dữ liệu | Logic quyền chia đôi; dễ sai như LAB-2 | Loại |
| OIDC + RBAC ở API | Đúng RFP, một nơi kiểm quyền | Phụ thuộc IdP khách (Q&A #11) | **Chọn** |

## Hệ quả

- Cần khách trả lời Q&A #11 (IdP nào, tài xế / thời vụ có tài khoản không). Phương án dự phòng: Cognito user pool riêng cho tài xế.
- Test bắt buộc: mọi endpoint trả 401 khi chưa đăng nhập, 403 khi sai vai trò.
