# Task breakdown — Product B (kho lạnh)

Nguồn duy nhất của backlog: [`05-tasks-progress/01-backlog/product-b-backlog.tsv`](05-tasks-progress/01-backlog/product-b-backlog.tsv).
Bản đọc được: [`product-backlog.md`](05-tasks-progress/01-backlog/product-backlog.md). Issue và board sinh từ TSV bằng script trong
[`05-tasks-progress/tools/`](05-tasks-progress/tools/).

## 1. Nguyên tắc

**Độ mịn**

- Một issue (task) là việc **một người làm xong trong một sprint**: ≤ 24 giờ. Thực tế lớn nhất là 24 giờ (T-302, T-601, T-702, T-803).
- BE, FE và QA tách thành issue riêng cho cùng một màn hình hay API, để gán đúng người và để task QA phụ thuộc task code.
- Mỗi issue truy về ít nhất một tài liệu LAB-4 (cột `spec` trong TSV, link trong body issue).

**Khi nào làm sub-issue / subtask**

- Epic → task dùng **sub-issue** của GitHub: mỗi task là sub-issue của epic, epic hiện % hoàn thành.
- Task → subtask: dùng **checklist trong body issue**, không tạo issue riêng. Subtask 1–10 giờ; giờ của task bằng tổng giờ subtask (script kiểm).
  Tách subtask thành issue riêng chỉ khi nó cần người khác làm hoặc nằm ở sprint khác; trường hợp đó thì tách hẳn thành task.
- Issue làm rõ (`Q-xx`, nhãn `clarification`) là sub-issue của epic mà nó chặn.

**Definition of Done của một task**

1. Đạt cột "Hoàn thành khi" trong TSV (lấy từ quy tắc trong spec, ví dụ "2 phiên song song không phân bổ trùng").
2. Có unit test cho quy tắc nghiệp vụ; task QA của tính năng đó qua 100% case P1.
3. Code đã review, merge vào nhánh chính, deploy lên môi trường dev.
4. Mã lỗi, thông báo khớp `error-codes.md`; không lộ secret.

**Dùng trên Project như thế nào**

| Cấp | Trên GitHub | Field trên board |
|---|---|---|
| Epic | Issue nhãn `epic`; Loại = Epic | SWP = tổng SWP các task con; giờ = tổng giờ task con; không gán Iteration (trải nhiều sprint) |
| Task / bug | Sub-issue của epic, milestone theo sprint | Status, Iteration, Thành viên (giả lập), SWP (đã review), Ước lượng (h), Còn lại (h), Ưu tiên, Ràng buộc, Epic |
| Subtask | Checklist trong body task | Đếm ở "Còn lại (h)" của task |
| Làm rõ | Sub-issue của epic, nhãn `clarification` | Status, Iteration, Thành viên = BRSE, giờ; không có SWP |

## 2. Spec → issue

| Spec (LAB-4) | Epic | Issue / sub-issue | Phần của spec chưa thành issue, vì sao |
|---|---|---|---|
| `_common/adr/ADR-001` | EP-01 | #2 T-101, #3 T-102 | Môi trường staging / prod: ngoài 4 sprint, làm ở giai đoạn trước UAT |
| `_common/api-conventions.md` | EP-01 | #4 T-103 | — |
| `_common/wireframes/` | EP-01 | #5 T-104 | — |
| `system-design/database-design/COLDCHAIN_DB.md` | EP-01, EP-08 | #6 T-105, #49 T-801 | Bảng master chưa có màn quản trị (A2–A9): LAB-4 chưa có spec |
| `_common/adr/ADR-004` | EP-01, EP-09 | #7 T-106, #59 T-903 | Màn quản trị ngưỡng: PREMISE S-02 |
| `_common/COLDCHAIN_DESIGN.md` | EP-01, EP-10 | #9 T-108, #76 T-1001 | Chức năng chỉ có ở mức kiến trúc (HACCP sổ sách, ERP, 12 báo cáo, POD offline…): chờ spec chi tiết vòng sau |
| `_common/api-list.md` | EP-01, 02, 03, 05, 08 | #8 T-107, #12 T-202, #18 T-301, #35 T-505, #53 T-805 | **OUT-6** ngoại lệ 日付逆転: PREMISE S-03 |
| `_common/spec-conventions.md` | EP-03, EP-05 | #31 T-501, #22 T-305 | — |
| `_common/adr/ADR-007`, `auth/LOGIN_SPEC.md` | EP-02 | #11 T-201, #13 T-203, #16 T-206 | — |
| `dashboard/DASHBOARD_SPEC.md` | EP-02 | #14 T-204, #15 T-205 | — |
| `inbound/INBOUND_CHECK_SPEC.md`, `RECEIVE_INBOUND_TECH.md`, `INB_2_API.md` | EP-03 | #19 T-302, #20 T-303, #21 T-304 | — |
| `inventory/INVENTORY_LIST_SPEC.md`, `LOT_DETAIL_SPEC.md` | EP-04 | #24 T-401, #25 T-402, #27 T-404, #28 T-405, #29 T-406 | — |
| `inventory/CHANGE_LOT_STATUS_TECH.md`, `INV_3_API.md` | EP-04 | #26 T-403 | — |
| `_common/adr/ADR-003` | EP-05 | #32 T-502 | — |
| `OUT_2_API.md` | EP-05 | #33 T-503 | — |
| `outbound/ALLOCATE_ORDER_TECH.md`, `OUT_3_API.md`, `_common/adr/ADR-002` | EP-05 | #34 T-504, #37 T-507 | ADR-002 là nguyên tắc (quy tắc trong service, khoá dòng), không thành issue riêng; nằm trong điều kiện Done của T-504 |
| `outbound/ORDER_ALLOCATION_SPEC.md` | EP-05 | #36 T-506 | — |
| `outbound/OUTBOUND_DISPATCH_SPEC.md`, `OUT_4_API.md` | EP-06 | #39 T-601, #40 T-602, #41 T-603 | Phiếu giao bản in (D6 LAB-1): spec ghi "chưa có trong phạm vi bản này" (`OUTBOUND_DISPATCH_SPEC.md` Q6, `DISPATCH_ORDER_TECH.md` "không in phiếu giao") |
| `outbound/DISPATCH_ORDER_TECH.md` | EP-10 | #77 T-1002 | — |
| `_common/adr/ADR-005`, `TMP_1_API.md` | EP-07 | #43 T-701 | Kết nối IoT trực tiếp: ADR-005 để làm option |
| `temperature/IMPORT_LOGGER_FILE_TECH.md` | EP-07 | #44 T-702 | — |
| `TMP_3_API.md`, `temperature/ALARM_QUEUE_SPEC.md` | EP-07 | #45 T-703, #46 T-704, #47 T-705 | — |
| `delivery-scheduling/OPTIMIZE_ROUTES_TECH.md` | EP-08, EP-09 | #50 T-802, #51 T-803, #67 T-911 | — |
| `DLV_1_API.md` | EP-08 | #52 T-804 | — |
| `delivery-scheduling/ROUTE_PLANNING_SPEC.md` | EP-08, EP-09 | #54 T-806, #55 T-807, #70 T-914 | Nút huỷ job trên màn hình (DLV-7 có API, chưa vẽ nút); quyền AUD xem lịch sử phương án (Q7 open) |
| `delivery-scheduling/VALIDATE_DRIVER_HOURS_TECH.md` | EP-09 | #57 T-901, #58 T-902, #61–#66 T-905…T-910, #72 T-916, #73 T-917, #74 T-918 | `R_ANNUAL_BINDING`, `R_OVERTIME_ANNUAL`: LAB-4 đã để v0.1 không sinh vi phạm (cần chấm công cả năm). Ngoại lệ của 告示 (nghỉ chia, 2 tài xế, phà, đường dài): validator áp mức thường, chặt hơn luật |
| `_common/adr/ADR-006` | EP-09 | #68 T-912 | — |
| `DLV_4_API.md` | EP-09 | #69 T-913 | — |
| `delivery-scheduling/DRIVER_SCHEDULE_SPEC.md`, `_common/adr/ADR-008` | EP-09 | #60 T-904, #71 T-915 | Nút báo sự cố bất khả kháng trên màn tài xế: API DLV-8 có (T-916), nút chưa thiết kế |

## 3. Ràng buộc đặc biệt: giới hạn giờ lái xe tải từ 2024

Toàn bộ nằm trong epic **#56 EP-09** (nhãn `GIO-LAI-2024`, field Ràng buộc = "Giờ lái 2024"): 18 task, 89 SWP, 230 giờ.

| Ràng buộc | Issue | Vì sao tách riêng |
|---|---|---|
| Hiểu đúng luật trước khi code (ngày đặc định, 1日 = 24h, 起算日) | #57 T-901, #58 T-902, #78 Q-01, #79 Q-02 | Hiểu sai thì tuyến "hợp lệ" trên hệ thống nhưng vi phạm thật. Cần khách / pháp chế xác nhận, nên phải là việc có hạn và có người chịu trách nhiệm |
| Ngưỡng theo thỏa thuận lao động, có phiên bản theo ngày hiệu lực | #59 T-903 | Ngưỡng khác nhau theo tài xế (284/310h); mọi tuyến phải lưu phiên bản quy tắc đã dùng (ADR-004) |
| Giờ làm thực tế làm đầu vào | #60 T-904 | Không có luật thì không cần ghi sự kiện ca; sửa chỉ bằng sự kiện đảo để giữ bằng chứng |
| Mỗi quy tắc một cửa sổ thời gian | #61 T-905 (dòng thời gian), #62 T-906 (4h liên tục), #63 T-907 (ngày, nghỉ), #64 T-908 (2 ngày, 2 tuần), #65 T-909 (tháng), #66 T-910 (cấp tuyến) | Gộp lại thì task > 24 giờ; tách ra mới test riêng bằng golden case và báo tiến độ từng quy tắc cho khách |
| Đưa vào tối ưu tuyến | #67 T-911 | Chèn điểm nghỉ thay đổi mô hình VRP; giữ EP-08 là VRP thuần để không lẫn rủi ro |
| Không tin kết quả heuristic: kiểm lại độc lập, chặn phát hành | #68 T-912, #69 T-913 | ADR-006; vi phạm HARD phải chặn, WARN phải có lý do |
| Hiển thị cho điều phối và tài xế | #70 T-914, #71 T-915 | Vi phạm phải hiện rõ khoảng thời gian; tài xế xác nhận bản tuyến mới |
| Sự cố bất khả kháng | #72 T-916 | 告示 cho loại thời gian sự cố, nhưng không được ghi đè kết quả gốc |
| Kiểm thử và hiệu năng | #73 T-917, #74 T-918 | Golden case qua 100% là điều kiện phát hành; validator chạy ≤ 2 giây cho 30 xe |

Task ngoài EP-09 có phụ thuộc: #53 T-805 (chỉnh tay điểm dừng phải gọi lại validator T-912) và #54 T-806 (màn lập tuyến, phần vi phạm tách sang T-914).

## 4. Chỗ hở, mâu thuẫn của spec phát hiện khi break

| Spec | Chỗ hở / mâu thuẫn | Xử lý |
|---|---|---|
| `_common/api-list.md` OUT-6 vs LAB-4 PREMISE §2–§3 | PREMISE đổi ngoại lệ 日付逆転 thành thực thể riêng, api-list có OUT-6, nhưng không có API design, không có màn hình, và cũng không có trong danh sách "chưa có spec". Lúc break lần đầu đã sót, phát hiện khi đối chiếu api-list với backlog | đã sửa thiết kế (PREMISE S-03); thêm rủi ro R-08 |
| LAB-1 F1 vs LAB-4 PREMISE §3 | LAB-1 có màn quản trị quy tắc giờ lái; LAB-4 không có spec và không ghi là để vòng sau | đã sửa thiết kế (PREMISE S-02) |
| `VALIDATE_DRIVER_HOURS_TECH.md` Q4 | "1か月", năm 協定 và 起算日 block 2 tuần chưa định nghĩa; T-908, T-909 không viết được điều kiện Done chính xác | giả định (PREMISE A-01) + tạo issue làm rõ (#78) |
| `VALIDATE_DRIVER_HOURS_TECH.md` Q1, `DRIVER_SCHEDULE_SPEC.md` Q1 | Không rõ giờ lái thực tế lấy từ đâu (デジタコ hay sự kiện ca) | giả định (PREMISE A-02) + tạo issue làm rõ (#79) |
| `ALLOCATE_ORDER_TECH.md` Q2 vs `spec-conventions.md` | Tech design hỏi có tính phân bổ chưa xuất vào mốc 日付逆転 không, trong khi spec-conventions chỉ nói `shipment_history` | tạo issue làm rõ (#80); tạm giữ spec (PREMISE mục 3) |
| `spec-conventions.md` §3 dòng 80 | Tự ghi "cách tính trung bình 2 ngày / 2 tuần cần đối chiếu thêm 解釈通達" nhưng không có việc nào để đối chiếu | đã sửa thiết kế (PREMISE S-01): thêm T-901, T-902 làm cổng |
| ADR-007 | Giả định có tenant IdP test của khách nhưng không nêu ai cấp, khi nào | giả định (PREMISE A-03) |
| `ROUTE_PLANNING_SPEC.md` Q3, qa.md #6 | Một hay nhiều kho xuất phát | giả định (PREMISE A-05) |
| `VALIDATE_DRIVER_HOURS_TECH.md` Q5 | `BR_TIME_WINDOW` là HARD hay WARN | để mở: T-910 làm cả hai mức theo cấu hình, chỉ cần khách chọn giá trị trước Sprint 4, không đổi công sức |
| `DRIVER_SCHEDULE_SPEC.md` Q4 | Hàng đợi ngoại tuyến > 8 giờ giữ hay huỷ (NFR-AVL-02 viết cho POD) | để mở: thiết kế đang giữ tiếp; không đổi task, chỉ đổi một tham số |
| `ROUTE_PLANNING_SPEC.md` Q7 | AUD có xem lịch sử phương án trên màn này không | để mở: chỉ thêm quyền đọc, ảnh hưởng < 2 giờ, chờ BrSE |
