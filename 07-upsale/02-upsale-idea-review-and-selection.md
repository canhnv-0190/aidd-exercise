# LAB-3 — Review và chọn lọc ý tưởng upsale

> Đầu vào: `01-upsale-idea-long-list.md` (33 ý tưởng vòng 1). Phản biện độc lập: `plans/reports/261206-lab3-upsale-idea-critique.md`
> (một agent AI riêng, không thấy quá trình sinh ý tưởng, được giao nhiệm vụ "tìm lỗi").

## 1. Quy trình review

1. **Phản biện độc lập.** Agent AI khác đối chiếu danh sách với function list, NFR và RFP coverage, rồi tra web để kiểm các nhận định về quy định Nhật.
2. **Kiểm lại phản biện.** Phản biện cũng do AI viết, nên các mã base nó dẫn ra (E10, F9, G4, IF-LOG-01, NFR-OPS-01, NFR-BCP-01) đều được grep lại trong `rfp-coverage.md` và `function-list.md`. Kết quả: đúng hết.
3. **Ba cổng loại** (chạy trước khi chấm điểm):
   - **Trùng base:** chức năng đã có trong 50 chức năng đã bán thì không bán lại.
   - **Sai đối tượng:** giá trị không thuộc về kho 3PL, hoặc quy định không áp dụng cho khách cỡ này.
   - **Không khả thi:** thiếu dữ liệu, hoặc quá lớn so với khách 30–50 người.
4. **Gộp và sửa hướng** các ý cùng một vấn đề, thêm các ý bị sót.
5. **Chấm điểm** các gói còn lại theo 4 tiêu chí (thang 1–5), chọn gói đạt **≥ 3.8** đưa vào proposal.

| Tiêu chí | Trọng số | Câu hỏi |
|---|---|---|
| Giá trị cho khách | 40% | Giải quyết nỗi đau có thật, đo được (giờ chờ, hàng hủy, lỗi nhập liệu, rủi ro pháp lý)? |
| Tận dụng hệ thống sẵn có | 25% | Dùng lại dữ liệu và chức năng đã có, hay phải xây mới từ đầu? |
| Khả thi / rủi ro | 20% | Có dữ liệu, có thiết bị, quy mô vừa sức đội và khách? |
| Thời điểm | 15% | Có áp lực thời gian (quy định có hiệu lực, mùa cao điểm)? |

## 2. Kết quả ba cổng loại

| Ý tưởng | Cổng | Lý do (đã kiểm) | Xử lý |
|---|---|---|---|
| B13 Tự gửi thông báo thu hồi | Trùng base | E10 đã có thông báo thu hồi có phiên bản, duyệt trước khi gửi | Loại |
| B11 Hồ sơ HACCP theo mẫu cơ quan | Trùng base + sai sự thật | E5, G4 đã có. Nhật **không có** biểu mẫu HACCP thống nhất của nhà nước, chỉ có sổ tay hướng dẫn theo ngành | Loại |
| T2 Tự upload file logger theo lịch | Trùng base | IF-LOG-01 đã cam kết upload CSV theo ca | Loại |
| T5 Giám sát vận hành | Trùng base | NFR-OPS-01 / BE-04 đã có log, trace, alert, runbook | Loại |
| T13 Offline trong kho | Trùng một phần | F9 đã có hàng đợi offline (phía tài xế) | Loại |
| T14 Dấu thời gian chống sửa | Trùng một phần | G4 đã có hash + manifest checksum | Loại |
| T7 Khôi phục thảm họa khác vùng | Trùng một phần | NFR-BCP-01 đã có RTO 4h, RPO 15 phút, diễn tập hằng quý | Backlog (chỉ khi khách đòi) |
| T8 EDI chuẩn 流通BMS | Sai đối tượng | 流通BMS là EDI giữa bán lẻ và bán buôn / nhà sản xuất. Kho 3PL nhận chỉ thị từ **chủ hàng** | Sửa thành "API / EDI với chủ hàng" |
| B12 QR cho người tiêu dùng | Sai đối tượng | QR trên bao bì là việc của nhà sản xuất | Sửa thành truy xuất hải sản theo 水産流通適正化法 |
| B5 Báo cáo thời gian chờ | Nói quá | Nghĩa vụ bắt buộc từ 04/2026 (改正物流効率化法) chỉ áp cho doanh nghiệp được chỉ định. Khách 30–50 người gần như chắc chắn không thuộc diện này. Người cần số liệu là **chủ hàng** của khách | Giữ, đổi cách nói: "giúp chủ hàng tuân thủ" |
| B14, B15, B10, T11, T12, T4 | Không khả thi / chung chung | Ghép chuyến liên doanh nghiệp, trợ lý AI, điện năng, tái tối ưu realtime, kho dữ liệu riêng: không neo vào dữ liệu hay nỗi đau đã ghi; quá lớn cho quy mô khách | Loại (T4 gộp vào T3 làm giai đoạn sau) |

## 3. Gộp, sửa hướng, bổ sung

| Gói | Gộp từ | Ghi chú |
|---|---|---|
| P1 Đặt lịch xe đến bến + số liệu thời gian chờ cho chủ hàng | B4 + B5 | Mở rộng B1 (lịch hẹn nhập) đã có |
| P2 Giám sát nhiệt trực tiếp + cảnh báo sớm hỏng máy lạnh | T1 + B9 | B9 vô nghĩa nếu không có dữ liệu liên tục của T1 |
| P3 Nối デジタコ + ghi nhiệt trên xe khi giao | **mới** (T16, T17) | Base chỉ có giờ lái bấm tay (F2) và chỉ đo nhiệt lúc xuất (D6) |
| P4 Cổng chủ hàng có bảng cận hạn | B2 + B3 | Dùng lại tồn, hạn, khung hạn (C3, A10), POD |
| P5 Quét GS1-128 trên máy cầm tay | T3 + T4 | OCR (T4) chỉ làm sau, cho hàng không có mã chuẩn |
| P6 Đánh giá và tăng cường bảo mật | T6 + T20 + T21 | Thêm ở review vòng 2. T6 ban đầu bị gộp vào gói vận hành nên bảo mật bị chìm |
| Gói vận hành định kỳ | T10 + T15 | Dịch vụ thu định kỳ, tách nhóm riêng, không chấm cùng tính năng |
| Billing theo kỳ | B6 + B7 | Sửa "pallet-ngày" thành **tính theo kỳ** (3 kỳ hoặc 2 kỳ một tháng), đúng tập quán kho Nhật |
| Năng suất + dự báo khối lượng để xếp ca | B8 + B1 | B1 đổi từ "dự báo nhu cầu" (việc của chủ hàng) sang dự báo khối lượng nhập / xuất của kho |
| B19 点呼 / kiểm tra cồn / 乗務記録 | **mới** | Bổ sung sau review |
| T18 In nhãn lô / pallet / vị trí | **mới** | **Không phải upsale.** Base thiếu chức năng này mà quét mã lại cần nhãn. Báo PM xử lý như change request hoặc lỗ hổng phạm vi |

Đổi phân loại sau review: T9 (nhiều kho), T11, T14 chuyển từ technical sang business, vì giá trị chính là nghiệp vụ.

## 4. Chấm điểm

| Gói | Giá trị ×0.4 | Tận dụng ×0.25 | Khả thi ×0.2 | Thời điểm ×0.15 | **Điểm** | Kết luận |
|---|---|---|---|---|---|---|
| P1 Đặt lịch xe + thời gian chờ | 5 | 4 | 4 | 5 | **4.55** | Chọn |
| P2 Nhiệt trực tiếp + cảnh báo hỏng máy lạnh | 5 | 5 | 3 | 4 | **4.45** | Chọn |
| P3 デジタコ + nhiệt trên xe | 4 | 5 | 3 | 5 | **4.20** | Chọn |
| P4 Cổng chủ hàng + cận hạn | 4 | 5 | 4 | 3 | **4.10** | Chọn |
| P5 Quét GS1-128 | 4 | 4 | 4 | 3 | **3.85** | Chọn |
| P6 Đánh giá và tăng cường bảo mật | 4 | 4 | 4 | 4 | **4.00** | Chọn (thêm ở vòng 2) |
| Gói vận hành định kỳ | 3 | 4 | 5 | 2 | 3.50 | Đi kèm, chào riêng |
| Billing theo kỳ | 4 | 3 | 3 | 3 | 3.40 | Backlog đợt 2 |
| B16 Thêm ngôn ngữ giao diện | 2 | 5 | 5 | 2 | 3.35 | Quick win, gắn vào gói khác |
| API / EDI với chủ hàng (T8 sửa) | 3 | 4 | 3 | 3 | 3.25 | Backlog đợt 2 |
| B19 点呼 / kiểm tra cồn | 3 | 3 | 4 | 3 | 3.20 | Backlog (thị trường đã có sản phẩm chuyên dụng) |
| Truy xuất hải sản (B12 sửa) | 3 | 4 | 3 | 2 | 3.10 | Backlog, chỉ khi khách nhận hàng thuộc diện luật |
| T9 Nhiều kho | 4 | 3 | 2 | 2 | 3.05 | Backlog, khi khách mở thêm kho |
| B18 Chấm công nối tính lương | 3 | 3 | 3 | 2 | 2.85 | Không chọn |
| T7 Khôi phục khác vùng | 2 | 4 | 4 | 1 | 2.75 | Backlog, chỉ khi khách đòi |
| Năng suất + dự báo khối lượng | 3 | 3 | 2 | 2 | 2.65 | Không chọn (thiếu dữ liệu lịch sử) |
| B17 CO2 vận chuyển | 2 | 3 | 3 | 2 | 2.45 | Không chọn |

## 5. Review vòng 2 — bảo mật

Sau vòng 1, người phụ trách hỏi lại: "ý tưởng đã có security chưa?". Rà lại thì thấy:

- Ý duy nhất về bảo mật (T6) bị gộp vào gói vận hành, nên trong proposal chỉ còn một dòng "kiểm thử bảo mật định kỳ".
- Cả vòng sinh ý tưởng lẫn agent phản biện đều **không nhận ra chính các gói upsale làm tăng rủi ro bảo mật**:
  - P2, P3 đưa hàng chục thiết bị kết nối vào hệ thống;
  - P4 lần đầu cho người ngoài công ty (chủ hàng) đăng nhập;
  - ngành logistics đã có tiền lệ ransomware: cảng Nagoya bị tấn công năm 2023, dừng bốc dỡ container khoảng 2–3 ngày.

Xử lý:

| Việc | Cách làm |
|---|---|
| Bảo mật thiết bị (T19) | Thành phần **bắt buộc** của P2 và P3, không bán riêng. Thiếu nó thì 2 gói này không nên triển khai |
| Cách ly dữ liệu giữa các chủ hàng, MFA, nhật ký truy cập | Thành phần **bắt buộc** của P4 |
| T6 + T20 + T21 | Tách thành gói P6, chấm điểm riêng: **4.00**, được chọn |

## 6. Phát hiện phụ cần xử lý trước khi gửi proposal

- **NFR mâu thuẫn với phạm vi.** `non-function-list.md` ghi "cảm biến gửi 1–5 phút, cảnh báo ≤ 2 phút". Nhưng base (E1, IF-LOG-01) chỉ import CSV theo ca, và IoT nằm ở OPTIONS. Nếu khách đã đọc NFR này, họ sẽ cho rằng P2 thuộc gói đã mua. Phải sửa NFR (hoặc xác nhận với khách) trước khi chào P2.
- **Thời gian lưu sổ HACCP chưa thống nhất:** NFR ghi ≥ 2 năm, E8 ghi 1 năm. Cần chốt qa.md #5.
- **Thiếu in nhãn** (T18): báo PM.

## 7. Kết quả

- 40 ý tưởng xét: 33 vòng 1 + 4 bổ sung sau phản biện + 3 bổ sung ở review bảo mật. Theo phân loại cuối: **18 technical, 22 business**.
- **14 ý tưởng** (B4, B5, T1, B9, T16, T17, B2, B3, T3, T4, T6, T19, T20, T21) gom thành **6 gói đưa vào proposal** (P1–P6). Thêm 1 gói vận hành chào riêng, gộp từ 2 ý (T10, T15).
- 8 ý vào backlog (B6, B7, B16, T8, B19, B12, T9, T7). 4 ý không chọn vì điểm thấp (B18, B8, B1, B17).
- 11 ý bị loại ở 3 cổng: trùng base, sai đối tượng, không khả thi. 1 ý (T18 in nhãn) chuyển cho PM vì là lỗ hổng của base.

Proposal: `03-upsale-proposal-for-customer.md`.
