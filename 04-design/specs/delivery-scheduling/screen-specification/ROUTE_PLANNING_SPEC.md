---
id: SPEC-DLV-001
title: Lập tuyến giao (điều phối)
type: ui
screen_id: ROUTE_PLANNING
feature: delivery-scheduling
feature_id: DLV
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-DLV-002, SPEC-DLV-003, SPEC-DLV-004, SPEC-DLV-005, SPEC-DLV-006, F3, F4a, F4b, F4c, F5, F7]
---

# ROUTE_PLANNING — Lập tuyến giao

> Biểu mẫu: **BM-2-901-51 v2.1** — Screen Specification · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add New | Khởi tạo từ function list F3–F7 (thiết kế từ yêu cầu, prototype LAB-2 chưa làm phần này) | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Layout

**Design:** [ROUTE_PLANNING — wireframe desktop 1440](../../_common/wireframes/ROUTE_PLANNING.html) (mở trực tiếp; thêm `?clean` để ẩn huy hiệu)

![ROUTE_PLANNING layout](./assets/ROUTE_PLANNING_layout.png)

![ROUTE_PLANNING annotated](./assets/ROUTE_PLANNING_annotated.png)

> - Ảnh chụp tự động từ wireframe HTML bằng `_common/wireframes/capture-wireframe-screenshots.sh` (`WF_HEIGHT=2440`).
> - Phần dưới khung chính là các trạng thái phụ của cùng màn hình: hộp thoại phát hành (section G), phát hành bị chặn, job lỗi, tuyến > 24h. Modal mô tả ngay trong file này.
> - Dữ liệu mẫu hư cấu: kho 新木場 DC, 12 xe `V01`–`V12`, khách `CUS-001`…`CUS-005` (seed prototype), tài xế tên mock.

---

## 3. Description

Màn hình làm việc chính của điều phối viên (`DSP`) để lập tuyến giao cho **một ngày giao**:

1. Chọn ngày, chọn cặp xe × tài xế khả dụng, bấm **Tạo phương án** → hệ thống chạy job tối ưu nền (OR-Tools VRPTW, giới hạn < 5 phút — NFR) theo [OPTIMIZE_ROUTES](../technical-design/OPTIMIZE_ROUTES_TECH.md).
2. Xem kết quả trên timeline theo xe: điểm giao, điểm nghỉ 休憩 hệ thống chèn, khoang nhiệt, tổng giờ lái / ràng buộc; xem **đơn chưa xếp kèm lý do** (F4c) và **vi phạm giờ lái kèm khoảng thời gian chính xác** (F4b).
3. Kéo thả chỉnh tay (F5) → mỗi lần thả, máy chủ tính lại ETA và chạy lại [VALIDATE_DRIVER_HOURS](../technical-design/VALIDATE_DRIVER_HOURS_TECH.md).
4. **Phát hành** (F7): chỉ được khi không còn vi phạm cứng; cảnh báo được phép kèm lý do; ngày đã có bản phát hành thì bắt buộc nhập lý do sửa. Tài xế nhận bản mới ở `DRIVER_SCHEDULE`.

Nguyên tắc: kết quả solver **không được tin** về tuân thủ — panel vi phạm luôn hiển thị kết quả của validator độc lập (NestJS), không phải của solver. Màn hình không có cách nào bỏ qua vi phạm cứng (role-list: DSP không bỏ qua ràng buộc cứng).

Đi tới: không chuyển màn hình khác (tài xế xem kết quả ở `DRIVER_SCHEDULE` trên thiết bị của họ).

---

## 4. View

**Đánh ID:** section là chữ (`A`, `B`, `C`…), item trong section là số (`1.0`, `2.0`…). Ba bảng dưới đây và mục 5 trỏ tới item bằng `{section}-{số}` — ví dụ `A-2`.

### 4.1 Danh sách item

| ID | Item Name | Item Type | Required | Note |
|---|---|---|---|---|
| **A** | **Phương án ngày giao** | | | |
| 1.0 | Ngày giao | Text box | Có | Date picker `YYYY-MM-DD` + thứ; mặc định ngày mai (JST) |
| 2.0 | Kho xuất phát | Label | - | Tên kho + giờ mở cửa depot (giờ depot là ràng buộc F4a). Phase 1 chỉ 1 kho — xem Q3 |
| 3.0 | Xe × tài xế khả dụng | Button | Có | Hiện "12 xe · 12 tài xế"; bấm "Chọn…" mở danh sách cặp xe – tài xế có checkbox. Nguồn danh sách: `MST-1` (xe + khoang), `MST-3` (tài xế) |
| 4.0 | Nút "Tạo phương án" | Button | - | Disabled khi A-1 sai hoặc A-3 rỗng, hoặc đang có job `optimizing` cho ngày này |
| 5.0 | Huy hiệu phương án | Label | - | `Phương án v{version_no} · {status} · đã chỉnh tay n lần`; dòng phụ: bản đang hiệu lực (version, giờ, người phát hành) |
| 6.0 | Phiên bản quy tắc giờ lái | Label | - | Mã + ngày hiệu lực của `driving_rule_versions` áp cho ngày giao |
| 7.0 | Mã job | Label | - | `solver_job_id` — để tra log khi job lỗi |
| 8.0 | Tiến trình job | Label | - | Hiện khi `status = optimizing`: bước n/5, thanh %, thời gian đã chạy / tối đa 05:00. Khi xong: giờ hoàn tất, tổng thời gian, tỷ lệ ma trận ước tính |
| 9.0 | Thẻ "Xe dùng" | Label | - | Số xe có tuyến / số xe đã chọn |
| 10.0 | Thẻ "Điểm đã xếp" | Label | - | Số điểm giao đã xếp / tổng đơn ngày |
| 11.0 | Thẻ "Chưa xếp" | Label | - | Bấm → cuộn tới section D |
| 12.0 | Thẻ "Vi phạm cứng" | Label | - | Số `route_violations` `HARD`; viền đỏ khi > 0. Bấm → lọc E-1 = Cứng |
| 13.0 | Thẻ "Cảnh báo" | Label | - | Số vi phạm `WARN`; viền vàng khi > 0 |
| 14.0 | Thẻ "Tổng lái / km" | Label | - | Tổng `total_driving_min` (H:MM) và tổng km |
| **B** | **Timeline theo xe** | | | |
| 1.0 | Trục thời gian | Label | - | 04:00–22:00 JST, vạch mỗi giờ; tự mở rộng nếu tuyến bắt đầu sớm hơn / kết thúc muộn hơn |
| 2.0 | Nhãn xe | Label | - | Nhãn thứ tự `V01…` (chỉ hiển thị, theo thứ tự xe trong phương án), biển số `plate_no`, loại xe; mỗi khoang một chip `{band} {capacity} · {% tải}` |
| 3.0 | Tài xế của xe | Label | - | Tên + mã tài xế; ▾ mở popover chỉ đọc: giờ kết thúc ca trước, giờ lái 2 ngày trước, ràng buộc tháng đến nay. Đổi tài xế = tạo lại phương án (A-3, A-4) |
| 4.0 | Khối kho (DEPOT) | Label | - | `route_stops.stop_type = DEPOT`: xếp hàng đầu ca, trả vỏ cuối ca. Không kéo được |
| 5.0 | Khối điểm giao (DELIVERY) | Button | - | Số thứ tự `seq`; rộng = `etd − eta`. Kéo thả được sang vị trí khác cùng xe, sang xe khác, hoặc ra section D. Bấm → B-12 |
| 6.0 | Khối nghỉ (BREAK / REST) | Label | - | Gạch chéo; hệ thống chèn (F4b), **không kéo được** — tự tính lại sau mỗi lần chỉnh |
| 7.0 | Dải vi phạm | Label | - | Khung đỏ (HARD) / vàng (WARN) phủ đúng `period_from`–`period_to` của vi phạm trên hàng của tài xế |
| 8.0 | Chỉ báo đang chỉnh | Label | - | Khối "bóng" viền cam tại vị trí thả + toast "Đang kiểm tra lại ràng buộc…" trong lúc chờ DLV-3 |
| 9.0 | Tổng của xe | Label | - | `total_driving_min` / `total_binding_min` (H:MM), số điểm; chữ đỏ/vàng khi tài xế có vi phạm |
| 10.0 | Nút "Hoàn tác" | Button | - | Hoàn tác lần chỉnh gần nhất trong phiên (tối đa 20 bước); disabled khi không còn bước |
| 11.0 | Nút "Chỉ hiện xe có vi phạm" | Button | - | Bật/tắt lọc hàng; trạng thái lọc chỉ ở client |
| 12.0 | Khung chi tiết điểm giao | Label | - | Khách, điểm giao, khung nhận `receive_from–receive_to`, ETA/ETD, điều kiện giao 車上渡し/軒先渡し, kg theo dải, mã đơn |
| **C** | **Bản đồ** | | | |
| 1.0 | Bản đồ tuyến | Image | - | Vẽ tuyến của xe đang chọn (điểm theo `seq`, kho). Chỉ hiển thị, không chỉnh trên bản đồ ở phase 1 |
| **D** | **Đơn chưa xếp tuyến** | | | |
| 1.0 | Bảng đơn chưa xếp | Label | - | Cột: mã đơn, điểm giao (khách), dải · kg, khung nhận, lý do, tay kéo. Rỗng → "Tất cả đơn đã được xếp tuyến" |
| 2.0 | Lý do không xếp được | Label | - | Mã lý do (`BR_TIME_WINDOW`, `BR_COMPARTMENT_BAND`, `BR_CAPACITY_EXCEEDED`, `BR_POINT_NO_COORDINATES`, `BR_DRIVER_*`, `BR_ROUTE_ESTIMATE_OVER_24H`) + giải thích có số liệu (`detail`) |
| 3.0 | Tay kéo đơn | Button | - | Kéo đơn vào một xe trên timeline → DLV-3 `assign` |
| **E** | **Vi phạm và cảnh báo** | | | |
| 1.0 | Bộ lọc mức độ | Button | - | `Cứng n` · `Cảnh báo n` · `Tất cả` |
| 2.0 | Dòng vi phạm | Label | - | Mức độ + `rule_code` + xe; câu M_40–M_48 có khoảng thời gian chính xác; dòng phụ: ngày/khoảng, giá trị thực tế / giới hạn (phút) |
| 3.0 | Liên kết "Xem trên timeline" | Button | - | Cuộn tới hàng của tài xế, nháy dải B-7 tương ứng |
| 4.0 | Thông tin lần kiểm tra cuối | Label | - | Giờ chạy validator, mã phiên bản quy tắc, mốc dữ liệu ca thực tế mới nhất đã dùng |
| **F** | **Thanh thao tác** | | | |
| 1.0 | Nút "Tải lại" | Button | - | Gọi lại DLV-2 |
| 2.0 | Nút "Phát hành" | Button | - | Disabled khi HARD > 0 (nhãn "Phát hành (còn n vi phạm cứng)"), khi `status ≠ ready`, hoặc đang chờ DLV-3. Bấm → mở G |
| **G** | **Hộp thoại phát hành** | | | |
| 1.0 | Tiêu đề | Label | - | "Phát hành phương án v{n} cho {ngày}" |
| 2.0 | Tóm tắt thay đổi | Label | - | Khi đã có bản phát hành: bản bị thay thế, số tuyến đổi, đơn chuyển xe, danh sách tài xế sẽ nhận bản mới. Lần đầu: "Phát hành lần đầu cho ngày này" |
| 3.0 | Phiên bản quy tắc áp dụng | Label | - | Phiên bản sẽ gắn vào bản phát hành (`rule_version_id`) |
| 4.0 | Danh sách cảnh báo | Label | - | Liệt kê mọi `WARN` sẽ được phát hành; ẩn khi không có |
| 5.0 | Lý do chấp nhận cảnh báo | Text box | Có (khi có WARN) | Textarea; ẩn khi không có WARN |
| 6.0 | Lý do sửa sau phát hành | Text box | Có (khi ngày đã có bản phát hành) | Textarea; ẩn khi phát hành lần đầu |
| 7.0 | Nút "Huỷ" | Button | - | Đóng hộp thoại, không gọi API |
| 8.0 | Nút "Xác nhận phát hành" | Button | - | Disabled khi G-5/G-6 bắt buộc mà rỗng |

> - `Item Type`: `Label` · `Image` · `Text box` · `Button`.
> - `Required`: `Có` · `Không` · `-` (item không nhận nhập liệu).

### 4.2 Validation

| ID | Type | Min | Max | Default | Ghi chú |
|---|---|---|---|---|---|
| A-1 | Date | Hôm nay (JST) | Hôm nay + 14 ngày | Ngày mai | Rỗng → `M_01`; sai định dạng → `M_02`; ngoài khoảng → `M_03`. Khoảng 14 ngày là giả định — Q5 |
| A-3 | Danh sách cặp | 1 cặp | Số xe active | Cặp của phương án gần nhất cho ngày đó (nếu có) | Rỗng → `M_01` ("xe × tài xế"). Một tài xế chỉ được gán 1 xe/ngày; một xe 1 tài xế (phase 1 không 2 người lái). Trùng → `M_12` |
| G-5 | String | 1 | 500 | *(trống)* | Bắt buộc khi có ≥ 1 WARN; `trim` trước khi kiểm. Rỗng → `M_01` |
| G-6 | String | 1 | 500 | *(trống)* | Bắt buộc khi ngày giao đã có bản `published`; `trim`. Rỗng → `M_01` |

> **Cố ý không validate ở client:** ràng buộc giờ lái, khung giờ, khoang nhiệt, tải trọng khi kéo thả. Client **không** tự phán đúng/sai — mọi kiểm tra do máy chủ (DLV-3, DLV-4) để chỉ có một nguồn sự thật (validator độc lập). Client chỉ chặn thao tác vô nghĩa: thả khối DEPOT/BREAK, thả vào xe không tồn tại.

### 4.3 Data Mapping

| ID | Data Source | API ID | API URL | Key / Param | Ghi chú |
|---|---|---|---|---|---|
| A-1 | API | `DLV-1` | `POST /api/v1/route-plans` | `delivery_date` | Gửi khi bấm A-4 |
| A-3 | API | `DLV-1` | `POST /api/v1/route-plans` | `assignments[].vehicle_id`, `assignments[].driver_id` | Nguồn danh sách để chọn: `MST-1`, `MST-3` |
| A-3 | API | `MST-1` | `GET /api/v1/vehicles?active=true` | `active=true` | Xe + khoang nhiệt, tải trọng |
| A-3 | API | `MST-3` | `GET /api/v1/drivers?active=true` | `active=true` | Tài xế + có thỏa thuận lao động hay không |
| A-1 | API | `DLV-0` | `GET /api/v1/route-plans?date=` | `date` = A-1 | Tìm phương án của ngày khi mở màn hình / đổi ngày → lấy `planId` |
| A-5 | API | `DLV-2` | `GET /api/v1/route-plans/{planId}` | `version_no`, `status`, `manual_edit_count`, `current_published` | |
| A-6 | API | `DLV-2` | `GET /api/v1/route-plans/{planId}` | `rule_version` (`rule_version_id`, `code`, `effective_from`) | |
| A-7, A-8 | API | `DLV-2` | `GET /api/v1/route-plans/{planId}` | `solver_job_id`, `job.step`, `job.progress_pct`, `job.elapsed_sec`, `job.matrix_fallback_pct`, `job.state`, `job.error` | Gọi lặp mỗi 3 giây khi `status = optimizing` |
| A-9 – A-14 | API | `DLV-2` | `GET /api/v1/route-plans/{planId}` | `summary.*` | |
| B-2, B-3, B-9 | API | `DLV-2` | `GET /api/v1/route-plans/{planId}` | `routes[].vehicle`, `routes[].compartments[]`, `routes[].driver`, `routes[].total_driving_min`, `routes[].total_binding_min` | Popover B-3: `routes[].driver.history` |
| B-4 – B-6, B-12 | API | `DLV-2` | `GET /api/v1/route-plans/{planId}` | `routes[].stops[]` (`stop_id`, `seq`, `stop_type`, `order_id`, `point`, `eta`, `etd`, `delivery_term`) | |
| B-5, D-3 | API | `DLV-3` | `PATCH /api/v1/route-plans/{planId}/stops` | `ops[]` (`op`: `move` · `assign` · `unassign`; `order_id`, `to_route_id`, `to_seq`), `expected_updated_at` | Trả về phương án đã tính lại (cùng cấu trúc DLV-2) |
| B-7, E-2 | API | `DLV-2` / `DLV-3` | như trên | `violations[]` (`rule_code`, `severity`, `route_id`, `driver_id`, `period_from`, `period_to`, `actual_value`, `limit_value`, `message_id`, `message_params`) | |
| B-10 | API | `DLV-3` | `PATCH /api/v1/route-plans/{planId}/stops` | `ops[]` đảo của lần chỉnh trước | Client giữ ngăn xếp hoàn tác |
| C-1 | API | `DLV-2` | `GET /api/v1/route-plans/{planId}` | `routes[].stops[].point.lat/lng` | Nền bản đồ: Google Maps JavaScript API (hiển thị) |
| D-1, D-2 | API | `DLV-2` | `GET /api/v1/route-plans/{planId}` | `unassigned[]` (`order_id`, `point`, `band`, `weight_kg`, `receive_from/to`, `reason`, `detail`) | Lưu ở `route_plans.unassigned_orders` (JSONB `[{order_id, reason, detail}]`) |
| E-4 | API | `DLV-2` | `GET /api/v1/route-plans/{planId}` | `validated_at`, `history_cutoff_at` | |
| G-2 | API | `DLV-2` | `GET /api/v1/route-plans/{planId}` | `diff_from_published` | |
| G-5 | API | `DLV-4` | `POST /api/v1/route-plans/{planId}/publish` | `warning_ack_reason` | |
| G-6 | API | `DLV-4` | `POST /api/v1/route-plans/{planId}/publish` | `edit_reason` | Lưu `route_plans.edit_reason` |
| G-8 | API | `DLV-4` | `POST /api/v1/route-plans/{planId}/publish` | `expected_updated_at` | Hợp đồng: [DLV_4_API](../../system-design/api-design/delivery-scheduling/DLV_4_API.md) |

> - `API ID` / `API URL` tra ở [`_common/api-list.md`](../../_common/api-list.md). DLV-2 và DLV-3 chưa có BM-52 — tên trường ở đây là đề xuất cho người viết hợp đồng.

---

## 5. Event

| ID | Given (Pre-condition) | When (Trigger/Action) | Then (Result) | Note |
|---|---|---|---|---|
| **Initializing Process（初期処理）** | | | | |
| - | Người dùng vai trò `DSP` | Mở màn hình | 1. A-1 = ngày mai<br>2. Tìm phương án mới nhất của ngày bằng `DLV-0` → có thì gọi `DLV-2`, hiển thị A–E<br>3. Không có → trạng thái rỗng "Chưa có phương án cho ngày này. Chọn xe × tài xế rồi bấm Tạo phương án"; F-2 disabled | Skeleton theo common-spec |
| - | Phương án đang `optimizing` | Mở màn hình / đổi ngày | Hiện A-8, gọi lặp `DLV-2` mỗi 3 giây; B, D, E ẩn; A-4, F-2 disabled | |
| A-1 | - | Đổi ngày giao | Như khởi tạo, cho ngày mới; xoá ngăn xếp hoàn tác | |
| **Standard Process（通常処理）** | | | | |
| A-3 | - | Bấm "Chọn…", tick cặp xe – tài xế, Đóng | Cập nhật nhãn "n xe · m tài xế" | Không gọi API ghi |
| A-4 | A-1 hợp lệ, A-3 ≥ 1 cặp | Bấm "Tạo phương án" | 1. Disable A-4, spinner<br>2. Gọi `DLV-1` (header `Idempotency-Key` sinh mới mỗi lần bấm)<br>3. `202` → lưu `plan_id`, hiện A-8 ở bước 1, bắt đầu gọi lặp `DLV-2`<br>4. Bản đã phát hành (nếu có) vẫn hiệu lực cho tới khi phát hành bản mới | Tạo phương án mới **không** sửa bản đã phát hành |
| A-8 | `status = optimizing` | `DLV-2` trả `status = ready` | 1. Ngừng gọi lặp<br>2. Hiện B–E với dữ liệu mới, toast `M_10`<br>3. F-2 enabled nếu HARD = 0 | |
| A-8 | `status = optimizing` | `DLV-2` trả `status = failed` | Hiện khung đỏ với `job.error.message_id` (`M_09` dịch vụ bản đồ, `M_08` lỗi khác) + nút "Tạo lại"; bản đã phát hành vẫn hiệu lực | Xem OPTIMIZE_ROUTES §4.6 |
| B-5 | `status ∈ {ready, published}` | Bắt đầu kéo khối điểm giao | Hiện vị trí thả hợp lệ (giữa các khối DELIVERY, sau DEPOT đầu, trước DEPOT cuối) ở mọi xe | |
| B-5 | Đang kéo | Thả vào vị trí mới (cùng xe hoặc xe khác) | 1. Hiện B-8 (khối bóng + toast), khoá kéo thả khác, disable F-2<br>2. Gọi `DLV-3` `{op: move, order_id, to_route_id, to_seq}`<br>3. `200` → thay toàn bộ B, D, E, A-9–A-14 bằng kết quả; đẩy op đảo vào ngăn xếp B-10<br>4. Vi phạm mới phát sinh → dải B-7 + dòng E-2 xuất hiện ngay | Máy chủ tính lại ETA, chèn lại BREAK, chạy validator (F5) |
| B-5 | Phương án đang xem là bản `published` | Thả lần đầu | `DLV-3` trả phương án **mới** (`version_no + 1`, `status = ready`); màn hình chuyển sang `plan_id` mới, A-5 hiện "v{n+1} · ready · đã chỉnh tay 1 lần" | Bản đã phát hành giữ nguyên tới khi phát hành bản mới (F7) |
| B-5 → D | - | Thả khối điểm giao ra section D | `DLV-3` `{op: unassign}`; đơn xuất hiện ở D với lý do "Điều phối gỡ thủ công" (`reason_detail`) | |
| D-3 | - | Kéo đơn từ D thả vào xe | `DLV-3` `{op: assign, order_id, to_route_id, to_seq}`; đơn rời D | |
| B-10 | Ngăn xếp không rỗng | Bấm "Hoàn tác" | Gọi `DLV-3` với op đảo; kết quả như thả | |
| B-11 | - | Bấm | Chỉ hiện hàng xe có ≥ 1 vi phạm; bấm lại để hiện tất cả | Client |
| B-5 | - | Bấm (không kéo) khối điểm giao | Hiện B-12 với chi tiết điểm | |
| B-3 | - | Bấm ▾ | Popover chỉ đọc lịch sử tài xế | |
| E-1 | - | Bấm chip | Lọc danh sách E-2 | Client |
| E-3 | - | Bấm "Xem trên timeline" | Cuộn tới hàng xe, nháy dải B-7 2 giây, chọn xe trên C-1 | |
| C-1 | - | Bấm hàng xe ở B | C-1 vẽ tuyến xe đó | |
| F-1 | - | Bấm "Tải lại" | Gọi `DLV-2`, thay dữ liệu | |
| F-2 | HARD = 0, `status = ready` | Bấm "Phát hành" | Mở G; G-5 hiện khi có WARN; G-6 hiện khi ngày đã có bản phát hành | |
| G-7 | - | Bấm "Huỷ" | Đóng G, giữ nội dung đã nhập trong phiên | |
| G-8 | G-5/G-6 hợp lệ | Bấm "Xác nhận phát hành" | 1. Disable G-8, spinner<br>2. Gọi `DLV-4`<br>3. `200` → đóng G, toast `M_10`, A-5 = "v{n} · published", bản cũ hiện `superseded`; tài xế có tuyến đổi nhận thông báo (DRIVER_SCHEDULE B-1) | Máy chủ chạy lại validator trước khi phát hành |
| **Error Handling（エラー制御）** | | | | |
| A-4 | - | `DLV-1` trả `409 DUPLICATE` | Toast "Ngày này đang có phương án đang tối ưu"; chuyển sang `plan_id` trong `details.existing_plan_id` và gọi lặp | Không tạo job thứ 2 |
| A-4 | - | `DLV-1` trả `400 INVALID` | Lỗi tại trường tương ứng (`M_01`/`M_02`/`M_03`/`M_12`) | |
| B-5, D-3 | Đang chờ `DLV-3` | `409 STALE` (người khác vừa sửa / phát hành) | Hoàn lại vị trí khối, dialog `M_07` + nút "Tải lại" | common-spec |
| B-5, D-3 | Đang chờ `DLV-3` | `409 BLOCKED` reason `BR_COMPARTMENT_BAND` | Hoàn lại vị trí; khung đỏ `M_48` ("Xe {vehicle} không có khoang {band}") | Thả đơn 冷凍 vào xe chỉ có 冷蔵 bị từ chối ngay, không lưu |
| B-5, D-3 | Đang chờ `DLV-3` | `502 EXTERNAL_UNAVAILABLE` (thiếu cặp ma trận, gọi bản đồ lỗi) | Hoàn lại vị trí; toast `M_09` | |
| B-5 | `DLV-3` thành công nhưng sinh vi phạm | - | **Không** chặn thao tác: lưu, hiện vi phạm (HARD đỏ / WARN vàng) với câu `M_40`–`M_47`; F-2 disabled nếu có HARD | Chỉnh tay được phép tạo vi phạm để DSP thấy hậu quả; chỉ phát hành mới bị chặn |
| G-8 | Đang chờ `DLV-4` | `409 BLOCKED` reason `BR_DRIVER_*` / `BR_TIME_WINDOW` / `BR_COMPARTMENT_BAND` | Đóng G; khung đỏ ở đầu E với câu M_xx của vi phạm đầu tiên; cập nhật E từ `details.violations` | Dữ liệu ca thực tế mới có thể sinh vi phạm mới lúc phát hành |
| G-8 | Đang chờ `DLV-4` | `409 BLOCKED` reason `BR_ROUTE_ESTIMATE_OVER_24H` | Đóng G; khung đỏ `M_46` | F3 |
| G-8 | Đang chờ `DLV-4` | `409 STALE` | Dialog `M_07` (đã có bản mới hơn được phát hành / phương án vừa bị sửa) | |
| G-8 | Đang chờ `DLV-4` | `400 INVALID` (thiếu lý do) | Lỗi `M_01` dưới G-5 hoặc G-6 | Phòng hờ — client đã chặn |
| - | Vai trò khác `DSP` | Mở màn hình | Trang 403 `M_05` (common-spec) | |

> - Mã message tra ở [`_common/error-codes.md`](../../_common/error-codes.md). Sự kiện chung (401, 403, 5xx, skeleton…) ở [`_common/common-spec.md`](../../_common/common-spec.md).

---

## 6. Other Notes

**Hiển thị theo vai trò**

| Vai trò | Xem màn hình | Tạo phương án (A-4) | Kéo thả (B, D) | Phát hành (F-2, G) | Ghi chú |
|---|---|---|---|---|---|
| `DSP` | Có | Có | Có | Có | Không có quyền bỏ qua vi phạm cứng — không tồn tại nút/ cờ override |
| `ADM` | Không (403) | Không | Không | Không | Quản lý `driving_rule_versions` ở màn master (F1), ngoài phạm vi |
| `WM`, `WS`, `QA`, `CS` | Không (403) | Không | Không | Không | api-list chỉ cho `DSP` gọi DLV-1…4 |
| `DRV` | Không (403) | Không | Không | Không | Xem kết quả ở `DRIVER_SCHEDULE` |
| `AUD` | Không (403) | Không | Không | Không | Kiểm toán xem lịch sử phát hành qua báo cáo G1 (giờ lái) — Q7 |

**Quy tắc nghiệp vụ áp dụng (không mô tả lại — nguồn ở `spec-conventions.md` §3 và tech design)**

| Mã | Nội dung | Ảnh hưởng tới màn hình |
|---|---|---|
| F1 | Quy tắc giờ lái có phiên bản | A-6, G-3; phát hành gắn `rule_version_id` |
| F2 | Ca thực tế của tài xế (`driver_work_events`) | Lịch sử dùng cho R_REST, R_DRIVING_2DAY/2WEEK, R_MONTHLY_BINDING; E-4 ghi mốc dữ liệu |
| F3 | Ma trận quãng đường; ước tính > 24h không phát hành | A-8 tỷ lệ ước tính; `R_ESTIMATE_24H` → `M_46` chặn phát hành |
| F4a | VRP: khung giờ, tải trọng, khoang nhiệt, service time, giờ depot | B-2 chip khoang; D-2 lý do `BR_TIME_WINDOW`, `BR_COMPARTMENT_BAND` |
| F4b | Chèn nghỉ trước 4h lái liên tục; vi phạm hiện khoảng thời gian chính xác | B-6, B-7, E-2 |
| F4c | Chạy nền, giới hạn thời gian giải; đơn chưa xếp luôn hiện lý do | A-8, D |
| F5 | Kéo thả, kiểm tra lại ràng buộc | B-5, B-8, D-3 |
| F7 | Phát hành có phiên bản, sửa sau phát hành có lý do, tài xế nhận bản mới | F-2, G |
| F8 | Sự cố bất khả kháng | **Không** hiển thị và **không** làm mất vi phạm ở màn hình này — ghi riêng, không ghi đè kết quả tuân thủ |
| F6, F9 | Màn tài xế, POD | Ở `DRIVER_SCHEDULE` / POD |
| `R_CONTINUOUS` | ≤ 4h, nghỉ tổng ≥ 30 phút (mỗi lần ≥ 10 phút) | HARD; `M_40` kèm `{from}–{to}` |
| `R_DAILY_BINDING` | 13h (cảnh báo) / 15h (cứng); > 14h quá 2 lần/tuần → cảnh báo | `M_41` |
| `R_REST` | < 11h cảnh báo / < 9h cứng | `M_42` |
| `R_DRIVING_2DAY` | TB 2 ngày ≤ 9h — vi phạm khi cả (hôm trước + hôm đó) và (hôm đó + hôm sau) > 9h | `M_43`; ngày sau chưa lập → WARN kèm giờ lái tối đa cho ngày sau |
| `R_DRIVING_2WEEK` | TB 2 tuần ≤ 44h/tuần | `M_44` |
| `R_MONTHLY_BINDING` | 284h; có thỏa thuận lao động 310h | `M_45` |
| `R_ESTIMATE_24H` | Ước tính tuyến > 24h | `M_46` |
| `R_ANNUAL_BINDING`, `R_OVERTIME_ANNUAL` | Năm | Không hiển thị ở màn này phase 1 — chưa có mã lý do/thông báo (Q8) |

Ngưỡng cụ thể và cách tính: [VALIDATE_DRIVER_HOURS_TECH.md](../technical-design/VALIDATE_DRIVER_HOURS_TECH.md).

**Ranh giới**

- Màn hình không tự tính vi phạm; số liệu B-9, B-7, E chỉ lấy từ API.
- Thời gian hiển thị JST `HH:mm`; giờ thập phân trong câu M_xx làm tròn 1 chữ số (`250 phút → 4.2h`), giá trị chính xác (phút) ở dòng phụ E-2.
- Hiệu năng: DLV-3 mục tiêu < 2 giây (NFR màn hình thường) với 30 xe / 300 điểm; trong lúc chờ chỉ khoá kéo thả, không khoá cuộn.
- API huỷ job đã có (`DLV-7`) nhưng nút huỷ chưa vẽ trên wireframe bản này; job tự dừng ở giới hạn 5 phút (Q9).

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | api-list chưa có API tra phương án theo ngày (vd. `GET /route-plans?date=`). Khi mở màn hình/đổi ngày, client lấy `planId` từ đâu? → **Đã giải quyết:** `DLV-0` | Khởi tạo, A-1 | Tech Lead | 2026-12-13 | resolved |
| Q2 | Danh sách xe và tài xế khả dụng để chọn (A-3) lấy từ API nào? api-list chưa có API master xe/tài xế (A2, A7) → **Đã giải quyết:** `MST-1` (xe), `MST-3` (tài xế) | A-3 | Tech Lead | 2026-12-13 | resolved |
| Q3 | Có nhiều kho xuất phát không? (qa.md #6 — đang Open) | A-2, OPTIMIZE_ROUTES | Khách hàng | 2026-12-20 | open |
| Q4 | Lý do "vượt sức chứa khoang/tải trọng" chưa có mã trong error-codes.md — cần thêm mã (vd. reason + M_xx) → **Đã giải quyết:** `BR_CAPACITY_EXCEEDED` / M_49 | D-2 | Tech Lead (chủ error-codes) | 2026-12-13 | resolved |
| Q5 | Được lập trước tối đa bao nhiêu ngày? (giả định 14) | A-1 | BrSE | 2026-12-13 | open |
| Q6 | `route_plans.unassigned_orders` chỉ có `{order_id, reason}` — đề nghị thêm khoá `detail` (giải thích có số liệu) và cho `reason` nhận chữ khi chưa có mã (vượt sức chứa) → **Đã giải quyết:** `COLDCHAIN_DB.md` §4.30 có khoá `detail`; vượt sức chứa dùng `BR_CAPACITY_EXCEEDED` | D | DB designer | 2026-12-13 | resolved |
| Q7 | `AUD` có cần xem lịch sử phương án đã phát hành trên màn này (chỉ đọc) không? | Mục 6 | BrSE | 2026-12-20 | open |
| Q8 | `R_ANNUAL_BINDING` / `R_OVERTIME_ANNUAL` chưa có reason/M_xx; 960h là giờ làm thêm (労基法) — cần dữ liệu chấm công, không suy ra được từ tuyến | E | BrSE + Tech Lead | 2026-12-20 | open |
| Q9 | Có cần API huỷ job đang tối ưu không? → **Đã giải quyết:** `DLV-7` (nút trên màn hình chưa vẽ) | A-8 | Tech Lead | 2026-12-13 | resolved |
| Q10 | Khung giờ nhận (`BR_TIME_WINDOW`) là cứng (chặn phát hành) hay cảnh báo? Thiết kế hiện tại: cứng | E, G | Khách hàng | 2026-12-20 | open |
