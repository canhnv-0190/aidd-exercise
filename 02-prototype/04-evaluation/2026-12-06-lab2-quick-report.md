# Quick Report LAB-2 — Làm việc với AI (Product B, kho lạnh Yuki)

## 1. Công cụ và skill đã dùng

| Công cụ / skill | Dùng vào việc |
|---|---|
| Claude Code (model Opus) trong VS Code | Viết toàn bộ code, SQL, test, tài liệu; chạy lệnh build/test/deploy |
| Takumi kit `tkm:takumi` (full path) | Quy trình làm prototype: chốt phạm vi → code → test → review → deploy, có cổng kiểm bằng chứng trước khi deploy |
| `tkm:estimate`, `tkm:bidding-proposal` | LAB-1: function list, estimate, proposal deck (đầu vào để chốt phạm vi LAB-2) |
| Agent reviewer độc lập (3 vòng) | Review bảo mật trước deploy, review lại sau khi sửa, review cuối ra kết luận SEALED |
| Vitest, PGlite (Postgres nhúng), script smoke test | Test quy tắc nghiệp vụ, chạy SQL thật có giả lập quyền Supabase, test đầu-cuối trên app đang chạy và trên URL production |
| Supabase, Vercel CLI | Database + đăng nhập; deploy production |

## 2. Chỗ AI sinh sai, cách phát hiện và cách sửa

| # | AI sinh sai | Phát hiện bằng | Sửa |
|---|---|---|---|
| 1 | Chính sách RLS `using (true)`: Supabase mặc định cho tự đăng ký, nên người lạ tự tạo tài khoản là đọc được toàn bộ dữ liệu qua API Supabase | Agent review độc lập | Chỉ tài khoản có trong `profiles` mới đọc được (`app_is_staff()`), thu hồi quyền ghi; thêm test; tắt tự đăng ký trên Supabase |
| 2 | Lô đã phân bổ rồi bị QA cách ly vẫn kiểm xuất được (lỗi an toàn thực phẩm) | Agent review | Hàm xuất kho kiểm lại trạng thái lô và khoá dòng; thêm test đỏ trước khi sửa |
| 3 | Gọi thẳng hàm phân bổ bỏ qua được quy tắc 納品期限, chấp nhận dòng trùng và danh sách rỗng (đơn bị kẹt) | Agent review + review lại | Đưa toàn bộ quy tắc vào database; thêm 5 test |
| 4 | Script cài đặt có mật khẩu demo mặc định viết cứng trong code | Agent review | Bắt buộc đặt `DEMO_PASSWORD`, không in ra màn hình |
| 5 | Dữ liệu mẫu: lịch sử giao trỏ nhầm lô (hạn không khớp), ca demo 日付逆転 sai nghĩa | Tự rà dữ liệu khi viết test | Thêm lô lịch sử riêng, sửa hạn cho khớp |
| 6 | Code theo kiểu Next.js cũ: build lỗi (hook URL ngoài Suspense), nối chuỗi trong `select` của Supabase làm mất kiểu dữ liệu, gọi setState trong effect | `next build`, typecheck, lint | Bọc Suspense, viết lại câu select, đổi cách nạp dữ liệu |
| 7 | Hướng dẫn điền `.env.local` thiếu: mật khẩu có ký tự `#` bị cắt (coi là ghi chú), dùng nhầm chuỗi Transaction pooler | Script kiểm kết nối in độ dài mật khẩu và mã lỗi | Bọc giá trị trong ngoặc kép; script tự mã hoá mật khẩu DB; dùng Session pooler |

Bài học: không tin code AI chỉ vì nó chạy được. Lỗi nghiêm trọng (1–3) đều chạy "bình thường" trên giao diện, chỉ lộ ra khi có reviewer độc lập đọc kỹ quyền truy cập và test gọi thẳng database.

## 3. Kiểm chứng cuối

- Unit test 20/20, test SQL trên Postgres thật 32/32, typecheck, lint, build: đạt.
- Smoke test trên URL production 19/19: người lạ bị chặn, đăng nhập, 日付逆転, phân quyền, kiểm xuất.

## 4. Số giờ thực tế (gộp theo tuần, làm tròn 0.5h)

| Tuần | Việc chính | Giờ |
|---|---|---|
| Tuần 49 (30/11 – 06/12/2026) | LAB-1 estimate + proposal; LAB-2 chốt phạm vi, code, test, deploy | ___ h |

*(Điền số giờ thật của bạn — AI không đo được thời gian bạn bỏ ra.)*
