# LAB-3 — Danh sách ý tưởng upsale (bản dài, chưa lọc)

> Sản phẩm: Product B — hệ thống quản lý chuỗi kho lạnh 3 dải nhiệt (LAB-1, LAB-2). Tên khách hàng và chi phí đã lược bỏ;
> gọi khách là **Khách hàng A** (doanh nghiệp logistics kho lạnh quy mô vừa, 30–50 nhân viên).
> Giả định bối cảnh upsale: gói cơ bản 50 chức năng (`01-estimate/02-function-list/function-list.md`) đã bàn giao và đang chạy.

## Cách sinh danh sách

AI (Claude Code) đọc 5 nguồn rồi sinh ý tưởng theo từng góc nhìn. Mỗi ý tưởng ghi rõ sinh ra từ góc nào để truy lại được.

| Mã góc | Góc nhìn | Nguồn đọc |
|---|---|---|
| G1 | Phần RFP để ngoài gói cơ bản, mục "Nice to have" | `input_one_time_and_options.py` (OPTIONS), function list |
| G2 | Phần prototype LAB-2 đang mock, phần làm thật mới lộ ra | `02-prototype/.../README.md` mục mock, scope LAB-2 mục 4–5 |
| G3 | Nỗi đau nghiệp vụ của khách: HACCP, vấn đề logistics 2024, hàng hủy, thiếu người | requirement, `qa.md`, `non-function-list.md` |
| G4 | Vận hành sau go-live: ổn định, mở rộng, chi phí bảo trì | NFR, kiến trúc dự kiến (AWS Tokyo) |
| G5 | Xu hướng thị trường / quy định Nhật quanh logistics lạnh | kiến thức chung của AI — **phải kiểm lại**, xem file review |

Phân loại: **T (technical)** = nâng chất lượng kỹ thuật của hệ thống (hạ tầng, bảo mật, tích hợp, thiết bị, tự động hoá).
**B (business)** = tính năng hoặc dịch vụ mới tạo giá trị kinh doanh cho khách (giảm chi phí, tăng doanh thu, tuân thủ, phục vụ chủ hàng).

## Technical — 15 ý tưởng

| # | Ý tưởng | Góc | Mô tả ngắn |
|---|---|---|---|
| T1 | Kết nối datalogger / IoT trực tiếp | G1, G2 | Thay import CSV bằng luồng dữ liệu nhiệt gửi mỗi 1–5 phút; cảnh báo vượt nhiệt gần thời gian thực |
| T2 | Tự động upload file logger theo lịch | G2 | Bước đệm rẻ hơn T1: agent nhỏ trên PC kho tự đẩy file CSV mỗi ca, không cần thay thiết bị |
| T3 | Quét mã GS1-128 trên máy cầm tay | G2, G3 | Đọc một lần ra mã hàng + lô + hạn dùng từ nhãn chuẩn; bỏ gõ tay khi kiểm nhập / xuất |
| T4 | Đọc hạn dùng trên nhãn bằng camera (OCR) | G3, G5 | Cho hàng không có mã vạch chuẩn; AI đề xuất, người xác nhận |
| T5 | Giám sát vận hành (observability) | G4 | Log tập trung, cảnh báo lỗi job SFTP / tối ưu tuyến, dashboard SLA |
| T6 | Bảo mật nâng cao | G4 | Kiểm thử xâm nhập định kỳ, quét lỗ hổng phụ thuộc, mở rộng MFA |
| T7 | Sao lưu và khôi phục thảm họa khác vùng | G4 | Bản sao Tokyo → Osaka, diễn tập khôi phục định kỳ |
| T8 | API / EDI chuẩn ngành bán lẻ thay SFTP CSV | G1, G3 | Nhận đơn trực tiếp từ chuỗi bán lẻ theo chuẩn EDI ngành (流通BMS), bớt khâu trung gian ERP |
| T9 | Mở rộng nhiều kho | G4 | Một hệ thống quản lý nhiều kho / chi nhánh, tồn liên kho, chuyển kho |
| T10 | Test tự động đầu-cuối + CI/CD | G2, G4 | Giảm chi phí và rủi ro mỗi lần sửa quy tắc (日付逆転, khung hạn) |
| T11 | Tái tối ưu tuyến theo thời gian thực | G3 | Khi tắc đường / sự cố, tính lại phần tuyến còn lại vẫn giữ ràng buộc giờ lái |
| T12 | Kho dữ liệu phân tích tách khỏi DB vận hành | G4 | Báo cáo nặng không làm chậm màn hình kho |
| T13 | Chế độ offline cho thiết bị trong kho | G2 | Sóng yếu trong kho đông lạnh: quét vẫn chạy, đồng bộ khi có mạng |
| T14 | Dấu thời gian chống sửa cho hồ sơ HACCP | G3, G5 | Ký thời gian (timestamp) cho bản xuất bằng chứng để tăng giá trị pháp lý |
| T15 | Gói vận hành / bảo trì định kỳ | G4 | Đội trực, cập nhật bảo mật, điều chỉnh quy tắc theo mùa |

## Business — 18 ý tưởng

| # | Ý tưởng | Góc | Mô tả ngắn |
|---|---|---|---|
| B1 | Dự báo nhu cầu, đề xuất bổ sung tồn | G1 | Option RFP; giảm tồn thừa và hàng hủy |
| B2 | Quản lý hàng cận hạn, giảm hủy | G3, G5 | Bảng cận hạn theo khung hạn từng khách, gợi ý xuất ưu tiên / chuyển kênh trước khi quá khung |
| B3 | Cổng thông tin cho chủ hàng | G3 | Chủ hàng tự xem tồn, hạn, lịch sử nhiệt, POD, tải chứng từ; bớt gọi điện hỏi |
| B4 | Đặt lịch xe đến bến nhập / xuất | G3, G5 | Xe nhà cung cấp và xe giao đặt giờ trước; giảm thời gian chờ ở kho |
| B5 | Báo cáo thời gian chờ, bốc xếp cho chủ hàng | G3, G5 | Số liệu để chủ hàng và kho cùng giảm thời gian chờ theo quy định mới |
| B6 | Tính phí lưu kho tự động | G3 | Tính theo pallet-ngày, dải nhiệt, phí nhập / xuất; xuất dữ liệu hoá đơn |
| B7 | Đối soát cước vận chuyển | G3 | Cước theo tuyến, phụ phí chờ, phụ phí nhiệt độ; đối chiếu với nhà xe thuê ngoài |
| B8 | Quản lý năng suất lao động kho | G3 | Năng suất theo người / ca, phân ca theo dự báo khối lượng |
| B9 | Cảnh báo sớm hỏng máy lạnh từ dữ liệu nhiệt | G3, G4 | Phát hiện dao động bất thường trước khi vượt ngưỡng; tránh mất cả kho hàng |
| B10 | Theo dõi điện năng kho lạnh | G3 | Điện là chi phí lớn của kho lạnh; đo theo khu, gợi ý giờ chạy |
| B11 | Bộ hồ sơ HACCP theo mẫu cơ quan kiểm tra | G3 | Xuất sẵn theo biểu mẫu khi bị thanh tra |
| B12 | Truy xuất mở rộng + QR cho người tiêu dùng | G3, G5 | Thêm hải sản, rau; QR trên bao bì cho chuỗi bán lẻ dùng |
| B13 | Tự động gửi thông báo thu hồi đến chuỗi bán lẻ | G3 | Gửi thẳng tới hệ thống khách sau khi duyệt |
| B14 | Giao hàng chung (ghép chuyến với doanh nghiệp khác) | G3, G5 | Ghép hàng cùng tuyến để tăng tải, giảm số chuyến |
| B15 | Trợ lý AI hỏi đáp quy trình cho nhân viên | G3 | Hỏi "lô này xử lý thế nào", tra quy trình HACCP, đa ngôn ngữ |
| B16 | Giao diện thêm ngôn ngữ cho lao động nước ngoài | G3 | Thêm ngôn ngữ ngoài Nhật / Việt (vd. Indonesia, Myanmar) |
| B17 | Tính phát thải CO2 vận chuyển cho chủ hàng | G5 | Số liệu phát thải theo chuyến cho báo cáo môi trường của chủ hàng |
| B18 | Chấm công tài xế nối với tính lương | G3 | Dùng dữ liệu giờ lái F2 để tính lương, tăng ca |

**Vòng 1: 33 ý tưởng — 15 technical, 18 business.**

## Bổ sung sau review

| # | Ý tưởng | Loại | Bổ sung ở | Mô tả ngắn |
|---|---|---|---|---|
| T16 | Nối thiết bị デジタコ | T | Phản biện vòng 1 | Lấy giờ lái, giờ nghỉ thực tế từ thiết bị thay cho bấm tay (F2) |
| T17 | Ghi nhiệt trên xe khi giao | T | Phản biện vòng 1 | Logger khoang xe; base chỉ đo nhiệt lúc xuất (D6) |
| T18 | In nhãn lô / pallet / vị trí | T | Phản biện vòng 1 | Lỗ hổng của base, không phải upsale |
| B19 | 点呼 / kiểm tra cồn / 乗務記録 | B | Phản biện vòng 1 | Hồ sơ an toàn tài xế trước mỗi chuyến |
| T19 | Bảo mật thiết bị IoT | T | Review vòng 2 (bảo mật) | Chứng thư riêng từng logger / デジタコ, thu hồi khi mất, chặn dữ liệu giả |
| T20 | Sao lưu chống ransomware | T | Review vòng 2 (bảo mật) | Bản sao lưu không sửa / không xoá được (immutable), diễn tập khôi phục |
| T21 | Giám sát đăng nhập bất thường | T | Review vòng 2 (bảo mật) | Phát hiện đăng nhập lạ, nhất là khi mở cổng cho người ngoài công ty |

**Tổng sau 2 vòng review: 40 ý tưởng — 18 technical, 22 business** (theo phân loại cuối, xem file review).
Review và chọn lọc: `02-upsale-idea-review-and-selection.md`.
