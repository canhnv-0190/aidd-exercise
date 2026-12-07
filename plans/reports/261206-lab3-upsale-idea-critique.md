# LAB-3 — Review độc lập danh sách upsale (33 ý tưởng)

> Đối tượng: `07-upsale/01-upsale-idea-long-list.md`. Đối chiếu: `01-estimate/02-function-list/function-list.md` (50 chức năng),
> `non-function-list.md`, `qa.md`, `rfp-coverage.md`, `03-wbs-estimate/estimate_workbook/input_one_time_and_options.py`,
> `02-prototype/01-scope-hypothesis/2026-12-05-lab2-prototype-scope.md`. Kiểm web ngày 2026-12-06.
> Độ tin cậy: **[X]** trích từ file / nguồn · **[S]** suy luận · **[?]** chưa kiểm được.

## 0. Năm phát hiện quan trọng nhất

1. **T1 rủi ro tranh chấp.** `non-function-list.md` (gửi kèm estimate) ghi "Cảm biến gửi mỗi 1–5 phút; cảnh báo ≤2 phút" và "xác thực thiết bị IoT bằng khóa riêng", tức đúng nội dung T1. Trong khi đó base (E1, IF-LOG-01) chỉ có CSV, và OPTIONS đã ước tính T1 riêng. Nếu khách đã thấy NFR này, bán T1 như upsale sẽ bị phản bác là "đã hứa rồi". Phải sửa NFR trước khi chào T1. qa.md #4 còn trỏ tới chức năng "I4" không có trong function list. [X]
2. **Khoảng 9/33 ý tưởng trùng hoặc trùng một phần với base hay RFP:** T2, T5, T7, T13, T14, B2, B4, B11, B13 (bảng 1). B13 gần như trùng hẳn E10.
3. **T8 (流通BMS) nhắm sai đối tượng.** 流通BMS là EDI giữa **nhà bán lẻ và nhà bán buôn/nhà sản xuất**. Một công ty 3PL kho lạnh nhận chỉ thị xuất từ **chủ hàng (荷主)**, không nhận đơn trực tiếp từ chuỗi bán lẻ. Hướng đúng là EDI với chủ hàng (ASN, báo kết quả xuất) theo chuẩn thông tin logistics. B12 (QR trên bao bì cho người tiêu dùng) cũng sai vai trò: 3PL không in bao bì bán lẻ.
4. **Ý tưởng regulation (G5) cần sửa.** B4/B5 có cơ sở thật nhưng phải dẫn đúng: 改正物流効率化法 áp **nghĩa vụ nỗ lực** cho mọi chủ hàng và nhà kho từ 2025-04-01; **nghĩa vụ bắt buộc** từ 2026-04 chỉ cho doanh nghiệp được chỉ định (đối với nhà kho: 特定倉庫業者 lưu ≥70 vạn tấn), nên khách 30–50 người gần như chắc chắn **không** bị chỉ định. Giá trị thật nằm ở chỗ **chủ hàng** của khách cần số liệu. B11 "theo mẫu cơ quan kiểm tra" là nói quá: Nhật **không có** biểu mẫu HACCP thống nhất của nhà nước, chỉ có sổ tay hướng dẫn theo ngành. B6 dùng "pallet-ngày", lệch với cách tính phí kho phổ biến ở Nhật (期制: 3 kỳ hoặc 2 kỳ một tháng).
5. **Thiếu các upsale sát thực tế hơn nhiều ý trong list:** nối デジタコ (thiết bị ghi tốc độ, thời gian kỹ thuật số) để có giờ lái thực tế thay cho bấm tay F2; ghi nhiệt **trên xe trong lúc giao** (base chỉ đo lúc xuất D6); 点呼 / kiểm tra nồng độ cồn và 乗務記録 (nhật ký chuyến) cho đội xe; in nhãn lô / pallet / vị trí (base không có chức năng in nhãn); 帳票 (chứng từ) gửi chủ hàng. Ngược lại, B14, B15, B10, T4, T12 là ý chung chung hoặc không khả thi ở quy mô này.

## 1. Trùng với base / RFP

| Ý tưởng | Trùng với | Mức | Ghi chú |
|---|---|---|---|
| T2 Tự upload file logger theo lịch | IF-LOG-01 "Upload CSV logger theo ca / ngày" → E1; LAB-2 §5 ghi "làm thật cần: lịch upload theo ca từ datalogger" | **Cao** | Base đã cam kết upload theo ca. Phần mới chỉ còn agent tự động trên PC, phải làm rõ E1 có gồm tự động hay không trước khi bán |
| T5 Observability | NFR-OPS-01 (metrics, log, trace, alert, runbook, correlation ID) → BE-04, Infra | **Cao** | Phần mới chỉ có dashboard SLA cho khách. Không bán lại được phần log tập trung + cảnh báo lỗi job |
| T7 DR khác vùng | NFR-BCP-01 (RTO 4h, RPO 15 phút, **diễn tập khôi phục hằng quý**) | Một phần | Bản sao Tokyo→Osaka là mới; "diễn tập định kỳ" đã nằm trong base |
| T13 Offline thiết bị trong kho | F9 + NFR-AVL-02 (hàng đợi offline mã hoá 8h cho POD) | Một phần | Đã có cơ chế offline cho tài xế; mở rộng sang quét trong kho dùng lại kiến trúc đó, giá phải thấp |
| T14 Dấu thời gian chống sửa | G4 (hash nguồn, manifest checksum, tái tạo được), G3 append-only | Một phần | Phần mới chỉ là chứng thực thời gian (認定タイムスタンプ). Phải chứng minh khách có nhu cầu pháp lý (vd. 電子帳簿保存法 cho chứng từ), HACCP không đòi |
| T6 Bảo mật nâng cao | A1 (MFA vai trò đặc quyền), NFR-SEC-01..03, ACC-NFR-01 (kiểm bảo mật) | Một phần | Phần mới: pentest định kỳ, quét phụ thuộc. "Mở rộng MFA" là hạng mục nhỏ |
| T10 Test E2E + CI/CD | OPS-TEST-01, ACC-NFR-01 | Một phần | CI/CD lẽ ra là phần giao hàng bình thường. Bán sau go-live là điểm yếu về uy tín; nên gộp vào T15 |
| B2 Hàng cận hạn | G1 (báo cáo "tồn theo hạn, cận hạn"), C3 + A10 (khung hạn theo khách–SKU) | Một phần | Bảng cận hạn theo khung đã có. Phần mới chỉ là cảnh báo chủ động tới chủ hàng; gộp vào B3 |
| B4 Đặt lịch xe | B1 (lịch hẹn nhập: ETA NCC, dải nhiệt xe) | Một phần | Phần mới: tự đặt chỗ, slot theo bến, chiều xuất. Gộp với B5 |
| B11 Bộ hồ sơ HACCP | E5 (sổ HACCP, review ngày/tháng), E8, G4 (xuất bằng chứng PDF/CSV) | **Cao** | Phần mới chỉ là mẫu in theo sổ tay ngành của khách (qa.md #5 vẫn Open) |
| B13 Gửi thông báo thu hồi | E9, **E10** (sinh từ ca, có phiên bản, duyệt trước khi gửi) | **Gần trùng hẳn** | Phần mới chỉ là kênh gửi; IF-MAIL-01 đã có email. Bán lẻ Nhật không có API thu hồi chuẩn → bỏ |
| T9 Nhiều kho | A3 "Kho / khu / vị trí", FR-INV-06 "theo quyền kho" | [S] Một phần | Base có vẻ đã mô hình hoá nhiều kho. Phần mới là chuyển kho + tồn liên kho; qa.md #6 còn Open |
| B18 Chấm công → lương | F2, G1 (báo cáo giờ lái) | Một phần | Chỉ còn xuất dữ liệu sang hệ thống lương |
| T1 IoT | Đã nằm trong OPTIONS (ước tính riêng) | — | Hợp lệ là upsale, nhưng xem phát hiện #1 |
| B1 Dự báo | Đã nằm trong OPTIONS (D8), "cần dữ liệu R-03" | — | Hợp lệ là upsale RFP, nhưng xem §4 |

## 2. Phân loại T/B sai hoặc mơ hồ

Theo định nghĩa của chính file: **T** = nâng chất lượng kỹ thuật; **B** = tính năng / dịch vụ mới, **bao gồm tuân thủ**.

| Ý tưởng | Hiện tại | Nên là | Lý do |
|---|---|---|---|
| T14 Dấu thời gian HACCP | T | B (tuân thủ) | Mục tiêu là giá trị pháp lý, đúng định nghĩa B của file |
| T9 Nhiều kho | T | B | Mở rộng kinh doanh (thêm chi nhánh), không phải nâng chất lượng kỹ thuật |
| T11 Tái tối ưu tuyến thời gian thực | T | B | Tính năng điều phối mới, giá trị cho vận hành |
| T15 Gói bảo trì | T | Tách nhóm **Dịch vụ / thu định kỳ** | Không phải tính năng; trộn vào T làm lệch số đếm 15/18 |
| T4 OCR hạn dùng | T | B (hoặc gộp T3) | Tính năng nhập liệu mới cho người dùng |
| B13 Gửi thu hồi | B | T (tích hợp), nếu giữ lại | Chỉ là kênh tích hợp |
| B9 Cảnh báo sớm hỏng máy lạnh | B | Chấp nhận B, nhưng phụ thuộc T1 | Xem §4 |

## 3. Kiểm tra quy định / thị trường Nhật

| Ý / Claim | Kết luận | Sự thật (ngày, nguồn) |
|---|---|---|
| B4, B5 "giảm thời gian chờ theo quy định mới" | **Đúng hướng, cần nói chính xác** | 改正物流効率化法: nghĩa vụ nỗ lực giảm 荷待ち・荷役時間 cho mọi chủ hàng và nhà vận hành logistics (**có cả nhà kho**) từ **2025-04-01**. Từ **2026-04**, doanh nghiệp được chỉ định là 特定事業者 phải lập kế hoạch trung–dài hạn và báo cáo định kỳ; chỉ **chủ hàng** được chỉ định mới phải bổ nhiệm 物流統括管理者 (CLO). Ngưỡng: 特定荷主 ≥9 vạn tấn hàng/năm, 特定倉庫業者 ≥70 vạn tấn lưu kho, nhà xe ≥150 xe. → Khách gần như chắc chắn không phải 特定倉庫業者; người mua thật của B5 là **chủ hàng** của khách. Nguồn: [MLIT 物流効率化法](https://www.mlit.go.jp/seisakutokatsu/freight/seisakutokatsu_freight_mn1_000034.html), [Canon giải thích ngưỡng](https://canon.jp/biz/trend/nvs-logistics-act), [METI Q&A](https://www.meti.go.jp/policy/economy/distribution/bukkouho-QA.pdf) |
| B4 "đặt lịch xe" là xu hướng | **Đúng** | Hướng dẫn chung 3 bộ (06/2023): bắt buộc **nắm được** thời gian chờ và bốc xếp; quy tắc **≤2 giờ** mỗi lần giao nhận, **mục tiêu nỗ lực ≤1 giờ**; trong mục khuyến nghị có "đưa vào hệ thống đặt lịch xe (トラック予約受付システム)". Q&A của METI giải thích **không bắt buộc** phải có hệ thống đặt lịch. → Không được nói "luật bắt buộc đặt lịch". Nguồn: [MLIT tóm tắt hướng dẫn](https://www.mlit.go.jp/report/press/content/001612798.pdf), [tỉnh Yamanashi tóm tắt](https://www.pref.yamanashi.jp/documents/112948/gideline_sum.pdf), [sổ giải thích tiêu chí đánh giá](https://revised-logistics-act-portal.mlit.go.jp/files/pdf/lorry-judgment-criteria-book.pdf) |
| B2 "giảm hủy" + nới quy tắc 1/3 | **Đúng, nhưng base đã có** | MAFF thúc đẩy nới 納品期限 từ 1/3 lên 1/2; đến 10/2025 có 250 siêu thị thực phẩm áp dụng. A10 đã có ONE_THIRD / ONE_HALF. Nguồn: [MAFF 商慣習](https://www.maff.go.jp/j/shokusan/recycle/syoku_loss/161227_3.html), [MAFF tài liệu 72](https://www.maff.go.jp/j/shokusan/recycle/syoku_loss/attach/pdf/joho_renrakukai-72.pdf) |
| T8 流通BMS "nhận đơn trực tiếp từ chuỗi bán lẻ" | **Sai đối tượng** | 流通BMS chuẩn hoá đặt hàng, xuất hàng, nhận hàng, trả hàng, hoá đơn, thanh toán **giữa bán lẻ và bán buôn/nhà sản xuất**. 3PL làm theo chỉ thị của chủ hàng. Chỉ hợp lý nếu 3PL gửi ASN thay chủ hàng, khi chủ hàng yêu cầu. qa.md #7 còn Open. Nguồn: [Impress Cloud Watch](https://cloud.watch.impress.co.jp/docs/news/430239.html), [issoh 流通BMS](https://www.issoh.co.jp/tech/details/18634/) |
| B11 "mẫu cơ quan kiểm tra" | **Nói quá** | Từ **2021-06-01**, kho lạnh/đông lạnh chuyển sang chế độ khai báo (営業届出) và phải quản lý vệ sinh theo HACCP. Mẫu ghi chép lấy từ **sổ tay hướng dẫn theo ngành**, có bản riêng cho kho lạnh; không có biểu mẫu thống nhất của nhà nước. Nguồn: [MHLW (dẫn sổ tay bản kho lạnh)](https://www.mhlw.go.jp/content/11130500/000673640.pdf), [MLIT Kanto – khai báo 2021](https://wwwtb.mlit.go.jp/kanto/content/000240642.pdf) |
| NFR "lưu HACCP ≥2 năm" vs E8 "1 năm" vs DR-RET-01 "3 năm / 1 năm" | **Mâu thuẫn trong input** | Không phải lỗi của list upsale, nhưng B11/T14 dựa trên con số này → phải chốt qa.md #5 trước |
| B12 mở rộng hải sản | **Có cơ sở cụ thể nhưng list không nêu** | 水産流通適正化法: アワビ, ナマコ (từ 2022-12), **シラスウナギ từ 2025-12-01**, **cá ngừ vây xanh Thái Bình Dương ≥30kg từ 2026-04-01**: phải truyền mã đánh bắt và lưu sổ giao dịch. Nên neo B12 vào luật này, bỏ phần QR tiêu dùng. Nguồn: [Tỉnh Mie](https://www.pref.mie.lg.jp/SUISAN/HP/89135000001_00003.htm), [Tỉnh Niigata](https://www.pref.niigata.lg.jp/sec/suisan/ryuutuutekiseika.html) |
| B16 thêm ngôn ngữ | **Đúng, bổ sung lý do mạnh** | Ngày **2026-01-23** Nội các quyết định thêm ngành **物流倉庫** vào 特定技能 và 育成就労; dự kiến nhận 18.300 người trong năm tài khoá 2026–2028. Nguồn: [MLIT 物流倉庫 SSW](https://www.mlit.go.jp/seisakutokatsu/freight/warehousing_ssw.html), [LNEWS](https://www.lnews.jp/2026/01/s0126105.html) |
| B17 CO2 | **Có cơ sở** | 省エネ法: 特定荷主 (≥3.000 vạn tấn-km/năm) báo cáo năng lượng vận chuyển trước cuối tháng 6 hằng năm, tính theo trọng lượng × quãng đường × hệ số tấn-km. F3 (ma trận quãng đường) + tải → khả thi. Nguồn: [ANRE – 荷主の義務](https://www.enecho.meti.go.jp/category/saving_and_new/saving/enterprise/transport/obligation/index.html) |
| B6 "pallet-ngày" | **Lệch tập quán** | Phí lưu kho ở Nhật phổ biến tính theo kỳ (三期制 1–10/11–20/21–cuối tháng: (tồn đầu kỳ + nhập trong kỳ) × đơn giá; kho lạnh hay dùng 2 kỳ). Nguồn: [issoh 保管料](https://www.issoh.co.jp/column/details/20046/), [ecnomikata kho lạnh](https://ecnomikata.com/ecnews/eclogistics/38056/) |

## 4. Gộp, khả thi, thiếu dữ liệu

**Nên gộp**

| Gộp | Thành |
|---|---|
| B4 + B5 | "Đặt lịch xe + đo 荷待ち / bốc xếp + báo cáo cho chủ hàng" (một gói, cùng dữ liệu) |
| B2 + B3 (+ phần báo cáo B5, B17) | Cổng chủ hàng có cảnh báo cận hạn, số liệu thời gian chờ, CO2 |
| T1 + B9 | B9 chỉ có nghĩa khi có dữ liệu gần thời gian thực; CSV theo ca (E1) phát hiện sau khi sự cố đã xảy ra |
| T3 + T4 | "Nhập liệu bằng quét": GS1-128 trước, OCR chỉ là phương án dự phòng |
| T5 + T6 + T10 + T15 | Một gói vận hành / bảo trì định kỳ (dịch vụ thu định kỳ) |
| B1 + B8 | Dự báo **khối lượng** để xếp ca nhân sự (3PL không sở hữu tồn kho, không quyết định bổ sung hàng) |
| B11 + T14 | Chỉ khi khách xác nhận nhu cầu thanh tra / pháp lý cụ thể |

**Không khả thi / thiếu dữ liệu ở quy mô 30–50 người, 10–30 xe**

| Ý | Vấn đề |
|---|---|
| B1 (dạng hiện tại) | 3PL không sở hữu hàng; bổ sung tồn là quyết định của chủ hàng. OPTIONS ghi "cần dữ liệu R-03 đầy đủ" |
| B9 không có T1 | Logger 15 phút, upload theo ca → không "phát hiện trước khi vượt ngưỡng" được |
| B10 | Không có đồng hồ điện theo khu (cần phần cứng mới); kho lạnh chạy liên tục, "gợi ý giờ chạy" chỉ còn là giảm đỉnh tải, cần dữ liệu biểu giá điện |
| B14 Giao chung | Cần đối tác ngoài, thoả thuận thương mại, nền tảng ghép chuyến; không phải phần mở rộng của WMS một công ty. Ý chung chung lấy từ chính sách nhà nước |
| T11 | Không có GPS / telematics xe hay dữ liệu giao thông trong base; với 10–30 xe, chỉnh tay F5 + phát hành lại F7 đã đủ |
| T12 DWH | 30–50 người dùng; NFR-PERF-02 (truy vết 3 năm ≤60s) giải quyết được bằng read replica / index. Quá mức cần |
| B7 | Base không có master cước (標準的運賃, phụ phí chờ). Khả thi nhưng phải làm thêm master + hợp đồng nhà xe |
| T4 | Chữ in trên nhãn đông lạnh (đóng băng, nhiều định dạng ngày như 年月表示) → độ chính xác thấp, người vẫn phải xác nhận → lợi ích nhỏ |
| B15 | Ý chung chung; rủi ro LLM đưa ra quyết định HACCP / giải phóng lô; quy mô 30–50 người thì sổ tay + đào tạo rẻ hơn |
| B7 + B18 | Cần hệ thống lương / kế toán của khách; chưa biết khách dùng gì |

**Upsale quan trọng còn thiếu**

| Ý mới | Vì sao | Dữ liệu sẵn có |
|---|---|---|
| Nối デジタコ / thiết bị trên xe lấy giờ lái thực tế | F2 bấm tay là điểm yếu nhất của tuân thủ 改善基準告示 2024 (giờ lái thực tế, lái liên tục 4h). Xe tải kinh doanh từ 7t trở lên đã bắt buộc lắp デジタコ [S, chưa kiểm web] | F1, F2, F4b |
| Ghi nhiệt **trong lúc vận chuyển** (logger trên xe), gửi chủ hàng | Base chỉ đo nhiệt xe lúc xuất (D6) và lúc POD; chuỗi lạnh bị đứt ở khâu vận chuyển; chủ hàng thực phẩm hay đòi bằng chứng này | D6, F9, A7 (khoang nhiệt) |
| 点呼 / kiểm tra cồn, 乗務記録 tự sinh | Nghĩa vụ của doanh nghiệp vận tải (輸送安全規則); sinh ra từ F2/F6 | F2, F6, F8 |
| In nhãn lô / pallet / vị trí (GS1-128) | Base có quét (B2, B4, D5) nhưng **không có chức năng in nhãn**; nếu chưa làm ở base thì đây là lỗ hổng, không phải upsale | A3, B2 |
| EDI / API với **chủ hàng** (chỉ thị xuất, ASN, báo nhận / xuất / tồn theo thời gian thực) | Thay T8; H1 hiện chỉ là batch CSV qua SFTP với một ERP | H1 |
| Chia sẻ ảnh hưởng nới 納品期限 theo từng khách | A10 có quy tắc nhưng không có báo cáo "nếu khách X chuyển từ 1/3 sang 1/2 thì giảm được bao nhiêu hàng hủy" — chứng cứ để chủ hàng đàm phán với bán lẻ | A10, C3, D3 |
| Thuê / mua trọn gói máy cầm tay + khảo sát Wi-Fi kho đông lạnh | Phần cứng là doanh thu và là tiền đề của T3/T13 | — |
| Mở rộng hồ sơ thủy sản theo 水産流通適正化法 | Có cơ sở pháp lý cụ thể (xem §3), dùng lại kiến trúc làn truy xuất A5/B3/E6 | A5, B3, E6 |

## 5. Dấu hiệu AI bịa / nội dung chung chung

| Vị trí | Vấn đề |
|---|---|
| Góc G5 nói chung | File đã tự ghi "phải kiểm lại" nhưng không gắn mức tin cậy cho từng ý; B4/B5/B12/B14/B17 dẫn "xu hướng" mà không có ngày hay nguồn |
| T8 | Hiểu sai chuỗi cung ứng (bán lẻ → 3PL) → dấu hiệu sinh ý theo từ khoá |
| B12 "QR cho người tiêu dùng" | Vai trò của nhà sản xuất / bán lẻ, không phải 3PL |
| B13 "gửi thẳng tới hệ thống khách" | Giả định có API thu hồi phía bán lẻ; ở Nhật không có chuẩn như vậy [S] |
| B14, B15, B10 | Ý chung chung của ngành logistics, không neo vào input (RFP, qa, NFR không nhắc) |
| B6 "pallet-ngày" | Mặc định kiểu Mỹ / quốc tế, không theo tập quán Nhật |
| "Đọc 5 nguồn" | Bảng góc nhìn trích `02-prototype/.../README.md` (đường dẫn rút gọn, không kiểm được) và "kiến thức chung của AI" là một trong các nguồn → G5 không truy lại được |
| Số đếm | "15 T / 18 B" bị lệch do T15 là dịch vụ, T14/T9/T11 lẽ ra là B |
| Dẫn file chưa tồn tại | `02-upsale-idea-review-and-selection.md` chưa có trong `07-upsale/` (có thể chủ đích) |

## Câu hỏi mở

- E1 trong base có gồm upload **tự động** theo ca không (quyết định T2 là upsale hay trùng)?
- `non-function-list.md` (IoT 1–5 phút) đã gửi khách chưa? Nếu rồi, cần tài liệu thay đổi trước khi chào T1.
- Khách có tự vận hành đội xe (緑ナンバー) hay thuê ngoài toàn bộ? Câu trả lời quyết định độ ưu tiên của デジタコ, 点呼, B7.
- Trong số chủ hàng của khách có ai là 特定荷主 không? (quyết định giá trị của B5 và B17)
