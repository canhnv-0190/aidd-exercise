---
id: SPEC-DLV-002
title: Lịch trình tài xế (PWA)
type: ui
screen_id: DRIVER_SCHEDULE
feature: delivery-scheduling
feature_id: DLV
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-DLV-001, SPEC-DLV-003, SPEC-DLV-006, F2, F6, F7, F9]
---

# DRIVER_SCHEDULE — Lịch trình tài xế

> Biểu mẫu: **BM-2-901-51 v2.1** — Screen Specification · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add New | Khởi tạo từ function list F2, F6, F7 (thiết kế từ yêu cầu, prototype LAB-2 chưa làm phần này) | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Layout

**Design:** [DRIVER_SCHEDULE — wireframe mobile 390](../../_common/wireframes/DRIVER_SCHEDULE.html) (mở trực tiếp; thêm `?clean` để ẩn huy hiệu)

![DRIVER_SCHEDULE layout](./assets/DRIVER_SCHEDULE_layout.png)

![DRIVER_SCHEDULE annotated](./assets/DRIVER_SCHEDULE_annotated.png)

> - Bốn khung 390px là bốn trạng thái của **cùng một màn hình**: ① trước ca, vừa nhận bản mới · ② đang lái, mất mạng · ③ đang nghỉ · ④ hộp thoại kết thúc ca. Ảnh chụp bằng Chrome headless cửa sổ 1720×1560.
> - Huy hiệu chỉ gắn ở lần xuất hiện đầu tiên của mỗi item.

---

## 3. Description

Màn hình PWA trên thiết bị quản lý của tài xế (`DRV`) — vai trò không có máy tính, thao tác bằng găng tay, sóng yếu khi chạy ngoại ô.

1. Xem tuyến **đã phát hành** của hôm nay: thứ tự điểm dừng, khung giờ nhận hàng, điều kiện giao 車上渡し (giao trên xe) / 軒先渡し (giao tận cửa), dải nhiệt, điểm nghỉ đã lên kế hoạch (F6).
2. Ghi sự kiện ca bằng 4 nút lớn: **Bắt đầu ca / Bắt đầu nghỉ / Kết thúc nghỉ / Kết thúc ca** (F2). Các sự kiện này là nguồn dữ liệu thực tế cho kiểm tra giờ lái các ngày sau (`driver_work_events`).
3. Thấy đồng hồ đếm ngược lái liên tục và tiến độ nghỉ tích luỹ để chủ động nghỉ trước 4h (`R_CONTINUOUS`).
4. Nhận thông báo khi điều phối phát hành bản tuyến mới (F7).
5. Mất mạng vẫn dùng được: lịch trình đã tải được cache, sự kiện ca xếp hàng đợi mã hoá trên máy và tự gửi khi có mạng.

Đi tới: nút "Giao hàng / POD" (D-6) mở màn hình POD (F9 — spec riêng, ngoài phạm vi file này).

---

## 4. View

**Đánh ID:** section là chữ (`A`, `B`, `C`…), item trong section là số (`1.0`, `2.0`…). Ba bảng dưới đây và mục 5 trỏ tới item bằng `{section}-{số}` — ví dụ `A-2`.

### 4.1 Danh sách item

| ID | Item Name | Item Type | Required | Note |
|---|---|---|---|---|
| **A** | **Thanh trên** | | | |
| 1.0 | Tiêu đề "Lịch trình hôm nay" | Label | - | |
| 2.0 | Dòng ngày · tài xế | Label | - | `YYYY-MM-DD (thứ)` · tên · mã tài xế |
| 3.0 | Chỉ báo kết nối | Label | - | "● Trực tuyến" / "○ Ngoại tuyến · n chờ gửi" (viền đỏ). n = số sự kiện trong hàng đợi |
| 4.0 | Phiên bản tuyến | Label | - | "Tuyến {mã xe} · bản v{version_no}" |
| 5.0 | Ghi chú ngoại tuyến | Label | - | Chỉ hiện khi ngoại tuyến: sự kiện lưu mã hoá tối đa 8h; bản tuyến đang hiển thị tải lúc HH:mm |
| **B** | **Thông báo bản mới** | | | |
| 1.0 | Banner bản tuyến mới | Label | - | Khung vàng: "Tuyến đã cập nhật: bản v{n}" + giờ phát hành + lý do (`edit_reason`) + tóm tắt thay đổi điểm dừng. Chỉ hiện khi bản đang xem khác bản đã xác nhận xem trên máy |
| 2.0 | Nút "Đã xem" | Button | - | Ẩn banner cho phiên bản này (lưu trên máy) |
| **C** | **Trạng thái ca** | | | |
| 1.0 | Trạng thái ca | Label | - | `Chưa bắt đầu ca` · `Đang trong ca (từ HH:mm)` · `Đang nghỉ (từ HH:mm)` · `Đã kết thúc ca` |
| 2.0 | Đếm ngược lái liên tục | Label | - | Chữ lớn "còn H:MM" + thanh tiến độ + dòng "Đã lái H:MM / 4:00 từ lần nghỉ đủ gần nhất · nghỉ kế hoạch HH:mm". Nhãn "(ước tính)". Còn ≤ 30 phút: khung vàng; ≤ 0: khung đỏ "Đã quá 4h lái liên tục — hãy nghỉ ngay" |
| 3.0 | Nghỉ tích luỹ | Label | - | "Nghỉ tích luỹ: m / 30 phút (chỉ tính lần ≥ 10 phút)"; khi đang nghỉ: số phút lần nghỉ này + "cần nghỉ thêm x phút" |
| 4.0 | Ràng buộc từ đầu ca · lái hôm nay | Label | - | "Ràng buộc từ đầu ca: H:MM / 13:00" (vàng > 13h, đỏ > 15h); "Lái hôm nay: H:MM" |
| 5.0 | Nghỉ giữa ca | Label | - | Trước ca: "Nghỉ giữa ca: HhMM từ {giờ kết thúc ca trước} (cần ≥ 11h)"; vàng < 11h, đỏ < 9h |
| 6.0 | Xe và khoang | Label | - | Biển số + chip khoang (冷蔵 / 冷凍 / 常温) |
| **D** | **Danh sách điểm dừng** | | | |
| 1.0 | Dòng kho xuất phát | Label | - | Tên kho, giờ `eta–etd` (xếp hàng, 点呼 trước ca) |
| 2.0 | Dòng điểm giao | Label | - | Số thứ tự, tên khách + điểm, ETA, **khung nhận** `receive_from–receive_to` (đậm), chip dải × số kiện, mã đơn, địa chỉ. Trạng thái: chưa đến / đang tới (viền đậm) / đã giao (xám, ✓ giờ POD) |
| 3.0 | Chip điều kiện giao | Label | - | `車上` hoặc `軒先` (viền đậm); lần đầu trên màn hình kèm chú thích "giao trên xe" / "giao tận cửa" |
| 4.0 | Dòng nghỉ kế hoạch | Label | - | `BREAK`/`REST`: "Nghỉ 休憩 n phút", giờ, ghi chú địa điểm gợi ý |
| 5.0 | Dòng về kho | Label | - | Giờ về kho, 点呼 sau ca |
| 6.0 | Nút "Giao hàng / POD" | Button | - | Chỉ trên điểm đang tới; mở màn hình POD (F9) |
| **E** | **Thanh thao tác (cố định cuối màn hình, cao ≥ 48px)** | | | |
| 1.0 | Nút "Bắt đầu ca" | Button | - | Chỉ hiện khi `Chưa bắt đầu ca` |
| 2.0 | Nút "Bắt đầu nghỉ" | Button | - | Enabled khi `Đang trong ca` |
| 3.0 | Nút "Kết thúc nghỉ" | Button | - | Thay chỗ E-2 khi `Đang nghỉ` |
| 4.0 | Nút "Kết thúc ca" | Button | - | Enabled khi `Đang trong ca`; disabled khi `Đang nghỉ` (phải kết thúc nghỉ trước) |
| **F** | **Hộp thoại kết thúc ca** | | | |
| 1.0 | Tiêu đề + câu xác nhận | Label | - | "Kết thúc ca?" + `M_11` (action = "kết thúc ca") |
| 2.0 | Tóm tắt ca | Label | - | Ràng buộc, lái, số lần / tổng phút nghỉ; "Ca sau: không sớm hơn {kết thúc + 9h} (9h) · nên từ {kết thúc + 11h} (nghỉ 11h)" |
| 3.0 | Nút "Quay lại" | Button | - | Đóng hộp thoại |
| 4.0 | Nút "Kết thúc ca" | Button | - | Ghi sự kiện `SHIFT_END` |

> - `Item Type`: `Label` · `Image` · `Text box` · `Button`.
> - `Required`: `Có` · `Không` · `-` (item không nhận nhập liệu).

### 4.2 Validation

Màn hình không có ô nhập. Ràng buộc nằm ở **thứ tự sự kiện**, kiểm ở cả client (ẩn/disable nút) và máy chủ (DLV-6):

| ID | Type | Min | Max | Default | Ghi chú |
|---|---|---|---|---|---|
| E-1 | Sự kiện `SHIFT_START` | - | 1 lần/ngày làm việc | - | Chỉ khi không có ca đang mở. Máy chủ từ chối ca thứ 2 đang mở → `409 BLOCKED` `BR_EVENT_ORDER` + `M_52` (mục 5) |
| E-2 | Sự kiện `BREAK_START` | - | - | - | Chỉ khi ca đang mở và không đang nghỉ |
| E-3 | Sự kiện `BREAK_END` | - | - | - | Chỉ khi đang nghỉ. Nghỉ < 10 phút vẫn ghi nhận nhưng **không** cộng vào nghỉ tích luỹ (C-3 hiện "lần nghỉ này < 10 phút, không được tính") |
| E-4 | Sự kiện `SHIFT_END` | - | - | - | Chỉ khi ca đang mở và không đang nghỉ; phải qua F |
| `occurred_at` | Timestamp | > sự kiện trước đó của tài xế | ≤ giờ máy chủ + 5 phút | Giờ thiết bị lúc bấm | Lấy giờ lúc **bấm**, không phải lúc gửi (quan trọng khi ngoại tuyến) |

### 4.3 Data Mapping

| ID | Data Source | API ID | API URL | Key / Param | Ghi chú |
|---|---|---|---|---|---|
| A-2, A-4, C-6 | API | `DLV-5` | `GET /api/v1/drivers/me/schedule?date=` | `date`, `driver`, `route.vehicle`, `route.compartments[]`, `plan.version_no` | Cache bằng Service Worker cho ngoại tuyến |
| A-3, A-5 | Local DB | - | - | IndexedDB `work_event_queue` (số bản ghi chưa gửi), `schedule_cache.fetched_at` | Hàng đợi mã hoá (Web Crypto AES-GCM, khoá không xuất được) |
| B-1 | API | `DLV-5` | `GET /api/v1/drivers/me/schedule?date=` | `plan.version_no`, `plan.published_at`, `plan.edit_reason`, `changes[]` | So với `last_seen_version` trên máy |
| B-2 | Local DB | - | - | `last_seen_version` | Lưu trên máy để ẩn banner |
| B-2 | API | `DLV-10` | `POST /api/v1/routes/{routeId}/acknowledgements` | `routeId`, phiên bản đã xem | Bằng chứng tài xế đã nhận bản tuyến mới (F7); ngoại tuyến → vào hàng đợi như `DLV-6` |
| C-1, C-3 | API + Local DB | `DLV-5` | `GET /api/v1/drivers/me/schedule?date=` | `work_events[]` (đã lên máy chủ) + hàng đợi local | Trạng thái = sự kiện cuối cùng (máy chủ ∪ hàng đợi) |
| C-2 | API + Local DB | `DLV-5` | như trên | `route.stops[].driving_min_from_prev`, `eta`, `etd`, `work_events[]` | Cách ước tính ở mục 6 |
| C-4 | Local DB | - | - | `SHIFT_START.occurred_at` | Giới hạn hiển thị lấy từ `rule_limits` trong DLV-5 |
| C-5 | API | `DLV-5` | như trên | `previous_shift_end_at`, `rule_limits.R_REST` | |
| D-1 – D-5 | API | `DLV-5` | như trên | `route.stops[]` (`seq`, `stop_type`, `point.name`, `point.address`, `receive_from`, `receive_to`, `eta`, `etd`, `delivery_term`, `bands[]`, `order_id`, `pod_done_at`) | `delivery_term` lấy từ hợp đồng khách – SKU (A10): `ON_TRUCK` → 車上, `AT_DOOR` → 軒先 |
| E-1 – E-4, F-4 | API | `DLV-6` | `POST /api/v1/drivers/me/work-events` | `event_type`, `occurred_at` (độ chính xác giây, giữ nguyên giá trị lúc bấm khi gửi lại), `route_id`, `plan_version_no` | Gửi ngay nếu trực tuyến; ngoại tuyến → vào hàng đợi |

> - `API ID` / `API URL` tra ở [`_common/api-list.md`](../../_common/api-list.md). DLV-5, DLV-6 chưa có BM-52 — tên trường là đề xuất.

---

## 5. Event

| ID | Given (Pre-condition) | When (Trigger/Action) | Then (Result) | Note |
|---|---|---|---|---|
| **Initializing Process（初期処理）** | | | | |
| - | Tài xế đã đăng nhập trên thiết bị quản lý, trực tuyến | Mở app | 1. Gọi `DLV-5` với `date` = hôm nay (JST; ca bắt đầu trước 04:00 vẫn thuộc ngày của ca đang mở)<br>2. Lưu cache lịch trình<br>3. Gửi các sự kiện còn trong hàng đợi (theo thứ tự `occurred_at`)<br>4. Hiển thị A–E theo trạng thái ca | |
| - | Ngoại tuyến, có cache hôm nay | Mở app | Hiển thị từ cache; A-3 "Ngoại tuyến", A-5 hiện giờ tải | |
| - | Ngoại tuyến, không có cache hôm nay | Mở app | Trạng thái rỗng "Chưa tải được lịch trình hôm nay. Kết nối mạng rồi thử lại" + `M_08`; E-1 vẫn bấm được (ghi ca không phụ thuộc lịch trình) | Tài xế vẫn phải ghi được giờ bắt đầu ca |
| - | `DLV-5` trả không có tuyến đã phát hành | - | Trạng thái rỗng "Hôm nay chưa có tuyến được phát hành cho bạn"; E-1 vẫn hiện | Có thể có ca không chạy tuyến (kho, đào tạo) |
| - | Trực tuyến | Mỗi 5 phút, khi app trở lại foreground, hoặc khi nhận thông báo đẩy | Gọi lại `DLV-5`; nếu `version_no` mới hơn `last_seen_version` → hiện B-1, rung nhẹ | F7 "tài xế nhận bản mới" |
| **Standard Process（通常処理）** | | | | |
| B-2 | Banner đang hiện | Bấm "Đã xem" | Lưu `last_seen_version`, gửi `DLV-10`, ẩn banner; điểm mới có nhãn "mới" tới hết ngày | |
| E-1 | `Chưa bắt đầu ca` | Bấm "Bắt đầu ca" | 1. Ghi `SHIFT_START` với `occurred_at` = giờ bấm<br>2. Cập nhật ngay C-1 = "Đang trong ca", bật C-2/C-4<br>3. Gửi `DLV-6` (hoặc vào hàng đợi) | Cập nhật lạc quan; không chờ máy chủ |
| E-2 | `Đang trong ca` | Bấm "Bắt đầu nghỉ" | Ghi `BREAK_START`; C-1 = "Đang nghỉ", C-3 chạy đồng hồ lần nghỉ; E-3 thay E-2; E-4 disabled | |
| E-3 | `Đang nghỉ` | Bấm "Kết thúc nghỉ" | 1. Ghi `BREAK_END`<br>2. Lần nghỉ ≥ 10 phút → cộng vào nghỉ tích luỹ; tích luỹ ≥ 30 → đặt lại C-2 về 4:00 và tích luỹ về 0<br>3. Lần nghỉ < 10 phút → không cộng, C-3 ghi chú | Cùng quy tắc với VALIDATE_DRIVER_HOURS (`R_CONTINUOUS`) |
| E-4 | `Đang trong ca` | Bấm "Kết thúc ca" | Mở F với tóm tắt ca | |
| F-3 | F đang mở | Bấm "Quay lại" | Đóng F, không ghi gì | |
| F-4 | F đang mở | Bấm "Kết thúc ca" | Ghi `SHIFT_END`; C-1 = "Đã kết thúc ca"; ẩn E; hiển thị tóm tắt ca thay đếm ngược | |
| C-2 | `Đang trong ca` | Đếm ngược còn 30 phút | Khung C-2 vàng, rung, banner "Còn 30 phút trước khi phải nghỉ — nghỉ kế hoạch HH:mm" | |
| C-2 | `Đang trong ca` | Đếm ngược về 0 | Khung C-2 đỏ "Đã quá 4h lái liên tục — hãy nghỉ ngay"; rung mỗi 5 phút tới khi bấm E-2 | Không chặn thao tác — ghi nhận thực tế |
| D-6 | Điểm đang tới | Bấm "Giao hàng / POD" | Mở màn hình POD (F9) cho `order_id` | Ngoài phạm vi |
| A-3 | Có sự kiện trong hàng đợi | Mạng trở lại | Gửi lần lượt theo `occurred_at`; mỗi bản gửi thành công (`201`) hoặc `409 DUPLICATE` → xoá khỏi hàng đợi; A-3 cập nhật n | Khoá duy nhất `(driver_id, event_type, occurred_at)` (`uq_dwe_dedup`) đảm bảo không ghi trùng |
| **Error Handling（エラー制御）** | | | | |
| E-1 – E-4 | Trực tuyến | `DLV-6` lỗi mạng / timeout 10 giây / 5xx | Giữ sự kiện trong hàng đợi, A-3 chuyển "n chờ gửi"; thử lại sau 30 giây, 2, 5 phút rồi mỗi 5 phút | Không hiện lỗi chặn — sự kiện đã được giữ |
| E-1 – E-4 | - | `DLV-6` trả `409 BLOCKED` `BR_EVENT_ORDER` (sai thứ tự sự kiện, vd. `BREAK_END` không có `BREAK_START` trên máy chủ) | Bỏ sự kiện khỏi hàng đợi, khung đỏ `BR_EVENT_ORDER` + `M_52` + "Liên hệ điều phối để ghi bù"; tải lại `DLV-5` để đồng bộ trạng thái | Ghi bù = DSP nhập qua `DLV-9` (`source = MANUAL`) |
| E-1 – E-4 | - | `DLV-6` trả `400 INVALID` (sai định dạng, vd. `occurred_at` tương lai) | Bỏ sự kiện khỏi hàng đợi, khung đỏ `M_02` + "Liên hệ điều phối để ghi bù"; tải lại `DLV-5` | |
| A-5 | Ngoại tuyến | Sự kiện cũ nhất trong hàng đợi đã 7h | Banner vàng "Sắp quá 8h chưa đồng bộ — hãy kết nối mạng" | NFR-AVL-02 (8h) |
| A-5 | Ngoại tuyến | Sự kiện cũ nhất quá 8h | Banner đỏ `M_08` + "Liên hệ điều phối"; sự kiện **vẫn giữ** tới khi gửi được hoặc tài xế đăng xuất có xác nhận | Không tự xoá dữ liệu giờ làm (Q4) |
| - | - | `DLV-5` trả `401` | Theo common-spec; hàng đợi **giữ nguyên**, gửi sau khi đăng nhập lại | |
| - | Vai trò khác `DRV` | Mở màn hình | Trang 403 `M_05` | common-spec |

> - Mã message tra ở [`_common/error-codes.md`](../../_common/error-codes.md); sự kiện chung ở [`_common/common-spec.md`](../../_common/common-spec.md).

---

## 6. Other Notes

**Hiển thị theo vai trò**

| Vai trò | Xem | Ghi sự kiện ca | Ghi chú |
|---|---|---|---|
| `DRV` | Chỉ lịch trình của **chính mình** (`/drivers/me`) | Có | Thiết bị quản lý đã đăng ký (A2). Không sửa đơn/lô (role-list) |
| `DSP` | Không (403) | Không | Xem tuyến ở `ROUTE_PLANNING`; ghi bù sự kiện thủ công qua `DLV-9` |
| Vai trò khác | Không (403) | Không | |

**Quy tắc nghiệp vụ áp dụng**

| Mã | Nội dung | Ảnh hưởng tới màn hình |
|---|---|---|
| F2 | Ghi giờ làm tài xế: bắt đầu / nghỉ / kết thúc | E, F; dữ liệu vào `driver_work_events` (`source = APP`), chỉ ghi thêm |
| F6 | Màn tài xế: lịch trình, điểm nghỉ, checkpoint POD | D |
| F7 | Tài xế nhận bản mới | B |
| F8 | Sự cố bất khả kháng | API đã có (`DLV-8`, DRV báo kèm bằng chứng, DSP duyệt) nhưng **nút báo sự cố chưa thiết kế** ở bản này (F8 ngoài phạm vi LAB-4). Sự cố ghi riêng, không sửa sự kiện ca |
| F9 | POD theo 車上/軒先, hàng đợi offline mã hoá ≤ 8h | D-3, D-6; hàng đợi sự kiện ca dùng chung cơ chế |
| `R_CONTINUOUS` | ≤ 4h lái liên tục; nghỉ tổng ≥ 30 phút, mỗi lần ≥ 10 phút | C-2, C-3, E-3 |
| `R_DAILY_BINDING` | 13h cảnh báo / 15h cứng | C-4 |
| `R_REST` | ≥ 11h, tối thiểu 9h | C-5, F-2 |

**Cách ước tính đếm ngược (C-2) — chỉ để nhắc tài xế, không phải kết quả tuân thủ**

- Mốc đặt lại = `SHIFT_START`, hoặc thời điểm nghỉ tích luỹ (các lần `BREAK_START→BREAK_END` ≥ 10 phút) đạt 30 phút.
- Lái ước tính = Σ `driving_min_from_prev` của các chặng kế hoạch đã qua (điểm dừng có `etd` ≤ giờ hiện tại, hoặc đã POD) kể từ mốc + thời gian thực đã trôi trên chặng đang chạy (từ `etd` kế hoạch hoặc giờ POD của điểm trước).
- Còn lại = 240 phút − lái ước tính. Dữ liệu GPS/デジタコ không có ở phase 1 nên đây là ước tính; kết quả tuân thủ chính thức do máy chủ tính bằng [VALIDATE_DRIVER_HOURS](../technical-design/VALIDATE_DRIVER_HOURS_TECH.md).
- Thời gian dỡ hàng tại điểm giao **không** được tính là nghỉ (theo cách hiểu thận trọng: nghỉ giữa chừng lái nguyên tắc là 休憩).

**Ranh giới**

- Màn hình không bao giờ sửa/xoá sự kiện đã ghi. Bấm nhầm → liên hệ điều phối (Q3).
- Không hiển thị giờ lái 2 ngày / 2 tuần / tháng cho tài xế ở phase 1 (thông tin quản lý, thuộc DSP).
- Giờ thiết bị là nguồn `occurred_at`; máy chủ ghi thêm giờ nhận. Lệch > 5 phút trong tương lai bị từ chối.

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | Ngày go-live: giờ kết thúc ca trước của từng tài xế lấy từ chấm công hiện tại hay nhập tay? (qa.md #10 — Open) | C-5, R_REST | Khách hàng | 2026-12-20 | open |
| Q2 | F7 có cần bằng chứng tài xế **đã xem** bản mới (ghi máy chủ) không? api-list chưa có API xác nhận → **Đã giải quyết:** `DLV-10` (B-2 gửi khi bấm "Đã xem") | B-2 | BrSE | 2026-12-13 | resolved |
| Q3 | Ghi bù / huỷ sự kiện ca (`source = MANUAL`, `reverses_id`, `reason`, `recorded_by` — đã có trong DB design) do DSP làm qua API nào? api-list chưa có → **Đã giải quyết:** `DLV-9` `POST /api/v1/drivers/{driverId}/work-events` (DSP) | Lỗi DLV-6, ngoại tuyến > 8h | Tech Lead | 2026-12-13 | resolved |
| Q4 | Hàng đợi > 8h (NFR-AVL-02 viết cho POD): giữ tiếp hay huỷ? Thiết kế hiện tại giữ tiếp vì là dữ liệu giờ làm | A-5 | BrSE + Security | 2026-12-13 | open |
| Q5 | API báo sự cố bất khả kháng (F8) từ màn tài xế → **Đã giải quyết:** `DLV-8` (API); nút trên màn hình chưa thiết kế | Thiếu nút | Tech Lead | 2026-12-13 | resolved |
| Q6 | Sai thứ tự sự kiện chưa có reason riêng — tạm dùng `INVALID` + `M_02`. Có cần mã riêng không? → **Đã giải quyết:** `BR_EVENT_ORDER` / M_52 (409 `BLOCKED`) | Lỗi DLV-6 | Tech Lead (chủ error-codes) | 2026-12-13 | resolved |
