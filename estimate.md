# Estimate — Product B (kho lạnh)

Báo cáo HTML của skill SWP: [`reports/estimate-swp-product-b-lab5-20261207.html`](reports/estimate-swp-product-b-lab5-20261207.html)
(skill `tkm:estimate-swp`, nguồn GitHub Project #1, 67 issue + 10 epic, mức `medium`, hiệu chỉnh `accepted`).

## 1. Issue mẫu skill chọn để review

Skill tự chọn 5 issue đại diện bằng script (nhỏ nhất, sát trung vị, lớn nhất, lệch xa nhất, độ tin thấp nhất). Người duyệt chọn
**chấp nhận cả 5**, nên không có điểm nào bị đổi và không có quy tắc hiệu chỉnh nào lan sang issue khác.

| Issue | Skill chấm (Scope × Complexity → SWP) | Bạn chốt | Lý do |
|---|---|---|---|
| #22 T-305 [Bug] hàng ở đúng -18°C bị xếp ngoài dải 冷凍 | 1 × 1 → **1** (rất dễ) | 1 | Nguyên nhân đã rõ (một phép so sánh biên sai), sửa một chỗ và thêm test -18.0 / -17.9. Giữ |
| #47 T-705 QA nhiệt độ | 3 × 2 → **5** (dễ) | 5 | Một luồng upload / review, nhưng dữ liệu test khó dựng: file lỗi dòng, file trùng, chuỗi ngoài dải nối qua 2 file. Giữ |
| #34 T-504 OUT-3 xác nhận phân bổ nguyên tử, khoá dòng | 5 × 5 → **15** (khó) | 15 | Issue rủi ro nhất backlog: khoá nhiều tầng theo thứ tự chung, 409 STALE, idempotency, test tranh chấp 2 phiên. Đây là chỗ LAB-2 đã từng lọt 日付逆転. Điểm cao nhất là hợp lý. Giữ |
| #2 T-101 hạ tầng AWS bằng Terraform | 8 × 2 → **12** (vừa) | 12 | Nhiều dịch vụ (VPC, ECS, RDS, Redis, S3, ALB, CloudFront, WAF, Route 53, Secrets, IAM) nhưng đều là cấu hình quen; Scope rộng, Complexity thấp đúng bản chất. Giữ |
| #57 T-901 spike đối chiếu 解釈通達 | 3 × 3 → **6** (vừa) | 6 | Độ tin thấp vì là diễn giải luật tiếng Nhật và phụ thuộc khách trả lời. Không có code; phần chưa chắc đã tách ra thành issue làm rõ #78, #79 thay vì đẩy điểm lên. Giữ |

Ngoài 5 issue trên, khi soát chéo giờ / SWP (mục 2) có 2 issue lệch, giữ điểm nhưng ghi lại để xem ở planning Sprint 4:
**#74 T-918** đo hiệu năng validator (1 SWP, 6 giờ: điểm có vẻ thấp vì dựng dữ liệu tải 30 xe × 2 tuần không nhỏ) và
**#3 T-102** CI/CD (8 SWP, 10 giờ: dùng lại mẫu pipeline có sẵn nên giờ ít).

Lỗi đã bắt: worker ghi 2 SWP cho ô Scope 1 × Complexity 1 ở #22 và #74; script kiểm chặn lại, điểm được tính lại từ ma trận thành 1.

## 2. Cách ra số giờ

**Phương pháp:** ước lượng giờ **từ dưới lên theo subtask**, độc lập với SWP. SWP chỉ dùng để soát chéo.

**Vì sao:** subtask đã có sẵn từ lúc break (mỗi subtask là một việc cụ thể 1–10 giờ, ví dụ T-504: "khoá đơn → advisory khách × SKU → lô theo lot_id, 8h", "test tranh chấp 2 phiên, 6h").
Ước lượng ở mức đó sát thực tế hơn nhân SWP với một hệ số, vì đội chưa có dữ liệu lịch sử giờ / SWP để lấy hệ số. Khi có velocity
thật sau 2–3 sprint thì chuyển sang dùng hệ số giờ / SWP của chính đội.

**Quy tắc áp dụng cho mọi issue:**

1. Mỗi subtask: giờ làm thực của một người, **gồm** viết unit test và tự test; **không gồm** review, họp, sửa bug sau QA, buffer rủi ro.
2. Giờ task = tổng giờ subtask (script kiểm, lệch là báo lỗi). Task > 24 giờ thì tách.
3. Giờ epic = tổng giờ task con. Issue làm rõ ghi giờ BrSE (1–2 giờ), không chấm SWP vì là câu hỏi gửi khách, không phải việc phát triển.
4. Buffer không đặt trong từng task mà ở mức sprint: năng lực ~230 giờ task / sprint, cam kết ≤ 212 giờ (S4 là ngoại lệ, xem rủi ro R-03).
5. Soát chéo: tính giờ / SWP của từng task (trung vị 2,67; toàn backlog 931 / 366 = 2,54). Task nào lệch quá 2 lần trung vị thì đọc lại
   (ra 2 issue ở mục 1).

## 3. Tổng theo epic

| Epic | Số issue | Tổng SWP | Tổng giờ | Ghi chú |
|---|---|---|---|---|
| #1 EP-01 Nền tảng kỹ thuật | 8 | 56 | 116 | S0–S1; giờ / SWP thấp nhất (2,07) vì nhiều việc cấu hình |
| #10 EP-02 Đăng nhập, phân quyền, dashboard | 6 | 30 | 68 | |
| #17 EP-03 Nhập hàng | 5 | 23 | 69 | Gồm bug T-305 (1 SWP, 3 giờ) phát sinh trong Sprint 1 |
| #23 EP-04 Tồn kho, trạng thái lô | 6 | 22 | 74 | |
| #30 EP-05 Phân bổ đơn xuất | 7 + 1 làm rõ | 49 | 115 + 1 | Chưa có OUT-6 (PREMISE S-03) |
| #38 EP-06 Kiểm hàng xuất | 3 | 18 | 50 | |
| #42 EP-07 Nhiệt độ, cảnh báo HACCP | 5 | 31 | 73 | |
| #48 EP-08 Lập tuyến (VRP thuần) | 7 | 40 | 112 | |
| #56 EP-09 Tuân thủ giờ lái 2024 | 18 + 2 làm rõ | 89 | 230 + 4 | 24% SWP, 25% giờ của backlog |
| #75 EP-10 Chất lượng xuyên suốt | 2 | 8 | 24 | |
| **Tổng** | **67 + 3 làm rõ** | **366** | **931 + 5** | 184 subtask |

Board vẫn giữ field "Story Points" (291 SP, thang Fibonacci đặt lúc break) làm lịch sử. Con số dùng để báo cáo là **"SWP (đã review)"**.

## 4. So với LAB-1

Chỉ so phần chức năng có trong backlog LAB-5. Giờ LAB-1 = BE + FE + QA của từng dòng chức năng trong workbook LAB-1.
Công thức LAB-1 mỗi dòng: triển khai × (1 + unit test 15–20% + sửa bug 15%) × (1 + buffer rủi ro 5–20%), QA có chạy lại 50%.

| Phần | LAB-1 | LAB-5 | Chênh | Vì sao |
|---|---|---|---|---|
| EP-01 nền tảng (BE-01, BE-02, BE-04, FE-01) | 97 h | 116 h | +19 h | LAB-5 gồm Terraform và CI/CD (T-101, T-102); LAB-1 để hai việc này ở bảng Infra riêng |
| EP-02 đăng nhập (A1) | 89 h | 68 h | −21 h | Không có hệ số sửa bug / buffer trong task (quy tắc 1 mục 2) |
| EP-03 nhập hàng (B2, B3, B4) | 164 h | 69 h | −95 h | Chỉ phủ một màn INBOUND_CHECK của LAB-4; luồng chọn vị trí khác có lý do, in nhãn chưa có spec |
| EP-04 tồn kho (C1, C4) | 92 h | 74 h | −18 h | Hệ số sửa bug / buffer |
| EP-05 phân bổ (C3, D2, D3, D4) | 274 h | 115 h | −159 h | Thiếu ngoại lệ 日付逆転 (PREMISE S-03); LAB-1 D2, D4 có buffer rủi ro cao (20%) |
| EP-06 kiểm xuất (D6) | 68 h | 50 h | −18 h | Không làm phiếu giao bản in (spec Q6) |
| EP-07 nhiệt độ (E1, E4) | 120 h | 73 h | −47 h | Hệ số sửa bug / buffer |
| EP-08 lập tuyến (F3, F4a, F4c, F5) | 230 h | 112 h | −118 h | Phần kiểm lại giờ lái của F5 chuyển sang EP-09 (T-914); hệ số sửa bug / buffer |
| EP-09 giờ lái (F1, F2, F4b, F7, F8) | 220 h | 230 h | +10 h | Thêm spike + golden case 26 h (PREMISE S-01) và validator độc lập 14 h; bớt màn quản trị quy tắc (PREMISE S-02) |
| EP-10 E2E, đồng thời | (trong QA chung) | 24 h | +24 h | LAB-1 tính trong QA cố định, không theo chức năng |
| **Tổng phần so được** | **1.355 h** | **931 h** | **−424 h (−31%)** | |

Tách chênh lệch −424 giờ:

- **Khoảng −223 giờ là do cách tính**, không phải do làm ít hơn. Bỏ phần sửa bug (100 h), buffer (81 h) và QA chạy lại (41 h) khỏi LAB-1
  thì còn 1.132 giờ. Ở LAB-5 các khoản này không nằm trong task mà nằm ở dư địa sprint và task bug phát sinh (như T-305).
- **Khoảng −201 giờ là do phạm vi hẹp hơn:** LAB-5 chỉ break những gì LAB-4 đã đặc tả chi tiết (10 màn hình, 7 technical design).
  Các phần chưa có spec (OUT-6, chọn vị trí khác, phiếu giao, màn quản trị quy tắc) chưa có issue.

**Hệ quả:** 931 giờ **không** thay cho tổng 5.036 giờ của LAB-1. LAB-1 còn PM, BrSE, design, infra, UAT, và khoảng 20 chức năng
chưa có spec chi tiết. Muốn so với giá đã báo thì cộng phần sửa bug / buffer vào và break nốt khi có spec.
