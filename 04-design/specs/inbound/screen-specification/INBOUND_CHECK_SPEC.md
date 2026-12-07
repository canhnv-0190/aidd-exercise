---
id: SPEC-INB-001
title: Kiểm hàng nhập (mobile)
type: ui
screen_id: INBOUND_CHECK
feature: inbound
feature_id: B2
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-INB-002, SPEC-INB-003, SPEC-DASH-001]
---

# INBOUND_CHECK — Kiểm hàng nhập (mobile)

> Biểu mẫu: **BM-2-901-51 v2.1** — Screen Specification · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add New | Khởi tạo từ function list B1, B2, B3, B4; RFP FR-REC-02/04/05, BR-TEMP-02, BR-EXP-01, BR-TRACE-01/02, DR-LOT-01; phát triển từ màn hình kiểm nhập prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Layout

**Design:** [INBOUND_CHECK.html — wireframe mobile 390px](../../_common/wireframes/INBOUND_CHECK.html) (mở `?clean` để ẩn huy hiệu)

![INBOUND_CHECK layout](./assets/INBOUND_CHECK_layout.png)

![INBOUND_CHECK annotated](./assets/INBOUND_CHECK_annotated.png)

> Ba khung điện thoại 390px đặt cạnh nhau: ① danh sách dòng chờ kiểm (section A, B), ② form kiểm (C, D) — ví dụ dòng `IL-02-1` SKU làn bò `CHI-001` (消費期限) kèm biến thể SKU làn gạo `AMB-001` (賞味期限), ③ ba panel kết quả (E) và các lỗi khi ghi. Ba "khung" là ba trạng thái của **một** màn hình (một route), không phải ba màn hình.

---

## 3. Description

Nhân viên kho (`WS`, máy dùng chung) hoặc quản lý kho (`WM`) kiểm từng dòng hàng nhập theo lịch hẹn trong ngày, ngay tại cửa kho lạnh: chọn dòng (bấm hoặc quét), nhập số lượng, lô NCC, ngày sản xuất, hạn (nhãn 賞味期限 hoặc 消費期限 theo SKU), nhiệt độ đo, tình trạng bao bì, vị trí cất, mã truy xuất (gạo / bò) và ảnh.

Hệ thống **tự quyết định** kết quả, người dùng không chọn:

| Điều kiện (máy chủ kiểm theo thứ tự) | Kết quả | Thông báo |
|---|---|---|
| Bao bì không đạt | `REJECTED` — không tạo lô | `M_31` |
| Bao bì đạt, nhiệt ngoài dải của SKU (phiên bản ngưỡng hiệu lực) | `QUARANTINED` — tạo lô `quarantine`, vị trí đổi sang khu cách ly cùng dải | `M_30` |
| Bao bì đạt, nhiệt trong dải (biên tính trong dải) | `ACCEPTED` — tạo lô `available` tại vị trí đã chọn | `M_10` |

Ghi xong, dòng nhập chuyển `DONE`, màn hình hiện panel kết quả và cho kiểm dòng tiếp theo. Luồng xử lý chi tiết: [`RECEIVE_INBOUND_TECH.md`](../technical-design/RECEIVE_INBOUND_TECH.md); hợp đồng API: [`INB_2_API.md`](../../system-design/api-design/inbound/INB_2_API.md).

**Đã chứng minh ở prototype LAB-2:** `receive_inbound()` (`supabase/sql/02-write-functions.sql`) — khoá dòng `FOR UPDATE`, chặn lô trùng, chặn thiếu nguồn gốc gạo / sai mã bò, quyết định REJECTED → QUARANTINED → ACCEPTED, ghi `lots` + `lot_events` + `inbound_checks`, đánh dấu dòng `DONE`, tất cả trong một giao dịch; form `src/components/inbound-check-form.tsx` đã đổi nhãn hạn theo `expiry_type` và hiện trường gạo / bò theo `trace_lane`. Bản thiết kế thêm: phiên bản ngưỡng, ảnh, vị trí có kiểm dải, idempotency, giao diện mobile.

---

## 4. View

**Đánh ID:** section là chữ (`A`, `B`, `C`…), item trong section là số (`1.0`, `2.0`…). Ba bảng dưới đây và mục 5 trỏ tới item bằng `{section}-{số}` — ví dụ `A-2`.

### 4.1 Danh sách item

| ID | Item Name | Item Type | Required | Note |
|---|---|---|---|---|
| **A** | **Thanh trên** | | | |
| 1.0 | Nút quay lại "←" | Button | - | Ở ①: về `DASHBOARD`; ở ②: như `D-16`; ở ③: như `E-5` |
| 2.0 | Tiêu đề | Label | - | ① "Kiểm hàng nhập" · ② "Kiểm dòng {line_id}" · ③ "Kết quả kiểm {line_id}" |
| 3.0 | Người dùng + giờ | Label | - | "{full_name} · {vai trò}" và giờ `HH:mm` JST |
| **B** | **Danh sách dòng chờ kiểm (①)** | | | |
| 1.0 | Ô quét / tìm "Quét mã dòng nhập / mã SKU" + nút "▣ Quét" | Text box | Không | Nhận gõ tay hoặc máy quét (bàn phím ảo / handy). Nút mở camera đọc mã vạch |
| 2.0 | Ngày "Ngày: {YYYY-MM-DD} (hôm nay)" | Label | - | Cố định ngày hôm nay JST; phase 1 không chọn ngày khác |
| 3.0 | Tóm tắt "Chờ {n} · đã kiểm {m}" | Label | - | Đếm theo `status` của các dòng trong ngày |
| 4.0 | Thẻ dòng nhập | Button | - | Mỗi dòng `PENDING` một thẻ: `{line_id} · {sku_id} {name_vi}` · nhãn dải (常温/冷蔵/冷凍 kèm chữ) · `name_ja` · `{appointment_id} · {tên NCC} · ETA {HH:mm} · dự kiến {expected_qty} {package_unit}`. Sắp theo ETA rồi `line_id`. Cao ≥ 48px |
| 5.0 | Trạng thái rỗng "Đã kiểm hết dòng nhập hôm nay." | Label | - | Thay danh sách khi `n = 0` |
| **C** | **Thông tin dòng đang kiểm (②)** | | | |
| 1.0 | SKU | Label | - | `{sku_id}` đậm + `name_vi`, dòng dưới `name_ja` |
| 2.0 | NCC · lịch hẹn | Label | - | `{tên NCC} · {appointment_id} · ETA {HH:mm}` |
| 3.0 | Dải nhiệt + ngưỡng | Label | - | Nhãn dải + "0.0 … 5.0°C" (FROZEN: "≤ -18.0°C") + "phiên bản ngưỡng hiệu lực từ {effective_from}" |
| 4.0 | Số lượng dự kiến | Label | - | `{expected_qty} {package_unit}` |
| 5.0 | Quy tắc SKU | Label | - | Huy hiệu loại hạn (`消費期限 USE_BY` / `賞味期限 BEST_BEFORE`) + làn truy xuất ("Làn gạo" / "Làn bò"; làn nội bộ không hiện) |
| **D** | **Form kiểm (②)** | | | |
| 1.0 | Mã lô kho + nút quét "▣" | Text box | Có (khi bao bì đạt) | Gợi ý sẵn `LOT-{sku_id bỏ "-"}-{YYMMDD}-{nn}`, `nn` = số dòng cùng SKU đã kiểm hôm nay + 1 (2 chữ số). Sửa được hoặc quét nhãn lô in sẵn. Tự chuyển chữ hoa |
| 2.0 | Lô NCC (ロット) | Text box | Có | Theo nhãn thùng của NCC |
| 3.0 | Số lượng nhận | Text box | Có | `inputmode=numeric`, mặc định = `expected_qty`; dưới ô "Dự kiến {expected_qty} {package_unit}"; khác dự kiến → chữ cam "Khác dự kiến — vẫn ghi được" |
| 4.0 | Ngày sản xuất | Text box | Có | Date picker; mặc định trống |
| 5.0 | Hạn dùng — nhãn theo SKU | Text box | Có | `USE_BY` → "消費期限 (hạn tiêu thụ an toàn)"; `BEST_BEFORE` → "賞味期限 (hạn dùng tốt nhất)". Một ô duy nhất, ghi `expiry_date` |
| 6.0 | Nhiệt độ đo (°C) | Text box | Có | `inputmode=decimal`, có phím dấu trừ; làm tròn 1 chữ số thập phân khi rời ô |
| 7.0 | Gợi ý dải (hiển thị tức thì) | Label | - | Trong dải: khung xanh "{t}°C trong dải {band} {min … max} → lô sẽ Khả dụng". Ngoài dải: khung cam "{t}°C ngoài dải → lô sẽ CÁCH LY, vị trí đổi sang khu -Q". Chỉ là gợi ý, máy chủ quyết định |
| 8.0 | Bao bì "✓ Đạt" / "✕ Không đạt" | Button | Có | Segmented 2 nút, mặc định "Đạt". Dưới: "Không đạt (móp, rách, rò rỉ) → TỪ CHỐI, không tạo lô". Chọn "Không đạt" thì ẩn `D-1`, `D-9` và bỏ bắt buộc `D-10`, `D-11` |
| 9.0 | Vị trí cất + nút quét "▣" | Text box | Có (khi bao bì đạt) | Combobox: gợi ý tối đa 3 vị trí cùng dải, đang mở, không phải khu cách ly, còn chỗ ("C-01-03 · trống 12/20"); gõ / quét được mã khác |
| 10.0 | Nguồn gốc gạo 産地 | Text box | Có (SKU làn gạo, bao bì đạt) | Chỉ hiện khi `trace_lane = rice`. Placeholder "VD: Niigata, Uonuma" |
| 11.0 | Mã cá thể bò 個体識別番号 (10 số) | Text box | Có (SKU làn bò, bao bì đạt) | Chỉ hiện khi `trace_lane = beef`. `inputmode=numeric` |
| 12.0 | Ảnh (tối đa 3) | Image | Không | Ô "＋ Chụp" mở camera sau; ảnh đã chụp hiện thumbnail 64px, bấm giữ để xoá. "JPEG/PNG ≤ 5 MB mỗi ảnh" |
| 13.0 | Ghi chú | Text box | Không | Textarea 2 dòng, placeholder "VD: thùng ngoài ẩm, hàng bên trong nguyên" |
| 14.0 | Vùng lỗi form | Label | - | Ẩn khi không lỗi. Khung đỏ ở đầu section D, mở đầu bằng mã lý do (vd `BR_TRACE_BEEF_FORMAT`) rồi câu `M_xx`; tự cuộn tới |
| 15.0 | Nút "Ghi kết quả kiểm" | Button | - | Cố định cuối màn hình, cao ≥ 48px. Spinner + vô hiệu hoá khi đang gửi |
| 16.0 | Nút "Huỷ" | Button | - | Cố định cuối màn hình cạnh `D-15`. Về ①, không lưu |
| **E** | **Kết quả (③)** | | | |
| 1.0 | Panel ACCEPTED | Label | - | Khung xanh: "✓ ĐÃ NHẬN — ACCEPTED", "Đã lưu. (M_10)", Lô · Trạng thái "Khả dụng" · Vị trí · Nhiệt đo (kèm ngưỡng) |
| 2.0 | Panel QUARANTINED | Label | - | Khung cam: "! NHẬN NHƯNG CÁCH LY — QUARANTINED", câu `M_30`, Lô · Trạng thái "Cách ly" · Vị trí khu -Q "(khu cách ly, hệ thống tự đổi)", dòng "WS không giải phóng được — QA xử lý ở LOT_DETAIL." |
| 3.0 | Panel REJECTED | Label | - | Khung đỏ: "✕ TỪ CHỐI — REJECTED", câu `M_31`, Dòng · Bằng chứng "{k} ảnh đã lưu" |
| 4.0 | Nút "Kiểm dòng tiếp theo" | Button | - | Cao ≥ 48px. Ẩn khi không còn dòng `PENDING` |
| 5.0 | Nút "Về danh sách" | Button | - | Cao ≥ 48px |

> - `Item Type`: `Label` · `Image` · `Text box` · `Button`.
> - `Required`: `Có` · `Không` · `-` (item không nhận nhập liệu).

### 4.2 Validation

Client kiểm trước khi gửi để báo lỗi ngay; máy chủ kiểm lại toàn bộ (không tin client) — xem [`INB_2_API.md`](../../system-design/api-design/inbound/INB_2_API.md) mục 3.

| ID | Type | Min | Max | Default | Ghi chú |
|---|---|---|---|---|---|
| B-1 | String | 1 | 30 | *(trống)* | `trim`, chữ hoa. So khớp `line_id` hoặc `sku_id` trong danh sách đã tải; không khớp → `M_06` |
| D-1 | String | 3 | 30 | `LOT-{sku}-{YYMMDD}-{nn}` | Mẫu `^[A-Z0-9][A-Z0-9-]{2,29}$`. Trống → `M_01`; sai mẫu → `M_02`; máy chủ báo trùng → `M_12` |
| D-2 | String | 1 | 30 | *(trống)* | `trim`. Trống → `M_01` |
| D-3 | Integer | 1 | 99999 | `expected_qty` | Số nguyên đơn vị `package_unit`. Trống → `M_01`; không phải số nguyên → `M_02`; ngoài khoảng → `M_03` |
| D-4 | Date | 2000-01-01 | hôm nay (JST) | *(trống)* | Trống → `M_01`; sau hôm nay → `M_03` |
| D-5 | Date | = `D-4` | `D-4` + 1825 ngày | *(trống)* | Trống → `M_01`; trước ngày sản xuất hoặc quá 5 năm → `M_03`. Max 5 năm là chặn nhập nhầm năm (giả định, Q3) |
| D-6 | Decimal(4,1) | -60.0 | 60.0 | *(trống)* | Làm tròn 1 chữ số. Trống → `M_01`; không phải số → `M_02`; ngoài khoảng → `M_03` (khoảng đo vật lý của nhiệt kế, không phải ngưỡng dải) |
| D-8 | Boolean | - | - | `true` (Đạt) | Luôn có giá trị |
| D-9 | String | 1 | 20 | gợi ý đầu tiên | Bắt buộc khi `D-8 = Đạt`. Trống → `M_01`. Máy chủ: dải vị trí ≠ dải SKU → `M_25`; vị trí không tồn tại / đóng / khu cách ly → `BR_LOCATION_INVALID` · `M_38` |
| D-10 | String | 1 | 100 | *(trống)* | Bắt buộc khi `trace_lane = rice` và `D-8 = Đạt`. `trim`; trống → `M_32` |
| D-11 | String | 10 | 10 | *(trống)* | Bắt buộc khi `trace_lane = beef` và `D-8 = Đạt`. Mẫu `^[0-9]{10}$`; sai → `M_33`. Đã nhập thì luôn kiểm mẫu, kể cả khi bao bì không đạt |
| D-12 | File | 0 tệp | 3 tệp | — | `image/jpeg`, `image/png`; mỗi tệp ≤ 5 MB. Sai → `M_02` (field "Ảnh") |
| D-13 | String | 0 | 500 | *(trống)* | Không bắt buộc |

> **Cố ý không validate ở client:** không so nhiệt với dải để chặn (nhiệt ngoài dải là **kết quả kiểm**, không phải lỗi nhập — `D-7` chỉ gợi ý); không chặn số lượng khác dự kiến (chênh lệch nhập là dữ liệu cho báo cáo G1, không phải lỗi).

### 4.3 Data Mapping

| ID | Data Source | API ID | API URL | Key / Param | Ghi chú |
|---|---|---|---|---|---|
| B-2, B-3, B-4 | API | `INB-1` | `GET /api/v1/inbound/lines?date=&status=` | `date={hôm nay JST}` (không gửi `status` để đếm cả `DONE`) → `line_id`, `status`, `expected_qty`, `appointment.appointment_id`, `appointment.eta`, `appointment.supplier.name` | `B-4` chỉ hiển thị phần tử `status = PENDING` |
| C-1, C-5 | API | `INB-1` | (như trên) | `sku.sku_id`, `sku.name_vi`, `sku.name_ja`, `sku.package_unit`, `sku.expiry_type`, `sku.trace_lane` | Không gọi lại khi mở ② |
| C-3, D-7 | API | `INB-1` | (như trên) | `sku.temperature_band`, `band.band_version_id`, `band.min_c`, `band.max_c`, `band.effective_from` | Phiên bản ngưỡng hiệu lực ngày `date` |
| D-9 | API | `INB-1` | (như trên) | `suggested_locations[]`: `location_code`, `capacity`, `free_capacity` | Gợi ý vị trí B4 — giả định trả kèm `INB-1` (xem mục 6, khoảng trống G-API-1) |
| D-1 | API | `INB-2` | `POST /api/v1/inbound/checks` | `lot_id` | multipart, phần `payload` (JSON) |
| D-2 | API | `INB-2` | (như trên) | `supplier_lot` | |
| D-3 | API | `INB-2` | (như trên) | `qty` | |
| D-4 | API | `INB-2` | (như trên) | `production_date` | `YYYY-MM-DD` |
| D-5 | API | `INB-2` | (như trên) | `expiry_date` | Cùng một trường cho cả 賞味 / 消費; loại hạn lấy từ SKU |
| D-6 | API | `INB-2` | (như trên) | `measured_temp_c` | |
| D-8 | API | `INB-2` | (như trên) | `package_ok` | |
| D-9 | API | `INB-2` | (như trên) | `location_code` | Không gửi khi bao bì không đạt |
| D-10 | API | `INB-2` | (như trên) | `rice_origin` | |
| D-11 | API | `INB-2` | (như trên) | `beef_individual_id` | |
| D-12 | API | `INB-2` | (như trên) | `photos` (file part, lặp tối đa 3) | |
| D-13 | API | `INB-2` | (như trên) | `note` | |
| - | API | `INB-2` | (như trên) | header `Idempotency-Key` | UUID v4 sinh **một lần khi mở form**; giữ nguyên khi bấm gửi lại sau lỗi mạng; sinh mới khi mở dòng khác |
| E-1 … E-3 | API | `INB-2` | (như trên) | response `decision`, `reason`, `message_id`, `lot_id`, `lot_status`, `location_code`, `measured_temp_c`, `band`, `photo_count` | Chọn panel theo `decision` |

> API ID tra ở [`api-list.md`](../../_common/api-list.md).

---

## 5. Event

| ID | Given (Pre-condition) | When (Trigger/Action) | Then (Result) | Note |
|---|---|---|---|---|
| **Initializing Process（初期処理）** | | | | |
| - | Vai trò có WS hoặc WM | Mở màn hình | 1. Hiện skeleton danh sách<br>2. Gọi `INB-1` với `date` = hôm nay JST<br>3. Hiển thị `B-3`, `B-4` (hoặc `B-5` nếu không còn dòng `PENDING`)<br>4. Đặt con trỏ ở `B-1` | |
| - | Vai trò không có WS / WM (QA, AUD, …) | Mở màn hình | Trang 403 `M_05` theo common-spec; không gọi `INB-1` | Khác prototype (QA được xem) — xem mục 6 |
| **Standard Process（通常処理）** | | | | |
| B-1 | Ở ① | Quét / gõ mã rồi Enter | 1. Khớp đúng 1 dòng `PENDING` theo `line_id` → mở ② của dòng đó<br>2. Khớp `sku_id` ở nhiều dòng → lọc `B-4` còn các dòng đó<br>3. Không khớp → `M_06` dưới ô, chọn sẵn chữ để quét lại | Tìm trên dữ liệu đã tải, không gọi API |
| B-4 | Ở ① | Bấm thẻ dòng | Mở ② của dòng: điền `C`, gợi ý `D-1`, `D-3 = expected_qty`, `D-9` = gợi ý đầu tiên; sinh `Idempotency-Key`; con trỏ ở `D-2` | Hiện `D-10` / `D-11` theo `trace_lane`; nhãn `D-5` theo `expiry_type` |
| D-6 | Ở ② | Nhập / sửa nhiệt độ | Tính tức thì so với `band.min_c` / `band.max_c` (biên tính trong dải) → cập nhật `D-7` xanh hoặc cam | FROZEN không có cận dưới |
| D-8 | Ở ② | Chọn "Không đạt" | Ẩn `D-1`, `D-9`; bỏ bắt buộc `D-10`, `D-11`; `D-7` đổi thành "Bao bì không đạt → dòng sẽ bị TỪ CHỐI" (đỏ) | Chọn lại "Đạt" thì hiện lại, giữ giá trị đã nhập |
| D-9 | Ở ② | Bấm "▣" và quét mã kệ | Điền mã vị trí vào ô | Máy chủ kiểm dải khi ghi |
| D-12 | Ở ② | Bấm "＋ Chụp" | Mở camera sau; ảnh hợp lệ thêm thumbnail; đủ 3 ảnh thì ẩn ô "＋ Chụp" | Ảnh giữ trong bộ nhớ trang tới khi gửi |
| D-15 | Ở ②, không lỗi client | Bấm "Ghi kết quả kiểm" | 1. Kiểm validation mục 4.2; lỗi → hiện dưới ô + `D-14`, dừng<br>2. Spinner, vô hiệu hoá `D-15`, `D-16`<br>3. Gọi `INB-2` (multipart + `Idempotency-Key`)<br>4. 201 / 200 → sang ③ với panel theo `decision` | Không hỏi xác nhận: kết quả do hệ thống quyết định, thao tác chỉ ghi nhận số đo |
| E-1 | `decision = ACCEPTED` | Nhận response | Hiện `E-1` với `lot_id`, "Khả dụng", `location_code`, nhiệt + ngưỡng | |
| E-2 | `decision = QUARANTINED` | Nhận response | Hiện `E-2` với câu `M_30` ({temp}, {band}), `lot_id`, "Cách ly", vị trí khu -Q do máy chủ chọn | Rung ngắn 1 lần (nếu thiết bị hỗ trợ) để người đeo găng nhận biết |
| E-3 | `decision = REJECTED` | Nhận response | Hiện `E-3` với câu `M_31`, số ảnh đã lưu; không có mã lô | Rung ngắn 1 lần |
| E-4 | Ở ③, còn dòng `PENDING` | Bấm "Kiểm dòng tiếp theo" | Gọi lại `INB-1`, mở ② của dòng `PENDING` kế tiếp theo ETA | |
| E-5, D-16 | - | Bấm "Về danh sách" / "Huỷ" | Về ①, gọi lại `INB-1` (`D-16` không gọi lại) | `D-16` khi form đã có dữ liệu: hỏi `M_11` "Bạn có chắc muốn huỷ kết quả đang nhập?" |
| **Error Handling（エラー制御）** | | | | |
| D-14 | Gửi `INB-2` | 400 `INVALID` | Hiện `M_01` / `M_02` / `M_03` dưới ô theo `details.field` và tóm tắt ở `D-14`; giữ nguyên dữ liệu; bật lại `D-15` | |
| D-10, D-14 | Gửi `INB-2` | 409 `BLOCKED` `BR_TRACE_RICE_MISSING` | `D-14`: "`BR_TRACE_RICE_MISSING` · M_32"; viền đỏ `D-10` | |
| D-11, D-14 | Gửi `INB-2` | 409 `BLOCKED` `BR_TRACE_BEEF_FORMAT` | `D-14`: "`BR_TRACE_BEEF_FORMAT` · M_33"; viền đỏ `D-11` | |
| D-9, D-14 | Gửi `INB-2` | 409 `BLOCKED` `BR_BAND_MISMATCH` | `D-14`: "`BR_BAND_MISMATCH` · M_25" với `{band}` = dải SKU; viền đỏ `D-9`, mở danh sách gợi ý | B4: vị trí sai dải luôn chặn |
| D-9, D-14 | Gửi `INB-2` | 409 `BLOCKED` `BR_LOCATION_INVALID` | `D-14`: "`BR_LOCATION_INVALID` · M_38" (`{location}`, `{cause}`); viền đỏ `D-9`, mở danh sách gợi ý | Vị trí không tồn tại / đang đóng / khu cách ly |
| D-1, D-14 | Gửi `INB-2` | 409 `DUPLICATE` (`details.field = lot_id`) | `D-14`: "M_12" với `{field}` = "Mã lô kho"; chọn sẵn chữ trong `D-1` để sửa / quét lại | Giữ `Idempotency-Key`: lần lỗi không lưu gì nên gửi lại với mã lô đã sửa vẫn dùng key cũ |
| - | Gửi `INB-2` | 409 `DUPLICATE` (`details.field = Idempotency-Key`) | Dialog `M_07`, nút "Tải lại" → về ① và gọi lại `INB-1` | Chỉ xảy ra khi một lần gửi trước (mất phản hồi) đã ghi thành công rồi người dùng sửa form và gửi lại — dòng đã `DONE`, không tự gửi lại |
| - | Gửi `INB-2` | 409 `STALE` (dòng đã `DONE` hoặc đang bị người khác khoá) | Dialog `M_07`, nút "Tải lại" → về ① và gọi lại `INB-1` | Ví dụ: 2 người cùng kiểm 1 dòng |
| - | Gửi `INB-2` | 404 `NOT_FOUND` | Dialog `M_06`, nút "Về danh sách" | Dòng bị xoá / huỷ lịch hẹn |
| D-12, D-14 | Gửi `INB-2` | 502 `EXTERNAL_UNAVAILABLE` (lưu ảnh lỗi) | `D-14`: `M_09` với `{service}` = "lưu ảnh"; giữ dữ liệu và ảnh; bật lại `D-15` | Gửi lại an toàn (cùng key) |
| D-15 | Gửi `INB-2` | Mất mạng / quá 15 giây | Toast `M_08`; giữ form, ảnh và `Idempotency-Key`; bật lại `D-15` | Gửi lại với cùng key: nếu lần trước đã ghi, máy chủ trả lại đúng kết quả cũ (200), không tạo lô trùng (FR-REC-04) |

> Mã message tra ở [`error-codes.md`](../../_common/error-codes.md). 401, 403, 5xx, khoá máy dùng chung 5 phút theo [`common-spec.md`](../../_common/common-spec.md) — khi bị khoá giữa chừng, form chưa gửi **bị mất** (không lưu nháp trên máy dùng chung).

---

## 6. Other Notes

**Bảng hiển thị / thao tác theo vai trò**

| Item | WS | WM | QA | AUD | DSP · DRV · CS · ADM |
|---|---|---|---|---|---|
| Vào màn hình (A, B, C) | Xem | Xem | — (403) | — (403) | — (403) |
| D-1 … D-13 nhập kết quả kiểm | Sửa | Sửa | — | — | — |
| D-15 ghi kết quả | Được | Được | — | — | — |
| E-1 … E-3 kết quả | Xem | Xem | — | — | — |
| Giải phóng / huỷ lô cách ly vừa tạo | **Không** (làm ở `LOT_DETAIL`, chỉ QA) | Không | Có (ở `LOT_DETAIL`) | — | — |

- Căn cứ: `INB-1` cho WM, WS; `INB-2` cho WS, WM ([`api-list.md`](../../_common/api-list.md)); role-list: WS không tự giải phóng hàng cách ly. Prototype cho QA xem trang kiểm nhập ở chế độ chỉ xem; bản thiết kế theo api-list nên QA không vào — QA theo dõi lô cách ly ở `DASHBOARD` (khối C) và `INVENTORY_LIST`.

**Truy vết yêu cầu**

| Nguồn | Nội dung | Thể hiện |
|---|---|---|
| Function list **B1** | Lịch hẹn nhập, dải xe, số dòng dự kiến | `B-4`, `C-2`, `C-4` (đọc, không sửa) |
| **B2** / RFP **FR-REC-02** | Kiểm từng dòng: bao bì, số lượng, lô, loại hạn, hạn, nhiệt, ảnh; thiếu trường P0 → chặn | `D-2` … `D-8`, `D-12`; validation 4.2 |
| **B3** / RFP **BR-TRACE-01**, **BR-TRACE-02**, **DR-TRACE-01** | Gạo: nguồn gốc; bò: đúng 10 chữ số; thiếu → chặn | `D-10`, `D-11`, `M_32`, `M_33` |
| **B4** / RFP **FR-INV-02** | Gợi ý vị trí theo dải, sức chứa; vị trí sai luôn chặn | `D-9`, `M_25` |
| **A4** / RFP **BR-TEMP-01**, **BR-TEMP-02** | Ngưỡng 3 dải có phiên bản; so dải SKU / vị trí / nhiệt đo khi nhập | `C-3`, `D-7`, quyết định QUARANTINED |
| **A5** / RFP **BR-EXP-01** | SKU khai 賞味 hoặc 消費 | Nhãn `D-5`, huy hiệu `C-5` |
| RFP **FR-REC-04** | Tạo lô bất biến, retry không trùng khóa | `Idempotency-Key`, `M_12` |
| RFP **FR-REC-05** | Lỗi nhiệt → cách ly | `E-2` |
| RFP **DR-LOT-01** | Lô có lô NCC, hạn, loại hạn, mã pháp định | `D-1`, `D-2`, `D-5`, `D-10`, `D-11` |
| **E5** / glossary CCP | Nhiệt lúc nhận hàng là bản ghi HACCP mỗi lần nhập | `inbound_checks` (chỉ ghi thêm) |
| Common-spec §1 | Mobile: nút chính cố định cuối, cao ≥ 48px (đeo găng) | `D-15`, `D-16`, `E-4`, `E-5`, `B-4` |

**Ghi chú thiết kế**

- Ngưỡng theo quy ước §3: 常温 15–25°C, 冷蔵 0–5°C, 冷凍 ≤ -18°C, biên tính trong dải (5.0°C với 冷蔵 là đạt, 5.1°C là cách ly). Client chỉ dùng để gợi ý; máy chủ dùng phiên bản hiệu lực tại thời điểm kiểm và lưu `band_version_id` vào `inbound_checks` và `lots`.
- Một dòng nhập = một lần kiểm = tối đa một lô (giống prototype). Nhận một phần / từ chối một phần số lượng theo mã lý do (FR-REC-03) **chưa** làm ở phase này — xem Q1.
- Nhãn hạn đổi theo SKU nhưng chỉ có **một** trường `expiry_date`; nhánh xử lý 賞味 / 消費 ở khâu phân bổ / xuất (C3, D2), không ở khâu nhập.
- Không lưu nháp trên máy dùng chung (dữ liệu nằm trong bộ nhớ trang, mất khi khoá phiên) để tránh người sau thấy dữ liệu người trước.

**Khoảng trống so với `_common`** (không tự sửa, đã báo Tech Lead)

| Mã | Nội dung |
|---|---|
| G-API-1 | ~~Không có API tra / gợi ý vị trí (B4).~~ **Đã giải quyết:** `api-list.md` khai `INB-1` trả dải nhiệt hiệu lực và `suggested_locations[]` |
| G-ERR-1 | ~~Không có reason code cho "vị trí không tồn tại / đang đóng / là khu cách ly".~~ **Đã giải quyết:** `BR_LOCATION_INVALID` / M_38 trong `error-codes.md` |

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | FR-REC-03 yêu cầu nhận / từ chối / giữ **theo số lượng + mã lý do**. Phase 1 có cần tách một dòng thành nhiều phần (vd. 28 nhận, 2 từ chối) không? Nếu có cần danh mục mã lý do | D, E, `INB-2` | Khách (qua BrSE) | 2026-12-18 | open |
| Q2 | Hàng 消費期限 đã quá hạn (hoặc còn quá ít ngày) lúc nhập có phải từ chối / cách ly không? RFP không nêu quy tắc ở khâu nhập | D-5, quyết định | Khách | 2026-12-18 | open |
| Q3 | Giới hạn trên của hạn dùng (đề xuất ngày sản xuất + 5 năm) để chặn nhập nhầm năm có phù hợp mọi SKU không? | D-5 | Khách / BrSE | 2026-12-18 | open |
| Q4 | Ảnh có bắt buộc khi từ chối (bằng chứng khiếu nại NCC) hoặc khi cách ly không? Bản này để không bắt buộc | D-12 | Khách | 2026-12-18 | open |
| Q5 | RFP FR-REC-05 ghi "lỗi nhiệt / **truy xuất** → chuyển cách ly", còn function list B3 ghi "thiếu → chặn". Bản này theo B3 + error-codes (chặn, `M_32` / `M_33`) | D-10, D-11 | BrSE xác nhận với khách | 2026-12-18 | open |
| Q6 | Mã lô kho: dùng nhãn in sẵn có mã do hệ thống cấp, hay nhân viên tự đặt theo mẫu gợi ý? | D-1 | Khách | 2026-12-18 | open |
| Q7 | Khi lô vào cách ly lúc nhập, có cần gửi mail cho QA ngay (như cảnh báo nhiệt E4) không? | E-2 | Khách | 2026-12-18 | open |
