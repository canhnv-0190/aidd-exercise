# LAB-2 — Phạm vi prototype Product B (chuỗi kho lạnh)

> Đầu vào: function list LAB-1 (`../../01-estimate/02-function-list/function-list.md`, 50 chức năng) và RFP v2.0
> (`../../01-estimate/01-requirements-input/product-b-rfp-ja-v2.0-rc4.pdf`). Mã nguồn: `../02-source/product-b-prototype/`.

## 1. Mục tiêu

Chạy thật trên trình duyệt phần nghiệp vụ lõi và rủi ro nhất của đề: **nhận hàng đúng nhiệt, xuất hàng đúng hạn,
không giao lô có hạn cũ hơn lô đã giao cho cùng khách (日付逆転), cảnh báo nhiệt từ file logger**.
Stack cố định: Next.js (App Router, API route), Supabase (Postgres + Auth), deploy Vercel.

## 2. Giả thuyết cần kiểm chứng

| # | Giả thuyết | Tiêu chí đạt |
|---|---|---|
| H1 | Thứ tự loại lô khi phân bổ (消費期限 → cách ly → khung hạn → 日付逆転 → FEFO) cài được rõ ràng và giải thích được cho người dùng | Màn phân bổ hiện từng lô bị loại kèm lý do; ca CUS-003 / CHI-002 (R-06) bị chặn |
| H2 | Phân bổ không bị trùng khi 2 người xác nhận cùng lúc | Hàm Postgres khóa dòng; lần thứ hai báo hết tồn |
| H3 | Kiểm hàng nhập chặn được nhiệt ngoài dải, thiếu mã gạo / bò | Nhiệt ngoài dải → lô vào trạng thái cách ly; mã bò khác 10 chữ số → không cho lưu |
| H4 | Import CSV logger + đánh giá ngưỡng đủ nhanh để hàng đợi cảnh báo dùng được | File mẫu vài trăm dòng import < 3 giây, cảnh báo hiện thời hạn review 15 phút |

## 3. Màn hình / tính năng sẽ dựng

| Màn hình | Chức năng LAB-1 | Đọc / ghi Supabase |
|---|---|---|
| Đăng nhập | A1 (đăng nhập, vai trò) | Supabase Auth, bảng `profiles` |
| Tổng quan | G1 (rút gọn) | đọc: tồn theo dải, lô cách ly, cảnh báo chưa review, đơn chờ |
| Kiểm hàng nhập | B1, B2, B3, C4 | đọc lịch hẹn; ghi `lots`, `inbound_checks`; nhiệt ngoài dải → lô `quarantine` |
| Tồn kho | C1, C4 | đọc `lots`; QA đổi trạng thái `quarantine → available / scrapped` (ghi `lot_events`) |
| Đơn xuất & phân bổ | D1, D2, D3, D4, C3, A10 | đọc đơn, lô, hợp đồng, lịch sử; **cảnh báo 日付逆転**; ghi phân bổ (hàm `allocate_order`) |
| Kiểm hàng xuất | D6 | quét lô + seal + nhiệt xe; sai lô / nhiệt ngoài dải → chặn; đạt → ghi `shipment_history` (hàm `dispatch_order`) |
| Cảnh báo nhiệt | E1, E4 | upload CSV logger → ghi `temperature_readings`, `alarms`; review cảnh báo |
| Lịch sử giao | D3 | đọc `shipment_history` theo khách × SKU |

Vai trò demo: Quản lý kho (WM), Nhân viên kho (WS), Chất lượng (QA). Chỉ QA được giải phóng / hủy lô cách ly và review cảnh báo.

## 4. Ngoài phạm vi so với LAB-1 và lý do

| Chức năng LAB-1 | Lý do để ngoài |
|---|---|
| A1 phần SSO / MFA (OIDC) | Lab chỉ cần chặn người lạ; dùng email + mật khẩu Supabase Auth. Làm thật cần IdP của khách (Entra ID…) |
| A2, A3–A7, A9 quản lý & duyệt master | Không phải rủi ro; master đổ sẵn bằng seed (12 SKU, 5 khách theo R-02, R-04) |
| A8 nhập master CSV, H1 ERP SFTP | Tích hợp ngoài; đơn xuất đổ sẵn |
| B4 gợi ý vị trí, C2 kiểm kê mù | Nghiệp vụ phụ, không nằm trong giả thuyết |
| D5 picking, D7 khiếu nại | D5 gộp vào kiểm hàng xuất; D7 không thuộc luồng chính |
| E2, E3, E5, E7–E10 (thiết bị, biểu đồ, sổ HACCP, hồ sơ sai lệch, thu hồi) | Khối lượng lớn, logic là quy trình duyệt; để giai đoạn thiết kế |
| E6, G3, G4 truy xuất, audit, xuất bằng chứng | `lot_events` ghi lại thay đổi trạng thái, nhưng chưa có màn tra cứu |
| F1–F9 lập lịch, tối ưu tuyến, POD offline | Rủi ro cao nhưng là PoC riêng (OR-Tools, PWA offline) theo kế hoạch tuần 3–5 |
| G1 đủ 12 báo cáo | Chỉ làm màn tổng quan rút gọn |

## 5. Phần mock và nếu làm thật thì cần gì

| Phần mock | Làm thật cần |
|---|---|
| Dữ liệu: SKU, khách, hợp đồng, lô, lịch sử giao, đơn xuất (seed theo fixture RFP, ngày tính tương đối so với ngày seed) | Chuyển đổi dữ liệu cũ theo S4-01 (profiling, lineage, 2 rehearsal) |
| Đăng nhập email + mật khẩu | OIDC với IdP công ty, MFA cho vai trò đặc quyền, xác thực thiết bị tài xế |
| Đơn xuất đổ sẵn | Batch CSV qua SFTP từ ERP (IF-ERP-01) |
| File CSV logger tải lên tay | Lịch upload theo ca từ datalogger, lưu hash file, xử lý trùng file (IF-LOG-01) |
| Quét mã = gõ mã lô vào ô nhập | Camera / máy quét cầm tay (ZXing hoặc SDK máy quét) |
| Cảnh báo chỉ hiện trên màn hình | Gửi email qua mail relay công ty, leo thang khi quá 15 phút |
| Quy tắc khung hạn 1/3, 1/2 tính theo ngày sản xuất – hạn | Cấu hình có phiên bản theo hợp đồng, BrSE xác nhận với khách |
| Không có hồ sơ sai lệch: lô cách ly giải phóng bằng 1 nút | Quy trình điều tra → khắc phục → quyết định có lý do và tệp đính kèm (FR-TEMP-04) |
