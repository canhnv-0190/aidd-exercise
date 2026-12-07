# Báo cáo tiến độ Sprint 1 — Hệ thống quản lý kho lạnh (Product B)

> Kỳ báo cáo: 15/02/2027 – 26/02/2027 · Ngày gửi: 26/02/2027 · Người gửi: PM
> **Dữ liệu sprint là giả lập** cho bài tập LAB-5. Backlog, ước lượng và board là thật: [GitHub Project](https://github.com/users/canhnv-0190/projects/1) · [backlog](../../01-backlog/product-backlog.md)

## 1. Tóm tắt

| Chỉ số | Kết quả |
|---|---|
| Đánh giá chung | 🟡 **Cần chú ý**: phần nhập hàng đạt mục tiêu; đăng nhập bằng IdP thật chưa xong do môi trường test của Quý công ty bàn giao trễ |
| Task hoàn thành | 13 / 17 (gồm 1 bug phát sinh) |
| Story point hoàn thành | 45 / 64 SP (70%) |
| Giờ đã làm / cam kết | 191 / 209 giờ (91%); còn 21 giờ chuyển sang Sprint 2 |
| Phạm vi thay đổi | +3 giờ: bug biên -18°C phát hiện khi test, đã sửa trong sprint |
| Mốc M3 (code complete 16/04) | Vẫn giữ, nhưng **rủi ro trễ ở Sprint 4** (mục 5) |

**Đã demo được:** kiểm hàng nhập trên điện thoại, hàng ngoài dải nhiệt tự chuyển cách ly, bao bì hỏng bị từ chối, thiếu nguồn gốc gạo / mã cá thể bò bị chặn. Dashboard hiển thị tồn theo 3 dải nhiệt.

## 2. Trạng thái task

| Trạng thái | Task |
|---|---|
| ✅ Done (13) | T-105 schema DB · T-106 phiên bản dải nhiệt · T-107 master xe / tài xế · T-108 worker · T-203 màn đăng nhập · T-204, T-205 dashboard · T-301, T-302, T-303 kiểm hàng nhập · T-305 bug -18°C · T-901 spike luật giờ lái · T-903 phiên bản quy tắc giờ lái |
| 🔵 In Progress (3) | T-201 đăng nhập OIDC (còn 6h: ghép IdP thật + MFA) · T-202 phân quyền (còn 4h: test ma trận 403 với phiên thật) · T-304 test nhập hàng (còn 6h: 9 / 22 case) |
| 🔴 Blocked (1) | T-206 test đăng nhập / dashboard (còn 5h): chờ đăng nhập IdP thật |

## 3. Burndown

![Burndown Sprint 1](../../03-sprints/sprint-01/sprint-01-burndown.svg)

| Ngày | 15/02 | 16/02 | 17/02 | 18/02 | 19/02 | 22/02 | 23/02 | 24/02 | 25/02 | 26/02 |
|---|---|---|---|---|---|---|---|---|---|---|
| Lý tưởng (h) | 188 | 167 | 146 | 125 | 105 | 84 | 63 | 42 | 21 | 0 |
| Thực tế (h) | 198 | 184 | 164 | 139 | 114 | 84 | 63 | 40 | 26 | 21 |

Nửa đầu sprint chậm hơn kế hoạch vì phải dựng IdP giả lập thay cho IdP test chưa có. Từ 22/02 tiến độ bắt kịp. Hai ngày cuối đi ngang: các task còn lại đều phụ thuộc đăng nhập thật.

## 4. Ràng buộc giờ lái xe tải 2024

Phần này được tách thành một epic riêng (EP-09: 18 task, 74 SP, 230 giờ, khoảng 25% khối lượng) để Quý công ty theo dõi riêng.

| Hạng mục | Sprint | Trạng thái |
|---|---|---|
| Đối chiếu thông tư 解釈通達 (ngày đặc định, 1日 = 24h, block 2 tuần) | 1 | ✅ Xong. Còn 1 câu hỏi chờ Quý công ty: **起算日** tính block 2 tuần |
| Ngưỡng giờ lái lưu theo phiên bản, cờ thỏa thuận lao động | 1 | ✅ Xong |
| Bộ ca kiểm thử theo luật | 2 | Chưa bắt đầu |
| Ghi giờ làm, dựng dòng thời gian ca, các quy tắc ngày / 2 ngày / 2 tuần | 3 | Chưa bắt đầu |
| Chèn điểm nghỉ khi tối ưu tuyến, kiểm tra độc lập, chặn phát hành, màn tài xế | 4 | Chưa bắt đầu |

## 5. Rủi ro trễ tiến độ

| Rủi ro | Mức | Ảnh hưởng | Đối sách |
|---|---|---|---|
| **IdP / MFA chưa đủ để test** | Cao | 15 giờ việc chuyển Sprint 2 | Nhóm tiếp tục với IdP giả lập; **xin Quý công ty cấp tài khoản MFA test cho ADM, QA, DSP trước 03/03** |
| **Sprint 4 dồn việc giờ lái** (240 giờ, 128 giờ thuộc giờ lái) | Cao | Mốc M3 16/04 | Làm sớm phần dựng dòng thời gian ca và các quy tắc ngày ở Sprint 3; thử nghiệm chèn điểm nghỉ 1 ngày ở Sprint 2; 2 hạng mục ưu tiên thấp (báo cáo bất khả kháng, đo hiệu năng) có thể lùi sau M3 nếu cần |
| **Tốc độ theo SP thấp hơn kế hoạch** (45 so với 64) | Trung bình | Nếu kéo dài, có thể trễ M3 khoảng 2–3 tuần | Mới có dữ liệu 1 sprint và có blocker từ bên ngoài; theo giờ đội đạt 91%. Đánh giá lại sau Sprint 2 (12/03) và báo phương án nếu cần |
| **Chưa có 起算日 và danh sách tài xế có thỏa thuận lao động** | Trung bình | Quy tắc 2 tuần / tháng ở Sprint 3–4 | Đang làm theo giả định (đầu tháng 4, cấu hình được); **cần Quý công ty trả lời trước 05/03** |

Sổ rủi ro đầy đủ: [risk-register.md](../../05-risks-issues-qa/risk-register.md)

## 6. Đề nghị Quý công ty hỗ trợ

| # | Nội dung | Hạn |
|---|---|---|
| 1 | Tài khoản MFA test cho 3 vai trò ADM, QA, DSP trên IdP | 03/03/2027 |
| 2 | 起算日 tính giờ lái trung bình 2 tuần | 05/03/2027 |
| 3 | Danh sách tài xế có thỏa thuận lao động (giới hạn tháng 310h / năm 3.400h) | 05/03/2027 |
| 4 | Khoá API Google Maps (hoặc đồng ý dùng tài khoản phía Sun*) | 15/03/2027 |

## 7. Kế hoạch Sprint 2 (01/03 – 12/03)

- Tồn kho, cách ly / giải phóng lô; phân bổ đơn xuất theo 消費期限, khung hạn, 日付逆転, FEFO; bộ ca kiểm thử luật giờ lái.
- Khối lượng: 203 giờ kế hoạch + 21 giờ chuyển từ Sprint 1 = 224 giờ trên năng lực ~230 giờ (97%). Để giữ dư địa, nhóm đề xuất lùi T-505 (giải phóng một phân bổ, ưu tiên thấp, 7 giờ) sang Sprint 3.
