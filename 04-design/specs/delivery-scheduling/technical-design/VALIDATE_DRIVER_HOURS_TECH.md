---
id: SPEC-DLV-003
title: Kiểm tra giờ lái độc lập (validator)
type: system
subtype: detail-design
design_id: VALIDATE_DRIVER_HOURS
function: validateDriverHours
endpoint:
component: DriverHoursValidator
feature: delivery-scheduling
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-DLV-001, SPEC-DLV-004, SPEC-DLV-005, SPEC-DLV-006, F1, F2, F3, F4b, F7, F8]
---

# VALIDATE_DRIVER_HOURS — Kiểm tra giờ lái độc lập

> Biểu mẫu: **BM-2-901-53 v01** — Detail Design (Chart + Description) · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Mục / Bước | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | — | Khởi tạo từ F1, F4b, spec-conventions §3 và 改善基準告示 (sửa đổi, hiệu lực 2024-04-01) | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Sequence diagram

`./assets/VALIDATE_DRIVER_HOURS_sequence.png` — **chưa xuất ảnh** (môi trường soạn thảo không có trình render Mermaid). Bản Mermaid dưới đây là nguồn tạm; xuất PNG trước khi gửi duyệt.

**File nguồn của sơ đồ:** khối Mermaid trong file này.

> - Tên thành phần trên sơ đồ khớp `component` ở frontmatter (`DriverHoursValidator`).
> - Mọi nhánh lỗi trên sơ đồ có dòng tương ứng trong bảng `Error` ở mục 4.

<details open>
<summary>Bản Mermaid</summary>

```mermaid
sequenceDiagram
    autonumber
    participant C as Caller (OptimizeRoutesWorker / RoutePlanService DLV-3, DLV-4)
    participant V as DriverHoursValidator
    participant DB as PostgreSQL

    C->>V: validate(planId, mode)
    V->>DB: SELECT route_plans, routes, route_stops, vehicles, vehicle_compartments, delivery_points
    V->>DB: SELECT driving_rule_versions WHERE effective_from <= delivery_date < effective_to
    alt Không có phiên bản quy tắc hiệu lực
        V-->>C: lỗi RULE_VERSION_MISSING (500, không ghi gì)
    end
    V->>DB: SELECT drivers (has_labor_agreement)
    V->>DB: SELECT driver_work_events (cửa sổ lịch sử)
    V->>DB: SELECT routes đã published của các ngày lân cận (giờ lái quá khứ/tương lai)
    V->>V: Dựng dòng thời gian ca theo tài xế (4.2)
    V->>V: Đánh giá R_CONTINUOUS, R_DAILY_BINDING, R_REST, R_DRIVING_2DAY, R_DRIVING_2WEEK, R_MONTHLY_BINDING (4.3)
    V->>V: Kiểm tra cấp tuyến R_ESTIMATE_24H, BR_TIME_WINDOW, BR_COMPARTMENT_BAND (4.4)
    V->>DB: BEGIN; DELETE route_violations WHERE plan_id; INSERT ...; COMMIT (4.5)
    V-->>C: ValidationResult {hard_count, warn_count, violations[]}
```

</details>

---

## 3. Description

`DriverHoursValidator` là module NestJS, **độc lập với solver**, kiểm tra lại mọi quy tắc giờ lái (F1) và ràng buộc cấp tuyến trên một phương án `route_plans`. Kết quả solver (Python OR-Tools) **không bao giờ được tin** về tuân thủ: solver chỉ là bộ đề xuất; quyết định phát hành dựa duy nhất vào kết quả của validator này.

Được gọi ở 3 chỗ:

| Caller | Khi nào | `mode` |
|---|---|---|
| `OptimizeRoutesWorker` | Sau khi ghi kết quả solver, trước khi chuyển `status = ready` | `PLAN` |
| `RoutePlanService` (DLV-3) | Sau mỗi lần chỉnh tay đã tính lại ETA | `EDIT` |
| `RoutePlanService` (DLV-4) | Trong transaction phát hành, với dữ liệu ca thực tế mới nhất | `PUBLISH` |

Ba mode chạy **cùng một thuật toán**; khác nhau chỉ ở caller xử lý kết quả (DLV-4 chặn nếu `hard_count > 0`).

Chạy xong: `route_violations` của plan được thay toàn bộ bằng kết quả mới (xác định — cùng đầu vào cho cùng đầu ra). Validator **không** sửa tuyến, **không** chèn nghỉ, **không** đọc `force_majeure_incidents`.

---

## 4. Detail function

### 4.1. Nạp dữ liệu

| Trường | Giá trị |
|---|---|
| Input | `planId` (BIGINT), `mode` (`PLAN` · `EDIT` · `PUBLISH`), `now` (timestamptz — mốc dữ liệu thực tế) |
| Output | `ValidationContext` { `plan`, `routes[]` (kèm `stops[]`, `vehicle`, `compartments[]`), `rules` (jsonb của phiên bản hiệu lực), `drivers{}` (`has_labor_agreement`), `events{driver_id: []}`, `publishedDays{driver_id: {date: {driving_min, binding_min, shift_start, shift_end}}}` } → bước 4.2 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Không tìm thấy `planId` | Ghi log WARN, dừng | 404 `NOT_FOUND` (caller trả ra) |
| Không có `driving_rule_versions` hiệu lực cho `delivery_date` | Ghi log ERROR, dừng, **không** xoá vi phạm cũ. Phương án không thể ready/phát hành khi chưa kiểm được | 500 `INTERNAL` |
| `rules` thiếu mã quy tắc bắt buộc (6 mã giờ lái + `R_ESTIMATE_24H`) | Như trên | 500 `INTERNAL` |
| Lỗi kết nối PostgreSQL | Ghi log ERROR, dừng | 500 `INTERNAL` |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Đọc plan, routes, route_stops (theo `seq`), vehicles, vehicle_compartments, delivery_points, dải nhiệt và trọng lượng của đơn (từ `delivery_orders` → dòng đơn → SKU) |
| 2 | Chọn phiên bản quy tắc: `effective_from ≤ delivery_date AND (effective_to IS NULL OR delivery_date < effective_to)`. Mode `PUBLISH` luôn chọn lại (phiên bản có thể mới được thêm sau khi tối ưu); id được trả về để DLV-4 ghi `route_plans.rule_version_id` |
| 3 | Đọc `drivers.has_labor_agreement`; `NULL` coi là `false` (ngưỡng chặt hơn) |
| 4 | Cửa sổ lịch sử theo mỗi tài xế: từ `min(ngày đầu năm 協定 (tháng bắt đầu theo `rules.R_MONTHLY_BINDING.year_start_month`, mặc định 4), ngày đầu block 2 tuần chứa T) − 1 ngày` tới `T + 13 ngày`. Đọc `driver_work_events` trong cửa sổ, **cộng** sự kiện `SHIFT_END` gần nhất trước cửa sổ (cho R_REST). Loại các sự kiện đã bị huỷ (có dòng `MANUAL` với `reverses_id` trỏ tới); dòng `MANUAL` không có `reverses_id` là sự kiện nhập thay, dùng như sự kiện thường |
| 5 | Đọc tuyến `published` (không superseded) của cùng tài xế ở các ngày ≠ T trong cửa sổ — lấy `total_driving_min`, `total_binding_min`, `depart_at`, `return_at` |
| 6 | **Không** đọc `force_majeure_incidents` (F8 — ghi riêng, không ghi đè kết quả) |

### 4.2. Dựng dòng thời gian ca theo tài xế

| Trường | Giá trị |
|---|---|
| Input | `ValidationContext` |
| Output | `DriverTimeline{driver_id}` = danh sách `Shift` { `date` (JST, theo giờ bắt đầu), `start`, `end`, `source` (`ACTUAL` · `PLANNED_T` · `PUBLISHED`), `driving_min`, `segments[]` (chỉ với `PLANNED_T`) } sắp theo `start` → bước 4.3 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Ca thực tế có `SHIFT_START` mà không có `SHIFT_END` (quên bấm) | **Đi tiếp**: dùng `return_at` của tuyến published ngày đó làm `end`; không có tuyến → `start + rules.R_DAILY_BINDING.hard` (giả định xấu nhất). Ghi log WARN | *không đổi* |
| Tài xế có 2 tuyến trong cùng plan | Dừng — dữ liệu sai (DLV-1/DLV-3 đã chặn) | 500 `INTERNAL` |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | **Ca của ngày T (`PLANNED_T`)**: `start = routes.depart_at` (= `eta` của DEPOT đầu — bao gồm 点呼 + xếp hàng), `end = routes.return_at` (= `etd` của DEPOT cuối). Một `stop_type = REST` trong tuyến chia tuyến thành 2 ca: ca 1 kết thúc ở `eta` của REST, ca 2 bắt đầu ở `etd` của REST |
| 2 | `segments[]` của ca T dựng từ `route_stops` theo `seq`: trước mỗi điểm dừng (trừ DEPOT đầu) là đoạn `DRIVE` dài `driving_min_from_prev`, kết thúc ở `eta` của điểm; tại điểm là đoạn `WORK` (DEPOT, DELIVERY: `eta → etd`, gồm cả thời gian chờ mở cửa) hoặc `BREAK` (`stop_type = BREAK`). Khoảng hở giữa `etd` điểm trước + lái và `eta` điểm sau (nếu có) tính là `WAIT` (không phải nghỉ) |
| 3 | **Ca thực tế (`ACTUAL`)**: ghép `SHIFT_START → SHIFT_END` theo thứ tự `occurred_at`; `BREAK_START → BREAK_END` gắn vào ca. `driving_min` của ca thực tế = `total_driving_min` của tuyến published được chạy trong ca đó (proxy — xem mục 5 "Giới hạn dữ liệu"); ca không có tuyến → 0 |
| 4 | **Ca tương lai đã phát hành (`PUBLISHED`, ngày > T)**: `start/end/driving_min` từ tuyến published |
| 5 | Nếu ngày T đã có ca `ACTUAL` (vd. kiểm tra lúc phát hành lại khi tài xế đã bắt đầu ca): phần đã qua lấy theo thực tế (`SHIFT_START` thật làm `start`), phần còn lại theo kế hoạch mới |
| 6 | Mọi phép tính dùng phút nguyên, múi giờ `Asia/Tokyo`; ngày của ca = ngày JST của `start` |

### 4.3. Đánh giá quy tắc giờ lái

| Trường | Giá trị |
|---|---|
| Input | `DriverTimeline`, `rules`, `drivers{}` |
| Output | `Violation[]` { `route_id`, `driver_id`, `rule_code`, `severity`, `period_from`, `period_to`, `actual_value` (phút), `limit_value` (phút), `message_id`, `message_params` } → bước 4.5 |

**Error**

`N/A — bước tính toán thuần (không I/O); dữ liệu thiếu được xử lý thành vi phạm WARN "không đủ dữ liệu" theo từng quy tắc, không dừng xử lý.`

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Với mỗi tài xế có tuyến trong plan, chạy lần lượt 6 quy tắc ở 4.3.1–4.3.6 |
| 2 | Mỗi quy tắc cho tối đa **một** mức cho mỗi cửa sổ vi phạm: vượt `hard` → `HARD` (không sinh thêm WARN trùng); chỉ vượt `warn` → `WARN`. So sánh **nghiêm ngặt**: bằng ngưỡng là đạt (vd. ràng buộc đúng 13:00 không cảnh báo; nghỉ đúng 9:00 không cứng) |
| 3 | `rule_code` = mã `R_*` ở spec-conventions §3; `message_id` theo error-codes (M_40–M_45); `{hours}` trong câu = phút ÷ 60 làm tròn 1 chữ số (half-up) — chỉ để hiển thị, so sánh luôn bằng phút |
| 4 | Vi phạm do ngày T gây ra trên cửa sổ có ngày khác (2 ngày, 2 tuần, tháng, nghỉ trước ca) vẫn gắn `route_id` của tuyến ngày T — vì phương án ngày T là thứ cần sửa |

**Ngưỡng của phiên bản `RV-2024-04` (hiệu lực 2024-04-01) — `driving_rule_versions.rules` (đơn vị phút)**

```json
{
  "R_CONTINUOUS":      { "warn": null,  "hard": 240, "break_total_min": 30, "break_unit_min": 10, "service_counts_as_break": false },
  "R_DAILY_BINDING":   { "warn": 780,   "hard": 900, "over_min_weekly": 840, "over_max_per_week": 2, "week_start": "MON" },
  "R_REST":            { "warn": 660,   "hard": 540 },
  "R_DRIVING_2DAY":    { "warn": null,  "hard": 540 },
  "R_DRIVING_2WEEK":   { "warn": 2520,  "hard": 2640, "anchor_date": "2024-04-01" },
  "R_MONTHLY_BINDING": { "warn": 16200, "hard": 17040, "warn_agreement": 17040, "hard_agreement": 18600,
                         "max_months_over_base_per_year": 6, "max_consecutive_months_over_base": 3, "year_start_month": 4 },
  "R_ESTIMATE_24H":    { "warn": null,  "hard": 1440 },
  "R_ANNUAL_BINDING":  { "warn": null,  "hard": 198000, "hard_agreement": 204000 },
  "R_OVERTIME_ANNUAL": { "warn": null,  "hard": 57600 }
}
```

| Mã | Cảnh báo (WARN) | Cứng (HARD) | Nguồn ngưỡng |
|---|---|---|---|
| `R_CONTINUOUS` | — | > 240 phút lái chưa nghỉ đủ | 告示: 連続運転 ≤ 4h, 中断 合計 ≥ 30 phút, mỗi lần おおむね ≥ 10 phút |
| `R_DAILY_BINDING` | > 780 (13h); hoặc > 840 (14h) lần thứ 3 trở lên trong tuần | > 900 (15h) | 告示: 13h cơ bản, tối đa 15h, > 14h mục tiêu ≤ 2 lần/tuần |
| `R_REST` | < 660 (11h) | < 540 (9h) | 告示: 継続 11h (努力) cơ bản, không dưới 9h |
| `R_DRIVING_2DAY` | TB với ngày sau chưa biết > 540 | Cả hai TB > 540 | 告示 + 解釈通達: vi phạm khi cả 2 trung bình vượt 9h |
| `R_DRIVING_2WEEK` | TB/tuần > 2520 (42h) — **ngưỡng quản trị nội bộ** | TB/tuần > 2640 (44h) | 告示: 2 tuần TB ≤ 44h/tuần |
| `R_MONTHLY_BINDING` (không thỏa thuận) | > 16200 (270h) — **ngưỡng quản trị nội bộ** | > 17040 (284h) | 告示: 284h |
| `R_MONTHLY_BINDING` (có thỏa thuận 労使協定) | > 17040 (284h) | > 18600 (310h); hoặc > 284h khi đã đủ 6 tháng > 284h trong năm / 3 tháng liên tiếp trước đó > 284h | 告示: 310h tối đa 6 tháng/năm, > 284h không quá 3 tháng liên tiếp |

`R_ANNUAL_BINDING`, `R_OVERTIME_ANNUAL` lưu trong phiên bản quy tắc để báo cáo G1 nhưng **không** được validator v0.1 phát sinh vi phạm — chưa có reason/M_xx trong error-codes, và 960h là giờ **làm thêm** theo 労基法 (cần chấm công), không suy ra được từ tuyến. Xem Q3.

#### 4.3.1. `R_CONTINUOUS` — lái liên tục (chỉ ca ngày T)

Duyệt `segments[]` theo thời gian, giữ `drive_acc` (phút lái tích luỹ), `break_acc` (phút nghỉ hợp lệ tích luỹ), `window_start`:

```
drive_acc = 0; break_acc = 0; window_start = null; flagged = false
for seg in segments:
  if seg.type == DRIVE:
      if window_start is null: window_start = seg.start
      drive_acc += seg.len
      if drive_acc > hard: flagged = true
      if flagged: window_end = seg.end              # kéo dài tới hết đoạn lái đang vượt
  elif seg.type == BREAK (hoặc WORK khi service_counts_as_break = true):
      if seg.len >= break_unit: break_acc += seg.len  # lần < 10 phút không được tính
      if break_acc >= break_total:
          if flagged: emit HARD(window_start, window_end, actual = drive_acc_at_window_end)
          drive_acc = 0; break_acc = 0; window_start = null; flagged = false
  # WORK (bốc dỡ, xếp hàng) và WAIT: không lái, không phải nghỉ → không cộng, không đặt lại
end: if flagged: emit HARD(window_start, window_end, actual)
```

- `period_from` = `window_start` (đầu chuỗi lái chưa được đặt lại), `period_to` = cuối đoạn lái cuối cùng trước khi nghỉ đủ (hoặc cuối ca). Đây là "khoảng thời gian chính xác" F4b yêu cầu, hiển thị trong `M_40 {from}–{to}`.
- `actual_value` = `drive_acc` tại `period_to`; `limit_value` = 240.
- Nghỉ đặt lại khi **tổng** các lần ≥ 10 phút đạt 30 phút (vd. 15 + 15). Đơn giản hoá thận trọng so với 告示 (告示 cho phép lần ngắn hơn 10 phút miễn không quá 2 lần liên tiếp) — chặt hơn luật, không lỏng hơn.
- Ngoại lệ 告示 "không đỗ được ở SA/PA → kéo dài tới 4h30" **không** áp dụng khi lập kế hoạch — kế hoạch không được dựa vào ngoại lệ.

**Ví dụ (V02 — 田中 誠, 2026-12-08)**

| Đoạn | Giờ | Loại | Dài | `drive_acc` | `break_acc` |
|---|---|---|---|---|---|
| Kho | 06:30–07:10 | WORK | 40 | 0 | 0 |
| → #1 | 07:10–08:00 | DRIVE | 50 | 50 (`window_start` 07:10) | 0 |
| #1 | 08:00–08:15 | WORK | 15 | 50 | 0 |
| → #2 | 08:15–09:05 | DRIVE | 50 | 100 | 0 |
| #2 | 09:05–09:20 | WORK | 15 | 100 | 0 |
| → #3 | 09:20–10:15 | DRIVE | 55 | 155 | 0 |
| #3 | 10:15–10:30 | WORK | 15 | 155 | 0 |
| → #4 | 10:30–11:20 | DRIVE | 50 | 205 | 0 |
| #4 | 11:20–11:35 | WORK | 15 | 205 | 0 |
| → #5 | 11:35–12:20 | DRIVE | 45 | **250 > 240** (vượt lúc 12:10) | 0 |
| #5 | 12:20–12:35 | WORK | 15 | 250 | 0 |
| 休憩 | 12:35–13:05 | BREAK | 30 | → emit, đặt lại 0 | 30 → 0 |

Kết quả: `HARD R_CONTINUOUS`, `period 07:10–12:20`, `actual 250`, `limit 240` → `M_40`: "Tài xế 田中 誠: lái liên tục 4.2h chưa nghỉ đủ 30 phút (07:10–12:20)."
Nếu nghỉ là 2 lần 15 phút (11:20–11:35 BREAK + 12:20–12:35 BREAK) thay cho WORK: đến 11:35 `break_acc` = 15 (chưa đặt lại), lái tiếp 45 → `drive_acc` 250 → vẫn HARD; lần thứ 2 đưa `break_acc` = 30 → đặt lại. Muốn đạt phải có 30 phút nghỉ trước 12:10.

#### 4.3.2. `R_DAILY_BINDING` — ràng buộc ngày (1日 = 24h từ giờ bắt đầu ca)

```
for S in shifts where S.date == T or S là ca ngay trước T (vì ca T có thể rơi vào 24h của ca trước):
  binding(S) = (S.end - S.start)
             + Σ over N in shifts after S with N.start < S.start + 1440:
                   min(N.end, S.start + 1440) - N.start
```

- Theo 告示, "1日" tính 24 giờ từ giờ bắt đầu ca: nếu ca sau bắt đầu trước khi đủ 24h kể từ đầu ca trước, phần chồng lấn được tính **thêm** vào ràng buộc của ca trước. Vì vậy validator kiểm cả ca T−1 (ca T có thể làm ca T−1 vượt) và ca T (ca T+1 đã phát hành có thể làm ca T vượt).
- Nghỉ 休憩 trong ca **tính vào** ràng buộc (拘束時間 = giờ làm + nghỉ giữa ca).
- `binding > 900` → HARD (`limit 900`); `> 780` → WARN (`limit 780`).
- Quy tắc tuần: đếm theo thứ tự `start` các ca trong tuần (thứ Hai–Chủ nhật, theo `week_start`) có `binding > 840`; nếu ca T có `binding > 840` (và ≤ 900) và là ca thứ 3 trở lên → WARN vẫn là một dòng nhưng đổi `limit_value = 840`, `message_params.note = "lần thứ n trong tuần"` (thay cho WARN `limit 780`). Ca > 900 luôn là HARD.
- `period_from = S.start`, `period_to = S.start + binding` (tức giờ kết thúc ca, hoặc mốc 24h nếu có chồng lấn).

**Ví dụ**

| Trường hợp | Ca | Tính | Kết quả |
|---|---|---|---|
| V03 鈴木 大輔 | 12-08 05:00–18:40 | 820 phút | `WARN`, 13.7h > 13h → `M_41` |
| Chồng lấn 24h | 12-08 05:00–19:30 (870); ca 12-09 bắt đầu 04:00 | 870 + (05:00 − 04:00 = 60) = 930 | `HARD` 15.5h > 15h cho ca 12-08 (cùng lúc R_REST 8.5h → HARD) |
| Lần thứ 3 > 14h | Tuần 12-07…12-13: 12-07 = 850, 12-09 = 860 (đã chạy), T = 12-11 = 845 | Ca T là ca > 840 thứ 3 trong tuần | `WARN`, `limit 840`, note "lần thứ 3 trong tuần" → `M_41` "14.1h vượt 14h". Nếu T = 830 → WARN thường `limit 780` |

#### 4.3.3. `R_REST` — nghỉ giữa 2 ca (休息期間)

```
for S in shifts with S.date == T, and ca đầu tiên sau ca T (nếu PUBLISHED):
  prev = ca kết thúc gần nhất trước S.start
  if prev is null: emit WARN(actual = 0, period_from = period_to = S.start)   # go-live, qa.md #10 — DLV-2 hiển thị "không có dữ liệu ca trước"
  rest = S.start - prev.end
  rest < 540 → HARD (limit 540); rest < 660 → WARN (limit 660)
  period_from = prev.end, period_to = S.start
```

- Kiểm cả nghỉ **sau** ca T nếu ngày T+1 đã có tuyến published (ca T kéo dài có thể làm thiếu nghỉ trước ca T+1).
- `prev` lấy theo thứ tự ưu tiên: `SHIFT_END` thực tế → `return_at` tuyến published (khi chưa có sự kiện) → không có.
- Ví dụ V03 鈴木: `SHIFT_END` 12-07 18:30, ca T bắt đầu 12-08 05:00 → 630 phút < 660 → `WARN`, `M_42`: "nghỉ giữa 2 ca 10.5h, cần ≥ 11h." Nếu ca T bắt đầu 03:00 → 510 < 540 → `HARD`, `limit 540`.
- Các đặc lệ 告示 (分割休息, 長距離 8h, 2人乗務, フェリー, 隔日勤務) **không hỗ trợ** ở phase 1 → mọi khoảng nghỉ áp ngưỡng thường (chặt hơn).

#### 4.3.4. `R_DRIVING_2DAY` — giờ lái trung bình 2 ngày

`D(d)` = tổng `driving_min` các ca có `date = d` (0 nếu không có ca). `D(d)` "chưa biết" khi `d > T` và không có tuyến published cho ngày đó.

```
for X in [T-1, T] (+ T+1 nếu D(T+2) đã biết):
  a1 = (D(X-1) + D(X)) / 2
  if D(X+1) known: a2 = (D(X) + D(X+1)) / 2
     if a1 > 540 and a2 > 540 → HARD(limit 540, actual = min(a1, a2), period = X-1 00:00 .. X+1 24:00)
  else (D(X+1) unknown, chỉ xảy ra với X = T):
     if a1 > 540 → WARN(limit 540, actual = a1, period = X-1 .. X,
                        message_params.next_day_max = 1080 - D(X))   # ngày sau phải lái ≤ giá trị này
```

- Theo 解釈通達 của 告示: một "ngày đặc định" vi phạm chỉ khi **cả** trung bình (hôm trước + hôm đó) **và** (hôm đó + hôm sau) đều > 9h. Vì vậy ngày T có thể làm ngày T−1 vi phạm (khi T−2 và T−1 đã cao) — validator phải kiểm X = T−1.
- Ví dụ V06 高橋 翔: D(12-06) = 450, D(12-07) = 588, D(12-08 = T) = 540.
  - X = 12-07: a1 = (450+588)/2 = 519 ≤ 540 → đạt.
  - X = 12-08: a1 = (588+540)/2 = 564 > 540; D(12-09) chưa biết → `WARN`, `actual 564` → `M_43` "9.4h vượt 9h", `next_day_max = 1080 − 540 = 540` (ngày 12-09 lái ≤ 9.0h, nếu không sẽ thành HARD khi lập ngày 12-09).
  - Biến thể HARD: nếu D(12-06) = 516 → X = 12-07: a1 = (516+588)/2 = 552 > 540, a2 = (588+540)/2 = 564 > 540 → `HARD`, `actual 552`. Sửa bằng cách giảm D(T) ≤ 492 (a2 = (588+492)/2 = 540, đạt).

#### 4.3.5. `R_DRIVING_2WEEK` — giờ lái trung bình 2 tuần

- Chia lịch thành block 14 ngày cố định từ `anchor_date` (起算日 của công ty): block chứa T = `[anchor + 14k, anchor + 14k + 13]`, `k = floor((T − anchor) / 14)`.
- `sum = Σ D(d)` trên block (quá khứ: proxy thực tế; T: kế hoạch; tương lai: published). `avg_week = sum / 2`.
- `avg_week > 2640` → HARD (`limit 2640`); `> 2520` → WARN (`limit 2520`). Vì quá khứ + kế hoạch chỉ tăng thêm, vượt ở thời điểm lập là vượt chắc chắn.
- `period_from/to` = đầu/cuối block.
- Ví dụ: anchor 2024-04-01 → block chứa 2026-12-08 là 2026-12-07 … 2026-12-20 (974 ngày từ anchor tới 12-01, 974 mod 14 = 8). Tài xế đã/ sẽ lái 9 ngày khác trong block tổng 4.800 phút, T = 540 → `sum` 5.340, `avg_week` 2.670 > 2.640 → `HARD`, `M_44` "44.5h/tuần vượt 44h". Với T = 480 → 2.640 → đạt (bằng ngưỡng), nhưng > 2.520 → `WARN`.

#### 4.3.6. `R_MONTHLY_BINDING` — ràng buộc tháng (thực tế đến nay + kế hoạch)

```
M = tháng dương lịch chứa T (Q4: hay kỳ chốt lương)
B(M) = Σ binding ca ACTUAL đã kết thúc trong M (từ driver_work_events)
     + Σ total_binding_min tuyến PUBLISHED trong M chưa chạy (ngày > hôm nay, ≠ T)
     + binding ca PLANNED_T
if not has_labor_agreement:
  B > 17040 → HARD(limit 17040);  B > 16200 → WARN(limit 16200)
else:
  B > 18600 → HARD(limit 18600)
  elif B > 17040:
     over_months   = số tháng trước M trong cùng năm 協定 có B_actual > 17040
     consecutive   = M-1, M-2, M-3 đều > 17040
     if over_months >= 6 or consecutive → HARD(limit 17040, note = "đã đủ 6 tháng" / "tháng thứ 4 liên tiếp")
     else → WARN(limit 17040)
period_from = đầu tháng M, period_to = cuối ngày T
```

- Ràng buộc của ca thực tế = `SHIFT_END − SHIFT_START` (gồm nghỉ). Tháng chưa hết nên đây là **dự kiến tối thiểu** (`M_45` "ràng buộc tháng dự kiến"); ngày chưa lập không cộng.
- Ví dụ không thỏa thuận (鈴木, lập ngày 2026-12-26): thực tế 12-01…12-25 = 15.720 (262h), T = 820 → 16.540 > 16.200 → `WARN` "275.7h vượt 270h"; còn dư tới cứng 500 phút.
- Ví dụ có thỏa thuận (高橋, lập ngày 2026-12-28): B = 17.400 + 750 = 18.150 (302.5h) ≤ 18.600; nhưng 9, 10, 11 đều > 284h → tháng 12 là tháng thứ 4 liên tiếp → `HARD`, `limit 17040` "302.5h vượt 284h".

### 4.4. Kiểm tra cấp tuyến

| Trường | Giá trị |
|---|---|
| Input | `routes[]` với `stops[]`, `vehicle_compartments`, dải + trọng lượng đơn, `delivery_points.receive_from/receive_to` |
| Output | `Violation[]` (cùng cấu trúc 4.3) → bước 4.5 |

**Error**

`N/A — tính toán thuần; dữ liệu master thiếu (điểm không có khung giờ) coi là "không ràng buộc", không lỗi.`

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `R_ESTIMATE_24H` (F3): `return_at − depart_at > 1440` → `HARD`, `rule_code = R_ESTIMATE_24H`, `M_46` (`{route}` = mã xe). Chặn phát hành |
| 2 | Khung giờ nhận: với mỗi `DELIVERY`, `eta > receive_to` → vi phạm `rule_code = BR_TIME_WINDOW`, `M_47`, `period = eta..etd`. Mức mặc định `HARD` (Q5). Đến sớm (`eta < receive_from`) không vi phạm — `etd` đã gồm thời gian chờ |
| 3 | Khoang nhiệt: dải của đơn ∉ tập `band` của `vehicle_compartments` → `HARD`, `rule_code = BR_COMPARTMENT_BAND`, `M_48` |
| 4 | Tải trọng theo khoang: Σ kg theo dải > `capacity_kg` của khoang (hoặc tổng > `max_payload_kg`) → `HARD`, `rule_code = BR_CAPACITY_EXCEEDED`, `M_49` (`{vehicle}`, `{band}`, `{load}`, `{capacity}`). Chặn phát hành |
| 5 | `rule_code` của các vi phạm cấp tuyến không phải giờ lái dùng đúng reason code ở error-codes.md (`BR_TIME_WINDOW`, `BR_COMPARTMENT_BAND`, `BR_CAPACITY_EXCEEDED`) vì chúng không có mã `R_*` — `COLDCHAIN_DB.md` §4.33 nhận cả hai nhóm mã |

### 4.5. Ghi kết quả

| Trường | Giá trị |
|---|---|
| Input | `Violation[]` từ 4.3 + 4.4, `planId`, `rule_version_id` đã dùng |
| Output | `ValidationResult` { `rule_version_id`, `validated_at`, `history_cutoff_at`, `hard_count`, `warn_count`, `violations[]` } → caller |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Lỗi ghi DB (deadlock, mất kết nối) | Rollback, giữ vi phạm cũ, ghi log ERROR; caller dừng (DLV-3/4 trả lỗi, worker đánh dấu job lỗi) | 500 `INTERNAL` |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Trong **một transaction** (caller đã giữ `SELECT … FOR UPDATE` trên `route_plans`): `DELETE FROM route_violations WHERE plan_id = $1`, rồi `INSERT` toàn bộ vi phạm mới |
| 2 | Cột: `plan_id`, `route_id`, `driver_id`, `rule_code`, `severity` (`HARD`/`WARN`), `period_from`, `period_to`, `actual_value`, `limit_value` (phút, NOT NULL theo `COLDCHAIN_DB.md` §4.33 — ca "không có dữ liệu ca trước" ghi `actual_value = 0`, `period_from = period_to`, Q6), `message_id` |
| 3 | `message_params` (tên tài xế, giờ, khoảng) dựng lại khi đọc (DLV-2) từ các cột trên — không lưu chuỗi đã dịch, để i18n Nhật/Việt |
| 4 | Ghi log INFO: `plan_id`, `mode`, `rule_version_id`, `hard_count`, `warn_count`, thời gian chạy (ms). Không ghi tên tài xế vào log (dữ liệu cá nhân) |
| 5 | Không ghi `audit_events` — caller (DLV-3/DLV-4) ghi audit cho thao tác của người dùng |

---

## 5. Other Notes

**Tiền đề trước khi gọi**

- Caller giữ khoá hàng `route_plans` (`FOR UPDATE`) để 2 lần kiểm tra trên cùng plan không chen nhau.
- `routes.depart_at/return_at`, `route_stops.eta/etd/driving_min_from_prev`, `routes.total_driving_min/total_binding_min` đã được worker (OPTIMIZE_ROUTES) hoặc DLV-3 tính xong.
- Có đúng một `driving_rule_versions` hiệu lực cho mỗi ngày (ràng buộc khoảng ngày không chồng lấn ở DB).

**Function này KHÔNG làm gì**

- Không tin và không đọc vi phạm/đánh giá do solver tự báo.
- Không chèn/dời điểm nghỉ, không sửa ETA — chỉ đọc.
- Không đọc `force_majeure_incidents`: sự cố F8 ghi riêng và **không ghi đè** kết quả tuân thủ. Kiểm tra phát hành dùng kết quả thô. Báo cáo tuân thủ hiển thị **cả kết quả thô lẫn kết quả sau khi loại trừ** khoảng thời gian sự cố đã được DSP duyệt (`force_majeure_incidents.excluded_from/to`) — `spec-conventions.md` §3.
- Không phát sinh vi phạm năm (`R_ANNUAL_BINDING`, `R_OVERTIME_ANNUAL`) ở v0.1.

**Giới hạn dữ liệu (cần khách xác nhận)**

| Dữ liệu | Nguồn phase 1 | Giới hạn |
|---|---|---|
| Ràng buộc thực tế | `driver_work_events` (SHIFT_START/END) | Đủ chính xác cho R_REST, R_DAILY_BINDING, R_MONTHLY_BINDING |
| Giờ lái thực tế | `total_driving_min` của tuyến published đã chạy (proxy) | `driver_work_events` không ghi giờ lái; số thật cần デジタコ / GPS. R_DRIVING_2DAY/2WEEK quá khứ là **ước tính kế hoạch** (Q1) |
| Ngày "1日" cho giờ lái 2 ngày | Theo ngày JST của giờ bắt đầu ca | 告示 định nghĩa 2日 = 48h từ giờ bắt đầu ca; khác biệt chỉ khi ca bắt đầu lệch giờ nhiều giữa các ngày |
| Ca trước ngày go-live | Không có | qa.md #10 — sinh `WARN R_REST` "không có dữ liệu" tới khi nhập baseline |

**Hiệu năng:** 30 tài xế × ~45 ngày lịch sử, toàn bộ trong bộ nhớ; mục tiêu < 300 ms cho mode `EDIT` để DLV-3 giữ < 2 giây. Hàm đánh giá (4.2–4.4) là hàm thuần `evaluate(context) → violations`, test đơn vị bằng các ví dụ số ở 4.3 (mỗi ví dụ là một test case biên: bằng ngưỡng, vượt 1 phút, nghỉ 9 phút không được tính, chồng lấn 24h, ngày sau chưa biết).

**Đối chiếu quy định:** ngưỡng lấy từ spec-conventions §3 (không đổi ở đây). Cách tính 2 ngày (cả hai trung bình), 24h từ giờ bắt đầu ca, ngoại lệ 予期し得ない事象 đối chiếu trang chính thức của 厚生労働省: <https://driver-roudou-jikan.mhlw.go.jp/truck/notice> và 解釈通達 令和4年12月23日 基発1223第3号.

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | Giờ lái thực tế: có tích hợp デジタコ/GPS không, hay chấp nhận proxy từ tuyến kế hoạch cho R_DRIVING_2DAY/2WEEK? | Khách hàng | 2026-12-20 | open |
| Q2 | Thiếu reason/M_xx cho vượt tải trọng/sức chứa khoang → **Đã giải quyết:** `BR_CAPACITY_EXCEEDED` / M_49 | Tech Lead (chủ error-codes) | 2026-12-13 | resolved |
| Q3 | Thiếu reason/M_xx cho `R_ANNUAL_BINDING`; `R_OVERTIME_ANNUAL` (960h 労基法) cần dữ liệu chấm công — có trong phạm vi không? | BrSE | 2026-12-20 | open |
| Q4 | "1か月" tính theo tháng dương lịch hay kỳ chốt lương của công ty? Năm 協定 bắt đầu tháng mấy (giả định 4)? 起算日 của block 2 tuần? | Khách hàng | 2026-12-20 | open |
| Q5 | `BR_TIME_WINDOW` là HARD hay WARN? | Khách hàng | 2026-12-20 | open |
| Q6 | Cột `route_violations.rule_code` nhận cả reason code `BR_TIME_WINDOW`/`BR_COMPARTMENT_BAND` không? Cấu trúc mở rộng `rules` jsonb (ngoài `warn`/`hard`/`hard_agreement`: `warn_agreement`, `break_*`, `anchor_date`, `week_start`…) có được chấp nhận? `actual_value` có cho NULL khi thiếu dữ liệu không? | DB designer | 2026-12-13 | open |
| Q7 | 告示 cho phép **loại** thời gian xử lý 予期し得ない事象 (tai nạn, hỏng xe, thiên tai có ghi chép khách quan) khỏi ràng buộc ngày, giờ lái 2 ngày và lái liên tục. Quy ước dự án "không ghi đè kết quả" vẫn giữ; báo cáo có cần cột "sau khi loại thời gian sự cố" không? → **Đã giải quyết:** `spec-conventions.md` §3 — báo cáo hiển thị cả kết quả thô và kết quả sau loại trừ sự cố đã duyệt | BrSE + khách hàng | 2026-12-20 | resolved |
| Q8 | Ngưỡng cảnh báo nội bộ 270h/tháng (không thỏa thuận) và 42h/tuần (2 tuần) là đề xuất — khách chốt giá trị | Khách hàng | 2026-12-20 | open |
