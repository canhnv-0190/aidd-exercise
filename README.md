# Hệ thống quản lý kho lạnh — LAB-5 · B120190 · Product B

## Tổng quan

- **Đầu vào:** bộ thiết kế LAB-4 nộp ngày **07/12/2026** (commit `385a431`, thư mục [`04-design/specs/`](04-design/specs/)).
- **PREMISE có thay đổi so với LAB-4:** có, 3 điểm về phạm vi spec, 6 giả định cho các câu hỏi spec còn mở. Chi tiết ở [PREMISE.md](PREMISE.md).
- **Backlog:** 10 epic · 67 task · 184 subtask, cộng 3 issue làm rõ gửi khách. Tổng **366 SWP** (đã có người duyệt) và **931 giờ**.
- **Ràng buộc giờ lái 2024:** tách thành epic riêng EP-09: 18 task, 89 SWP, 230 giờ (25% tổng giờ).
- **Sprint giả lập:** Iteration **Sprint 1** (15–26/02/2027). Kết quả: 13/17 issue Done, 62/87 SWP, còn 21 giờ chuyển sang Sprint 2.

## Đường dẫn

| Nội dung | Link |
|---|---|
| Repo | https://github.com/canhnv-0190/aidd-exercise |
| GitHub Project | https://github.com/users/canhnv-0190/projects/1 |
| Báo cáo HTML của skill SWP | [`reports/estimate-swp-product-b-lab5-20261207.html`](reports/estimate-swp-product-b-lab5-20261207.html) |

Repo và Project đều để public. Ngày 07/12/2026 đã thử mở cả hai trong cửa sổ ẩn danh, không đăng nhập: mở được.

## Cấu trúc repo

| File / thư mục | Nội dung |
|---|---|
| `README.md` | File này |
| `PREMISE.md` | Những gì thay đổi so với LAB-4: spec thêm / bỏ / sửa, giả định, hướng đã chốt |
| `task-breakdown.md` | Nguyên tắc break, bảng spec → issue, ràng buộc giờ lái 2024, chỗ hở của spec |
| `estimate.md` | Issue mẫu đã duyệt SWP, cách ra số giờ, tổng theo epic, so với LAB-1 |
| `progress-report.md` | Báo cáo tiến độ Iteration Sprint 1 (giả lập): trạng thái, burndown, rủi ro trễ |
| `AI-report.md` | Skill và prompt đã dùng, cách review đầu ra AI, bài học |
| `reports/` | Báo cáo HTML của skill `tkm:estimate-swp` (SWP của 67 issue, 10 epic) |
| `01-estimate/` | LAB-1: yêu cầu đầu vào, function list 50 chức năng, WBS, ước lượng, proposal |
| `02-prototype/` | LAB-2: prototype Next.js + Supabase chạy thật, giả thuyết phạm vi, đánh giá |
| `03-project-setup/` | Khung khởi động dự án: charter, RACI, môi trường, chuyển prototype sang code chính |
| `04-design/` | LAB-4: PREMISE, 10 screen spec, 7 technical design, API, DB, 8 ADR |
| `05-tasks-progress/` | LAB-5 chi tiết: backlog TSV (nguồn duy nhất), sprint, burndown, sổ rủi ro, báo cáo gửi khách, script tạo issue và đồng bộ board |
| `06-monitoring-kpi/` | Khung cho giai đoạn đo KPI (chưa dùng ở LAB-5) |
| `07-upsale/` | LAB-3: danh sách ý tưởng upsale, chọn lọc, đề xuất gửi khách |
| `docs/`, `src/`, `templates/` | Chỗ dành cho tài liệu codebase, mã nguồn chính thức, mẫu dùng chung (chưa dùng ở LAB-5) |
| `plans/reports/` | Báo cáo review do agent viết ở LAB-3, LAB-4 |

## Spec → epic

| Spec (LAB-4) | Epic | Ghi chú |
|---|---|---|
| `_common/COLDCHAIN_DESIGN.md`, ADR-001, `api-conventions.md`, `wireframes/`, `COLDCHAIN_DB.md` (phần chung), ADR-004 (dải nhiệt) | #1 — EP-01 Nền tảng kỹ thuật | Hạ tầng, khung BE/FE, schema, master, worker |
| `auth/LOGIN_SPEC.md`, `dashboard/DASHBOARD_SPEC.md`, ADR-007 | #10 — EP-02 Đăng nhập, phân quyền, dashboard | |
| `inbound/INBOUND_CHECK_SPEC.md`, `RECEIVE_INBOUND_TECH.md`, `INB_2_API.md` | #17 — EP-03 Nhập hàng | Gồm bug T-305 phát sinh trong sprint |
| `inventory/INVENTORY_LIST_SPEC.md`, `LOT_DETAIL_SPEC.md`, `CHANGE_LOT_STATUS_TECH.md`, `INV_3_API.md` | #23 — EP-04 Tồn kho và trạng thái lô | |
| `outbound/ORDER_ALLOCATION_SPEC.md`, `ALLOCATE_ORDER_TECH.md`, `OUT_2_API.md`, `OUT_3_API.md`, ADR-003 | #30 — EP-05 Phân bổ đơn xuất | OUT-6 (ngoại lệ 日付逆転) chưa có issue: xem PREMISE S-03 |
| `outbound/OUTBOUND_DISPATCH_SPEC.md`, `OUT_4_API.md` | #38 — EP-06 Kiểm hàng xuất | |
| `temperature/ALARM_QUEUE_SPEC.md`, `IMPORT_LOGGER_FILE_TECH.md`, `TMP_1_API.md`, `TMP_3_API.md`, ADR-005 | #42 — EP-07 Nhiệt độ và cảnh báo HACCP | |
| `delivery-scheduling/ROUTE_PLANNING_SPEC.md`, `OPTIMIZE_ROUTES_TECH.md`, `DLV_1_API.md` (phần VRP) | #48 — EP-08 Lập tuyến giao hàng | Chỉ phần tối ưu tuyến thuần |
| `VALIDATE_DRIVER_HOURS_TECH.md`, `DRIVER_SCHEDULE_SPEC.md`, `DLV_4_API.md`, ADR-006, ADR-004 (quy tắc giờ lái), phần giờ lái của `ROUTE_PLANNING_SPEC.md` và `OPTIMIZE_ROUTES_TECH.md` | #56 — EP-09 Tuân thủ giờ lái 2024 | Epic riêng cho ràng buộc đặc biệt |
| `DISPATCH_ORDER_TECH.md` (tranh chấp), `COLDCHAIN_DESIGN.md` (luồng chính) | #75 — EP-10 Chất lượng xuyên suốt | E2E, test đồng thời |
