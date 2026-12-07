# PREMISE — Thay đổi so với LAB-4

Bản LAB-4 làm gốc: [`04-design/specs/PREMISE.md`](04-design/specs/PREMISE.md), nộp ngày 07/12/2026. Các mục dưới đây chỉ ghi
những gì **khác** hoặc **mới đặt ra** khi break LAB-4 thành issue. Những gì LAB-4 đã chốt (stack, ADR-001…008, giả định Q&A #1–#11)
vẫn giữ nguyên.

## 1. Spec thêm / bỏ / sửa

| # | Spec | Thêm / Bỏ / Sửa | Trước → sau | Vì sao (nguồn) | Issue bị ảnh hưởng |
|---|---|---|---|---|---|
| S-01 | `VALIDATE_DRIVER_HOURS_TECH.md`, `spec-conventions.md` §3 | Thêm | Trước: một dòng giả định "ngưỡng phải được khách hoặc pháp chế xác nhận trước khi chốt validator" → sau: hai cổng xác nhận có hạn: spike đối chiếu 解釈通達 (Sprint 1) và bộ golden case có BrSE ký (Sprint 2), làm trước mọi quy tắc R_* | LAB-4 PREMISE §5 và `spec-conventions.md` dòng 80 ghi "cách tính trung bình 2 ngày / 2 tuần cần đối chiếu thêm 解釈通達 基発1223第3号". Không có cổng này thì quy tắc có thể code sai mà test vẫn xanh | #57 T-901, #58 T-902, chặn #61–#66 T-905…T-910 |
| S-02 | Màn quản trị quy tắc giờ lái (F1 của LAB-1) | Bỏ khỏi 4 sprint | Trước: LAB-1 có F1 gồm cả UI quản trị; LAB-4 không có spec màn này nhưng cũng không ghi là chưa làm → sau: ngưỡng R_* nạp bằng migration có phiên bản (ADR-004); đổi ngưỡng qua một bản phát hành, chưa có màn quản trị | LAB-4 PREMISE §3 không có màn quản trị quy tắc trong danh sách spec chi tiết lẫn danh sách "chưa có spec". Không có spec thì không break được | #59 T-903 |
| S-03 | `_common/api-list.md` OUT-6 (đề xuất / duyệt ngoại lệ 日付逆転) | Bỏ tạm | Trước: LAB-4 PREMISE §2 đổi "ngoại lệ 日付逆転 thành thực thể riêng, người đề xuất ≠ người duyệt" và api-list có OUT-6 → sau: chưa có issue trong 4 sprint; trong thời gian đó 日付逆転 luôn chặn cứng, không có đường ngoại lệ | OUT-6 chỉ là một dòng trong api-list: không có API design, không có màn hình, không có trong danh sách "chưa có spec" của LAB-4. Phát hiện khi đối chiếu api-list với backlog (`task-breakdown.md` mục 4) | #30 EP-05 (thiếu task); ghi rủi ro R-08 trong `progress-report.md` |

## 2. Giả định

| # | Giả định | Chỗ spec / RFP để ngỏ | Ảnh hưởng tới issue / estimate |
|---|---|---|---|
| A-01 | "1か月" là tháng dương lịch; năm 協定 bắt đầu 1/4; 起算日 của block 2 tuần là 1/4 hằng năm, cấu hình được trong phiên bản quy tắc | `VALIDATE_DRIVER_HOURS_TECH.md` Q4 (open) | #64 T-908, #65 T-909, #58 T-902. Khách trả lời khác thì chỉ đổi cấu hình và chạy lại golden case (khoảng +4 giờ). Đã hỏi khách: #78 Q-01 |
| A-02 | Bản đầu không tích hợp デジタコ / GPS; giờ lái thực tế lấy từ sự kiện ca tài xế bấm trên PWA (DLV-6), DSP nhập bù (DLV-9) | `VALIDATE_DRIVER_HOURS_TECH.md` Q1, `DRIVER_SCHEDULE_SPEC.md` Q1 (open) | #60 T-904, #63 T-907, #64 T-908. Nếu phải tích hợp デジタコ thì là change request, chưa nằm trong 931 giờ. Đã hỏi khách: #79 Q-02 |
| A-03 | Khi IdP test của khách chưa sẵn sàng, đội dùng IdP giả lập (user pool Cognito test) để code và test | ADR-007 giả định có tenant IdP test, không nêu ngày bàn giao | #11 T-201, #12 T-202, #16 T-206. Sprint 1 giả lập: tenant bàn giao trễ 4 ngày, 15 giờ việc chuyển sang Sprint 2 |
| A-04 | Khách cấp khoá API Google Maps trước Sprint 4; trong lúc chờ, dev dùng ma trận quãng đường giả lập | `OPTIMIZE_ROUTES_TECH.md`: dịch vụ bản đồ có bản quyền, không nói ai trả phí | #50 T-802 |
| A-05 | Một kho xuất phát | qa.md #6, `ROUTE_PLANNING_SPEC.md` Q3 (open) | #51 T-803. Nhiều kho thì mô hình VRP đổi (multi-depot), ước tính +8 đến +16 giờ |
| A-06 | Năng lực đội: 10 người, khoảng 230 giờ task mỗi sprint 2 tuần (phần còn lại cho họp, review, hỗ trợ) | RFP và LAB-4 không nêu; lấy từ lịch và đội của LAB-1 | Tải sprint: S1 212 giờ, S2 203, S3 212, S4 240 giờ (vượt năng lực, rủi ro R-03) |

## 3. Hướng đã chốt

| Vấn đề | Các phương án ở LAB-4 | Phương án chốt | Vì sao |
|---|---|---|---|
| Mốc so sánh 日付逆転 khi phân bổ | (a) chỉ lịch sử đã xuất `shipment_history`; (b) thêm cả phân bổ chưa xuất của cùng khách × SKU (`ALLOCATE_ORDER_TECH.md` Q2) | (a), giữ đúng spec; kiểm lại lần hai ở kiểm xuất (ADR-003) | (a) là cái spec đang viết và T-502 đã có điều kiện Done theo nó. (b) chặn sớm hơn nhưng cần khách đồng ý. Đã hỏi ở #80 Q-03; nếu chọn (b) thì thêm khoảng 7 giờ |
| Nguồn giờ lái thực tế | デジタコ / GPS, hoặc proxy từ tuyến kế hoạch và sự kiện ca (`VALIDATE_DRIVER_HOURS_TECH.md` Q1) | Sự kiện ca trên PWA + DSP nhập bù | Không cần tích hợp thiết bị trong 4 sprint; dữ liệu vẫn đủ cho mọi quy tắc R_* trừ năm (LAB-4 đã để năm ở v0.1) |
| Cách chia việc giờ lái | LAB-4 không nói (ADR-006 chỉ chốt có validator độc lập) | Epic riêng EP-09, mỗi quy tắc hoặc cặp quy tắc một task, dùng chung bộ golden case | Mỗi quy tắc có cửa sổ thời gian riêng; gộp lại thì task > 24 giờ, khó test và khó báo tiến độ riêng cho khách |
| Đăng nhập khi chưa có IdP khách | Chờ IdP khách, hoặc IdP giả lập | IdP giả lập cho dev, IdP thật cho test tích hợp | Không chặn các màn khác; đổi lại phải test lại phân quyền khi có IdP thật (đã thấy ở Sprint 1) |
