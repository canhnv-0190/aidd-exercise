# Kho lạnh Yuki — Prototype LAB-2 (Product B)

Prototype chạy thật cho hệ thống quản lý kho lạnh thực phẩm. Khách hàng "Công ty CP Logistics Lạnh Yuki" là khách giả định.
**Toàn bộ dữ liệu là dữ liệu mẫu (mock)**, dựng từ fixture của RFP. Không có dữ liệu nghiệp vụ thật.

- **URL demo: https://product-b-prototype-nine.vercel.app** (mở lên là gặp trang đăng nhập)
- **Project Supabase:** https://supabase.com/dashboard/project/kpnfrtsmvmayzqvfrswi (database + Auth, region ap-southeast-2)
- Stack: Next.js 16 (App Router, API route) · Supabase (Postgres + Auth) · deploy Vercel
- Phạm vi và giả thuyết: [`../../01-scope-hypothesis/2026-12-05-lab2-prototype-scope.md`](../../01-scope-hypothesis/2026-12-05-lab2-prototype-scope.md)

## Tài khoản demo (cho giảng viên)

Phải đăng nhập mới vào được app. Người lạ mở URL sẽ bị chuyển về `/login`, còn API trả `401`.
**3 tài khoản này được giữ nguyên tới hết LAB-6** (không đổi mật khẩu, không xoá) để người review bài dùng được.

| Vai trò | Email | Mật khẩu | Được làm |
|---|---|---|---|
| Quản lý kho (WM) | `wm@demo.coldchain.local` | *(xem dưới bảng)* | Kiểm nhập, phân bổ đơn, kiểm xuất, import CSV nhiệt độ |
| Nhân viên kho (WS) | `ws@demo.coldchain.local` | *(xem dưới bảng)* | Kiểm nhập, kiểm xuất |
| Chất lượng (QA) | `qa@demo.coldchain.local` | *(xem dưới bảng)* | Cách ly / giải phóng / huỷ lô, import CSV, review cảnh báo nhiệt |

**Mật khẩu chung cho 3 tài khoản: `Bap020392!@#`**

Mật khẩu là giá trị `DEMO_PASSWORD` trong file env cục bộ, được gán cho 3 tài khoản khi chạy `npm run setup:db` (tối thiểu 12 ký tự). Đổi mật khẩu thì chạy lại `npm run setup:db` và sửa dòng trên cho khớp. Script không có mật khẩu mặc định và không in mật khẩu ra màn hình.

## Nếu app báo lỗi kết nối database

Supabase gói free **tự tạm dừng (pause) project sau khoảng 7 ngày không có truy cập**. Khi đó đăng nhập hoặc tải dữ liệu sẽ báo lỗi.
Cách xử lý: mở link project Supabase ở trên, bấm **Resume project**, chờ 1–2 phút rồi tải lại app. Dữ liệu và tài khoản demo vẫn còn nguyên.

## Kịch bản demo 5 phút

1. Đăng nhập **WM**, mở **Đơn xuất**, rồi mở **ORD-1001** (khách CUS-003, sữa chua CHI-002).
   Lô `LOT-CHI002-A` (hạn +13 ngày) bị chặn với nhãn **日付逆転**, vì lần trước khách đã nhận lô hạn +15.
   Hệ thống đề xuất `LOT-CHI002-B` (hạn +20) theo FEFO. Bấm **Xác nhận phân bổ**.
2. Mở **ORD-1003** (CUS-002, kem FRO-002): lô `LOT-FRO002-B` cũng bị chặn 日付逆転.
   Mở **ORD-1004** (CUS-003, CHI-004): khách chưa có thoả thuận 納品期限, nên không phân bổ được.
3. Bấm **Kiểm xuất** cho ORD-1001. Quét nhầm `LOT-CHI002-A` thì bị từ chối. Nhiệt xe 8°C cũng bị từ chối.
   Nhập đúng lô, nhiệt 3°C, số seal thì xuất được. Vào **Lịch sử giao hàng**: mốc hạn của CUS-003 × CHI-002 giờ là +20.
4. Mở **Kiểm hàng nhập**, chọn `IL-01-2` (CHI-002), nhập nhiệt 9°C: lô tự vào **cách ly**.
   Thử `IL-02-1` (bò): mã cá thể phải đủ 10 chữ số.
5. Đăng xuất, đăng nhập **QA**. Ở **Tồn kho**, giải phóng hoặc huỷ lô đang cách ly (bắt buộc ghi lý do).
   Ở **Cảnh báo nhiệt độ**, import `logger-chilled-excursion.csv` (có link tải ngay trên màn hình): ra 2 cảnh báo đã gộp, hạn review 15 phút.
   Import lại cùng file thì bị từ chối (trùng hash). Review cảnh báo kèm nhận xét.

## Màn hình

| Màn | Đường dẫn | API |
|---|---|---|
| Đăng nhập | `/login` | `POST /api/auth/login`, `POST /api/auth/logout` |
| Tổng quan ca | `/` | `GET /api/dashboard` |
| Kiểm hàng nhập | `/inbound` | `GET /api/inbound/lines`, `GET/POST /api/inbound/checks` |
| Tồn kho, cách ly | `/inventory`, `/inventory/[lotId]` | `GET /api/inventory`, `GET /api/inventory/[lotId]`, `POST …/status` |
| Đơn xuất, phân bổ FEFO + 日付逆転 | `/orders`, `/orders/[orderId]` | `GET /api/orders`, `GET /api/orders/[id]`, `POST …/allocation` |
| Kiểm hàng xuất | `/outbound/[orderId]` | `POST /api/orders/[id]/dispatch` |
| Cảnh báo nhiệt + import CSV | `/alarms` | `GET /api/alarms`, `POST /api/alarms/import`, `POST /api/alarms/[id]/review` |
| Lịch sử giao hàng | `/history` | `GET /api/shipment-history` |

## Bảo mật: kiểm ở ba lớp

1. **`src/proxy.ts`** làm mới session Supabase và chuyển người chưa đăng nhập về `/login`. Lớp này chỉ chặn sớm cho trang.
2. **API route** nào cũng gọi `requireSignedInUser()`: kiểm session với Supabase Auth, rồi kiểm vai trò.
   Riêng phân bổ thì kiểm lại toàn bộ quy tắc trước khi ghi, và database cũng kiểm lại toàn bộ (kể cả 納品期限).
3. **Database:**
   - RLS: chỉ tài khoản nhân viên (có dòng trong `profiles`) mới đọc được bảng. Người tự đăng ký qua Supabase Auth đọc ra 0 dòng.
     Khách (`anon`) không có quyền đọc. Không ai ghi trực tiếp vào bảng.
   - Nên tắt luôn tự đăng ký: Supabase → Authentication → Sign In / Providers → bỏ chọn **Allow new users to sign up**.
   - Mọi thao tác ghi đi qua hàm `SECURITY DEFINER`. Hàm tự kiểm vai trò qua `auth.uid()` và kiểm lại quy tắc cứng: trạng thái lô, tồn, 消費期限, 日付逆転.
   - Hàm phân bổ khoá lô (`FOR UPDATE`), nên hai người không phân bổ trùng một lô.

Secret key (`sb_secret_…`) chỉ dùng trong script cài đặt chạy trên máy, không đưa lên Vercel.

## Chạy local

```bash
npm install
cp .env.example .env.local     # điền URL, publishable key, secret key, DB URL (+ mật khẩu DB), DEMO_PASSWORD
npm run setup:db               # tạo bảng, hàm, RLS, dữ liệu mẫu, 3 tài khoản demo (chạy lại được, sẽ nạp lại dữ liệu)
npm run dev                    # http://localhost:3000
```

Mở http://localhost:3000, đăng nhập bằng một trong 3 tài khoản demo. `npm run dev` tự đọc `.env.local`.
Chỉ cần `npm run setup:db` khi dựng database lần đầu hoặc muốn đưa dữ liệu mẫu về ban đầu.

Deploy Vercel: import repo, đặt Root Directory là `02-prototype/02-source/product-b-prototype`, rồi khai biến
`NEXT_PUBLIC_SUPABASE_URL` và `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`.

Dữ liệu mẫu dùng ngày tương đối (`current_date + n`), nên các ca demo vẫn đúng dù nạp vào ngày nào.
Sau khi demo, chạy lại `npm run setup:db` để về trạng thái ban đầu.

## Kiểm thử

| Lệnh | Kiểm gì |
|---|---|
| `npm test` | 20 test cho quy tắc phân bổ và bộ đọc CSV datalogger: 日付逆転, 消費期限, 納品期限 1/3 và 1/2, FEFO, gộp cảnh báo, dòng lỗi |
| `npm run test:sql` | 32 ca chạy SQL thật trên Postgres nhúng (PGlite), với lớp `auth` giả: chặn vai trò, 日付逆転, kiểm xuất, kiểm nhập, cách ly, import trùng, review, người tự đăng ký không đọc được dữ liệu, lô bị cách ly sau khi phân bổ không xuất được |
| `npm run typecheck`, `npm run build` | Kiểu dữ liệu và bản build production |

## Phần mock, và nếu làm thật thì cần gì

| Phần mock trong prototype | Nếu làm thật thì cần |
|---|---|
| Dữ liệu mẫu: 12 SKU, 5 khách, 4 NCC, lô, đơn, lịch sử giao (theo fixture RFP) | Migration từ hệ thống cũ (Excel / WMS hiện tại), làm sạch dữ liệu, đối soát số tồn |
| Datalogger nhiệt độ: upload file CSV bằng tay | Kết nối IoT/SFTP tự động theo lịch, xử lý mất kết nối, đồng bộ giờ thiết bị (option IoT ~30 MD) |
| Cảnh báo: chỉ hiện trong app, hạn review 15 phút | Thông báo mail/chat/điện thoại, leo thang khi quá hạn, ca trực |
| Quét mã: gõ tay mã lô | Máy quét cầm tay hoặc camera, chạy offline rồi đồng bộ, in nhãn |
| Đơn xuất nạp sẵn | Nhận đơn từ EDI / hệ thống khách, tách lô cho một dòng, giao một phần |
| Phân bổ: một lô cho mỗi dòng, quy tắc 納品期限 tính đơn giản theo ngày | Ghép nhiều lô, ngoại lệ theo khách, lịch nghỉ, quy tắc 年月表示 |
| Đăng nhập: email + mật khẩu Supabase, 3 vai trò | SSO/OIDC với IdP của khách, đủ 8 vai trò, nhật ký kiểm toán, khoá tài khoản |
| Không có điều phối xe, giới hạn giờ lái 2024, cổng khách hàng, báo cáo HACCP | Các chức năng này nằm ở estimate LAB-1, ngoài phạm vi prototype (xem tài liệu phạm vi) |
| Một môi trường Supabase free | 4 môi trường, sao lưu PITR, giám sát, thử tải |
