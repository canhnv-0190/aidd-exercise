# Index — spec theo feature

> Sinh tự động từ frontmatter bằng `python3 _common/build-spec-indexes.py` (chạy từ thư mục `specs/`). Tất cả đang là bản nháp AI, chưa có khách duyệt.

17 tài liệu — 10 screen specification · 7 technical design

| ID | Tên tài liệu | Feature | Loại | Version | Updated | Link |
|---|---|---|---|---|---|---|
| SPEC-AUTH-001 | Màn hình đăng nhập (SSO công ty) | auth | SPEC | 0.1.0 | 2026-12-06 | [LOGIN_SPEC.md](auth/screen-specification/LOGIN_SPEC.md) |
| SPEC-DASH-001 | Tổng quan ca làm việc | dashboard | SPEC | 0.1.0 | 2026-12-06 | [DASHBOARD_SPEC.md](dashboard/screen-specification/DASHBOARD_SPEC.md) |
| SPEC-DLV-002 | Lịch trình tài xế (PWA) | delivery-scheduling | SPEC | 0.1.0 | 2026-12-06 | [DRIVER_SCHEDULE_SPEC.md](delivery-scheduling/screen-specification/DRIVER_SCHEDULE_SPEC.md) |
| SPEC-DLV-001 | Lập tuyến giao (điều phối) | delivery-scheduling | SPEC | 0.1.0 | 2026-12-06 | [ROUTE_PLANNING_SPEC.md](delivery-scheduling/screen-specification/ROUTE_PLANNING_SPEC.md) |
| SPEC-DLV-004 | Tối ưu tuyến giao (job nền) | delivery-scheduling | TECH | 0.1.0 | 2026-12-06 | [OPTIMIZE_ROUTES_TECH.md](delivery-scheduling/technical-design/OPTIMIZE_ROUTES_TECH.md) |
| SPEC-DLV-003 | Kiểm tra giờ lái độc lập (validator) | delivery-scheduling | TECH | 0.1.0 | 2026-12-06 | [VALIDATE_DRIVER_HOURS_TECH.md](delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| SPEC-INB-001 | Kiểm hàng nhập (mobile) | inbound | SPEC | 0.1.0 | 2026-12-06 | [INBOUND_CHECK_SPEC.md](inbound/screen-specification/INBOUND_CHECK_SPEC.md) |
| SPEC-INB-002 | Chi tiết xử lý — Ghi kết quả kiểm hàng nhập (INB-2) | inbound | TECH | 0.1.0 | 2026-12-06 | [RECEIVE_INBOUND_TECH.md](inbound/technical-design/RECEIVE_INBOUND_TECH.md) |
| SPEC-INV-001 | Tồn kho theo lô | inventory | SPEC | 0.1.0 | 2026-12-06 | [INVENTORY_LIST_SPEC.md](inventory/screen-specification/INVENTORY_LIST_SPEC.md) |
| SPEC-INV-002 | Chi tiết lô | inventory | SPEC | 0.1.0 | 2026-12-06 | [LOT_DETAIL_SPEC.md](inventory/screen-specification/LOT_DETAIL_SPEC.md) |
| SPEC-INV-003 | Chi tiết xử lý — Đổi trạng thái lô (cách ly / giải phóng / huỷ) | inventory | TECH | 0.1.0 | 2026-12-06 | [CHANGE_LOT_STATUS_TECH.md](inventory/technical-design/CHANGE_LOT_STATUS_TECH.md) |
| SPEC-OUT-001 | Phân bổ lô cho đơn xuất | outbound | SPEC | 0.1.0 | 2026-12-06 | [ORDER_ALLOCATION_SPEC.md](outbound/screen-specification/ORDER_ALLOCATION_SPEC.md) |
| SPEC-OUT-005 | Kiểm xuất trên máy cầm tay (出荷検品) | outbound | SPEC | 0.1.0 | 2026-12-06 | [OUTBOUND_DISPATCH_SPEC.md](outbound/screen-specification/OUTBOUND_DISPATCH_SPEC.md) |
| SPEC-OUT-002 | Chi tiết xử lý — Phân bổ lô cho đơn xuất | outbound | TECH | 0.1.0 | 2026-12-06 | [ALLOCATE_ORDER_TECH.md](outbound/technical-design/ALLOCATE_ORDER_TECH.md) |
| SPEC-OUT-006 | Chi tiết xử lý — Kiểm xuất và ghi lịch sử giao | outbound | TECH | 0.1.0 | 2026-12-06 | [DISPATCH_ORDER_TECH.md](outbound/technical-design/DISPATCH_ORDER_TECH.md) |
| SPEC-TMP-001 | Hàng đợi cảnh báo nhiệt và import CSV datalogger | temperature | SPEC | 0.1.0 | 2026-12-06 | [ALARM_QUEUE_SPEC.md](temperature/screen-specification/ALARM_QUEUE_SPEC.md) |
| SPEC-TMP-002 | Chi tiết xử lý — Import CSV datalogger, đánh giá ngưỡng, gộp cảnh báo, nhắc quá hạn | temperature | TECH | 0.1.0 | 2026-12-06 | [IMPORT_LOGGER_FILE_TECH.md](temperature/technical-design/IMPORT_LOGGER_FILE_TECH.md) |

Thiết kế hệ thống: [database-design/_index.md](./system-design/database-design/_index.md) · [api-design/_index.md](./system-design/api-design/_index.md) · [_common/COLDCHAIN_DESIGN.md](./_common/COLDCHAIN_DESIGN.md)
