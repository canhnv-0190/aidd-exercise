# Báo cáo LAB-3 — Ứng dụng AI tạo đề xuất upsale (Product B, kho lạnh)

> Dùng tiếp Product B của LAB-1/LAB-2 (hệ thống quản lý chuỗi kho lạnh 3 dải nhiệt). Tên khách hàng và mọi con số chi phí đã lược bỏ;
> khách gọi là **Khách hàng A**, quy mô ghi theo cỡ S/M và số tuần.

| File | Nội dung |
|---|---|
| `01-upsale-idea-long-list.md` | Danh sách ý tưởng vòng 1 (33 ý), ghi nguồn sinh ra từng ý |
| `02-upsale-idea-review-and-selection.md` | Phản biện, 3 cổng loại, gộp, chấm điểm, kết quả chọn |
| `03-upsale-proposal-for-customer.md` | Proposal gửi khách (6 gói + gói vận hành, lộ trình 3 đợt) |
| `plans/reports/261206-lab3-upsale-idea-critique.md` | Bản phản biện độc lập của agent AI, có nguồn tra cứu quy định |

## 1. Tóm tắt kết quả

| | Số lượng |
|---|---|
| Tổng ý tưởng đã xét | **40** (33 vòng 1 + 4 bổ sung sau phản biện + 3 bổ sung ở review bảo mật) |
| Upsale liên quan phần **technical** | **18** |
| Upsale liên quan phần **business** | **22** |
| Loại vì trùng phạm vi đã bán / sai đối tượng / không khả thi | 11 |
| Không chọn vì điểm thấp | 4 |
| Đưa vào backlog | 8 |
| Chuyển PM (lỗ hổng của gói cơ bản, không phải upsale) | 1 |
| **Đưa vào proposal** | **14 ý → 6 gói** + 1 gói vận hành định kỳ (2 ý) |

Sáu gói chọn (điểm ≥ 3.8/5):

| Gói | Hướng | Điểm |
|---|---|---|
| P1 Đặt lịch xe đến bến + số liệu thời gian chờ cho chủ hàng | Business | 4.55 |
| P2 Giám sát nhiệt trực tiếp (IoT) + cảnh báo sớm hỏng máy lạnh | Technical + business | 4.45 |
| P3 Nối デジタコ + ghi nhiệt trên xe khi giao | Technical | 4.20 |
| P4 Cổng thông tin chủ hàng + bảng hàng cận hạn | Business | 4.10 |
| P6 Đánh giá và tăng cường bảo mật (thêm ở review vòng 2) | Technical | 4.00 |
| P5 Quét mã GS1-128 trên máy cầm tay | Technical | 3.85 |

P2, P3, P4 còn kèm phần bảo mật **bắt buộc** trong gói: bảo mật thiết bị IoT; cách ly dữ liệu giữa các chủ hàng, MFA, nhật ký truy cập.

## 2. Quá trình ứng dụng AI

Công cụ: Claude Code (Opus) trong VS Code, bộ kit Takumi. Dùng 2 phiên AI tách biệt:
- **phiên chính** sinh ý tưởng, chấm điểm, viết proposal;
- **agent phản biện** (subagent riêng, không thấy quá trình sinh ý tưởng, có tra web) chỉ được giao nhiệm vụ tìm lỗi.

### 2.1 Tạo danh sách ý tưởng

1. **Cấp đầu vào có sẵn thay vì hỏi chung chung.** AI đọc 5 nguồn của dự án:
   - requirement gốc;
   - function list 50 chức năng (phạm vi đã bán);
   - danh sách option RFP để ngoài gói;
   - NFR và Q&A còn mở;
   - phần mock của prototype LAB-2.
2. **Sinh theo 5 góc nhìn.** Mỗi ý tưởng ghi rõ góc sinh ra để truy lại:
   - G1: phần RFP để ngoài gói;
   - G2: phần prototype đang mock;
   - G3: nỗi đau nghiệp vụ của khách (HACCP, vấn đề logistics 2024, hàng hủy, thiếu người);
   - G4: vận hành sau go-live;
   - G5: xu hướng thị trường và quy định Nhật.
3. **Ép bề rộng trước, chưa lọc.** Vòng 1 ra 33 ý (15 technical, 18 business). Định nghĩa T/B được viết sẵn để AI phân loại nhất quán:
   - T = nâng chất lượng kỹ thuật của hệ thống;
   - B = giá trị kinh doanh mới.

### 2.2 Review và chọn lọc

1. **Phản biện độc lập.** Agent thứ hai đối chiếu từng ý với function list, NFR, RFP coverage và tra web các nhận định về quy định. Kết quả gồm:
   - 9/33 ý trùng một phần hoặc gần trùng hẳn với gói đã bán;
   - 2 ý nhắm sai đối tượng;
   - vài nhận định quy định bị nói quá;
   - 4 ý bị sót.
2. **Kiểm lại chính bản phản biện.** Phản biện cũng là output AI, nên các mã chức năng nó dẫn ra (E10, F9, G4, IF-LOG-01, NFR-OPS-01, NFR-BCP-01) được grep lại trong tài liệu LAB-1. Tất cả đúng.
3. **Ba cổng loại** chạy trước khi chấm điểm, để không mất công chấm ý không bán được:
   - trùng phạm vi đã bán;
   - sai đối tượng;
   - không khả thi với khách 30–50 người.
4. **Gộp và sửa hướng:**
   - gộp các ý cùng giải một vấn đề, ví dụ IoT + cảnh báo hỏng máy lạnh;
   - sửa các ý đúng ý tưởng nhưng sai cách làm, ví dụ EDI 流通BMS → API / EDI với chủ hàng; tính phí "pallet-ngày" → tính theo kỳ.
5. **Chấm điểm có trọng số** (thang 1–5):
   - giá trị cho khách 40%;
   - tận dụng hệ thống sẵn có 25%;
   - khả thi 20%;
   - thời điểm 15%.

   Lấy gói ≥ 3.8 vào proposal.

6. **Review vòng 2 do người hỏi lại.** Sau khi có bản đầu, người phụ trách hỏi: "ý tưởng đã có security chưa?". Rà lại thì thấy ý bảo mật duy nhất (T6) đã bị gộp vào gói vận hành và gần như biến mất khỏi proposal. Trong khi đó, chính P2, P3, P4 làm tăng rủi ro: thêm thiết bị kết nối, lần đầu cho người ngoài công ty đăng nhập. Cách xử lý:
   - thêm 3 ý T19–T21;
   - đưa phần bảo mật thành mục bắt buộc trong P2, P3, P4;
   - tách gói P6, được 4.00 điểm.

### 2.3 Tạo proposal gửi khách

1. **Viết theo vấn đề của khách, không theo danh sách tính năng.** Mở đầu bằng 5 điểm còn tồn tại sau go-live, trong đó có rủi ro an ninh mạng. Mỗi gói trả lời: làm gì, giá trị gì, đo bằng KPI nào, quy mô bao nhiêu.
2. **Lộ trình 3 đợt** xếp theo logic:
   - đánh giá bảo mật và sao lưu (P6) đi đầu, trước khi thêm bất kỳ thiết bị nào;
   - gói nhỏ cho kết quả nhanh và gói giảm rủi ro lớn nhất đi tiếp theo;
   - gói cần khảo sát thiết bị đi sau;
   - cổng chủ hàng đi cuối để dùng lại dữ liệu các đợt trước.
3. **Bước tiếp theo cụ thể:** workshop 2 giờ, đo baseline 1 tháng, báo giá đợt 1. Proposal không hứa con số KPI khi chưa có baseline.
4. **Lược bỏ bảo mật:** không tên khách, không đơn giá, không man-day. Quy mô chỉ ghi S/M và số tuần.
5. **Ràng buộc trước khi gửi.** Review đã phát hiện NFR của gói cơ bản ghi "cảnh báo nhiệt ≤ 2 phút" trong khi phạm vi chỉ có import CSV. Phải chốt lại điểm này với khách trước khi chào P2, nếu không khách sẽ coi P2 thuộc gói đã mua.

## 3. Đánh giá output của AI

### Chỗ AI sinh sai hoặc yếu

| # | AI sinh sai | Phát hiện bằng | Sửa |
|---|---|---|---|
| 1 | 9/33 ý trùng một phần hoặc gần trùng hẳn chức năng đã bán (thông báo thu hồi, hàng đợi offline, giám sát, upload logger theo lịch). AI có function list trong tay nhưng vẫn đề xuất lại | Agent phản biện đối chiếu mã chức năng | Thêm cổng "trùng base" chạy trước chấm điểm |
| 2 | Nhắm sai đối tượng: đề xuất EDI 流通BMS (chuẩn giữa bán lẻ và bán buôn) và QR cho người tiêu dùng (việc của nhà sản xuất) cho một kho 3PL | Phản biện + tra cứu | Sửa thành API / EDI với chủ hàng; truy xuất hải sản theo luật |
| 3 | Nói quá quy định: ngầm cho rằng khách bị bắt buộc theo luật logistics mới; tưởng có "mẫu HACCP của cơ quan nhà nước" | Phản biện tra nguồn MLIT / MHLW | Đổi cách nói: khách hỗ trợ **chủ hàng** tuân thủ; loại ý mẫu HACCP |
| 4 | Theo kiến thức chung, không theo tập quán Nhật: tính phí kho theo "pallet-ngày" thay vì theo kỳ | Phản biện | Sửa thành tính theo kỳ |
| 5 | Sót các ý sát nghề nhất: nối デジタコ, ghi nhiệt trên xe khi giao. Lại sinh ý chung chung (trợ lý AI, ghép chuyến, CO2) | Phản biện | Bổ sung P3; loại các ý chung chung |
| 6 | Bảo mật bị chìm: ý T6 bị gộp vào gói vận hành. Cả phiên sinh lẫn agent phản biện đều không nhận ra chính các gói upsale (IoT, cổng chủ hàng) làm tăng bề mặt tấn công | **Người** hỏi lại “đã có security chưa?” | Thêm T19–T21, bảo mật bắt buộc trong P2/P3/P4, tách gói P6 |

### Nhận xét

- **Mạnh:**
  - Ra bề rộng nhanh: 33 ý trong vài phút, có nguồn cho từng ý.
  - Viết proposal có cấu trúc nhanh.
  - Khi được giao vai phản biện có tra web, AI tìm ra lỗi thật và có ích, kể cả lỗi của chính tài liệu LAB-1 (NFR mâu thuẫn phạm vi, thiếu chức năng in nhãn).
- **Yếu:**
  - Vòng 1 thiên về ý tưởng "nghe hay" mà chung chung.
  - Không tự đối chiếu với phạm vi đã bán dù có tài liệu.
  - Hiểu quy định và tập quán ngành Nhật ở mức bề mặt.
  - Không biết quan hệ, ngân sách hay người ra quyết định phía khách: đây là thứ quyết định upsale có thành hay không.
- **Bài học:** một phiên AI "vừa sinh vừa tự duyệt" không đủ. Agent phản biện cũng chỉ soát đúng những gì được giao (trùng phạm vi, quy định), nên bỏ qua bảo mật. Lần sau, đưa sẵn checklist góc nhìn bắt buộc (bảo mật, dữ liệu cá nhân, vận hành) vào đề bài cho cả hai vai. Tách vai sinh và vai phản biện, cho phản biện quyền tra cứu, rồi người kiểm lại các điểm phản biện đưa ra. Mỗi bước tốn ít công mà bắt được phần lớn lỗi.

### Khả năng ứng dụng ở phase upsale thực tế

| Việc | Dùng AI được tới đâu |
|---|---|
| Sinh danh sách ý tưởng từ tài liệu dự án, ticket, log vận hành | Tốt. Nên cấp đủ dữ liệu thật (backlog, khiếu nại, số liệu vận hành) thay vì mô tả chung |
| Đối chiếu trùng phạm vi hợp đồng, phân loại, chấm điểm sơ bộ | Tốt, với điều kiện có bước phản biện riêng và tiêu chí chấm do người đặt |
| Tra quy định, xu hướng ngành | Chỉ là điểm xuất phát. Phải kiểm nguồn gốc; với khách Nhật cần BrSE / pháp chế xác nhận |
| Viết nháp proposal, dịch sang tiếng Nhật | Tốt cho bản nháp. Giọng văn, cách xưng hô và mức cam kết do người chốt |
| Chọn thời điểm, cách chào, định giá, đàm phán | AI không làm được. Phụ thuộc quan hệ và thông tin nội bộ của khách |

Kết luận: AI rút ngắn rõ phần chuẩn bị (sinh, lọc, viết nháp) và giúp người làm upsale không bỏ sót hướng. Nhưng giá trị thật chỉ có khi người phụ trách dự án kiểm lại với dữ liệu vận hành và với khách.
