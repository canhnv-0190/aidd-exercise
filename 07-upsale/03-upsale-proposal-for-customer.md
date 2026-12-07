# Đề xuất mở rộng hệ thống quản lý kho lạnh — Giai đoạn 2

> Gửi: Khách hàng A (tên đã lược bỏ) · Phiên bản nháp 2026-12-06 · Chi phí đã lược bỏ; quy mô ghi theo cỡ và thời gian.

## 1. Bối cảnh

Giai đoạn 1 đã đưa vào vận hành các nghiệp vụ lõi sau:
- kiểm hàng nhập / xuất theo 3 dải nhiệt, phân bổ FEFO;
- chặn 日付逆転 theo lịch sử giao từng khách;
- sổ HACCP, cảnh báo nhiệt từ file logger;
- lập tuyến có ràng buộc giờ lái 2024.

Sau go-live, còn 5 điểm mà hệ thống hiện tại chưa giải quyết hết:

1. **Xe chờ ở bến.** Quy định mới (改正物流効率化法, hiệu lực từ 04/2025) yêu cầu chủ hàng và kho cùng nỗ lực giảm thời gian chờ và bốc xếp. Chủ hàng của quý công ty sẽ cần số liệu này.
2. **Nhiệt độ chỉ biết sau mỗi ca.** File logger được nhập theo ca, nên khi máy lạnh trục trặc ban đêm thì sáng hôm sau mới phát hiện.
3. **Giờ lái và nhiệt trên xe ghi tay hoặc chỉ đo lúc xuất.** Số liệu tuân thủ phụ thuộc vào việc tài xế bấm đúng giờ. Lúc xe đang đi, không có bằng chứng nhiệt độ.
4. **Chủ hàng hỏi qua điện thoại.** Câu hỏi về tồn kho, hạn dùng, POD đều phải nhờ nhân viên tra cứu.
5. **Rủi ro an ninh mạng tăng theo mức kết nối.** Ngành logistics đã có tiền lệ: năm 2023 một cảng lớn ở Nhật dừng bốc dỡ container khoảng 2–3 ngày vì ransomware. Mở rộng thiết bị kết nối và cho người ngoài công ty đăng nhập sẽ làm tăng thêm rủi ro này.

## 2. Các gói đề xuất

### P1. Đặt lịch xe đến bến + số liệu thời gian chờ

- **Làm gì:**
  - Nhà cung cấp và nhà xe đặt khung giờ nhập / xuất trên web, mở rộng từ lịch hẹn nhập đã có.
  - Hệ thống ghi giờ xe đến, giờ bắt đầu và kết thúc bốc xếp.
  - Tự lập báo cáo thời gian chờ theo từng chủ hàng.
- **Giá trị:**
  - Giảm xe dồn giờ cao điểm.
  - Có số liệu để cùng chủ hàng giảm thời gian chờ, mục tiêu theo hướng dẫn nhà nước là ≤ 2 giờ (nỗ lực ≤ 1 giờ).
  - Tăng vị thế khi chủ hàng lựa chọn kho.
- **KPI:** thời gian chờ trung bình / xe; tỷ lệ xe đến đúng khung giờ.
- **Quy mô:** M · khoảng 8–10 tuần.

### P2. Giám sát nhiệt trực tiếp + cảnh báo sớm hỏng máy lạnh

- **Làm gì:**
  - Datalogger gửi dữ liệu mỗi 1–5 phút thay cho file CSV theo ca.
  - Vượt ngưỡng thì cảnh báo ngay qua email / điện thoại.
  - Dao động bất thường (nhiệt tăng dần, rã đông kéo dài) thì cảnh báo trước khi vượt ngưỡng.
- **Giá trị:**
  - Phát hiện sự cố ban đêm trong vài phút thay vì vài giờ, tránh hủy cả khu hàng.
  - Sổ HACCP đầy đủ hơn mà không phải nhập tay.
- **Bảo mật (bắt buộc trong gói):** mỗi logger có chứng thư riêng; thu hồi được ngay khi mất hoặc hỏng; dữ liệu không đến từ thiết bị đã đăng ký thì bị từ chối.
- **KPI:** thời gian từ lúc vượt ngưỡng đến lúc có người xử lý; số lô phải cách ly vì sự cố nhiệt.
- **Quy mô:** M · khoảng 6–8 tuần, chưa gồm thời gian chọn thiết bị. Cần khảo sát loại logger đang dùng.

### P3. Nối thiết bị デジタコ + ghi nhiệt trên xe khi giao

- **Làm gì:**
  - Lấy giờ lái, giờ nghỉ thực tế từ デジタコ thay cho tài xế bấm tay.
  - Gắn logger trên khoang xe; lưu đường nhiệt cả chuyến vào phiếu giao.
- **Giá trị:**
  - Báo cáo giờ lái dựa trên số liệu thiết bị, đáng tin hơn khi bị kiểm tra.
  - Có bằng chứng nhiệt cả chuyến khi khách khiếu nại.
- **Bảo mật (bắt buộc trong gói):** như P2, áp cho thiết bị trên xe. Dữ liệu từ xe được ký trước khi gửi để không bị sửa trên đường truyền.
- **KPI:** tỷ lệ chuyến có đủ dữ liệu giờ lái và nhiệt; số giờ nhập tay tiết kiệm được mỗi tháng.
- **Quy mô:** M · khoảng 6–8 tuần, phụ thuộc hãng thiết bị đang lắp trên xe.

### P4. Cổng thông tin cho chủ hàng + bảng hàng cận hạn

- **Làm gì:**
  - Chủ hàng đăng nhập và tự xem tồn, hạn dùng, lịch sử nhiệt, POD, tải chứng từ.
  - Bảng cận hạn tính theo khung hạn giao (1/3, 1/2) của từng hợp đồng.
  - Báo trước cho chủ hàng các lô sắp quá khung để họ chủ động xử lý.
- **Giá trị:**
  - Giảm cuộc gọi hỏi tồn.
  - Giảm hàng quá khung hạn phải trả về hoặc hủy, đóng góp vào mục tiêu giảm lãng phí thực phẩm của chủ hàng.
- **Bảo mật (bắt buộc trong gói):** mỗi chủ hàng chỉ thấy hàng của mình, được kiểm ở cả tầng database chứ không chỉ ở màn hình; đăng nhập có MFA; nhật ký truy cập; kiểm thử xâm nhập trước khi mở cổng.
- **KPI:** số cuộc gọi hỏi tồn / tháng; số lô quá khung hạn / tháng.
- **Quy mô:** M · khoảng 6–8 tuần.

### P5. Quét mã GS1-128 trên máy cầm tay

- **Làm gì:**
  - Quét một lần nhãn chuẩn GS1-128 để đọc mã hàng, số lô, hạn dùng khi kiểm nhập / xuất, thay cho gõ tay.
  - Giai đoạn sau: đọc hạn dùng bằng camera cho hàng không có mã chuẩn.
- **Giá trị:**
  - Giảm sai số lô và hạn dùng ngay từ đầu vào. Đây là dữ liệu quyết định việc chặn 日付逆転 và khung hạn.
  - Kiểm hàng nhanh hơn trong kho lạnh, nơi đeo găng gõ phím rất khó.
- **KPI:** thời gian kiểm một dòng hàng; số lỗi nhập lô / hạn phải sửa.
- **Quy mô:** S · khoảng 3–4 tuần.

### P6. Đánh giá và tăng cường bảo mật

- **Làm gì:**
  - Đánh giá lỗ hổng toàn hệ thống mỗi năm và kiểm thử xâm nhập trước mỗi lần mở kết nối mới (thiết bị, cổng chủ hàng).
  - Sao lưu dạng không sửa, không xoá được (immutable), tách khỏi tài khoản vận hành; diễn tập khôi phục từ bản sao lưu.
  - Giám sát đăng nhập bất thường: đăng nhập từ nơi lạ, thử mật khẩu nhiều lần, tải dữ liệu hàng loạt.
- **Giá trị:**
  - Nếu bị ransomware vẫn khôi phục được, không phải trả tiền chuộc, kho không phải dừng nhiều ngày.
  - Có bằng chứng bảo mật để trả lời khi chủ hàng đánh giá nhà cung cấp.
- **KPI:** số lỗ hổng mức cao còn mở; thời gian khôi phục thực tế trong lần diễn tập; thời gian phát hiện đăng nhập bất thường.
- **Quy mô:** S · khoảng 3–4 tuần cho lần đánh giá đầu và sao lưu; giám sát và đánh giá lại theo năm.

### Gói đi kèm: vận hành định kỳ

Bộ test tự động cho các quy tắc nghiệp vụ, điều chỉnh quy tắc theo mùa, đội trực sự cố. Hợp đồng theo tháng.

## 3. Lộ trình đề xuất

| Đợt | Gói | Lý do thứ tự |
|---|---|---|
| Đợt 1 (quý 1) | P6, P5, P2 | P6 đánh giá và sao lưu làm trước, trước khi thêm bất kỳ thiết bị nào. P5 nhỏ, cho kết quả nhanh. P2 giảm rủi ro mất hàng lớn nhất |
| Đợt 2 (quý 2) | P1, P3 | Cùng phục vụ tuân thủ logistics; cần khảo sát nhà xe và thiết bị trước |
| Đợt 3 (quý 3) | P4 | Dùng dữ liệu nhiệt (P2) và thời gian chờ (P1) để cổng chủ hàng có nhiều thông tin hơn. Chỉ mở cổng sau khi qua kiểm thử xâm nhập (P6) |

## 4. Đề nghị bước tiếp theo

1. Workshop 2 giờ để chọn thứ tự ưu tiên, xác nhận loại logger và デジタコ đang dùng.
2. Đo số liệu nền (baseline) 1 tháng: thời gian chờ, số cuộc gọi hỏi tồn, lỗi nhập lô.
3. Báo giá chi tiết và kế hoạch cho đợt 1 sau workshop.

## 5. Điều kiện và giả định

- Thiết bị (logger, máy cầm tay, デジタコ) do quý công ty mua hoặc thuê; chúng tôi hỗ trợ chọn loại có kết nối được.
- Thông tin quy định trong tài liệu này là tóm tắt tham khảo, cần bộ phận pháp chế của quý công ty xác nhận.
- Mục tiêu KPI sẽ chốt sau khi có baseline.
