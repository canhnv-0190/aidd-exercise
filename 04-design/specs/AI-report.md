# Báo cáo sử dụng AI — LAB-4 (bộ thiết kế Product B)

> Phạm vi: dựng bộ thiết kế chi tiết trong `specs/` từ prototype LAB-2 và kết quả LAB-1.
> Công cụ chính: Claude Code (model Opus) chạy trong VS Code, cùng bộ kit Takumi của công ty.

## 1. Đã dùng những gì

| Công cụ / skill | Dùng vào việc gì |
|---|---|
| Claude Code (phiên chính) | Đọc LAB-1 / LAB-2, viết các file dùng chung, chia việc cho agent, gom kết quả, viết `README.md`, `PREMISE.md`, file này |
| Template spec-standard (pin `9cd03bc`, kèm System Design pin `46de562`) trong kit Takumi | Khung của mọi tài liệu: BM-2-901-50 (DB), -51 (màn hình), -52 (API), -53 (technical design). Chép nguyên vào `_templates/`, kiểm SHA khớp nguồn |
| Hướng dẫn của các skill `up-create-screen-spec`, `up-create-api-design`, `up-create-database-design`, `up-create-detail-design`, `up-create-system-design` | Quy tắc điền template: đánh số item, bảng event, bảng response, frontmatter `id` / `related` |
| 5 agent chạy song song (general-purpose) | A: auth, dashboard, inbound · B: inventory, phân bổ · C: kiểm xuất, nhiệt độ · D: lập tuyến, giờ lái · E: thiết kế DB |
| 1 agent rà chéo độc lập | Rà toàn bộ bộ spec sau khi 5 agent xong (mục 3) |
| Chrome headless + script `capture-wireframe-screenshots.sh` | Chụp 20 ảnh wireframe (layout + annotated) từ HTML |
| mermaid-cli | Xuất 4 sơ đồ ER ra PNG |
| Python (`build-spec-indexes.py`) | Sinh `_index.md` và README từng feature từ frontmatter, khỏi viết tay |
| Trang MHLW (改善基準告示) | Đối chiếu ngưỡng giờ lái 2024 trước khi đưa vào quy tắc |

## 2. Cách viết prompt

**Viết hợp đồng chung trước, rồi mới chia việc.** Trước khi giao cho agent nào, phiên chính viết xong:

- `_common/spec-conventions.md`: danh sách feature và ID, vai trò, toàn bộ quy tắc nghiệp vụ (3 dải nhiệt, 消費期限, khung hạn 1/3–1/2, thứ tự loại lô, 日付逆転, ngưỡng giờ lái R_*), thứ tự khoá dòng;
- `_common/api-list.md`: API ID nào thuộc màn nào, vai trò nào được gọi;
- `_common/error-codes.md`: mã lỗi, mã lý do BR_*, thông báo M_xx.

Mỗi ngưỡng chỉ ghi ở một chỗ (§3 của conventions). Spec feature được dẫn chiếu, không tự đặt lại số.

**Brief của từng agent ghi rõ:**

- phạm vi: màn nào, technical design nào, API design nào;
- file phải đọc: template, sample, conventions, prototype LAB-2 tương ứng;
- quy tắc bắt buộc tuân theo, trích từ conventions;
- luật "**báo chứ không sửa**" với file dùng chung: thiếu API hay mã lỗi thì ghi vào bảng câu hỏi mở và báo về, không tự thêm. Nhờ vậy 5 agent không ghi đè lên nhau;
- cuối báo cáo có trạng thái (DONE / DONE_WITH_CONCERNS / …) và danh sách chỗ thiếu.

**Wireframe trước, spec sau.** Mỗi vùng trên wireframe HTML có nhãn cam (`A-1`, `C-10`…) trùng số item trong bảng của spec. Nhãn ẩn được bằng `?clean`, nên một file HTML ra cả ảnh layout lẫn ảnh annotated.

## 3. Review output của AI thế nào, người tham gia ở đâu

| Vòng | Ai làm | Làm gì |
|---|---|---|
| 1. Tự kiểm | Từng agent | Đối chiếu spec của mình với template và conventions trước khi báo DONE |
| 2. Gom chỗ thiếu | Phiên chính | Đọc báo cáo của 5 agent, bổ sung vào file dùng chung: thêm API (OUT-7, TMP-4, DLV-0/7/9/10, MST-1/2/3), thêm mã BR_* / M_38–M_52, viết thêm `api-conventions.md` |
| 3. Sửa DB | Phiên chính ↔ agent E | 3 lượt nhắn bổ sung cột theo yêu cầu của các spec (inbound_checks, logger_uploads, giải phóng phân bổ mềm, route_plans `failed`…) |
| 4. Xem ảnh | Phiên chính | Mở từng PNG wireframe, ER kiểm chữ tràn, nhãn sai chỗ |
| 5. Rà chéo độc lập | Agent mới, không biết quá trình viết | Kiểm bằng script rồi đọc chỗ bị đánh dấu: mọi API ID / M_xx / BR_* / link ảnh có tồn tại; tên cột trong SQL khớp DB; heading đúng template; menu theo vai trò khớp api-list. Báo cáo: [`plans/reports/261206-lab4-spec-cross-review.md`](../../plans/reports/261206-lab4-spec-cross-review.md) |
| 6. Người duyệt | **Chưa làm** | Mọi tài liệu để trạng thái `draft`, ô Approve trống. Tech Lead cần duyệt trước khi dùng cho LAB-5 |

Người dùng (tôi) tham gia ở: đưa đề bài, chọn hướng ở LAB-1 (stack, AWS Tokyo), hỏi lại khi thấy thiếu (ví dụ câu hỏi về security ở LAB-3 dẫn tới thêm phần bảo mật). Ở LAB-4 phần duyệt chi tiết của người còn mỏng — xem mục 6.

## 4. Vấn đề phát hiện và cách xử lý

| # | Vấn đề | Ai phát hiện | Xử lý |
|---|---|---|---|
| 1 | Hạn review cảnh báo nhiệt = `first_at` + 15 phút → vì CSV logger tải lên sau ca, **mọi cảnh báo quá hạn ngay khi tạo** | Agent C khi viết luồng import | Đổi thành `processed_at` + 15 phút ở conventions, COLDCHAIN_DESIGN, IMPORT_LOGGER_FILE, ALARM_QUEUE, DASHBOARD, DB |
| 2 | Mốc 日付逆転: prototype lấy lần giao gần nhất; đúng ra là hạn lớn nhất đã giao (giao lô hạn ngắn sau lô hạn dài vẫn là đảo ngày) | Phiên chính khi viết conventions | Mốc = `max(expiry_date)` các dòng `SHIPPED` / `OPENING_BALANCE` chưa đảo, kiểm cả lúc phân bổ lẫn lúc xuất. Ghi rõ khác prototype trong `PREMISE.md` |
| 3 | DISPATCH_ORDER khoá sai thứ tự, khoá advisory khác key với ALLOCATE, mốc 日付逆転 tính cả dòng đã đảo → phân bổ và xuất không chặn nhau, có thể lọt đảo ngày | Agent rà chéo | Sửa theo thứ tự khoá chung và cùng một query với ALLOCATE. **Cần Tech Lead ký** |
| 4 | Huỷ lô thì `DELETE` phân bổ, trong khi DB thiết kế giải phóng mềm; 3 query không lọc `released_at IS NULL` | Agent rà chéo | Đổi sang `UPDATE`, thêm điều kiện lọc |
| 5 | 9 chỗ tên cột / trạng thái lệch DB (`check_id`, `photo_urls`, `order_line_allocations.order_id`, job lỗi quay về `draft`…) | Agent rà chéo | Sửa theo `COLDCHAIN_DB.md` |
| 6 | Thiếu API, mã lỗi, quy ước API chung → các spec ghi 37 câu hỏi mở | 5 agent báo về | Bổ sung vào `_common`, agent rà chéo đóng 37 câu hỏi |
| 7 | Menu theo vai trò trên 4 wireframe sai (WM thiếu mục, QA thấy mục không được dùng) | Agent rà chéo | Sửa HTML, chụp lại 8 PNG |
| 8 | Quy tắc dòng CSV lệch (khoảng đo -50 vs -60°C, thiếu `NO_BAND_VERSION`, trùng trong DB có phải lỗi không); màu cận hạn vàng vs đỏ | Agent rà chéo | Phiên chính chốt theo bản chi tiết hơn (tech design, spec + wireframe) để không phải vẽ lại |
| 9 | Thời hạn lưu dữ liệu nhiệt: COLDCHAIN_DESIGN ghi 1 năm, PREMISE ghi 3 năm | Phiên chính | Thống nhất 3 năm (giả định, chờ khách) |
| 10 | Script sinh index cắt sai tên (`ORDER_ALLOCATI`); đếm API sai (37 → 35) | Phiên chính khi xem kết quả | Sửa script, đếm lại |
| 11 | Ngưỡng giờ lái: dễ nhầm giữa 改善基準告示 và 労基法 (960h là giờ làm thêm, không phải ràng buộc) | Phiên chính | Đối chiếu trang MHLW, tách R_OVERTIME_ANNUAL riêng. Cách tính TB 2 ngày / 2 tuần vẫn phải đối chiếu 解釈通達 |
| 12 | Sự cố bất khả kháng: nếu loại hẳn khỏi kiểm tra thì chặt / lỏng hơn luật tuỳ cách hiểu | Agent D | Báo cáo hiện cả kết quả gốc lẫn kết quả đã loại; kiểm phát hành vẫn dùng kết quả gốc; không ghi đè `route_violations` |

## 5. Điểm đặc biệt của cách dùng AI lần này

- **Song song có hợp đồng.** 5 agent viết cùng lúc mà không ghi đè nhau, vì file dùng chung chỉ phiên chính được sửa. Chỗ lệch dồn về một nơi để quyết.
- **Một nguồn cho ngưỡng.** Dải nhiệt, khung hạn, giờ lái chỉ ghi ở conventions §3 và bảng `temperature_band_versions` / quy tắc có phiên bản. Đổi luật không phải sửa từng spec.
- **Wireframe ↔ spec nối bằng nhãn.** Nhãn trên ảnh annotated trùng số item trong bảng, người đọc dò được ngay.
- **Tự động phần cơ học.** Chụp PNG, sinh index, kiểm tham chiếu đều bằng script, chạy lại được khi sửa.
- **Có một vòng rà không bị "neo".** Agent rà chéo không biết quá trình viết nên bắt được lỗi khoá / 日付逆転 mà 5 agent viết và phiên chính đều bỏ sót.

**Tự tin ở:** tính nhất quán tham chiếu (đã kiểm bằng script), quy tắc nghiệp vụ dùng chung, ngưỡng giờ lái (đã đối chiếu MHLW), cấu trúc theo đúng template công ty.

## 6. Điểm yếu và cần cải thiện

| Điểm yếu | Cần làm |
|---|---|
| Người duyệt chi tiết còn ít; đúng sai về nghiệp vụ mới qua AI kiểm AI | Tech Lead / BrSE duyệt trước LAB-5, nhất là phần khoá dòng và 日付逆転 |
| Chưa có xác nhận của khách; nhiều chỗ chạy trên giả định (qa.md #1–#11, cận hạn 7 ngày, lưu 3 năm) | Gửi câu hỏi mở cho khách, cập nhật PREMISE khi có trả lời |
| Đồng thời (H2) mới chứng minh trên giấy | Viết test tranh chấp thật khi code (hai phiên phân bổ cùng lô, phân bổ + xuất cùng khách × SKU) |
| Cách tính TB 2 ngày / 2 tuần chưa đối chiếu 解釈通達 | Đối chiếu trước khi chốt validator |
| Mới phủ các màn cốt lõi: chưa có B1, D1, E2, F1, OUT-6 và một số API chưa có nút trên màn hình | Bổ sung ở vòng thiết kế sau, xem README §5 |
| Sequence diagram chỉ có Mermaid, chưa xuất ảnh | Xuất PNG nếu người đọc không xem được Mermaid |
| Tốn token: 5 agent viết + 1 agent rà (riêng agent rà ~280k token) | Lần sau: viết api-list / error-codes đầy đủ hơn ngay từ đầu để bớt vòng bổ sung; cho agent rà chạy script trước, chỉ đọc chỗ bị đánh dấu (đã làm) |
| Lỗi nặng nhất (khoá / 日付逆転 ở DISPATCH) chỉ lộ ra ở vòng rà cuối | Cho agent rà chéo chạy sớm hơn, ngay sau khi xong cặp ALLOCATE + DISPATCH, thay vì chờ toàn bộ |
