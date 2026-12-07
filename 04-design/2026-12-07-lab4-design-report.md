# Báo cáo LAB-4 — Bộ thiết kế chi tiết Product B (kho lạnh)

> Bài nộp: thư mục [`specs/`](./specs/). File này tóm tắt để báo cáo; chi tiết nằm trong từng tài liệu được dẫn link.
> Trạng thái: toàn bộ là **bản nháp AI**, chưa có người duyệt (ô Approve trống).

## 1. Kết quả nộp

| Yêu cầu đề bài | File | Nội dung chính |
|---|---|---|
| README | [`specs/README.md`](./specs/README.md) | Cây thư mục; tách rõ template kế thừa từ spec-standard công ty, tài liệu viết trên template đó, và file tạo mới; bảng truy vết ràng buộc khách → tài liệu |
| PREMISE | [`specs/PREMISE.md`](./specs/PREMISE.md) | Một hướng đi duy nhất; thêm / bớt / đổi so với LAB-1; phạm vi spec lần này; giả định cho 11 câu Q&A còn mở |
| Spec chi tiết theo spec-standard | các thư mục feature + `system-design/` | Xem mục 2 |
| AI-report | [`specs/AI-report.md`](./specs/AI-report.md) | Skill, cách viết prompt, cách review, vấn đề gặp, điểm mạnh / yếu |

## 2. Bộ thiết kế gồm những gì

| Loại | Số lượng | Template | Ghi chú |
|---|---|---|---|
| Wireframe | 10 màn + sơ đồ luồng màn | HTML | 20 PNG (bản sạch + bản có nhãn item) |
| Screen spec | 10 | BM-2-901-51 | Trường, validate, trạng thái, event, quyền theo vai trò |
| Technical design | 7 | BM-2-901-53 | Nhập hàng, đổi trạng thái lô, phân bổ, xuất hàng, import logger, kiểm giờ lái, tối ưu tuyến |
| API | 35 trong danh sách, 9 có API design chi tiết | BM-2-901-52 | Cộng quy ước API chung, bảng mã lỗi |
| DB | 36 bảng, 4 sơ đồ ER | BM-2-901-50 | Master, kho, nhiệt độ, lập tuyến |
| Kiến trúc | 1 system design + 8 ADR | System Design | Sơ đồ thành phần, luồng dữ liệu, NFR, AC |

**Phạm vi màn hình:** đăng nhập, dashboard, kiểm hàng nhập, tồn kho, chi tiết lô, phân bổ đơn xuất, kiểm hàng xuất, hàng đợi cảnh báo nhiệt, lập tuyến, lịch trình tài xế. Hai màn cuối là thiết kế mới, prototype LAB-2 chưa có.

## 3. Ràng buộc của khách được phản ánh thế nào

**3 dải nhiệt**
- Ngưỡng: 常温 15–25°C, 冷蔵 0–5°C, 冷凍 ≤ -18°C, tính cả biên.
- Lưu dạng dữ liệu có phiên bản theo ngày hiệu lực (ADR-004). Đổi ngưỡng không phải sửa code; giao dịch cũ vẫn tra được ngưỡng đã dùng lúc đó.
- Áp dụng ở: kiểm hàng nhập (ngoài dải → cách ly), vị trí cất, khoang xe khi xuất, cảnh báo từ logger.

**Giờ lái 2024 (改善基準告示)**
- Ràng buộc ngày 13h (tối đa 15h), nghỉ giữa ca 11h (tối thiểu 9h), lái liên tục 4h, TB 2 ngày 9h, TB 2 tuần 44h, ràng buộc tháng 284h / năm 3.300h. Đã đối chiếu trang MHLW.
- Validator độc lập với bộ tối ưu tuyến (ADR-006): vi phạm cứng chặn phát hành tuyến; vi phạm cảnh báo phải ghi lý do.
- Sự cố bất khả kháng: báo cáo hiện cả kết quả gốc lẫn kết quả đã loại trừ, không ghi đè.

**Quy tắc xuất hàng**
- Thứ tự loại lô: 消費期限 → dải nhiệt → cách ly → khung hạn 1/3, 1/2 → 日付逆転 → FEFO.
- 日付逆転 so với hạn lớn nhất đã giao cho khách × SKU, kiểm cả lúc phân bổ lẫn lúc xuất.
- Phân bổ và xuất khoá dòng theo một thứ tự chung để tránh tranh chấp.

## 4. Quyết định chính so với LAB-1

- Kiến trúc: Next.js + NestJS modular monolith + worker + optimizer Python, PostgreSQL, AWS Tokyo. Quy tắc nghiệp vụ nằm ở service, trong transaction có khoá dòng; DB giữ ràng buộc làm lớp chặn cuối.
- Một dòng đơn được phân bổ từ nhiều lô.
- Ngoại lệ 日付逆転 thành thực thể riêng, người đề xuất phải khác người duyệt.
- Bỏ NFR "cảm biến gửi 1–5 phút, cảnh báo ≤ 2 phút" vì mâu thuẫn với RFP (chỉ upload CSV).
- Hạn review cảnh báo nhiệt tính từ lúc import file + 15 phút, không phải từ lúc đo (vì CSV tải lên sau ca).
- Chức năng in nhãn: ghi nhận, chuyển PM như change request, không tự thêm vào phạm vi.

## 5. Cách dùng AI (tóm tắt — chi tiết ở AI-report)

1. **Viết hợp đồng chung trước:** quy ước spec, danh sách API, bảng mã lỗi. Mỗi ngưỡng chỉ ghi ở một chỗ.
2. **5 agent viết song song** theo feature; agent chỉ báo chỗ thiếu, không tự sửa file chung.
3. **Phiên chính gom chỗ thiếu**, bổ sung API, mã lỗi và cột DB.
4. **1 agent rà chéo độc lập** kiểm bằng script và đọc lại toàn bộ.
5. **Tự động phần cơ học:** chụp wireframe, xuất ER, sinh index.

**Lỗi đáng kể AI tự phát hiện và đã sửa**
- Hạn review cảnh báo tính từ lúc đo → mọi cảnh báo quá hạn ngay khi tạo.
- Xuất hàng khoá sai thứ tự và dùng key khoá khác với phân bổ → có thể lọt 日付逆転 khi chạy đồng thời.
- Huỷ lô xoá cứng phân bổ, trong khi DB thiết kế giải phóng mềm.
- 9 chỗ lệch tên cột với DB, 37 câu hỏi mở đã có câu trả lời, menu vai trò sai trên 4 wireframe.

## 6. Tự đánh giá

**Tự tin:** tham chiếu giữa các tài liệu nhất quán (kiểm bằng script); quy tắc nghiệp vụ và ngưỡng chỉ có một nguồn; đúng cấu trúc template công ty.

**Còn yếu / việc tiếp theo**
- Người duyệt chi tiết còn ít, chủ yếu AI kiểm AI → Tech Lead duyệt trước LAB-5, nhất là phần khoá dòng và 日付逆転.
- Chưa có xác nhận của khách; nhiều chỗ chạy trên giả định (Q&A #1–#11, cận hạn 7 ngày, lưu 3 năm).
- Cách tính TB giờ lái 2 ngày / 2 tuần chưa đối chiếu 解釈通達 基発1223第3号.
- Chưa có spec: lịch hẹn nhập (B1), nhập đơn (D1), quản lý logger (E2), quản trị quy tắc giờ lái (F1), màn duyệt ngoại lệ 日付逆転. Một số API chưa có nút trên màn hình.
- Xử lý đồng thời mới đúng trên giấy, cần test tranh chấp khi code.

## 7. Đầu vào cho LAB-5

Tách task theo 7 feature trong `specs/`; mỗi screen spec / technical design / API design là một đơn vị. Danh sách việc còn mở ở [`specs/README.md`](./specs/README.md) §5.
