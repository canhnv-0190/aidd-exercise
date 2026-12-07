# PREMISE — Tiền đề của bộ thiết kế LAB-4

> Ghi lại những quyết định bổ sung sau LAB-1 (estimate, 50 chức năng) và LAB-2 (prototype chạy thật) để làm nền cho bộ spec này.
> Nguồn: `01-estimate/02-function-list/` (LAB-1), `02-prototype/` (LAB-2), `07-upsale/` (LAB-3).

## 1. Chốt một hướng đi

LAB-1 đưa ra một stack chính, mỗi hạng mục kèm một phương án thay thế: Vue/Nuxt, React Native, Spring/Laravel, SQS + Lambda,
dịch vụ tối ưu tuyến thương mại, Timestream, GCP, CDK. LAB-2 dựng prototype trên Vercel + Supabase cho nhanh.
Bộ thiết kế này **chốt một hướng duy nhất**:

- **Stack chính của LAB-1:** Next.js (web + PWA), NestJS modular monolith, dịch vụ tối ưu tuyến Python + OR-Tools, PostgreSQL 16 trên RDS, Redis, S3.
- **Hạ tầng:** AWS Tokyo (ECS Fargate, Terraform). Đăng nhập OIDC qua Cognito tới IdP của khách (ADR-001, ADR-007).
- **Bỏ hẳn các phương án thay thế.** Prototype Vercel + Supabase chỉ dùng để kiểm chứng; code chính không kế thừa nền tảng đó.
- **Một điểm đổi so với LAB-1, rút ra từ LAB-2:** quy tắc nghiệp vụ lõi đặt trong service NestJS, chạy trong transaction có khoá dòng. Database chỉ giữ ràng buộc làm lớp chặn cuối, **không** giữ logic trong hàm SQL như prototype (ADR-002). Lý do: hàm SQL khó test và khó review. Review LAB-2 cũng đã bắt được lỗi bỏ qua quy tắc khi gọi thẳng hàm.

## 2. Thêm, bớt, đổi so với LAB-1

| Loại | Nội dung | Lý do |
|---|---|---|
| **Đổi** | D2: một dòng đơn được tách ra nhiều lô (bảng `order_line_allocations`). Prototype chỉ cho 1 lô / dòng | FEFO thực tế thường không đủ một lô cho cả dòng |
| **Đổi** | Ngoại lệ 日付逆転 (D4) thành thực thể riêng, có người đề xuất ≠ người duyệt | LAB-1 chỉ ghi "ngoại lệ cần duyệt", chưa có chỗ lưu |
| **Đổi** | Ngưỡng nhiệt và quy tắc giờ lái lưu dạng dữ liệu có phiên bản theo ngày hiệu lực; mọi giao dịch lưu id phiên bản đã dùng (ADR-004) | Prototype để ngưỡng cố định trong 1 bảng |
| **Đổi** | Kiểm 日付逆転 ở **cả hai** thời điểm: phân bổ và kiểm xuất | Lịch sử giao có thể đổi giữa hai thời điểm |
| **Bỏ khỏi NFR** | "Cảm biến gửi 1–5 phút, cảnh báo ≤ 2 phút" trong `non-function-list.md` | Mâu thuẫn với RFP IF-LOG-01 (chỉ upload CSV). Lỗi này phát hiện ở LAB-3. Kết nối IoT giữ là option (ADR-005) |
| **Thêm** | Validator giờ lái độc lập với bộ tối ưu tuyến; vi phạm cứng thì chặn phát hành (ADR-006) | LAB-1 chỉ ghi "chèn điểm nghỉ" trong solver; không tin được kết quả heuristic cho việc tuân thủ |
| **Ghi nhận, chưa thêm** | Chức năng in nhãn lô / pallet / vị trí | LAB-3 phát hiện gói cơ bản thiếu chức năng này mà quét mã lại cần nhãn. Chuyển PM xử lý như change request, không tự thêm vào phạm vi |

Không bỏ chức năng nào trong 50 chức năng LAB-1. Bộ spec chi tiết lần này chỉ phủ các **màn hình cốt lõi** (mục 3). Các chức
năng còn lại được phủ ở mức kiến trúc trong `COLDCHAIN_DESIGN.md`, đặc tả chi tiết ở vòng sau.

## 3. Phạm vi spec chi tiết lần này

| Feature | Màn hình | Lý do chọn |
|---|---|---|
| auth, dashboard | LOGIN, DASHBOARD | Cửa vào, phân quyền 8 vai trò |
| inbound | INBOUND_CHECK | Ngưỡng 3 dải nhiệt, cách ly, truy xuất gạo / bò |
| inventory | INVENTORY_LIST, LOT_DETAIL | Trạng thái lô, QA cách ly / giải phóng |
| outbound | ORDER_ALLOCATION, OUTBOUND_DISPATCH | 消費期限, khung hạn, 日付逆転, FEFO — rủi ro nghiệp vụ cao nhất |
| temperature | ALARM_QUEUE | HACCP, review cảnh báo ≤ 15 phút |
| delivery-scheduling | ROUTE_PLANNING, DRIVER_SCHEDULE | Ràng buộc giờ lái 2024. Prototype chưa làm, đây là thiết kế mới |

Chưa có spec chi tiết (vẫn trong phạm vi dự án):
- Quản lý và duyệt master (A2–A9);
- Kiểm kê (C2), picking (D5), khiếu nại (D7);
- Sổ HACCP, hồ sơ sai lệch, thu hồi (E5, E7–E10);
- Biểu đồ nhiệt (E3);
- Sự cố bất khả kháng và POD offline (F8, F9);
- 12 báo cáo, audit, xuất bằng chứng (G1, G3, G4);
- Tích hợp ERP (H1): đã có ở mức kiến trúc (EV1, EV2).

## 4. Giả định đặt thêm cho các câu hỏi Q&A còn mở

Các câu hỏi trong `01-estimate/02-function-list/qa.md` đều còn **Open**. Để thiết kế được, bộ spec đặt giả định dưới đây.
Mỗi giả định ghi lại ở mục "Câu hỏi mở" của tài liệu bị ảnh hưởng, để sửa khi khách trả lời.

| Q&A | Giả định |
|---|---|
| #1 Ngưỡng nhiệt | Dùng ngưỡng RFP: 常温 15–25°C, 冷蔵 0–5°C, 冷凍 ≤ -18°C, tính cả biên. Đổi được bằng phiên bản mới, không cần sửa code |
| #2 Khung hạn theo khách | Có. Lưu quy tắc theo hợp đồng khách × SKU (`ONE_THIRD` / `ONE_HALF` / `LABEL_DATE_ONLY`). Hợp đồng chưa có quy tắc → không phân bổ |
| #3 日付逆転 so theo gì | Theo **khách × SKU** (khớp ca R-06 của RFP). Nếu khách chọn điểm giao × SKU, chỉ thêm `point_id` vào khoá so sánh |
| #4 Cảm biến nhiệt | Chưa kết nối trực tiếp; upload file CSV theo ca |
| #5 Thời gian lưu sổ HACCP | Đầu vào ghi 1 / 2 / 3 năm, lệch nhau. Thiết kế theo mức **dài nhất (3 năm)** cho tới khi khách chốt |
| #6 Đội xe | 10–30 xe / ngày, 1 kho xuất phát, xe có thể nhiều khoang nhiệt |
| #7 Nhận đơn | Chỉ qua file CSV trên SFTP từ ERP, không làm API / EDI với chuỗi bán lẻ |
| #8, #9 Dữ liệu cũ | Có chuyển đổi, gồm lịch sử giao 3 năm, để 日付逆転 có mốc so ngay ngày đầu. Khách × SKU chưa từng giao → cho phép lần đầu |
| #10 Giờ kết thúc ca trước go-live | DSP nhập tay ca gần nhất của từng tài xế khi go-live (nguồn `MANUAL` trong `driver_work_events`) |
| #11 Đăng nhập | IdP OIDC của khách, MFA cho ADM / QA / DSP. Tài xế và nhân viên thời vụ không có tài khoản công ty thì dùng tài khoản Cognito riêng do ADM cấp |

## 5. Giả định khác

- **Quy định giờ lái** theo 改善基準告示 sửa đổi, hiệu lực 2024-04-01. Các ngưỡng ghi ở `_common/spec-conventions.md` §3. Đây là bản tóm tắt của đội dự án; **phải được khách hoặc bộ phận pháp chế xác nhận** trước khi chốt validator.
- **Ngôn ngữ giao diện:** tiếng Nhật và tiếng Việt. Spec viết nhãn tiếng Việt; bản tiếng Nhật đi qua i18n.
- **Người dùng:** 30–50 người, tối đa 80 phiên đồng thời. Đơn vị là một công ty, không đa khách thuê.
- **Dữ liệu trong spec và wireframe:** lấy từ seed mock của prototype (khách hư cấu, SKU mẫu), không chứa dữ liệu thật.
- **Trạng thái tài liệu:** mọi spec đều là `draft` do AI viết, chờ BrSE / Tech Lead review. Cột Approve để trống vì khách chưa duyệt.
