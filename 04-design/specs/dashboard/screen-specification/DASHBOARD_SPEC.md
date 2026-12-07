---
id: SPEC-DASH-001
title: Tổng quan ca làm việc
type: ui
screen_id: DASHBOARD
feature: dashboard
feature_id: G1
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-AUTH-001, SPEC-INB-001]
---

# DASHBOARD — Tổng quan ca làm việc

> Biểu mẫu: **BM-2-901-51 v2.1** — Screen Specification · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add New | Khởi tạo từ function list G1 (rút gọn), C1, C4, D2, E4; phát triển từ trang tổng quan prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Layout

**Design:** [DASHBOARD.html — wireframe desktop 1440](../../_common/wireframes/DASHBOARD.html) (mở `?clean` để ẩn huy hiệu)

![DASHBOARD layout](./assets/DASHBOARD_layout.png)

![DASHBOARD annotated](./assets/DASHBOARD_annotated.png)

> Bố cục chính vẽ theo vai trò `WM` (thấy nhiều thẻ nhất). Hàng cuối "Biến thể theo vai trò và trạng thái" chỉ để review: bố cục của WS, QA/DSP, ADM/CS/AUD (`G-2`), skeleton, rỗng, lỗi toàn trang. Khung trái (menu, người dùng, Đăng xuất) theo [`common-spec.md`](../../_common/common-spec.md) §1, không đánh số ở đây.

---

## 3. Description

Màn hình đầu tiên sau đăng nhập cho người làm việc trong ca. Cho biết nhanh: tồn khả dụng theo 3 dải nhiệt, lô đang cách ly, cảnh báo nhiệt đang mở / quá hạn review 15 phút, đơn chờ phân bổ / chờ kiểm xuất, dòng nhập chờ kiểm hôm nay. Mỗi thẻ là lối tắt sang màn hình xử lý.

- Người dùng: `WM`, `WS`, `QA`, `DSP` (có số liệu); `ADM`, `CS`, `AUD` thấy thẻ hướng dẫn `G-2`; `DRV` không vào màn hình này (LOGIN chuyển thẳng `DRIVER_SCHEDULE`).
- Thẻ hiển thị theo **vai trò** — máy chủ chỉ trả phần dữ liệu vai trò được xem; client ẩn thẻ không có dữ liệu.
- Màn hình chỉ đọc, không có thao tác ghi.

**Đã chứng minh ở prototype LAB-2:** `GET /api/dashboard` + `src/app/(app)/page.tsx` đã đếm dòng nhập chờ, lô cách ly, đơn theo trạng thái, cảnh báo mở / quá hạn trực tiếp từ DB. Bản thiết kế thêm: tồn theo dải có phiên bản ngưỡng, lọc theo vai trò ở máy chủ, tự làm mới.

---

## 4. View

**Đánh ID:** section là chữ (`A`, `B`, `C`…), item trong section là số (`1.0`, `2.0`…). Ba bảng dưới đây và mục 5 trỏ tới item bằng `{section}-{số}` — ví dụ `A-2`.

### 4.1 Danh sách item

| ID | Item Name | Item Type | Required | Note |
|---|---|---|---|---|
| **A** | **Đầu trang** | | | |
| 1.0 | Tiêu đề "Tổng quan ca làm việc" | Label | - | Kèm breadcrumb "Trang chủ / Tổng quan" |
| 2.0 | Ngày giờ JST + "cập nhật lúc HH:mm:ss · tự làm mới 60 giây" | Label | - | Ngày `YYYY-MM-DD (曜日)`, giờ JST |
| 3.0 | Nút "⟳ Làm mới" | Button | - | Gọi lại API khởi tạo; spinner khi đang tải |
| 4.0 | Lời chào "Xin chào {full_name} · {tên vai trò} ({mã})" | Label | - | Nhiều vai trò → nối bằng " · " |
| **B** | **Tồn khả dụng theo 3 dải nhiệt** | | | |
| 1.0 | Thẻ 常温 Thường | Label | - | Nhãn dải (xám) + ngưỡng "15.0 … 25.0°C · hiệu lực từ {effective_from}" + 3 số: Lô khả dụng · Tổng số lượng · Lô cách ly. Bấm thẻ → `INVENTORY_LIST?band=AMBIENT` |
| 2.0 | Thẻ 冷蔵 Mát | Label | - | Như B-1, ngưỡng "0.0 … 5.0°C", nhãn xanh. Lô cách ly > 0 tô đỏ |
| 3.0 | Thẻ 冷凍 Đông | Label | - | Như B-1, ngưỡng "≤ -18.0°C", nhãn tím |
| 4.0 | Liên kết "Xem tồn kho theo lô →" | Button | - | → `INVENTORY_LIST` |
| **C** | **Lô đang cách ly** | | | |
| 1.0 | Số lô cách ly | Label | - | Màu cam (trạng thái "Cách ly"). WS chỉ thấy số này |
| 2.0 | Bảng 5 lô cách ly mới nhất | Label | - | Cột: Lô · SKU (mã + tên) · Dải · Lý do · Từ lúc (`MM-DD HH:mm`) · Vị trí. Sắp theo thời điểm vào cách ly mới nhất. Bấm dòng → `LOT_DETAIL` |
| 3.0 | Liên kết "Xem tất cả lô cách ly →" | Button | - | → `INVENTORY_LIST?status=quarantine` |
| **D** | **Cảnh báo nhiệt độ** | | | |
| 1.0 | Số cảnh báo đang mở | Label | - | `alarms.status = open` |
| 2.0 | Số cảnh báo quá hạn review 15 phút | Label | - | Đỏ khi > 0. Quá hạn = `now > review_due_at` (= lúc import xong + 15 phút) và chưa review (E4) |
| 3.0 | Bảng cảnh báo mở (tối đa 5) | Label | - | Cột: Thiết bị · Khu · Dải · Đỉnh (°C, đỏ) · Bắt đầu · Hạn review. Sắp theo hạn review tăng dần; dòng quá hạn nền đỏ nhạt + chữ "quá hạn". Bấm dòng → `ALARM_QUEUE` |
| 4.0 | Liên kết "Mở hàng đợi cảnh báo →" | Button | - | → `ALARM_QUEUE` |
| **E** | **Đơn xuất chờ xử lý** | | | |
| 1.0 | Thẻ "Đơn chờ phân bổ" + liên kết "Phân bổ lô →" | Button | - | Số đơn `delivery_orders.status = created`. → `ORDER_ALLOCATION` |
| 2.0 | Thẻ "Đơn chờ kiểm xuất" + liên kết "Kiểm hàng xuất →" | Button | - | Số đơn `status = allocated`. → `OUTBOUND_DISPATCH` |
| **F** | **Nhập hàng hôm nay** | | | |
| 1.0 | Thẻ "Dòng nhập chờ kiểm ({ngày})" | Label | - | Số dòng `PENDING` của ngày hôm nay (JST) + danh sách mã lịch hẹn · NCC |
| 2.0 | Nút "Kiểm hàng nhập →" | Button | - | → `INBOUND_CHECK` |
| **G** | **Thông báo trạng thái** | | | |
| 1.0 | Khung lỗi từng phần | Label | - | Ẩn khi bình thường. Hiện khi 1 trong 2 API khởi tạo lỗi: "Không tải được {tên khối} — M_08" + nút "Thử lại"; các khối khác vẫn hiển thị |
| 2.0 | Thẻ hướng dẫn cho vai trò không có số liệu | Label | - | "Tổng quan ca làm việc dành cho kho, QA và điều phối. Dùng menu bên trái để vào chức năng của bạn." Chỉ hiện với ADM / CS / AUD |

> - `Item Type`: `Label` · `Image` · `Text box` · `Button`.
> - `Required`: `Có` · `Không` · `-` (item không nhận nhập liệu).

### 4.2 Validation

N/A — màn hình chỉ đọc, không có ô nhập liệu. Tham số duy nhất là ngày hôm nay (JST) do client tự tính cho `INB-1`, người dùng không sửa được.

### 4.3 Data Mapping

| ID | Data Source | API ID | API URL | Key / Param | Ghi chú |
|---|---|---|---|---|---|
| B-1 … B-3 | API | `DASH-1` | `GET /api/v1/dashboard/summary` | `stock_by_band[]`: `band`, `min_c`, `max_c`, `effective_from`, `available_lots`, `available_qty`, `quarantine_lots` | Ngưỡng lấy từ `temperature_band_versions` hiệu lực hôm nay. `available_*` chỉ đếm lô `available` có `qty_available > 0` |
| C-1 | API | `DASH-1` | `GET /api/v1/dashboard/summary` | `quarantine.count` | |
| C-2 | API | `DASH-1` | `GET /api/v1/dashboard/summary` | `quarantine.latest[]` (≤ 5): `lot_id`, `sku_id`, `sku_name`, `band`, `reason`, `since`, `location_code` | `reason`, `since` lấy từ `lot_events` mới nhất có `to_status = quarantine`. Không trả cho WS |
| D-1, D-2 | API | `DASH-1` | `GET /api/v1/dashboard/summary` | `alarms.open_count`, `alarms.overdue_count` | |
| D-3 | API | `DASH-1` | `GET /api/v1/dashboard/summary` | `alarms.items[]` (≤ 5): `alarm_id`, `device_id`, `zone`, `band`, `peak_c`, `first_at`, `review_due_at`, `overdue` | |
| E-1, E-2 | API | `DASH-1` | `GET /api/v1/dashboard/summary` | `orders.awaiting_allocation`, `orders.awaiting_dispatch` | WS chỉ nhận `awaiting_dispatch` |
| F-1 | API | `INB-1` | `GET /api/v1/inbound/lines?date=&status=` | `date={hôm nay JST}`, `status=PENDING` → đếm phần tử, gom `appointment_id` + tên NCC | Dùng lại API của `INBOUND_CHECK`, không thêm trường vào `DASH-1` |
| A-4 | API | `AUTH-4` | `GET /api/v1/me` | `full_name`, `roles[]` | Đã có từ khung chung, không gọi lại |

> Khối không có trong response `DASH-1` (do vai trò) thì **vắng mặt** — không phải `null`, không phải 0. Client ẩn khối tương ứng. Hợp đồng `DASH-1` chỉ khai ở [`api-list.md`](../../_common/api-list.md), chưa có BM-52.

---

## 5. Event

| ID | Given (Pre-condition) | When (Trigger/Action) | Then (Result) | Note |
|---|---|---|---|---|
| **Initializing Process（初期処理）** | | | | |
| - | Vai trò có ít nhất một trong WM, WS, QA, DSP | Mở màn hình | 1. Hiện skeleton đúng bố cục thẻ<br>2. Gọi song song `DASH-1` và (nếu có WM hoặc WS) `INB-1`<br>3. Hiển thị các khối có trong response; ẩn khối vắng mặt<br>4. Ghi giờ cập nhật ở `A-2`, bắt đầu hẹn giờ 60 giây | |
| G-2 | Vai trò chỉ gồm ADM / CS / AUD | Mở màn hình | Hiện `A-1`, `A-2`, `A-4`, `G-2`; **không** gọi `DASH-1`, `INB-1` | Tránh gọi API sẽ trả 403 |
| - | Vai trò DRV | Mở URL `/` | Chuyển sang `DRIVER_SCHEDULE` | |
| **Standard Process（通常処理）** | | | | |
| A-3 | - | Bấm "Làm mới" | Gọi lại API khởi tạo; giữ số liệu cũ trên màn hình tới khi có kết quả mới; cập nhật `A-2` | |
| A-2 | Tab đang hiển thị | Đủ 60 giây | Tự gọi lại API khởi tạo như `A-3` | Tab bị ẩn (`visibilitychange`) thì dừng hẹn giờ, mở lại thì gọi ngay. Phiên WS vẫn khoá sau 5 phút không thao tác — tự làm mới **không** tính là thao tác |
| B-1 … B-3 | - | Bấm thẻ dải | Sang `INVENTORY_LIST` lọc `band` tương ứng | |
| B-4 | - | Bấm liên kết | Sang `INVENTORY_LIST` | |
| C-1, C-3 | - | Bấm số hoặc liên kết | Sang `INVENTORY_LIST?status=quarantine` | |
| C-2 | - | Bấm một dòng | Sang `LOT_DETAIL` của lô đó | |
| D-3, D-4 | - | Bấm dòng hoặc liên kết | Sang `ALARM_QUEUE` (bấm dòng thì cuộn tới cảnh báo đó) | |
| E-1 | - | Bấm thẻ | Sang `ORDER_ALLOCATION` | |
| E-2 | - | Bấm thẻ | Sang `OUTBOUND_DISPATCH` | |
| F-2 | - | Bấm nút | Sang `INBOUND_CHECK` | |
| - | Khối có số 0 / danh sách rỗng | Hiển thị | Thẻ hiện 0; bảng `C-2` / `D-3` thay bằng câu "Không có lô cách ly" / "Không có cảnh báo mở" | Theo common-spec "danh sách rỗng" |
| **Error Handling（エラー制御）** | | | | |
| G-1 | Gọi 2 API | Đúng 1 API lỗi mạng / 5xx | Khối của API lỗi hiện "—"; `G-1` hiện "Không tải được {tên khối} — M_08" kèm correlation ID (nếu 5xx) và nút "Thử lại" (chỉ gọi lại API lỗi). Khối còn lại hiển thị bình thường | Khác common-spec (toast) vì dashboard cần phân biệt số 0 thật với số không tải được |
| G-1 | Tự làm mới | API lỗi | Giữ số liệu lần trước, hiện `G-1` kèm "dữ liệu lúc {giờ}"; lần tự làm mới sau thành công thì ẩn `G-1` | Không xoá số cũ để tránh người dùng tưởng là 0 |
| - | - | Cả hai API lỗi lần đầu | Thay toàn bộ vùng nội dung bằng khung đỏ `M_08` + correlation ID + nút "Thử lại" | |
| - | - | `DASH-1` trả 403 (vai trò bị thu hồi trong phiên) | Theo common-spec: toast `M_05`; ẩn mọi khối số liệu, hiện `G-2` | |

> Mã message tra ở [`error-codes.md`](../../_common/error-codes.md). 401, STALE, skeleton, spinner theo [`common-spec.md`](../../_common/common-spec.md).

---

## 6. Other Notes

**Bảng hiển thị theo vai trò** (máy chủ lọc trong `DASH-1`; client ẩn khối vắng mặt)

| Khối / item | WM | WS | QA | DSP | ADM | CS | AUD | DRV |
|---|---|---|---|---|---|---|---|---|
| A Đầu trang | Xem | Xem | Xem | Xem | Xem | Xem | Xem | — |
| B-1 … B-4 Tồn theo dải | Xem | Xem | Xem | — | — | — | — | — |
| C-1 Số lô cách ly | Xem | Xem (chỉ số) | Xem | — | — | — | — | — |
| C-2, C-3 Bảng lô cách ly | Xem | — | Xem | — | — | — | — | — |
| D-1 … D-4 Cảnh báo nhiệt | Xem | — | Xem | — | — | — | — | — |
| E-1 Đơn chờ phân bổ | Xem | — | — | Xem | — | — | — | — |
| E-2 Đơn chờ kiểm xuất | Xem | Xem | — | Xem | — | — | — | — |
| F-1, F-2 Nhập hàng hôm nay | Xem | Xem | — | — | — | — | — | — |
| G-2 Thẻ hướng dẫn | — | — | — | — | Xem | Xem | Xem | — |

- Không vai trò nào **sửa** được gì trên màn hình này; mọi thao tác ghi nằm ở màn hình đích.
- Người có nhiều vai trò: hợp các khối của từng vai trò.
- Cơ sở phân quyền: khối nào thì theo quyền đọc của API nghiệp vụ tương ứng ở [`api-list.md`](../../_common/api-list.md) — tồn theo `INV-1` (WM, WS, QA), cảnh báo theo `TMP-2` (QA, WM), đơn theo `OUT-1` (WM, DSP) và `OUT-4` (WS, WM), nhập theo `INB-1` (WM, WS). WS không thấy chi tiết lô cách ly vì không có quyền xử lý (role-list: WS không tự giải phóng hàng cách ly). DSP không xem tồn kho vì không phải việc của điều phối.

**Truy vết yêu cầu**

| Nguồn | Nội dung | Thể hiện |
|---|---|---|
| Function list **G1** (rút gọn) | Báo cáo vận hành: tồn, cách ly, SLA cảnh báo | B, C, D. 12 báo cáo đầy đủ (cận hạn, chênh lệch nhập…) **không** thuộc màn hình này |
| **C1**, **C4** | Tồn theo dải / trạng thái lô | B, C |
| **E4**, quy ước §3 | Hàng đợi cảnh báo, review lần đầu ≤ 15 phút, quá hạn đánh dấu | D-2, D-3 |
| **D2**, **D6** | Phân bổ, kiểm xuất | E-1, E-2 |
| **B2** | Kiểm hàng nhập | F |
| **A4** / RFP **BR-TEMP-01** | Ngưỡng 3 dải có phiên bản theo ngày hiệu lực | Ngưỡng + "hiệu lực từ" ở B-1 … B-3 |
| RFP **NFR-PERF-01** | p95 đọc ≤ 2 giây | `DASH-1` chỉ trả số đếm + tối đa 5 dòng mỗi bảng |
| RFP **FR-TEMP-03** | Hàng đợi cảnh báo, review ≤ 15 phút | D |

**Ghi chú khác**

- Ngưỡng dải hiển thị đúng như quy ước §3: 常温 15–25°C, 冷蔵 0–5°C, 冷凍 ≤ -18°C (biên tính trong dải). Máy chủ đọc từ phiên bản hiệu lực, client không hard-code.
- Số "Lô cách ly" trong thẻ dải (B) và tổng ở C-1 phải khớp nhau (C-1 = tổng `quarantine_lots` của 3 dải).
- Tự làm mới 60 giây đủ cho SLA review 15 phút; NFR "cảnh báo ≤ 2 phút sau khi vượt ngưỡng" do luồng import / mail relay đảm nhận, không do dashboard.

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | ADM / CS / AUD có cần số liệu nào trên dashboard không (vd. AUD xem số lô cách ly)? Bản này chỉ hiện thẻ hướng dẫn | G-2, `DASH-1` | Khách (qua BrSE) | 2026-12-18 | open |
| Q2 | Có cần thẻ "lô cận hạn" như prototype (≤ 3 ngày) không? Ngưỡng ngày bao nhiêu? Hiện để ở báo cáo G1 | Thêm khối mới | Khách | 2026-12-18 | open |
| Q3 | Khách vận hành nhiều kho? Nếu có, dashboard cần lọc theo kho (RFP FR-INV-06 "theo quyền kho") | Toàn bộ | Khách | 2026-12-18 | open |
