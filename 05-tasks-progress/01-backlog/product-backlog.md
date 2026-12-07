# Product backlog — Product B (kho lạnh)

> Sinh tự động từ [`product-b-backlog.tsv`](./product-b-backlog.tsv) bằng `tools/render-backlog-markdown.py`. Sửa TSV rồi chạy lại, không sửa tay file này.
> Nguồn: bộ thiết kế LAB-4 [`04-design/specs/`](../../04-design/specs/). Mỗi task dẫn link tới tài liệu thiết kế làm căn cứ.

## 1. Tổng quan

- **10 epic · 67 task · 184 subtask · 291 SP · 931 giờ.**
- Quy tắc tách: task ≤ 8 SP và ≤ 24 giờ; giờ của task = tổng giờ subtask; SP theo Fibonacci (1, 2, 3, 5, 8), phản ánh độ phức tạp và độ chưa chắc chắn, không quy đổi cứng từ giờ.
- Task chịu ràng buộc giờ lái 2024 gắn nhãn `GIO-LAI-2024` và gom riêng vào **EP-09**: 18 task · 74 SP · 230 giờ (25% tổng giờ).

| Epic | Tên | Task | SP | Giờ | Sprint |
|---|---|---|---|---|---|
| [EP-01](https://github.com/canhnv-0190/aidd-exercise/issues/1) | Nền tảng kỹ thuật (hạ tầng, khung BE/FE, master dùng chung) | 8 | 32 | 116 | S0, S1 |
| [EP-02](https://github.com/canhnv-0190/aidd-exercise/issues/10) | Đăng nhập, phân quyền, dashboard | 6 | 22 | 68 | S1 |
| [EP-03](https://github.com/canhnv-0190/aidd-exercise/issues/17) | Nhập hàng (kiểm hàng nhập, cách ly theo dải nhiệt) | 5 | 22 | 69 | S1 |
| [EP-04](https://github.com/canhnv-0190/aidd-exercise/issues/23) | Tồn kho và trạng thái lô | 6 | 19 | 74 | S2 |
| [EP-05](https://github.com/canhnv-0190/aidd-exercise/issues/30) | Phân bổ đơn xuất (消費期限, khung hạn, 日付逆転, FEFO) | 7 | 39 | 115 | S2 |
| [EP-06](https://github.com/canhnv-0190/aidd-exercise/issues/38) | Kiểm hàng xuất | 3 | 16 | 50 | S3 |
| [EP-07](https://github.com/canhnv-0190/aidd-exercise/issues/42) | Nhiệt độ và cảnh báo HACCP | 5 | 22 | 73 | S3 |
| [EP-08](https://github.com/canhnv-0190/aidd-exercise/issues/48) | Lập tuyến giao hàng (VRP: khung giờ, tải trọng, khoang nhiệt) | 7 | 37 | 112 | S4 |
| [EP-09](https://github.com/canhnv-0190/aidd-exercise/issues/56) | Tuân thủ giới hạn giờ lái 2024 (改善基準告示) ⚠ giờ lái 2024 | 18 | 74 | 230 | S1, S2, S3, S4 |
| [EP-10](https://github.com/canhnv-0190/aidd-exercise/issues/75) | Chất lượng xuyên suốt (E2E, đồng thời) | 2 | 8 | 24 | S3 |
| | **Tổng** | **67** | **291** | **931** | |

## 2. Theo sprint

| Sprint | Task | SP | Giờ | Trong đó giờ lái 2024 |
|---|---|---|---|---|
| Sprint 0 (chuẩn bị, tuần 3–5) | 4 | 18 | 64 | 0 h (0 task) |
| Sprint 1 (15–26/02/2027) | 17 | 64 | 212 | 23 h (2 task) |
| Sprint 2 (01–12/03) | 14 | 63 | 203 | 14 h (1 task) |
| Sprint 3 (15–26/03) | 15 | 67 | 212 | 65 h (5 task) |
| Sprint 4 (29/03–16/04, 3 tuần) | 17 | 79 | 240 | 128 h (10 task) |

## 3. Chi tiết theo epic

### EP-01 — Nền tảng kỹ thuật (hạ tầng, khung BE/FE, master dùng chung)

Căn cứ: [COLDCHAIN_DESIGN](../../04-design/specs/_common/COLDCHAIN_DESIGN.md) · 8 task · 32 SP · 116 giờ

| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |
|---|---|---|---|---|---|---|---|---|---|
| [T-101](https://github.com/canhnv-0190/aidd-exercise/issues/2) | Hạ tầng AWS dev/test bằng Terraform | INFRA | 5 | 16 | S0 |  | VPC, ECS Fargate, RDS PostgreSQL 16, ElastiCache Redis, S3 (8h)<br>ALB, CloudFront, WAF, Route 53 (4h)<br>Secrets Manager, IAM role theo service (4h) | terraform apply dựng lại được môi trường dev từ đầu; không có secret trong repo | [ADR-001-target-architecture-modular-monolith-aws](../../04-design/specs/_common/adr/ADR-001-target-architecture-modular-monolith-aws.md) |
| [T-102](https://github.com/canhnv-0190/aidd-exercise/issues/3) | CI/CD GitHub Actions → ECR → ECS | INFRA | 3 | 10 | S0 | T-101 | Pipeline build + test BE/FE/optimizer (6h)<br>Deploy tự động lên dev, rollback 1 bước (4h) | Merge vào main tự build, test, deploy lên dev | [ADR-001-target-architecture-modular-monolith-aws](../../04-design/specs/_common/adr/ADR-001-target-architecture-modular-monolith-aws.md) |
| [T-103](https://github.com/canhnv-0190/aidd-exercise/issues/4) | Khung NestJS modular monolith theo quy ước API chung | TL | 5 | 18 | S0 |  | Khung module, config, logging (6h)<br>Bộ lọc lỗi chung, correlation ID, rate limit (6h)<br>Middleware Idempotency-Key (Redis 24h) + CSRF (6h) | Mọi lỗi trả đúng một dạng error-codes §1; có X-Correlation-Id; Idempotency-Key chạy với 1 API mẫu | [api-conventions](../../04-design/specs/_common/api-conventions.md) |
| [T-104](https://github.com/canhnv-0190/aidd-exercise/issues/5) | Khung Next.js: layout, sidebar theo vai trò, component dùng chung | FE1 | 5 | 20 | S0 |  | Shell ứng dụng, i18n, giờ JST (8h)<br>Sidebar theo vai trò (4h)<br>Bảng, form, dialog xác nhận dùng chung (8h) | Sidebar hiện đúng menu 8 vai trò theo api-list; bảng/form dùng chung có trạng thái loading/empty/error | [README](../../04-design/specs/_common/wireframes/README.md) |
| [T-105](https://github.com/canhnv-0190/aidd-exercise/issues/6) | Schema DB nền: bảng master, audit_events, công cụ migration | DATA | 5 | 18 | S1 | T-101 | Migration bảng master (SKU, khách, nhà cung cấp, vị trí) (8h)<br>audit_events + service ghi audit (6h)<br>Dữ liệu mẫu cho dev/test (4h) | Migration chạy lên/xuống sạch; mọi thao tác ghi sinh audit_events | [COLDCHAIN_DB](../../04-design/specs/system-design/database-design/COLDCHAIN_DB.md) |
| [T-106](https://github.com/canhnv-0190/aidd-exercise/issues/7) | Phiên bản dải nhiệt + API MST-2 | BE1 | 3 | 13 | S1 | T-105 | Bảng temperature_band_versions + truy vấn theo ngày (6h)<br>API MST-2 (4h)<br>Unit test biên 3 dải (3h) | Tra ngưỡng theo ngày đúng khoảng [from, to); biên 0/5/15/25/-18°C tính cả biên | [ADR-004-versioned-temperature-bands-and-driving-rules](../../04-design/specs/_common/adr/ADR-004-versioned-temperature-bands-and-driving-rules.md) |
| [T-107](https://github.com/canhnv-0190/aidd-exercise/issues/8) | Master xe/khoang nhiệt và tài xế (MST-1, MST-3) | BE2 | 3 | 11 | S1 | T-105 | Bảng vehicles, compartments, drivers (4h)<br>API MST-1, MST-3 (4h)<br>Test (3h) | Trả xe kèm khoang theo dải; tài xế kèm cờ thỏa thuận lao động | [api-list](../../04-design/specs/_common/api-list.md) |
| [T-108](https://github.com/canhnv-0190/aidd-exercise/issues/9) | Worker BullMQ + trạng thái job dùng chung | TL | 3 | 10 | S1 | T-103 | Service worker, hàng đợi (6h)<br>Trạng thái job, retry, dead-letter (4h) | Job có trạng thái queued/running/done/failed, retry có giới hạn, xem được qua API | [COLDCHAIN_DESIGN](../../04-design/specs/_common/COLDCHAIN_DESIGN.md) |

### EP-02 — Đăng nhập, phân quyền, dashboard

Căn cứ: [LOGIN_SPEC](../../04-design/specs/auth/screen-specification/LOGIN_SPEC.md) · 6 task · 22 SP · 68 giờ

| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |
|---|---|---|---|---|---|---|---|---|---|
| [T-201](https://github.com/canhnv-0190/aidd-exercise/issues/11) | Đăng nhập OIDC qua Cognito, phiên cookie (AUTH-1/2/3) | TL | 8 | 20 | S1 | T-103 | Cấu hình Cognito broker + IdP test (6h)<br>Callback PKCE, tạo phiên (8h)<br>CSRF token, hết hạn phiên (4h)<br>Đăng xuất (2h) | Đăng nhập bằng IdP khách (hoặc IdP test), MFA cho ADM/QA/DSP, cookie HttpOnly, đăng xuất huỷ phiên | [ADR-007-oidc-login-and-rbac-in-api](../../04-design/specs/_common/adr/ADR-007-oidc-login-and-rbac-in-api.md) |
| [T-202](https://github.com/canhnv-0190/aidd-exercise/issues/12) | Guard RBAC 8 vai trò + AUTH-4 | BE1 | 3 | 12 | S1 | T-201 | Guard vai trò theo api-list (6h)<br>API /me (2h)<br>Test ma trận 403 (4h) | Ma trận vai trò × API trong api-list có test 200/403 cho từng ô | [api-list](../../04-design/specs/_common/api-list.md) |
| [T-203](https://github.com/canhnv-0190/aidd-exercise/issues/13) | Màn LOGIN | FE2 | 2 | 6 | S1 | T-201 | Trang đăng nhập + chuyển hướng (4h)<br>Trạng thái lỗi (2h) | Đúng các trạng thái trong spec (chuyển hướng, lỗi IdP, phiên hết hạn) | [LOGIN_SPEC](../../04-design/specs/auth/screen-specification/LOGIN_SPEC.md) |
| [T-204](https://github.com/canhnv-0190/aidd-exercise/issues/14) | API DASH-1 tổng hợp | BE2 | 3 | 9 | S1 | T-105 | Truy vấn tổng hợp (6h)<br>Test (3h) | Số liệu tồn theo dải, lô cách ly, cảnh báo mở/quá hạn khớp dữ liệu mẫu | [DASHBOARD_SPEC](../../04-design/specs/dashboard/screen-specification/DASHBOARD_SPEC.md) |
| [T-205](https://github.com/canhnv-0190/aidd-exercise/issues/15) | Màn DASHBOARD | FE2 | 3 | 11 | S1 | T-204 | Các thẻ số liệu (6h)<br>Hiển thị theo vai trò (3h)<br>Huy hiệu cảnh báo quá hạn (2h) | Thẻ hiển thị theo vai trò đúng spec; cảnh báo quá hạn tô đỏ | [DASHBOARD_SPEC](../../04-design/specs/dashboard/screen-specification/DASHBOARD_SPEC.md) |
| [T-206](https://github.com/canhnv-0190/aidd-exercise/issues/16) | QA: test case + chạy test đăng nhập, phân quyền, dashboard | QA1 | 3 | 10 | S1 | T-202 | Viết test case (5h)<br>Chạy test (5h) | Test case đã review; 100% case P1 đã chạy, bug ghi issue | [LOGIN_SPEC](../../04-design/specs/auth/screen-specification/LOGIN_SPEC.md) |

### EP-03 — Nhập hàng (kiểm hàng nhập, cách ly theo dải nhiệt)

Căn cứ: [INBOUND_CHECK_SPEC](../../04-design/specs/inbound/screen-specification/INBOUND_CHECK_SPEC.md) · 5 task · 22 SP · 69 giờ

| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |
|---|---|---|---|---|---|---|---|---|---|
| [T-301](https://github.com/canhnv-0190/aidd-exercise/issues/18) | API INB-1 dòng nhập dự kiến + gợi ý vị trí | BE2 | 3 | 12 | S1 | T-105 | Truy vấn dòng nhập (5h)<br>Gợi ý vị trí theo dải và sức chứa (4h)<br>Test (3h) | Trả dòng nhập theo ngày/trạng thái kèm dải hiệu lực và suggested_locations đúng dải | [api-list](../../04-design/specs/_common/api-list.md) |
| [T-302](https://github.com/canhnv-0190/aidd-exercise/issues/19) | API INB-2 ghi kiểm hàng nhập: nhận / cách ly / từ chối | BE1 | 8 | 24 | S1 | T-106, T-301 | Validate dải nhiệt, truy xuất gạo/bò (6h)<br>Transaction tạo lô / cách ly / từ chối (8h)<br>Idempotency + ảnh lên S3 (5h)<br>Test biên nhiệt 3 dải và các nhánh (5h) | Ngoài dải → lô CÁCH LY; bao bì hỏng → từ chối, không tạo lô; thiếu nguồn gốc gạo / mã bò sai → chặn; gửi lại cùng key không tạo lô thứ hai | [RECEIVE_INBOUND_TECH](../../04-design/specs/inbound/technical-design/RECEIVE_INBOUND_TECH.md) |
| [T-303](https://github.com/canhnv-0190/aidd-exercise/issues/20) | Màn INBOUND_CHECK | FE1 | 5 | 16 | S1 | T-302 | Form kiểm hàng + gợi ý dải (8h)<br>Chụp và tải ảnh (4h)<br>Trạng thái kết quả (nhận / cách ly / từ chối) (4h) | Đủ item, validate, trạng thái theo spec; ảnh chụp từ camera điện thoại | [INBOUND_CHECK_SPEC](../../04-design/specs/inbound/screen-specification/INBOUND_CHECK_SPEC.md) |
| [T-304](https://github.com/canhnv-0190/aidd-exercise/issues/21) | QA nhập hàng | QA1 | 5 | 14 | S1 | T-303 | Viết test case (biên 3 dải, gạo, bò) (6h)<br>Chạy test (8h) | Có case biên cho cả 3 dải và truy xuất gạo/bò; 100% case P1 đã chạy | [INBOUND_CHECK_SPEC](../../04-design/specs/inbound/screen-specification/INBOUND_CHECK_SPEC.md) |
| [T-305](https://github.com/canhnv-0190/aidd-exercise/issues/22) | [Bug] Hàng ở đúng -18°C bị xếp ngoài dải 冷凍 (phát sinh giữa Sprint 1) | BE1 | 1 | 3 | S1 | T-302 | Sửa so sánh biên, thêm test (2h)<br>QA test lại (1h) | Biên ≤ -18°C tính là trong dải; thêm test biên -18.0 / -17.9 | [spec-conventions](../../04-design/specs/_common/spec-conventions.md) |

### EP-04 — Tồn kho và trạng thái lô

Căn cứ: [INVENTORY_LIST_SPEC](../../04-design/specs/inventory/screen-specification/INVENTORY_LIST_SPEC.md) · 6 task · 19 SP · 74 giờ

| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |
|---|---|---|---|---|---|---|---|---|---|
| [T-401](https://github.com/canhnv-0190/aidd-exercise/issues/24) | API INV-1 tra cứu lô (lọc, sắp FEFO, phân trang) | BE2 | 3 | 12 | S2 | T-302 | Truy vấn + bộ lọc (6h)<br>Phân trang, sắp xếp (3h)<br>Test (3h) | Đủ bộ lọc trong api-list; mặc định sắp theo hạn tăng dần | [INVENTORY_LIST_SPEC](../../04-design/specs/inventory/screen-specification/INVENTORY_LIST_SPEC.md) |
| [T-402](https://github.com/canhnv-0190/aidd-exercise/issues/25) | API INV-2 chi tiết lô + lịch sử sự kiện | BE2 | 2 | 8 | S2 | T-401 | Truy vấn chi tiết + sự kiện (5h)<br>Test (3h) | Trả lịch sử sự kiện đúng thứ tự; phân bổ mở lọc released_at IS NULL | [LOT_DETAIL_SPEC](../../04-design/specs/inventory/screen-specification/LOT_DETAIL_SPEC.md) |
| [T-403](https://github.com/canhnv-0190/aidd-exercise/issues/26) | API INV-3 cách ly / giải phóng / huỷ lô | BE1 | 5 | 18 | S2 | T-302 | Máy trạng thái lô (6h)<br>Giải phóng phân bổ mềm khi huỷ (5h)<br>Phân quyền, cấm tự duyệt (3h)<br>Test (4h) | Chỉ chuyển trạng thái hợp lệ; huỷ lô giải phóng phân bổ mềm; QA mới được giải phóng/huỷ | [CHANGE_LOT_STATUS_TECH](../../04-design/specs/inventory/technical-design/CHANGE_LOT_STATUS_TECH.md) |
| [T-404](https://github.com/canhnv-0190/aidd-exercise/issues/27) | Màn INVENTORY_LIST | FE1 | 3 | 12 | S2 | T-401 | Bảng + bộ lọc (8h)<br>Tô màu cận hạn, loại hạn (4h) | Lô còn ≤ 7 ngày tô đỏ; bộ lọc đúng spec | [INVENTORY_LIST_SPEC](../../04-design/specs/inventory/screen-specification/INVENTORY_LIST_SPEC.md) |
| [T-405](https://github.com/canhnv-0190/aidd-exercise/issues/28) | Màn LOT_DETAIL + dialog đổi trạng thái | FE2 | 3 | 12 | S2 | T-402, T-403 | Màn chi tiết + lịch sử (7h)<br>Dialog đổi trạng thái (5h) | Dialog bắt buộc lý do; nút ẩn theo vai trò | [LOT_DETAIL_SPEC](../../04-design/specs/inventory/screen-specification/LOT_DETAIL_SPEC.md) |
| [T-406](https://github.com/canhnv-0190/aidd-exercise/issues/29) | QA tồn kho | QA2 | 3 | 12 | S2 | T-405 | Viết test case (5h)<br>Chạy test (7h) | 100% case P1 đã chạy | [LOT_DETAIL_SPEC](../../04-design/specs/inventory/screen-specification/LOT_DETAIL_SPEC.md) |

### EP-05 — Phân bổ đơn xuất (消費期限, khung hạn, 日付逆転, FEFO)

Căn cứ: [ALLOCATE_ORDER_TECH](../../04-design/specs/outbound/technical-design/ALLOCATE_ORDER_TECH.md) · 7 task · 39 SP · 115 giờ

| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |
|---|---|---|---|---|---|---|---|---|---|
| [T-501](https://github.com/canhnv-0190/aidd-exercise/issues/31) | Quy tắc khung hạn theo hợp đồng khách × SKU | BE1 | 3 | 10 | S2 | T-105 | Bảng quy tắc + service tính hạn chót (6h)<br>Test bảng giá trị (4h) | 1/3, 1/2 làm tròn xuống; chưa có quy tắc → chặn phân bổ (BR_NO_WINDOW_RULE) | [spec-conventions](../../04-design/specs/_common/spec-conventions.md) |
| [T-502](https://github.com/canhnv-0190/aidd-exercise/issues/32) | Lịch sử giao bất biến + mốc 日付逆転 + OUT-5 | DATA | 5 | 16 | S2 | T-105 | Bảng shipment_history + dòng đảo (6h)<br>Truy vấn mốc theo khách × SKU (4h)<br>API OUT-5 (3h)<br>Test (3h) | Mốc = max hạn các dòng SHIPPED/OPENING_BALANCE chưa đảo; sửa lịch sử chỉ bằng dòng đảo | [ADR-003-date-reversal-from-immutable-shipment-history](../../04-design/specs/_common/adr/ADR-003-date-reversal-from-immutable-shipment-history.md) |
| [T-503](https://github.com/canhnv-0190/aidd-exercise/issues/33) | OUT-1, OUT-2: lô ứng viên, lý do loại theo thứ tự D2, gợi ý FEFO | BE2 | 8 | 22 | S2 | T-501, T-502 | Chuỗi loại lô theo thứ tự (8h)<br>Gợi ý FEFO, tách nhiều lô / dòng (4h)<br>Lý do BR_* và thông báo (4h)<br>Test dạng bảng cho từng quy tắc (6h) | Thứ tự loại 消費期限 → dải → cách ly → khung hạn → 日付逆転 → FEFO; mỗi lô bị loại có đúng một BR_* | [OUT_2_API](../../04-design/specs/system-design/api-design/outbound/OUT_2_API.md) |
| [T-504](https://github.com/canhnv-0190/aidd-exercise/issues/34) | OUT-3 xác nhận phân bổ nguyên tử, khoá dòng | TL | 8 | 22 | S2 | T-503 | Khoá đơn → advisory khách × SKU → lô theo lot_id (8h)<br>Trừ tồn khả dụng, phát hiện STALE (5h)<br>Idempotency (3h)<br>Test tranh chấp 2 phiên (6h) | Khoá đúng thứ tự chung; trừ tồn khi phân bổ; dữ liệu cũ → 409 STALE; 2 phiên song song không phân bổ trùng | [ALLOCATE_ORDER_TECH](../../04-design/specs/outbound/technical-design/ALLOCATE_ORDER_TECH.md) |
| [T-505](https://github.com/canhnv-0190/aidd-exercise/issues/35) | OUT-7 giải phóng một phân bổ | BE1 | 2 | 7 | S2 | T-504 | API + trả tồn (4h)<br>Test (3h) | Giải phóng mềm, bắt buộc lý do, trả lại tồn khả dụng | [api-list](../../04-design/specs/_common/api-list.md) |
| [T-506](https://github.com/canhnv-0190/aidd-exercise/issues/36) | Màn ORDER_ALLOCATION | FE1 | 8 | 22 | S2 | T-503, T-504 | Danh sách đơn (5h)<br>Bảng lô ứng viên + lý do loại (8h)<br>Xác nhận, xử lý STALE (5h)<br>Cập nhật realtime (WebSocket) (4h) | Lô bị loại hiện lý do; 409 STALE hiện M_07 và tải lại; cập nhật realtime | [ORDER_ALLOCATION_SPEC](../../04-design/specs/outbound/screen-specification/ORDER_ALLOCATION_SPEC.md) |
| [T-507](https://github.com/canhnv-0190/aidd-exercise/issues/37) | QA phân bổ: ma trận quy tắc + đồng thời | QA1 | 5 | 16 | S2 | T-506 | Viết test case (8h)<br>Chạy test (8h) | Mỗi quy tắc loại lô có case đạt/không đạt; có case 2 người phân bổ cùng lô | [ALLOCATE_ORDER_TECH](../../04-design/specs/outbound/technical-design/ALLOCATE_ORDER_TECH.md) |

### EP-06 — Kiểm hàng xuất

Căn cứ: [DISPATCH_ORDER_TECH](../../04-design/specs/outbound/technical-design/DISPATCH_ORDER_TECH.md) · 3 task · 16 SP · 50 giờ

| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |
|---|---|---|---|---|---|---|---|---|---|
| [T-601](https://github.com/canhnv-0190/aidd-exercise/issues/39) | OUT-4 kiểm xuất: quét lô, nhiệt khoang xe, seal, ghi lịch sử giao | BE2 | 8 | 24 | S3 | T-504 | Đối chiếu lô và số lượng quét (6h)<br>Nhiệt khoang xe, seal (4h)<br>Kiểm lại 日付逆転 với cùng khoá advisory (6h)<br>Ghi shipment_history (4h)<br>Test (4h) | Quét sai lô / sai số lượng → chặn; khoang ngoài dải → chặn; kiểm lại 日付逆転 cùng khoá với phân bổ; ghi shipment_history | [OUT_4_API](../../04-design/specs/system-design/api-design/outbound/OUT_4_API.md) |
| [T-602](https://github.com/canhnv-0190/aidd-exercise/issues/40) | Màn OUTBOUND_DISPATCH (PWA quét mã) | FE2 | 5 | 14 | S3 | T-601 | Quét mã bằng camera (6h)<br>Form xe, nhiệt, seal (4h)<br>Trạng thái lỗi (4h) | Quét bằng camera; lỗi chặn hiện đúng M_xx | [OUTBOUND_DISPATCH_SPEC](../../04-design/specs/outbound/screen-specification/OUTBOUND_DISPATCH_SPEC.md) |
| [T-603](https://github.com/canhnv-0190/aidd-exercise/issues/41) | QA kiểm xuất | QA2 | 3 | 12 | S3 | T-602 | Viết test case (5h)<br>Chạy test (7h) | 100% case P1 đã chạy, gồm case đảo ngày xảy ra giữa phân bổ và xuất | [OUTBOUND_DISPATCH_SPEC](../../04-design/specs/outbound/screen-specification/OUTBOUND_DISPATCH_SPEC.md) |

### EP-07 — Nhiệt độ và cảnh báo HACCP

Căn cứ: [IMPORT_LOGGER_FILE_TECH](../../04-design/specs/temperature/technical-design/IMPORT_LOGGER_FILE_TECH.md) · 5 task · 22 SP · 73 giờ

| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |
|---|---|---|---|---|---|---|---|---|---|
| [T-701](https://github.com/canhnv-0190/aidd-exercise/issues/43) | Bảng temperature_readings chia partition + logger_uploads | DATA | 3 | 11 | S3 | T-105 | Partition theo tháng (pg_partman) (6h)<br>Bảng logger_uploads, logger_devices (3h)<br>Test (2h) | Partition theo tháng tạo tự động; khoá unique (device_id, recorded_at) | [ADR-005-logger-csv-import-and-partitioned-readings](../../04-design/specs/_common/adr/ADR-005-logger-csv-import-and-partitioned-readings.md) |
| [T-702](https://github.com/canhnv-0190/aidd-exercise/issues/44) | TMP-1/TMP-4 upload CSV + job import + gộp cảnh báo | BE1 | 8 | 24 | S3 | T-701, T-108 | Đọc CSV, mã loại dòng (6h)<br>COPY + bỏ trùng (6h)<br>Gộp chuỗi ngoài dải thành cảnh báo (8h)<br>Test (4h) | Dòng lỗi có mã §4; file trùng hash → DUPLICATE; bản ghi đã có → rows_duplicate; cảnh báo nối qua 2 file | [IMPORT_LOGGER_FILE_TECH](../../04-design/specs/temperature/technical-design/IMPORT_LOGGER_FILE_TECH.md) |
| [T-703](https://github.com/canhnv-0190/aidd-exercise/issues/45) | TMP-2/TMP-3 hàng đợi + review cảnh báo | BE2 | 3 | 11 | S3 | T-702 | Hàng đợi + số mở / quá hạn (5h)<br>Review có ghi chú (3h)<br>Tính quá hạn (3h) | Hạn review = processed_at + 15 phút; review bắt buộc ghi chú | [TMP_3_API](../../04-design/specs/system-design/api-design/temperature/TMP_3_API.md) |
| [T-704](https://github.com/canhnv-0190/aidd-exercise/issues/46) | Màn ALARM_QUEUE | FE1 | 5 | 15 | S3 | T-703 | Upload + theo dõi job (5h)<br>Bảng hàng đợi (5h)<br>Dialog review (3h)<br>Tô quá hạn (2h) | Upload hiện tiến độ job; cảnh báo quá hạn tô đỏ | [ALARM_QUEUE_SPEC](../../04-design/specs/temperature/screen-specification/ALARM_QUEUE_SPEC.md) |
| [T-705](https://github.com/canhnv-0190/aidd-exercise/issues/47) | QA nhiệt độ | QA2 | 3 | 12 | S3 | T-704 | Viết test case (5h)<br>Chạy test (7h) | Có case file lỗi dòng, file trùng, ca nối 2 file | [ALARM_QUEUE_SPEC](../../04-design/specs/temperature/screen-specification/ALARM_QUEUE_SPEC.md) |

### EP-08 — Lập tuyến giao hàng (VRP: khung giờ, tải trọng, khoang nhiệt)

Căn cứ: [OPTIMIZE_ROUTES_TECH](../../04-design/specs/delivery-scheduling/technical-design/OPTIMIZE_ROUTES_TECH.md) · 7 task · 37 SP · 112 giờ

| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |
|---|---|---|---|---|---|---|---|---|---|
| [T-801](https://github.com/canhnv-0190/aidd-exercise/issues/49) | Dữ liệu điểm giao: toạ độ, khung giờ nhận, service time | DATA | 3 | 10 | S4 | T-105 | Bảng delivery_points + khung giờ (5h)<br>Kiểm toạ độ, dữ liệu mẫu 30 điểm (5h) | Điểm thiếu toạ độ bị đánh dấu (BR_POINT_NO_COORDINATES) | [COLDCHAIN_DB](../../04-design/specs/system-design/database-design/COLDCHAIN_DB.md) |
| [T-802](https://github.com/canhnv-0190/aidd-exercise/issues/50) | Ma trận quãng đường (Google Routes) + cache + timeout | BE2 | 5 | 16 | S4 | T-801 | Client Compute Route Matrix (5h)<br>Cache theo cặp điểm (4h)<br>Timeout, lỗi dịch vụ ngoài (4h)<br>Test (3h) | Lỗi / quá thời gian → EXTERNAL_UNAVAILABLE; gọi lại cùng cặp điểm dùng cache | [OPTIMIZE_ROUTES_TECH](../../04-design/specs/delivery-scheduling/technical-design/OPTIMIZE_ROUTES_TECH.md) |
| [T-803](https://github.com/canhnv-0190/aidd-exercise/issues/51) | Optimizer FastAPI + OR-Tools: khung giờ, tải trọng, khoang nhiệt | TL | 8 | 24 | S4 | T-802 | Mô hình VRPTW (10h)<br>Khoang nhiệt, sức chứa (6h)<br>Giới hạn thời gian giải (4h)<br>pytest (4h) | Giải 30 xe / 300 điểm trong giới hạn thời gian; đơn không xếp được có lý do | [OPTIMIZE_ROUTES_TECH](../../04-design/specs/delivery-scheduling/technical-design/OPTIMIZE_ROUTES_TECH.md) |
| [T-804](https://github.com/canhnv-0190/aidd-exercise/issues/52) | DLV-0/1/2/7: tạo phương án, chạy job nền, huỷ | BE1 | 5 | 16 | S4 | T-803, T-108 | API tạo / tìm / xem phương án (6h)<br>Điều phối job tối ưu (6h)<br>Lý do đơn chưa xếp (4h) | Job lỗi → trạng thái failed + error_message; huỷ được job đang chạy | [DLV_1_API](../../04-design/specs/system-design/api-design/delivery-scheduling/DLV_1_API.md) |
| [T-805](https://github.com/canhnv-0190/aidd-exercise/issues/53) | DLV-3 chỉnh tay điểm dừng | BE1 | 3 | 10 | S4 | T-804, T-912 | API đổi thứ tự / chuyển xe (6h)<br>Test (4h) | Mỗi lần chỉnh gọi lại validator giờ lái và trả vi phạm mới | [api-list](../../04-design/specs/_common/api-list.md) |
| [T-806](https://github.com/canhnv-0190/aidd-exercise/issues/54) | Màn ROUTE_PLANNING: bản đồ, kéo thả, đơn chưa xếp | FE1 | 8 | 20 | S4 | T-804 | Bản đồ tuyến (8h)<br>Kéo thả điểm dừng (8h)<br>Bảng đơn chưa xếp + lý do (4h) | Đủ item spec trừ phần vi phạm giờ lái (tách sang T-914) | [ROUTE_PLANNING_SPEC](../../04-design/specs/delivery-scheduling/screen-specification/ROUTE_PLANNING_SPEC.md) |
| [T-807](https://github.com/canhnv-0190/aidd-exercise/issues/55) | QA lập tuyến (phần VRP) | QA1 | 5 | 16 | S4 | T-806 | Viết test case (6h)<br>Chạy test (10h) | Case khung giờ, khoang nhiệt, sức chứa, thiếu toạ độ | [ROUTE_PLANNING_SPEC](../../04-design/specs/delivery-scheduling/screen-specification/ROUTE_PLANNING_SPEC.md) |

### EP-09 — Tuân thủ giới hạn giờ lái 2024 (改善基準告示)

Căn cứ: [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) · 18 task · 74 SP · 230 giờ

| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |
|---|---|---|---|---|---|---|---|---|---|
| [T-901](https://github.com/canhnv-0190/aidd-exercise/issues/57) ⚠ | Spike: đối chiếu 解釈通達 基発1223第3号 (ngày đặc định, 1日 = 24h, 起算日 2 tuần) | BRSE | 3 | 12 | S1 |  | Đọc thông tư, lập bảng cách hiểu (6h)<br>Q&A với khách (3h)<br>Cập nhật technical design (3h) | Bảng cách hiểu từng quy tắc có trích nguồn; câu hỏi gửi khách (起算日, thỏa thuận lao động) | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| [T-902](https://github.com/canhnv-0190/aidd-exercise/issues/58) ⚠ | Bộ ca kiểm thử luật (golden cases) cho từng quy tắc R_* | QA1 | 5 | 14 | S2 | T-901 | Viết case theo thông tư (10h)<br>Review với BrSE (4h) | ≥ 5 case / quy tắc, có biên đúng ngưỡng; BrSE ký duyệt kết quả mong đợi | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| [T-903](https://github.com/canhnv-0190/aidd-exercise/issues/59) ⚠ | Phiên bản quy tắc giờ lái + cờ thỏa thuận lao động (310h, 3.400h) | BE2 | 3 | 11 | S1 | T-105 | Bảng phiên bản quy tắc (4h)<br>Dữ liệu ngưỡng R_* ban đầu (2h)<br>Cờ thỏa thuận lao động theo tài xế (3h)<br>Test (2h) | Ngưỡng R_* lưu theo phiên bản có ngày hiệu lực; tài xế có cờ thỏa thuận | [ADR-004-versioned-temperature-bands-and-driving-rules](../../04-design/specs/_common/adr/ADR-004-versioned-temperature-bands-and-driving-rules.md) |
| [T-904](https://github.com/canhnv-0190/aidd-exercise/issues/60) ⚠ | Ghi sự kiện ca tài xế DLV-6 / DLV-9 + sự kiện đảo | BE1 | 5 | 15 | S3 | T-903 | Mô hình sự kiện + kiểm thứ tự (6h)<br>DSP nhập tay, sự kiện đảo (5h)<br>Test (4h) | Sai thứ tự → BR_EVENT_ORDER; sửa bằng sự kiện đảo, không ghi đè | [DRIVER_SCHEDULE_SPEC](../../04-design/specs/delivery-scheduling/screen-specification/DRIVER_SCHEDULE_SPEC.md) |
| [T-905](https://github.com/canhnv-0190/aidd-exercise/issues/61) ⚠ | Dựng dòng thời gian ca theo tài xế | TL | 5 | 16 | S3 | T-904 | Dựng đoạn lái / nghỉ / làm việc (8h)<br>Ca qua nửa đêm, cửa sổ 24h (4h)<br>Test (4h) | Tách đoạn lái / nghỉ / làm; ca qua nửa đêm; 1日 = 24h tính từ giờ bắt đầu ca | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| [T-906](https://github.com/canhnv-0190/aidd-exercise/issues/62) ⚠ | Quy tắc R_CONTINUOUS (4h lái, nghỉ đủ 30 phút) | BE2 | 3 | 10 | S3 | T-905 | Cài đặt quy tắc (6h)<br>Chạy golden case (4h) | Qua toàn bộ golden case của quy tắc | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| [T-907](https://github.com/canhnv-0190/aidd-exercise/issues/63) ⚠ | Quy tắc R_DAILY_BINDING (13h / tối đa 15h) và R_REST (11h / tối thiểu 9h) | BE2 | 3 | 10 | S3 | T-905 | Cài đặt 2 quy tắc (6h)<br>Chạy golden case (4h) | Qua toàn bộ golden case; phân biệt mức HARD / WARN | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| [T-908](https://github.com/canhnv-0190/aidd-exercise/issues/64) ⚠ | Quy tắc R_DRIVING_2DAY (9h) và R_DRIVING_2WEEK (44h) | TL | 5 | 14 | S3 | T-905, T-901 | Trung bình 2 ngày theo ngày đặc định (5h)<br>Block 2 tuần theo 起算日 (5h)<br>Chạy golden case (4h) | Ngày đặc định vi phạm khi cả 2 trung bình > 9h; block 14 ngày theo 起算日 khách chốt | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| [T-909](https://github.com/canhnv-0190/aidd-exercise/issues/65) ⚠ | Quy tắc R_MONTHLY_BINDING có thỏa thuận (284h / 310h, ≤ 6 tháng, ≤ 3 tháng liên tiếp) | BE1 | 5 | 14 | S4 | T-905 | Cộng dồn thực tế + kế hoạch (6h)<br>Đếm tháng vượt, tháng liên tiếp (4h)<br>Chạy golden case (4h) | Đếm đúng số tháng vượt 284h trong năm và số tháng liên tiếp | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| [T-910](https://github.com/canhnv-0190/aidd-exercise/issues/66) ⚠ | Kiểm cấp tuyến: ước tính > 24h, khung giờ nhận, mức HARD / WARN | BE1 | 3 | 10 | S4 | T-905 | Kiểm tuyến + phân mức (6h)<br>Test (4h) | Tuyến > 24h không phát hành được (BR_ROUTE_ESTIMATE_OVER_24H) | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| [T-911](https://github.com/canhnv-0190/aidd-exercise/issues/67) ⚠ | Chèn điểm nghỉ trong optimizer (time dimension, break intervals) | TL | 8 | 22 | S4 | T-803, T-906, T-907 | Mô hình điểm nghỉ trong OR-Tools (10h)<br>Giới hạn ca theo giờ còn lại của tài xế (6h)<br>pytest (6h) | Tuyến đề xuất có điểm nghỉ trước 4h lái; không vượt giới hạn ca theo giờ còn lại của tài xế | [OPTIMIZE_ROUTES_TECH](../../04-design/specs/delivery-scheduling/technical-design/OPTIMIZE_ROUTES_TECH.md) |
| [T-912](https://github.com/canhnv-0190/aidd-exercise/issues/68) ⚠ | Validator độc lập sau optimizer + ghi route_violations | BE2 | 5 | 14 | S4 | T-906, T-907, T-908, T-909, T-910 | Gọi validator sau optimizer và sau chỉnh tay (6h)<br>Ghi route_violations (4h)<br>Test tích hợp (4h) | Mọi phương án qua validator trước khi lưu; vi phạm ghi đủ khoảng thời gian, ngưỡng, thực tế | [ADR-006-route-optimizer-with-independent-driver-hours-validator](../../04-design/specs/_common/adr/ADR-006-route-optimizer-with-independent-driver-hours-validator.md) |
| [T-913](https://github.com/canhnv-0190/aidd-exercise/issues/69) ⚠ | DLV-4 phát hành có phiên bản quy tắc + lý do WARN; DLV-10 tài xế xác nhận | BE2 | 3 | 10 | S4 | T-912 | Phát hành có phiên bản (6h)<br>Tài xế xác nhận phiên bản mới (4h) | Còn HARD → chặn; WARN phải có lý do; tuyến gắn id phiên bản quy tắc | [DLV_4_API](../../04-design/specs/system-design/api-design/delivery-scheduling/DLV_4_API.md) |
| [T-914](https://github.com/canhnv-0190/aidd-exercise/issues/70) ⚠ | Hiển thị vi phạm giờ lái trên ROUTE_PLANNING | FE2 | 3 | 10 | S4 | T-806, T-912 | Panel vi phạm theo tài xế (6h)<br>Chặn phát hành, nhập lý do (4h) | HARD đỏ chặn nút phát hành; WARN vàng bắt nhập lý do | [ROUTE_PLANNING_SPEC](../../04-design/specs/delivery-scheduling/screen-specification/ROUTE_PLANNING_SPEC.md) |
| [T-915](https://github.com/canhnv-0190/aidd-exercise/issues/71) ⚠ | Màn DRIVER_SCHEDULE (PWA): lịch trình, điểm nghỉ, ghi ca | FE2 | 5 | 16 | S4 | T-904, T-913 | Lịch trình + điểm nghỉ (6h)<br>Nút ghi sự kiện ca (6h)<br>Xác nhận phiên bản tuyến mới (4h) | Tài xế ghi bắt đầu / nghỉ / kết thúc ca; thấy điểm nghỉ bắt buộc | [DRIVER_SCHEDULE_SPEC](../../04-design/specs/delivery-scheduling/screen-specification/DRIVER_SCHEDULE_SPEC.md) |
| [T-916](https://github.com/canhnv-0190/aidd-exercise/issues/72) ⚠ | Báo cáo sự cố bất khả kháng: kết quả gốc + kết quả loại trừ (DLV-8) | BE1 | 3 | 10 | S4 | T-912 | API báo / duyệt sự cố (5h)<br>Báo cáo gốc + loại trừ (5h) | Không ghi đè route_violations; kiểm phát hành vẫn dùng kết quả gốc | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| [T-917](https://github.com/canhnv-0190/aidd-exercise/issues/73) ⚠ | QA tuân thủ giờ lái: chạy golden case + E2E phát hành | QA1 | 5 | 16 | S4 | T-913, T-914 | Chạy golden case qua API (6h)<br>E2E lập tuyến → phát hành (10h) | 100% golden case qua; E2E lập → chỉnh → phát hành | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |
| [T-918](https://github.com/canhnv-0190/aidd-exercise/issues/74) ⚠ | Hiệu năng validator (30 xe, lịch sử 2 tuần) | TL | 2 | 6 | S4 | T-912 | Dữ liệu tải + đo (6h) | Kiểm 30 tài xế < 2 giây | [VALIDATE_DRIVER_HOURS_TECH](../../04-design/specs/delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md) |

### EP-10 — Chất lượng xuyên suốt (E2E, đồng thời)

Căn cứ: [COLDCHAIN_DESIGN](../../04-design/specs/_common/COLDCHAIN_DESIGN.md) · 2 task · 8 SP · 24 giờ

| Task | Tên | Phụ trách | SP | Giờ | Sprint | Phụ thuộc | Subtask (giờ) | Hoàn thành khi | Thiết kế |
|---|---|---|---|---|---|---|---|---|---|
| [T-1001](https://github.com/canhnv-0190/aidd-exercise/issues/76) | E2E Playwright: nhập → phân bổ → xuất | QA2 | 5 | 14 | S3 | T-602 | Kịch bản E2E (10h)<br>Đưa vào CI (4h) | Luồng chính chạy trong CI trên môi trường test | [COLDCHAIN_DESIGN](../../04-design/specs/_common/COLDCHAIN_DESIGN.md) |
| [T-1002](https://github.com/canhnv-0190/aidd-exercise/issues/77) | Test đồng thời phân bổ + xuất cùng khách × SKU | TL | 3 | 10 | S3 | T-601 | Kịch bản tranh chấp (6h)<br>Chạy, ghi kết quả (4h) | Không lọt 日付逆転 khi 2 thao tác chạy song song | [DISPATCH_ORDER_TECH](../../04-design/specs/outbound/technical-design/DISPATCH_ORDER_TECH.md) |
