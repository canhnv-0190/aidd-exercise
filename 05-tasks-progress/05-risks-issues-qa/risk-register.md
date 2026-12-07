# Sổ rủi ro — Product B (cập nhật cuối Sprint 1, 26/02/2027, giả lập)

Mức = khả năng (1–3) × ảnh hưởng (1–3). ≥ 6: theo dõi hằng tuần với khách.

| ID | Rủi ro | Khả năng | Ảnh hưởng | Mức | Ảnh hưởng tới | Đối sách | Người theo dõi | Hạn | Trạng thái |
|---|---|---|---|---|---|---|---|---|---|
| R-01 | IdP / MFA của khách chưa sẵn sàng đủ (tenant test bàn giao trễ 4 ngày ở Sprint 1) | 2 | 3 | 6 | T-201, T-202, T-206 → mọi màn cần đăng nhập thật | Tiếp tục dùng IdP giả lập cho dev; xin tài khoản MFA test cho 3 vai trò ADM/QA/DSP trước 03/03 | PM | 03/03/2027 | Đang xảy ra |
| R-02 | Khách chưa chốt 起算日 tính block 2 tuần và danh sách tài xế có thỏa thuận lao động (310h / 3.400h) | 2 | 3 | 6 | T-908, T-909 (Sprint 3–4), golden case T-902 | Giả định 起算日 = ngày đầu tháng 4 hằng năm, cấu hình được; hỏi lại trong họp tuần 01/03; hạn trả lời 05/03 | BrSE | 05/03/2027 | Mở |
| R-03 | Sprint 4 nặng nhất: 240 giờ, trong đó 128 giờ là giờ lái 2024, chuỗi phụ thuộc dài T-905 → T-906/907/908 → T-912 → T-913 → T-914/T-917 | 3 | 3 | 9 | Mốc M3 code complete (16/04) | Kéo T-905 (dòng thời gian ca) và các quy tắc ngày sang đầu Sprint 3 như kế hoạch; PoC chèn điểm nghỉ OR-Tools (T-911) 1 ngày ở Sprint 2; T-916, T-918 (P2) sẵn sàng lùi sau M3 | Tech Lead | 12/03/2027 | Mở |
| R-04 | Tốc độ Sprint 1 theo SP là 45 / 64 (70%); nếu giữ tốc độ này, 228 SP còn lại cần ~5 sprint chuẩn, trong khi chỉ còn 3,5 | 2 | 3 | 6 | Mốc M3 | Chưa đủ dữ liệu (1 sprint, có blocker ngoài). Theo giờ đội đã làm 191 / 209 giờ (91%). Chốt lại sau Sprint 2; nếu vẫn < 55 SP thì đề xuất với khách lùi phần P2 hoặc thêm 1 BE | PM | 12/03/2027 | Mở |
| R-05 | Khoá / 日付逆転 khi phân bổ và xuất chạy song song (lỗi đã thấy ở bản thiết kế) | 2 | 3 | 6 | T-504, T-601, T-1002 | Tech Lead làm T-504; test tranh chấp bắt buộc (T-504-4, T-1002) trước khi Done | Tech Lead | 26/03/2027 | Mở |
| R-06 | Khoá API Google Maps / hạn mức phí chưa có | 1 | 2 | 2 | T-802 (Sprint 4) | Xin khách cấp key trước 15/03; dữ liệu giả lập ma trận cho dev | PM | 15/03/2027 | Mở |
| R-07 | Thiếu lịch sử giờ làm tài xế trước go-live để tính ràng buộc tháng / 2 tuần | 2 | 2 | 4 | T-909, T-904 (DLV-9 nhập tay) | Đã có DLV-9 cho DSP nhập tay; xin khách file mẫu giờ làm 1 tháng gần nhất | BrSE | 26/03/2027 | Mở |
| R-08 | Ngoại lệ 日付逆転 (OUT-6) có trong api-list nhưng chưa có spec chi tiết và chưa có issue (phát hiện khi đối chiếu api-list với backlog, 07/12/2026) | 2 | 2 | 4 | EP-05; go-live (thiếu thì mọi ca 日付逆転 bị chặn cứng) | Báo khách như change request; nếu đồng ý thì viết spec ở Sprint 2 | PM + BrSE | 01/03/2027 | Mở |
| R-09 | Chưa chốt nguồn giờ lái thực tế (デジタコ / GPS hay sự kiện ca trên PWA) — issue #79 | 2 | 2 | 4 | T-904, T-907, T-908 (Sprint 3) | Làm theo giả định dùng sự kiện ca (PREMISE A-02); デジタコ là change request | BrSE | 05/03/2027 | Mở |
