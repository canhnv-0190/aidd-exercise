---
id: SPEC-DLV-004
title: Tối ưu tuyến giao (job nền)
type: system
subtype: detail-design
design_id: OPTIMIZE_ROUTES
function: optimizeRoutes
endpoint: POST /api/v1/route-plans
component: OptimizeRoutesWorker
feature: delivery-scheduling
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-DLV-001, SPEC-DLV-003, SPEC-DLV-005, F3, F4a, F4b, F4c]
---

# OPTIMIZE_ROUTES — Tối ưu tuyến giao (job nền)

> Biểu mẫu: **BM-2-901-53 v01** — Detail Design (Chart + Description) · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Mục / Bước | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | — | Khởi tạo từ F3, F4a, F4b, F4c, NFR (< 5 phút; 10–30 xe/ngày; vài trăm điểm/ngày) và tech stack estimate | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Sequence diagram

`./assets/OPTIMIZE_ROUTES_sequence.png` — **chưa xuất ảnh** (môi trường soạn thảo không có trình render Mermaid). Bản Mermaid dưới đây là nguồn tạm; xuất PNG trước khi gửi duyệt.

**File nguồn của sơ đồ:** khối Mermaid trong file này.

> - Tên thành phần chính khớp `component` ở frontmatter (`OptimizeRoutesWorker`).
> - Mọi nhánh lỗi trên sơ đồ có dòng tương ứng trong bảng `Error` ở mục 4.

<details open>
<summary>Bản Mermaid</summary>

```mermaid
sequenceDiagram
    autonumber
    actor DSP
    participant API as RoutePlanController
    participant SVC as RoutePlanService
    participant Q as BullMQ (route-optimization)
    participant W as OptimizeRoutesWorker
    participant RC as RouteMatrixClient
    participant R as Redis cache
    participant G as Google Routes API
    participant OPT as OptimizerService (Python FastAPI + OR-Tools)
    participant V as DriverHoursValidator
    participant DB as PostgreSQL

    DSP->>API: POST /api/v1/route-plans (DLV-1)
    API->>SVC: createPlan(date, assignments, idempotencyKey)
    SVC->>DB: INSERT route_plans (status=optimizing, version_no=max+1, solver_job_id)
    SVC-)Q: add job (jobId = plan_id, timeout 300s)
    SVC-->>API: 202 {plan_id, status: optimizing}
    API-->>DSP: 202

    Q->>W: process(job)
    W->>DB: SELECT đơn, điểm giao, xe, khoang, lịch sử tài xế (4.2)
    W->>RC: getMatrix(points, departure bucket)
    RC->>R: MGET cặp điểm
    RC->>G: computeRouteMatrix (lô ≤ 25×25, timeout 10s, retry 2)
    alt Google lỗi / quá thời gian
        RC->>RC: dùng cache cũ, rồi ước tính đường chim bay
        opt Tỷ lệ ước tính > 5%
            W->>DB: UPDATE route_plans SET status=failed, error_message
            W-->>Q: fail EXTERNAL_UNAVAILABLE (M_09)
        end
    end
    RC->>R: SET cặp mới (TTL)
    W->>OPT: POST /v1/solve (time_limit ≤ 180s)
    alt Optimizer lỗi / quá 200s
        W->>DB: UPDATE route_plans SET status=failed, error_message
        W-->>Q: fail INTERNAL (M_08)
    end
    OPT-->>W: routes, breaks, dropped
    W->>DB: BEGIN; kiểm status=optimizing và solver_job_id; ghi routes, route_stops, đơn chưa xếp
    W->>V: validate(plan_id, PLAN)
    V->>DB: DELETE/INSERT route_violations
    W->>DB: UPDATE route_plans SET status=ready; COMMIT
    W-->>Q: completed
```

</details>

---

## 3. Description

Sinh phương án tuyến cho một ngày giao từ các đơn đã sẵn sàng, với ràng buộc F4a (khung giờ nhận, tải trọng, khoang nhiệt, service time, giờ depot) và F4b (chèn nghỉ trước 4h lái liên tục, giới hạn giờ lái theo lịch sử tài xế). Chạy nền qua BullMQ vì có thể mất vài phút (F4c); tổng thời gian ≤ 5 phút (NFR).

Phân công:

| Thành phần | Trách nhiệm |
|---|---|
| `RoutePlanService` (NestJS, trong DLV-1) | Tạo `route_plans`, đẩy job, trả 202 |
| `OptimizeRoutesWorker` (NestJS worker) | Gom dữ liệu, lấy ma trận quãng đường, gọi optimizer, ghi kết quả, gọi validator, chuyển `ready` |
| `RouteMatrixClient` (NestJS) | Google Maps Routes API — Compute Route Matrix, cache Redis, timeout, fallback |
| `OptimizerService` (Python 3.12 + FastAPI + Google OR-Tools) | **Không trạng thái, không DB, không gọi ngoài**: nhận mô hình, trả lời giải |
| `DriverHoursValidator` (NestJS) | Kiểm lại độc lập — xem [VALIDATE_DRIVER_HOURS_TECH](./VALIDATE_DRIVER_HOURS_TECH.md) |

Chạy xong, phương án ở một trong hai trạng thái: `ready` (có tuyến, đơn chưa xếp kèm lý do, vi phạm đã kiểm — kể cả còn HARD, DSP sẽ thấy và sửa) hoặc `failed` kèm `route_plans.error_message` (DLV-2 trả `status = failed`). Bản đã phát hành của ngày đó **không bị đụng tới** trong mọi trường hợp.

---

## 4. Detail function

### 4.1. Tạo phương án và đẩy job (trong DLV-1)

| Trường | Giá trị |
|---|---|
| Input | `delivery_date`, `assignments[]` (`vehicle_id`, `driver_id`), header `Idempotency-Key`, người gọi (`DSP`) |
| Output | `route_plans` mới (`status = optimizing`) + job BullMQ `route-optimization` → bước 4.2 (bất đồng bộ); response 202 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| `Idempotency-Key` đã dùng trong 24h với cùng nội dung | Trả lại kết quả cũ (cùng `plan_id`), không tạo mới | 202 (như lần đầu) |
| `Idempotency-Key` đã dùng với nội dung khác | Dừng | 409 `DUPLICATE` |
| Ngày đã có phương án `optimizing` | Dừng, trả `existing_plan_id` | 409 `DUPLICATE` |
| Không có đơn đủ điều kiện cho ngày | Dừng | 400 `INVALID` (`M_06`) |
| Xe/tài xế không tồn tại, không active, tài xế/xe trùng | Dừng | 400 `INVALID` (`M_02`/`M_12`) |
| Không có phiên bản quy tắc hiệu lực | Ghi log ERROR, dừng | 500 `INTERNAL` |
| Không đẩy được job (Redis lỗi) | Rollback insert, ghi log ERROR | 502 `EXTERNAL_UNAVAILABLE` (`M_09`) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Kiểm `Idempotency-Key` trên Redis (`idem:dlv1:{key}`, TTL 24h, lưu hash request + `plan_id`) |
| 2 | Transaction: khoá theo ngày (`pg_advisory_xact_lock(hash('route_plan', date))`); kiểm không có plan `optimizing` cho ngày; `version_no = max(version_no của ngày) + 1`; chọn `rule_version_id` hiệu lực; INSERT `route_plans` (`status = optimizing`, `created_by`) |
| 3 | `solver_job_id = 'opt:' || plan_id` (`plan_id` BIGINT); lưu `assignments` vào payload job (không có bảng riêng — Q3) |
| 4 | Sau commit: `queue.add('optimize', {plan_id}, {jobId: plan_id, attempts: 1, removeOnComplete: {age: 7 ngày}, removeOnFail: {age: 7 ngày}})`. `jobId = plan_id` → BullMQ tự khử trùng nếu đẩy lại |
| 5 | Ghi `audit_events` (`route_plan.create`), trả 202 |

### 4.2. Gom dữ liệu đầu vào

| Trường | Giá trị |
|---|---|
| Input | `plan_id` từ job |
| Output | `ProblemInput` { `depot`, `orders[]` (`order_id`, `point_id`, `lat/lng`, `receive_from/to`, `service_minutes`, `kg_by_band{}`), `vehicles[]` (`vehicle_id`, `driver_id`, `capacity_by_band{}`, `max_payload_kg`, `earliest_start`, `soft_earliest_start`, `max_span`, `soft_max_span`, `max_driving`, `soft_max_driving`) } → bước 4.3 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Plan không còn `optimizing` (đã bị thay) | Bỏ job, ghi log INFO, kết thúc không ghi gì | *(job completed — skipped)* |
| Điểm giao thiếu toạ độ | **Đi tiếp**: đơn đó vào danh sách chưa xếp, lý do `BR_POINT_NO_COORDINATES` (M_51) | *không đổi* |
| Lỗi DB | Đánh dấu job lỗi (4.6) | `INTERNAL` |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Đơn: `delivery_orders` có `requested_date = delivery_date` và trạng thái đã phân bổ, chưa huỷ (giá trị trạng thái cụ thể theo DB design — Q5). `kg_by_band` tổng hợp từ dòng đơn × SKU (dải nhiệt của SKU) |
| 2 | Điểm giao: `delivery_points` (`lat`, `lng`, `receive_from`, `receive_to`, `service_minutes`). Nhiều đơn cùng điểm gộp thành 1 node, service = max(service_minutes) + 5 phút × (số đơn − 1) (giả định — Q6) |
| 3 | Xe: `vehicles`, `vehicle_compartments` → `capacity_by_band` (band không có khoang = 0) |
| 4 | Giới hạn theo tài xế (tính bằng cùng thư viện của validator để không lệch): `earliest_start = prev_shift_end + R_REST.hard`, `soft_earliest_start = prev_shift_end + R_REST.warn`; `max_span = min(R_DAILY_BINDING.hard, monthly_hard − B_tháng_khác)`, `soft_max_span = R_DAILY_BINDING.warn`; `max_driving` = min(`5280 − Σ giờ lái các ngày khác trong block 2 tuần`, nếu `D(T−2)+D(T−1) > 1080` thì `1080 − D(T−1)`), `soft_max_driving = 1080 − D(T−1)` |
| 5 | Giờ depot: `depot.open/close` từ master kho (A3) |
| 6 | Cập nhật tiến trình job `{step: 1, pct: 10}` |

### 4.3. Lấy ma trận quãng đường (F3)

| Trường | Giá trị |
|---|---|
| Input | Danh sách node (depot + điểm giao, toạ độ làm tròn 5 chữ số), `delivery_date` |
| Output | `durations[i][j]` (phút), `distances[i][j]` (m), `estimated[i][j]` (bool), `fallback_pct` → bước 4.4 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Một lô request lỗi 429 / 5xx / quá 10 giây | Thử lại tối đa 2 lần (chờ 1s, 3s) | *không đổi* |
| Sau retry vẫn thiếu cặp | **Đi tiếp**: lấy cache cũ hơn (mọi khung giờ, ≤ 90 ngày); vẫn thiếu → ước tính `haversine × 1,3 ÷ 25 km/h`, đánh dấu `estimated` | *không đổi* |
| Tỷ lệ cặp ước tính > 5% | Dừng, đánh dấu job lỗi (4.6) | `EXTERNAL_UNAVAILABLE` (`M_09`, `{service}` = "bản đồ") |
| Lỗi 400/403 từ Google (khoá API, quota) | Không retry; dừng như trên, log ERROR + cảnh báo vận hành | `EXTERNAL_UNAVAILABLE` |
| Quá ngân sách 60 giây cho cả bước | Dừng gọi thêm; xử lý phần thiếu như "sau retry vẫn thiếu" | *không đổi* |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Khoá cache: `rm:v1:{lat1,lng1}:{lat2,lng2}:{daytype}:{bucket}` — `daytype` = ngày thường / thứ Bảy / Chủ nhật–lễ; `bucket` = khung 2 giờ của giờ xuất phát đại diện. TTL 30 ngày (chính sách cache phải hợp điều khoản Google — Q7) |
| 2 | Cặp thiếu gom thành lô ≤ 25 origin × 25 destination (≤ 625 phần tử/request — giới hạn Compute Route Matrix với `TRAFFIC_AWARE`; xác nhận lại theo tài liệu hiện hành), chạy song song tối đa 5 request |
| 3 | Request: `POST https://routes.googleapis.com/distanceMatrix/v2:computeRouteMatrix`, `travelMode = DRIVE`, `routingPreference = TRAFFIC_AWARE`, `departureTime` = `delivery_date` 08:00 JST (giờ đại diện — phase 1 không mô hình giao thông theo giờ, Q8), field mask `originIndex,destinationIndex,duration,distanceMeters,condition`. Phần tử `condition ≠ ROUTE_EXISTS` → coi là thiếu |
| 4 | Ghi cặp mới vào Redis; ghi số liệu: số cặp, tỷ lệ cache hit, số request, số ước tính (log INFO + metric) |
| 5 | Cập nhật tiến trình `{step: 2, pct: 30, matrix_fallback_pct}` |
| 6 | Ví dụ quy mô: 300 điểm → 90.300 cặp; ngày thường cache hit ~97% (điểm giao lặp lại) → ~2.700 cặp mới ≈ 5 request |

### 4.4. Dựng mô hình và giải (OptimizerService)

| Trường | Giá trị |
|---|---|
| Input | `ProblemInput` + ma trận; `time_limit_sec = min(180, 280 − giây đã dùng)` |
| Output | `Solution` { `status`, `routes[]` (`vehicle_id`, `visits[]` (`node`, `arrival`, `departure`), `breaks[]` (`start`, `duration`)), `dropped[]` (node), `objective`, `solve_sec` } → bước 4.5 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Optimizer không phản hồi / HTTP timeout 200 giây | Dừng, đánh dấu job lỗi (4.6) | `INTERNAL` (`M_08`) |
| Optimizer trả 4xx (input không hợp lệ) | Dừng, log ERROR kèm payload rút gọn | `INTERNAL` |
| `status = NO_SOLUTION` (không có lời giải kể cả bỏ đơn) | **Đi tiếp**: coi mọi đơn là `dropped`, sang 4.5 để sinh lý do | *không đổi* |

**Detail — ràng buộc mô hình OR-Tools (Routing Solver, VRPTW)**

| No | Ràng buộc / thiết lập | Cách mô hình |
|---|---|---|
| 1 | Node, xe | Node 0 = depot; mỗi xe 1 chuyến xuất phát và về depot (phase 1 không quay về nạp hàng giữa ca — Q9) |
| 2 | Tải trọng theo khoang (F4a) | Mỗi dải 1 dimension `KG_CHILLED`, `KG_FROZEN`, `KG_AMBIENT`; capacity xe = `capacity_kg` khoang tương ứng (0 nếu không có) → đơn khác dải tự động không vào được xe thiếu khoang |
| 3 | Tải trọng tổng | Dimension `KG_TOTAL`, capacity = `max_payload_kg` |
| 4 | Thời gian (`TIME`) | Transit(i→j) = `service(i) + duration(i,j)`; slack (chờ) ≤ 120 phút; giới hạn ngày 04:00–28:00 |
| 5 | Khung giờ nhận (F4a) | `TIME.CumulVar(node)` ∈ [`receive_from`, `receive_to`] (giờ **đến**); điểm không có khung → [depot.open, depot.close] |
| 6 | Giờ depot (F4a) | Start/End của mỗi xe ∈ [depot.open, depot.close] |
| 7 | Nghỉ giữa ca 休息 (R_REST) | Start xe ≥ `earliest_start` (cứng); `SetCumulVarSoftLowerBound(start, soft_earliest_start, phạt)` |
| 8 | Ràng buộc ngày (R_DAILY_BINDING) | `SetSpanUpperBoundForVehicle(max_span)` (cứng); vượt `soft_max_span` (13h) bị phạt theo phút |
| 9 | Chèn nghỉ trước 4h lái (F4b, R_CONTINUOUS) | Mỗi xe có các `IntervalVar` nghỉ tuỳ chọn dài 30 phút (`SetBreakIntervalsOfVehicle`) + `SetBreakDistanceDurationOfVehicle(240, 30)` trên dimension `TIME`. Vì `TIME` gồm cả thời gian dỡ hàng, điều kiện này **chặt hơn** quy tắc chỉ đếm giờ lái — chấp nhận để solver không đề xuất tuyến sai; validator vẫn kiểm chính xác |
| 10 | Giờ lái (R_DRIVING_2DAY/2WEEK) | Dimension `DRIVE` (transit = `duration(i,j)`), capacity = `max_driving`; vượt `soft_max_driving` bị phạt |
| 11 | Cho phép bỏ đơn (F4c) | `AddDisjunction([node], penalty = 1.000.000)` → không xếp được thì bỏ, thay vì vô nghiệm |
| 12 | Hàm mục tiêu | Tổng thời gian tuyến + 300 phút-tương-đương cho mỗi xe được dùng + các phạt mềm (7, 8, 10) |
| 13 | Tìm kiếm | First solution `PARALLEL_CHEAPEST_INSERTION`; metaheuristic `GUIDED_LOCAL_SEARCH`; `time_limit = time_limit_sec`; `log_search = false` |
| 14 | Đầu ra | Với mỗi xe: thứ tự node, `arrival = TIME.CumulVar`, `departure = arrival + chờ + service`; nghỉ: `start` của IntervalVar được thực hiện |

Cập nhật tiến trình mỗi 15 giây trong lúc chờ (`{step: 3, pct: 30 + 60 × giây/limit}`).

### 4.5. Ghi kết quả và sinh lý do đơn chưa xếp

| Trường | Giá trị |
|---|---|
| Input | `Solution`, `ProblemInput`, ma trận |
| Output | `routes`, `route_stops`, `route_plans.unassigned_orders` đã ghi trong transaction đang mở → bước 4.6 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| `route_plans.status ≠ optimizing` hoặc `solver_job_id` khác (đã bị thay) | Rollback, bỏ kết quả, log INFO | *(job completed — skipped)* |
| Lỗi ghi DB | Rollback, đánh dấu job lỗi (4.6) | `INTERNAL` |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `BEGIN`; `SELECT … FROM route_plans WHERE plan_id = $1 FOR UPDATE`; kiểm guard. Xoá `routes`/`route_stops` cũ của plan (chạy lại sau khi worker chết giữa chừng) |
| 2 | Mỗi xe có ít nhất 1 điểm: INSERT `routes` (`vehicle_id`, `driver_id`, `depart_at` = start, `return_at` = end, `total_driving_min` = Σ duration, `total_binding_min` = end − start) |
| 3 | INSERT `route_stops` theo thứ tự: `DEPOT` (seq 1, `eta` = start, `etd` = start + thời gian xếp hàng của depot), `DELIVERY` (mỗi đơn 1 dòng; nhiều đơn cùng node cùng `eta/etd`), `BREAK` (đặt theo `start` của IntervalVar), `DEPOT` cuối. `driving_min_from_prev` = duration của chặng tới điểm đó |
| 4 | Ghi `route_plans.unassigned_orders` = `[{order_id, reason, detail}]` (khoá `detail` có trong `COLDCHAIN_DB.md` §4.30). Sinh lý do cho mỗi đơn bị bỏ, kiểm **theo thứ tự**, dừng ở lý do đầu tiên đúng (xác định, không dựa vào solver): ① không xe nào có khoang dải của đơn → `BR_COMPARTMENT_BAND`; ② kg của đơn > sức chứa khoang lớn nhất cùng dải → `BR_CAPACITY_EXCEEDED` (M_49); ③ `depot.open + service(depot) + duration(depot, điểm) > receive_to` → `BR_TIME_WINDOW` (kèm giờ đến sớm nhất); ④ thử chèn đơn vào vị trí rẻ nhất của từng tuyến, chạy hàm đánh giá của validator: mọi phương án chèn đều sinh HARD giờ lái → `BR_DRIVER_*` của vi phạm gặp nhiều nhất; tuyến vượt 24h → `BR_ROUTE_ESTIMATE_OVER_24H`; ⑤ còn lại → "không đủ năng lực xe/giờ lái trong giới hạn thời gian giải" (chưa có mã — Q4) |
| 5 | Cập nhật tiến trình `{step: 4, pct: 92}` |

### 4.6. Kiểm tra độc lập, hoàn tất hoặc đánh dấu lỗi

| Trường | Giá trị |
|---|---|
| Input | Transaction đang mở của 4.5 |
| Output | `route_plans.status = ready` (thành công) hoặc `failed` + `error_message` |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Validator lỗi (vd. thiếu phiên bản quy tắc) | Rollback toàn bộ 4.5, đánh dấu job lỗi | `INTERNAL` |
| Tổng thời gian job > 300 giây (BullMQ timeout) | Worker huỷ qua `AbortController` (huỷ HTTP tới optimizer), rollback, đánh dấu lỗi | `INTERNAL` (`M_08`) |
| Worker chết giữa chừng | BullMQ phát hiện job stalled (`lockDuration` 30s, `maxStalledCount` 1) → chạy lại 1 lần; an toàn vì 4.5 xoá/ghi lại trong transaction và guard theo `solver_job_id` | *không đổi* |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Gọi `DriverHoursValidator.validate(plan_id, PLAN)` trong cùng transaction — kết quả solver không được dùng để kết luận tuân thủ |
| 2 | `UPDATE route_plans SET status = 'ready'` — **kể cả** khi còn HARD (DSP cần thấy để sửa; DLV-4 sẽ chặn phát hành). Tuyến > 24h được validator ghi `R_ESTIMATE_24H` HARD → không phát hành được (F3) |
| 3 | `COMMIT`; cập nhật tiến trình `{step: 5, pct: 100}`; job completed với kết quả tóm tắt (`solve_sec`, `matrix_fallback_pct`, `dropped_count`, `hard_count`, `warn_count`) |
| 4 | **Đánh dấu lỗi** (dùng chung cho mọi nhánh lỗi 4.2–4.6): transaction riêng `UPDATE route_plans SET status = 'failed', error_message = $msg WHERE plan_id = $1 AND status = 'optimizing'` (`$msg` = JSON `{error_code, message_id}`); job BullMQ cũng `failed` (giữ 7 ngày); ghi `audit_events` (`route_plan.optimize_failed`) |
| 5 | Log INFO/ERROR mỗi bước với `plan_id`, `solver_job_id`, thời gian bước; không log toạ độ khách kèm tên |

---

## 5. Other Notes

**Ngân sách thời gian (NFR < 5 phút)**

| Bước | Ngân sách | Ghi chú |
|---|---|---|
| 4.2 Gom dữ liệu | ≤ 10s | |
| 4.3 Ma trận | ≤ 60s | Thường < 10s nhờ cache |
| 4.4 Giải | ≤ 180s | `time_limit` co lại nếu bước trước tốn hơn |
| 4.5–4.6 Ghi + lý do + validator | ≤ 30s | Bước ④ của lý do: tối đa 20 đơn × 30 tuyến lượt đánh giá |
| **Tổng** | ≤ 280s, cứng 300s | Đo p95 bằng PoC (estimate: "PoC tối ưu tuyến") với 30 xe / 300 điểm |

**Idempotency và đồng thời**

- DLV-1 có `Idempotency-Key`; một ngày tối đa 1 plan `optimizing` (advisory lock + kiểm tra); `jobId = plan_id`.
- Worker chỉ ghi khi `status = optimizing` và `solver_job_id` khớp → kết quả muộn của job cũ không bao giờ đè phương án mới.
- Optimizer không trạng thái → gọi lại an toàn.

**Huỷ:** DSP huỷ job đang chạy qua `DLV-7` (api-list); worker dừng bằng `AbortController`. Không huỷ thì job tự dừng ở 300 giây.

**Function này KHÔNG làm gì**

- Không phát hành, không đổi bản đã phát hành.
- Không kết luận tuân thủ — việc của validator.
- Không gọi Google từ Python: optimizer không có quyền ra Internet (chỉ mạng nội bộ VPC, xác thực bằng token nội bộ).
- Không mô hình đặc lệ 告示 (2 người lái, フェリー, 分割休息, 長距離 16h).

**Tích hợp ngoài**

| Hệ thống | Timeout | Retry | Lỗi thì |
|---|---|---|---|
| Google Routes API (Compute Route Matrix) | 10s/request, 60s/bước | 2 lần (1s, 3s) cho 429/5xx/timeout | Cache cũ → ước tính; > 5% ước tính → dừng `M_09` |
| OptimizerService (nội bộ) | 200s | Không | Dừng `M_08` |
| Redis (cache, BullMQ) | 2s | 1 | Cache lỗi → gọi thẳng Google; BullMQ lỗi ở DLV-1 → 502 |

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | Nhiều kho xuất phát? Số xe/tài xế/điểm thực tế, xe nhiều khoang? (qa.md #6 — Open) | Khách hàng | 2026-12-20 | open |
| Q2 | Bảng `route_plans` chưa có trạng thái `failed` / cột lỗi — thiết kế này về `draft` và đọc lỗi từ BullMQ (giữ 7 ngày). Có cần lưu bền trong DB không? → **Đã giải quyết:** `COLDCHAIN_DB.md` §4.30 có trạng thái `failed` + cột `error_message`; job lỗi chuyển `failed` | DB designer | 2026-12-13 | resolved |
| Q3 | Chưa có nơi lưu `assignments` (xe × tài xế của lần tạo); `unassigned_orders` cần thêm khoá `detail` | DB designer | 2026-12-13 | open |
| Q4 | Thiếu mã lý do: vượt sức chứa, điểm chưa có toạ độ, "không đủ năng lực" → **Đã giải quyết:** `BR_CAPACITY_EXCEEDED` (M_49), `BR_POINT_NO_COORDINATES` (M_51). Riêng "không đủ năng lực trong giới hạn thời gian giải" vẫn chưa có mã | Tech Lead (chủ error-codes) | 2026-12-13 | resolved |
| Q5 | Trạng thái `delivery_orders` nào được đưa vào tối ưu? | Tech Lead (outbound) | 2026-12-13 | open |
| Q6 | Service time khi nhiều đơn cùng điểm | Khách hàng | 2026-12-20 | open |
| Q7 | Điều khoản Google Maps Platform có cho phép cache kết quả Route Matrix 30 ngày không? Nếu không, cần giảm TTL hoặc chuyển phương án (OSRM tự host) — F3 yêu cầu "có bản quyền + cache" | Tech Lead + pháp chế | 2026-12-20 | open |
| Q8 | Có cần thời gian di chuyển theo giờ (giờ cao điểm Tokyo) không? Phase 1 dùng 1 giờ đại diện | Khách hàng | 2026-12-20 | open |
| Q9 | Xe có quay về kho nạp hàng chuyến 2 trong ca không? | Khách hàng | 2026-12-20 | open |
