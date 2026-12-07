# Báo cáo LAB-5 — Break task, GitHub Project và báo cáo tiến độ (Product B, kho lạnh)

> Đầu vào: bộ thiết kế LAB-4 [`04-design/specs/`](../04-design/specs/). Sprint 1 là **giả lập**; backlog, ước lượng, issue và board là thật.

## 1. Kết quả nộp

| Yêu cầu đề bài | Kết quả | File / link |
|---|---|---|
| Break epic → task / subtask, mỗi task có SP + giờ | 10 epic · 67 task · 184 subtask · 291 SP · 931 giờ | [product-backlog.md](./01-backlog/product-backlog.md) (sinh từ [product-b-backlog.tsv](./01-backlog/product-b-backlog.tsv)) |
| Đưa vào GitHub Project thật | 77 issue (10 epic + 67 task), task là sub-issue của epic; milestone theo sprint; board có trạng thái, SP, giờ, sprint, người phụ trách | [GitHub Project](https://github.com/users/canhnv-0190/projects/1) · [Issues](https://github.com/canhnv-0190/aidd-exercise/issues) |
| Báo cáo tiến độ mẫu 1 sprint | Sprint 1 (15–26/02/2027): trạng thái task, burndown, rủi ro trễ, đề nghị khách hỗ trợ | [2027-02-26-sprint-01-progress-report.md](./04-progress-reports/weekly/2027-02-26-sprint-01-progress-report.md) |
| Tách riêng hạng mục chịu ràng buộc giờ lái 2024 | Epic riêng EP-09 + nhãn `GIO-LAI-2024` + field "Ràng buộc" trên board | Mục 3 |

Tài liệu đi kèm: [kế hoạch Sprint 1](./03-sprints/sprint-01/sprint-01-plan.md) · [sổ rủi ro](./05-risks-issues-qa/risk-register.md) · script trong [`tools/`](./tools/).

## 2. Cách break task

**Nguồn và truy vết.** Mỗi screen spec, technical design, API design của LAB-4 sinh ra ít nhất một task. Mỗi task có link tới tài liệu thiết kế làm căn cứ và cột "Hoàn thành khi" lấy từ quy tắc trong spec, nên không có task kiểu "làm màn X" chung chung.

**Quy tắc kích thước**

- Task ≤ 8 SP và ≤ 24 giờ; lớn hơn thì tách. Kết quả: task lớn nhất 24 giờ (T-302, T-601, T-702, T-803).
- Giờ của task = tổng giờ subtask (script kiểm). Subtask 1–10 giờ.
- SP theo Fibonacci, đo độ phức tạp và độ chưa chắc chắn; giờ đo công sức. Hai con số được ước lượng riêng, không quy đổi cứng.
- BE, FE, QA tách task riêng, để gán đúng người và để task QA phụ thuộc task code.

**Thứ tự sprint** theo lịch LAB-1 (4 sprint, tuần 7–15, M3 code complete 16/04/2027), có một điều chỉnh: kéo 2 task giờ lái (spike luật, phiên bản quy tắc) lên Sprint 1 và bộ ca kiểm thử luật lên Sprint 2 để hỏi khách sớm.

| Sprint | Task | SP | Giờ | Giờ lái 2024 |
|---|---|---|---|---|
| S0 chuẩn bị | 4 | 18 | 64 | 0 |
| S1 15–26/02 | 17 | 64 | 212 | 23 h |
| S2 01–12/03 | 14 | 63 | 203 | 14 h |
| S3 15–26/03 | 15 | 67 | 212 | 65 h |
| S4 29/03–16/04 | 17 | 79 | 240 | 128 h |

## 3. Ràng buộc giờ lái 2024 ảnh hưởng thế nào tới break task và effort

**Tách riêng thay vì gộp vào "lập tuyến".** EP-08 chỉ giữ phần tối ưu tuyến thuần (khung giờ, tải trọng, khoang nhiệt). Mọi việc phát sinh vì luật giờ lái nằm ở **EP-09: 18 task · 74 SP · 230 giờ (25% tổng giờ)**. Trên board lọc được bằng field "Ràng buộc = Giờ lái 2024" hoặc nhãn `GIO-LAI-2024`.

**Luật làm phát sinh những task mà nếu không có luật thì không cần:**

| Nhóm | Task | Giờ | Vì sao luật đòi |
|---|---|---|---|
| Hiểu luật cho đúng | T-901 spike 解釈通達, T-902 bộ golden case | 26 | Ngày đặc định, 1日 = 24h, 起算日 dễ hiểu sai; sai là tuyến "hợp lệ" trên hệ thống nhưng vi phạm thật |
| Dữ liệu | T-903 phiên bản quy tắc + thỏa thuận lao động, T-904 ghi giờ làm | 26 | Ngưỡng đổi theo thỏa thuận (284/310h); cần giờ làm thực tế làm đầu vào |
| Mỗi quy tắc một task | T-905 dòng thời gian ca, T-906–T-910 | 74 | Mỗi quy tắc có cửa sổ thời gian riêng (4h liên tục, 24h, 2 ngày, block 14 ngày, tháng); gộp lại thì task > 24 giờ và khó kiểm |
| Đưa vào tối ưu + chặn | T-911 chèn điểm nghỉ, T-912 validator độc lập, T-913 chặn phát hành | 46 | ADR-006: không tin kết quả heuristic cho việc tuân thủ, phải kiểm lại độc lập |
| Giao diện, sự cố, kiểm thử | T-914, T-915, T-916, T-917, T-918 | 58 | Vi phạm phải hiện rõ, có lý do khi WARN; sự cố bất khả kháng báo cáo riêng |

**So với LAB-1:** các dòng LAB-1 liên quan giờ lái (F1, F2, F4b, F7, F8) cộng lại khoảng 220 giờ BE + FE + QA, mỗi chức năng là một dòng. LAB-5 ra 230 giờ, tổng gần bằng nhưng cấu trúc khác:

- thêm spike + golden case (26h) và validator độc lập (24h);
- bớt màn quản trị quy tắc (F1 UI), chưa có thiết kế LAB-4;
- POD offline (F9) không tính vào đây.

**Ảnh hưởng tới lịch:** 128 / 240 giờ của Sprint 4 là giờ lái, nằm trên một chuỗi phụ thuộc dài. Đây là rủi ro lớn nhất của mốc M3 (R-03 trong sổ rủi ro).

## 4. GitHub Project

| Thành phần | Cách làm |
|---|---|
| Issue | 1 issue / epic, 1 issue / task. Tiêu đề có mã (`T-302 …`); body có SP, giờ, sprint, phụ thuộc (link issue), link thiết kế, subtask dạng checklist, "Hoàn thành khi" |
| Phân cấp | Task là **sub-issue** của epic (GitHub hiện tiến độ % ở epic) |
| Sprint | Milestone theo sprint (có hạn) + field `Sprint` trên board |
| Field board | Status (Todo / In Progress / In Review / Blocked / Done), Story Points, Ước lượng (h), Còn lại (h), Epic, Loại, Ưu tiên, Ràng buộc, Thành viên (giả lập) |
| Gán việc | Repo chỉ có 1 tài khoản thật nên issue Sprint 0–1 gán cho tài khoản này; người phụ trách giả lập (TL, BE1, FE1, QA1…) ở field "Thành viên" |
| Trạng thái | Sprint 0 và task Done của Sprint 1 đã đóng; task dở dang mang trạng thái cuối Sprint 1 |
| Tái lập | `tools/create-github-issues-from-backlog.py` và `tools/sync-github-project-board.py` đọc TSV, chạy lại không tạo trùng |

## 5. Báo cáo tiến độ Sprint 1 (giả lập)

- 13 / 17 task Done; 45 / 64 SP; 191 / 209 giờ; còn 21 giờ chuyển Sprint 2; +3 giờ phạm vi (bug biên -18°C).
- Kịch bản: IdP test của khách bàn giao trễ 4 ngày → đăng nhập thật, test phân quyền, test dashboard dở dang. Burndown chậm nửa đầu, bắt kịp giữa sprint, đi ngang 2 ngày cuối.
- Báo cáo viết để gửi khách: không lộ chi phí, nêu rõ việc cần khách làm và hạn.

## 6. Cách dùng AI và tự đánh giá

**Quy trình**

- Claude Code đọc LAB-4 và LAB-1, đề xuất cấu trúc epic, viết backlog dạng TSV, script kiểm tra (giờ task = tổng subtask, SP Fibonacci, ≤ 24 giờ, phụ thuộc tồn tại, tải từng người / sprint), script sinh markdown, burndown SVG, issue và board.
- Người kiểm: con số tải từng người, thứ tự sprint, nội dung báo cáo gửi khách.

**Lỗi đã bắt được trong quá trình**

- TSV lệch cột ở dòng subtask, dòng epic và cột phụ thuộc: phát hiện bằng script, đã chuẩn hoá.
- 6 đường dẫn ADR sai tên file: đã kiểm từng đường dẫn và sửa.

**Tự tin**

- Mỗi task truy về một tài liệu thiết kế.
- Số liệu nhất quán giữa TSV, markdown, issue và board vì sinh từ một nguồn.
- Phần giờ lái tách bạch.

**Còn yếu**

- Giờ ước lượng chưa hiệu chỉnh bằng dữ liệu đội thật.
- Sprint 1 là kịch bản do AI dựng, không phải số liệu thật.
- Backlog chỉ phủ phạm vi đã thiết kế ở LAB-4; các chức năng chưa có thiết kế chi tiết (master, ERP, HACCP sổ sách, báo cáo…) chưa có trong backlog.
- Board chỉ có 1 người thật nên phần "gán việc" mang tính minh họa.
