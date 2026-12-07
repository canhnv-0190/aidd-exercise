---
id: SPEC-TMP-001
title: Hàng đợi cảnh báo nhiệt và import CSV datalogger
type: ui
screen_id: ALARM_QUEUE
feature: temperature
feature_id: TMP
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-TMP-002, SPEC-TMP-003, SPEC-TMP-004, E1, E2, E4, E7, IF-LOG-01, IF-MAIL-01]
---

# ALARM_QUEUE — Hàng đợi cảnh báo nhiệt và import CSV datalogger

> Biểu mẫu: **BM-2-901-51 v2.1** — Screen Specification · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add New | Khởi tạo từ function list E1, E4, RFP FR-TEMP-01..03, prototype LAB-2 `alarms/page.tsx`, `logger-csv-upload.tsx` | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Layout

**Design:** [ALARM_QUEUE — wireframe desktop 1440px](../../_common/wireframes/ALARM_QUEUE.html) (mở `?clean` để ẩn huy hiệu)

![ALARM_QUEUE layout](./assets/ALARM_QUEUE_layout.png)

![ALARM_QUEUE annotated](./assets/ALARM_QUEUE_annotated.png)

> - Ảnh chụp tự động từ wireframe HTML (Chrome headless, `WF_HEIGHT=1540`).
> - Section A vẽ cùng lúc hai trạng thái kết quả (M_37 và M_36) để reviewer thấy cả hai; trên màn hình thật chỉ hiện một.
> - Section D là modal review, mô tả ngay trong file này.

---

## 3. Description

Màn hình web của **QA** (và WM chỉ xem) để:

1. **Import file CSV datalogger** (E1, IF-LOG-01 — upload theo ca / ngày, không kết nối live). File lưu S3, hash SHA-256 chống import trùng; phân tích dòng và đánh giá ngưỡng chạy nền (BullMQ worker), chi tiết: [`IMPORT_LOGGER_FILE_TECH.md`](../technical-design/IMPORT_LOGGER_FILE_TECH.md).
2. **Theo dõi hàng đợi cảnh báo** (E4): mỗi cảnh báo là một chuỗi bản ghi ngoài dải liên tiếp của một logger (first / last / peak / số bản ghi). Hạn review lần đầu = lúc import xong + 15 phút; quá hạn → nhãn đỏ "QUÁ HẠN" và hệ thống đã gửi mail qua mail relay (một lần).
3. **Review cảnh báo** (modal D): chọn quyết định `NO_IMPACT` · `QUARANTINE_LOTS` · `DEVIATION_CASE`, ghi chú bắt buộc. Review xong cảnh báo chuyển `reviewed`, ra khỏi danh sách "Đang mở".

Đi tới: sau review `QUARANTINE_LOTS` → mở `INVENTORY_LIST` lọc theo khu của logger để QA cách ly từng lô (`INV-3`). `DEVIATION_CASE` (E7) chưa có màn hình trong bộ spec này — chỉ ghi quyết định (mục 6, Q3).

---

## 4. View

**Đánh ID:** section là chữ (`A`, `B`, `C`…), item trong section là số (`1.0`, `2.0`…). Ba bảng dưới đây và mục 5 trỏ tới item bằng `{section}-{số}` — ví dụ `C-9`.

### 4.1 Danh sách item

| ID | Item Name | Item Type | Required | Note |
|---|---|---|---|---|
| **A** | **Import CSV datalogger** | | | Chỉ hiện với QA, WM |
| 1.0 | Ô chọn file CSV | Text box | Có | `input type=file accept=".csv,text/csv"`; nhãn ghi định dạng `device_id, recorded_at, value_c · UTF-8 · ≤ 10 MB` |
| 2.0 | Liên kết file mẫu | Label | - | 2 liên kết tải: `logger-chilled-excursion.csv` (vượt nhiệt khu lạnh), `logger-frozen-normal-with-bad-rows.csv` (khu đông bình thường + dòng lỗi) |
| 3.0 | Nút "Import CSV" | Button | - | Disabled khi chưa chọn file hoặc đang gửi |
| 4.0 | Khung kết quả import | Label | - | Ẩn tới khi có kết quả. M_37 + số cảnh báo tạo; nếu có dòng loại: danh sách "Dòng {n}: {lý do}" (tối đa 20 dòng đầu, kèm "và k dòng khác") |
| 5.0 | Khung lỗi file trùng | Label | - | Khung đỏ `DUPLICATE` + M_36 với thời điểm import lần trước |
| 6.0 | Trạng thái đang xử lý nền | Label | - | Hiện khi API trả `202` (file lớn chưa xử lý xong trong thời gian chờ) |
| **B** | **Bộ lọc và tóm tắt** | | | |
| 1.0 | Bộ lọc trạng thái | Button | - | 3 chip: "Đang mở" (mặc định) · "Đã review" · "Tất cả"; chip hiện số lượng |
| 2.0 | Ô "Chỉ quá hạn" | Text box | Không | Checkbox |
| 3.0 | Thẻ tóm tắt | Label | - | "Mở n · Quá hạn m" (m tô đỏ khi > 0) |
| 4.0 | Tự làm mới + liên kết "Làm mới" | Label | - | Tự gọi lại danh sách mỗi 60 giây khi tab đang hiển thị |
| **C** | **Bảng cảnh báo** | | | Sắp xếp: quá hạn trước, rồi `review_due_at` tăng dần |
| 1.0 | Cột Thiết bị | Label | - | `device_id` |
| 2.0 | Cột Khu | Label | - | `zone` của logger |
| 3.0 | Cột Dải | Label | - | Nhãn màu + chữ + khoảng nhiệt (vd. "冷蔵 mát 0–5°C") |
| 4.0 | Cột Bắt đầu (first) | Label | - | `first_at`, `YYYY-MM-DD HH:mm` JST |
| 5.0 | Cột Kết thúc (last) | Label | - | `last_at` |
| 6.0 | Cột Đỉnh (peak) | Label | - | `peak_c`, 1 chữ số thập phân, tô đỏ |
| 7.0 | Cột Số bản ghi | Label | - | `reading_count` |
| 8.0 | Cột Thời lượng | Label | - | `last_at − first_at` (phút); 1 bản ghi = "0 phút" |
| 9.0 | Cột Hạn review | Label | - | `review_due_at` |
| 10.0 | Cột Trạng thái | Label | - | `Mở · còn n phút` · nhãn đỏ `QUÁ HẠN` (+ "đã gửi mail {overdue_notified_at}" nếu có) · `Đã review` (+ quyết định, người, giờ) |
| 11.0 | Nút "Review" (từng dòng) | Button | - | Chỉ QA, chỉ dòng `open` |
| 12.0 | Phân trang | Label | - | 50 dòng / trang, phân trang phía client |
| **D** | **Modal review cảnh báo** | | | |
| 1.0 | Tóm tắt cảnh báo | Label | - | Dải + khoảng nhiệt, đỉnh, bắt đầu, kết thúc, số bản ghi, hạn review (đỏ nếu quá hạn), tên file nguồn, bản ngưỡng |
| 2.0 | Quyết định | Text box | Có | Radio 3 lựa chọn: `NO_IMPACT` "Không ảnh hưởng" · `QUARANTINE_LOTS` "Cách ly lô trong khu" · `DEVIATION_CASE` "Mở hồ sơ sai lệch"; mỗi lựa chọn có dòng giải thích |
| 3.0 | Ghi chú | Text box | Có | Textarea, đếm ký tự |
| 4.0 | Nút "Huỷ" | Button | - | Đóng modal, không lưu |
| 5.0 | Nút "Lưu review" | Button | - | |
| 6.0 | Vùng lỗi của modal | Label | - | Lỗi validate dưới ô; lỗi API ở đầu modal |

> - `Item Type`: `Label` · `Image` · `Text box` · `Button`.
> - `Required`: `Có` · `Không` · `-` (item không nhận nhập liệu).

### 4.2 Validation

| ID | Type | Min | Max | Default | Ghi chú |
|---|---|---|---|---|---|
| A-1 | File | 1 byte | 10 MB | *(trống)* | Đuôi `.csv`. Chưa chọn → M_01 (`{field}` = "File CSV"); quá 10 MB → M_03; sai đuôi → M_02. Nội dung (tiêu đề, từng dòng) chỉ máy chủ kiểm |
| B-2 | Boolean | — | — | `false` | |
| D-2 | Enum | — | — | *(chưa chọn)* | Bắt buộc. Chưa chọn → M_01 (`{field}` = "Quyết định") |
| D-3 | String | 1 | 1000 | *(trống)* | `trim`. Rỗng → M_01 (`{field}` = "Ghi chú"); > 1000 → M_03 |

> **Cố ý KHÔNG validate ở client:** tiêu đề CSV, định dạng thời điểm, thiết bị có đăng ký, giá trị nhiệt — logic phân tích chỉ có một nơi (worker), client kiểm thêm sẽ thành hai nguồn quy tắc.

### 4.3 Data Mapping

| ID | Data Source | API ID | API URL | Key / Param | Ghi chú |
|---|---|---|---|---|---|
| A-1 | API | `TMP-1` | `POST /api/v1/logger-uploads` | multipart `file` | Hợp đồng: [`TMP_1_API.md`](../../system-design/api-design/temperature/TMP_1_API.md) |
| A-4 | API | `TMP-1` | (như trên) | response `201`: `rows_total`, `rows_accepted`, `rows_rejected`, `rejected_rows[]`, `alarms_created` | `{rows}` = `rows_accepted`, `{rejected}` = `rows_rejected` |
| A-5 | API | `TMP-1` | (như trên) | `409 DUPLICATE`: `details.uploaded_at` | `{uploaded_at}` của M_36 |
| A-6 | API | `TMP-1` | (như trên) | response `202`: `upload_id`, `status` | |
| A-4, A-6 | API | `TMP-4` | `GET /api/v1/logger-uploads/{uploadId}` | `uploadId` từ response `202` | Trạng thái job + danh sách dòng bị loại |
| A-2 | — | — | — | — | Tệp tĩnh `/samples/*.csv` của frontend |
| B-1, B-2, C-1 … C-10 | API | `TMP-2` | `GET /api/v1/alarms?status=&overdue=` | `status` = `open` · `reviewed` · *(bỏ trống)*; `overdue` = `true` khi B-2 bật | Trường dùng: `id`, `device_id`, `zone`, `band`, `band_min_c`, `band_max_c`, `first_at`, `last_at`, `peak_c`, `reading_count`, `review_due_at`, `is_overdue`, `overdue_notified_at`, `status`, `file_name`, `band_version_id`, `last_review` |
| B-3 | API | `TMP-2` | (như trên) | `summary.open`, `summary.overdue` | ⚠ Cần `TMP-2` trả kèm `summary` — mục 6, Q2 |
| D-2 | API | `TMP-3` | `POST /api/v1/alarms/{alarmId}/reviews` | `decision` | Hợp đồng: [`TMP_3_API.md`](../../system-design/api-design/temperature/TMP_3_API.md) |
| D-3 | API | `TMP-3` | (như trên) | `note` | Gửi bản đã `trim` |
| D-5 | API | `TMP-3` | (như trên) | path `alarmId` | |

> - `API ID` / `API URL` tra ở [`_common/api-list.md`](../../_common/api-list.md).

---

## 5. Event

| ID | Given (Pre-condition) | When (Trigger/Action) | Then (Result) | Note |
|---|---|---|---|---|
| **Initializing Process（初期処理）** | | | | |
| - | Vai trò QA hoặc WM | Mở `/alarms` | 1. Gọi `TMP-2` với `status=open`<br>2. Hiển thị bảng C theo thứ tự quá hạn trước<br>3. Bật hẹn giờ làm mới 60 giây | |
| - | Không có cảnh báo khớp bộ lọc | Tải xong | Trạng thái rỗng "Không có cảnh báo mở" (hoặc "… quá hạn" khi B-2 bật) | |
| - | Vai trò WM | Mở màn hình | Ẩn cột C-11; section A vẫn hiện (WM được import) | |
| **Standard Process（通常処理）** | | | | |
| A-1 | - | Chọn file | Kiểm đuôi / dung lượng (4.2); hợp lệ → bật A-3; ẩn A-4, A-5 cũ | |
| A-3 | Đã chọn file hợp lệ | Bấm "Import CSV" | 1. Disable A-3, spinner<br>2. Gọi `TMP-1` (multipart)<br>3. `201` → hiện A-4 với M_37 + "Tạo {alarms_created} cảnh báo" + danh sách dòng bị loại; gọi lại `TMP-2`<br>4. `202` → hiện A-6; gọi `TMP-4` lại định kỳ tới khi `status` = `done` / `failed` (chu kỳ do Tech Lead chốt), rồi hiện A-4 như ca `201` và gọi lại `TMP-2` | Khung A-4 dạng cảnh báo (vàng) khi `rows_rejected > 0`, dạng thành công khi = 0 |
| B-1 | - | Chọn chip trạng thái | Gọi `TMP-2` với `status` tương ứng; giữ B-2 | |
| B-2 | - | Bật / tắt "Chỉ quá hạn" | Gọi `TMP-2` với `overdue=true` / bỏ tham số | |
| B-4 | Tab đang hiển thị | Mỗi 60 giây hoặc bấm "Làm mới" | Gọi lại `TMP-2` với bộ lọc hiện tại; cột C-10 "còn n phút" tính lại theo giờ máy chủ trả | Tab ẩn → dừng hẹn giờ |
| C-11 | Vai trò QA, dòng `open` | Bấm "Review" | Mở modal D, D-1 từ dữ liệu dòng; D-2 chưa chọn; D-3 trống; focus D-2 | |
| D-4 | Modal mở | Bấm "Huỷ" hoặc Esc | Đóng modal, không gọi API | Có nhập dở → M_11 (`{action}` = "bỏ nội dung review") |
| D-5 | D-2 đã chọn, D-3 hợp lệ | Bấm "Lưu review" | 1. Disable D-5, spinner<br>2. Gọi `TMP-3`<br>3. `201` → đóng modal, toast M_10, gọi lại `TMP-2`<br>4. Nếu `decision = QUARANTINE_LOTS` → toast kèm liên kết "Mở Tồn kho khu {zone}" sang `INVENTORY_LIST` (`location` = khu) | |
| **Error Handling（エラー制御）** | | | | |
| A-3 | Đang gọi `TMP-1` | `409 DUPLICATE` | Hiện A-5: M_36 với `{uploaded_at}`; không gọi lại `TMP-2` | Đã chứng minh ở prototype: cùng hash bị từ chối, không tạo bản ghi |
| A-3 | Đang gọi `TMP-1` | `400 INVALID` (tiêu đề sai, file rỗng, không phải UTF-8, quá 10 MB) | Hiện dưới A-1: M_02 / M_03 theo `message_id`; `details.expected_header` nếu có | |
| A-3 | Đang gọi `TMP-1` | `201` với `rows_rejected = rows_total` | A-4 dạng cảnh báo: M_37 (0 bản ghi) + danh sách lý do | File vẫn được ghi nhận (hash đã lưu) — import lại cùng file sẽ bị M_36 |
| D-5 | Đang gọi `TMP-3` | `400 INVALID` | Hiện M_01 / M_02 / M_03 tại D-2 / D-3 theo `details.field` | |
| D-5 | Đang gọi `TMP-3` | `409 STALE` (người khác đã review) | Đóng modal, dialog M_07 (chung), gọi lại `TMP-2` | |
| D-5 | Đang gọi `TMP-3` | `403` (vai trò đổi trong phiên) | Toast M_05 (chung), đóng modal | |
| D-5 | Đang gọi `TMP-3` | `404` | Hiện M_06 ở D-6, gọi lại `TMP-2` | |

> - Mã message tra ở [`_common/error-codes.md`](../../_common/error-codes.md). Sự kiện chung (401, 5xx, mạng, skeleton, chống bấm 2 lần) ở [`_common/common-spec.md`](../../_common/common-spec.md).

---

## 6. Other Notes

**Hiển thị theo vai trò**

| Vai trò | Vào màn hình | Section A (import) | Bảng C | Nút C-11 / modal D | Ghi chú |
|---|---|---|---|---|---|
| QA | Có | Có | Có | Có | Người review duy nhất (`TMP-3` chỉ QA) |
| WM | Có | Có | Có | Ẩn | `TMP-1`, `TMP-2` cho QA, WM |
| WS, DSP, DRV, CS, AUD, ADM | Không — trang 403 (M_05) | — | — | — | Dashboard (`DASH-1`) cho WS/DSP thấy số cảnh báo mở / quá hạn |

**Quy tắc nghiệp vụ chi phối**

| Quy tắc | Ảnh hưởng tới màn hình | Nguồn |
|---|---|---|
| Bản ghi ngoài dải liên tiếp của cùng logger gộp thành 1 cảnh báo (first / last / peak / count); bản ghi trong dải kế tiếp đóng chuỗi | C-4 … C-8 | `spec-conventions.md` §3 (E4); `IMPORT_LOGGER_FILE_TECH.md` §4.4 |
| Hạn review lần đầu = lúc import xong (`processed_at`) + 15 phút; quá hạn → đánh dấu, gửi mail relay | C-9, C-10, B-3 | `spec-conventions.md` §3; IF-MAIL-01 |
| Đánh giá theo bản ngưỡng có hiệu lực tại thời điểm đo; biên tính là trong dải | C-3, D-1 | `spec-conventions.md` §3 |
| File trùng hash SHA-256 → từ chối, không tạo bản ghi | A-5 | `spec-conventions.md` §3; FR-TEMP-01 |
| Lỗi định dạng từ chối theo số dòng, không bỏ âm thầm | A-4 | E1 |
| `alarm_reviews` chỉ ghi thêm; QA không xoá sự kiện | D-5 | `spec-conventions.md` §5; role-list |

**Tiền đề**

- Logger đã đăng ký ở E2 (`logger_devices`: dải, khu, múi giờ, hiệu lực). File chứa logger chưa đăng ký → dòng đó bị loại, không chặn cả file.
- File upload sau ca thường có `first_at` cách hiện tại nhiều giờ. Vì vậy hạn review tính từ lúc import xong, không từ `first_at` (nếu không mọi cảnh báo quá hạn ngay khi tạo) — xem Q1.
- Giờ hiển thị luôn JST; worker lưu `timestamptz` (UTC).

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | Vì nhập CSV theo ca, hầu hết cảnh báo sẽ quá hạn ngay khi import và mail đi ngay. **Chốt tạm:** hạn review = lúc import xong + 15 phút (như prototype LAB-2), `spec-conventions.md` §3 đã sửa theo. Khách xác nhận cách hiểu E4 | C-9, C-10, mail | BrSE → khách | 2026-12-13 | chốt tạm |
| Q2 | `TMP-2` cần trả `summary {open, overdue}` và các trường ở 4.3 (zone, khoảng dải, tên file, review gần nhất) — cập nhật mô tả `TMP-2` trong `api-list.md` → **Đã giải quyết:** `api-list.md` đã mô tả `TMP-2` trả `summary`, zone, khoảng dải, tên file, review gần nhất | B-3, C | Tech Lead | 2026-12-13 | resolved |
| Q3 | `DEVIATION_CASE` (E7) chưa có màn hình / API trong bộ spec LAB-4 — chỉ ghi quyết định. Có cần tạo hồ sơ sai lệch tự động không? | D-2 | BrSE | 2026-12-13 | open |
| Q4 | Chưa có API đọc trạng thái một lần upload (cho ca `202`); màn hình chỉ biết khi cảnh báo xuất hiện ở `TMP-2`, không thấy danh sách dòng bị loại. Đề xuất bổ sung `GET /api/v1/logger-uploads/{id}` vào `api-list.md` → **Đã giải quyết:** `TMP-4` `GET /api/v1/logger-uploads/{uploadId}` | A-6 | Tech Lead | 2026-12-13 | resolved |
| Q5 | File logger của khách là UTF-8 hay Shift_JIS? Bản này chỉ nhận UTF-8 (có/không BOM) | A-1 | BrSE → khách (qa.md #4) | 2026-12-13 | open |
