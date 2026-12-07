---
id: SPEC-INV-002
title: Chi tiết lô
type: ui
screen_id: LOT_DETAIL
feature: inventory
feature_id: INV
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-INV-001, SPEC-INV-003, SPEC-INV-004, SPEC-OUT-001]
---

# LOT_DETAIL — Chi tiết lô

> Biểu mẫu: **BM-2-901-51 v2.1** — Screen Specification · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add New | Khởi tạo từ function list C1, C4, E6 (một bước) và màn `/inventory/[lotId]` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Layout

**Design:** [Wireframe LOT_DETAIL — Desktop 1440](../../_common/wireframes/LOT_DETAIL.html)

![LOT_DETAIL layout](./assets/LOT_DETAIL_layout.png)

![LOT_DETAIL annotated](./assets/LOT_DETAIL_annotated.png)

> - Ví dụ trên ảnh: lô `LOT-AMB001-A` (gạo, làn truy xuất 米) đã phân bổ 40 cho `ORD-1002` rồi bị QA cách ly do cảnh báo nhiệt khu A — đúng kịch bản test SQL "dispatch refuses a lot quarantined after allocation" của prototype. Khung "Biến thể khi SKU làn bò" minh hoạ C-3 cho lô `LOT-CHI001-A`.
> - Hộp thoại xác nhận đổi trạng thái (section G) mô tả ngay trong file này. Ảnh vẽ ca **Huỷ lô** đang có phân bổ mở; ca Cách ly / Giải phóng cùng bố cục, khác tiêu đề, G-2 và G-4.

---

## 3. Description

Màn xem một lô: thông tin lô, truy xuất nguồn gốc một bước trước (nhà cung cấp, kiểm hàng nhập, nguồn gốc gạo / mã cá thể bò) và một bước sau (đơn đang giữ phân bổ, khách đã nhận), cùng **lịch sử sự kiện bất biến** của lô (nhận hàng, phân bổ, xuất, đổi trạng thái).

QA và WM thực hiện chuyển trạng thái lô tại đây (C4): **Cách ly** (QA, WM), **Giải phóng** và **Huỷ lô** (chỉ QA). Mọi chuyển trạng thái bắt buộc nhập lý do và được ghi vào `lot_events`; xử lý phía máy chủ ở [`CHANGE_LOT_STATUS_TECH.md`](../technical-design/CHANGE_LOT_STATUS_TECH.md).

Vào từ `INVENTORY_LIST` (bấm mã lô), từ màn phân bổ / kiểm xuất (bấm mã lô). Quay lại bằng A-1.

---

## 4. View

**Đánh ID:** section là chữ (`A`, `B`, `C`…), item trong section là số (`1.0`, `2.0`…). Ba bảng dưới đây và mục 5 trỏ tới item bằng `{section}-{số}` — ví dụ `A-2`.

### 4.1 Danh sách item

| ID | Item Name | Item Type | Required | Note |
|---|---|---|---|---|
| **A** | **Đầu trang** | | | |
| 1.0 | Liên kết "← Tồn kho" | Button | - | Về `INVENTORY_LIST` giữ bộ lọc cũ (history back nếu đến từ đó) |
| 2.0 | Tiêu đề "Lô {lot_id}" | Label | - | |
| 3.0 | Nhãn trạng thái lô | Label | - | Khả dụng / Cách ly / Đã huỷ theo `common-spec.md` §3 |
| 4.0 | Nhãn dải nhiệt | Label | - | Dải của SKU |
| **B** | **Thông tin lô** | | | |
| 1.0 | Sản phẩm | Label | - | `sku_id` + tên VI (tên JA trong ngoặc) |
| 2.0 | Nhà cung cấp | Label | - | Mã + tên NCC · lô NCC |
| 3.0 | Ngày sản xuất | Label | - | `YYYY-MM-DD` |
| 4.0 | Hạn dùng | Label | - | Ngày + nhãn loại hạn `賞味期限 · hạn ngon nhất` / `消費期限 · hạn an toàn` |
| 5.0 | Còn lại | Label | - | `expiry_date − hôm nay` ngày; ≤ 7 tô đỏ (cùng ngưỡng `INVENTORY_LIST`) |
| 6.0 | Tồn khả dụng / nhận | Label | - | Kèm chú thích "đã giao x · đang phân bổ y" |
| 7.0 | Vị trí | Label | - | `location_code` (khu, dải của vị trí) |
| 8.0 | Ngày nhận | Label | - | `received_at` `YYYY-MM-DD HH:mm` |
| 9.0 | Phiên bản dải nhiệt | Label | - | `band_version_id` đã dùng khi nhận: mã dải, version, ngưỡng, ngày hiệu lực (A4) |
| **C** | **Truy xuất nguồn gốc** | | | |
| 1.0 | Làn truy xuất | Label | - | `米 gạo` · `牛 bò` · `nội bộ` |
| 2.0 | Nguồn gốc gạo | Label | - | Chỉ hiện khi làn gạo |
| 3.0 | Mã cá thể bò (個体識別番号) | Label | - | Chỉ hiện khi làn bò; 10 chữ số |
| 4.0 | Kiểm hàng nhập | Label | - | Thời điểm, nhiệt đo, bao bì, quyết định, người kiểm |
| **D** | **Phân bổ mở và lịch sử giao** | | | |
| 1.0 | Bảng "Phân bổ đang giữ" | Label | - | Đơn (liên kết `ORDER_ALLOCATION`), khách, ngày giao, SL, trạng thái đơn. Rỗng → "Không có phân bổ mở" |
| 2.0 | Bảng "Khách đã nhận lô này" | Label | - | Thời điểm hoàn tất giao, khách, đơn, SL, hạn ghi nhận. Rỗng → "Chưa giao cho khách nào" |
| 3.0 | Cảnh báo "cách ly nhưng còn phân bổ mở" | Label | - | Khung cam; chỉ hiện khi A-3 = Cách ly và D-1 có dòng |
| **E** | **Lịch sử sự kiện** | | | |
| 1.0 | Dòng sự kiện | Label | - | Mới nhất trên cùng: thời điểm · loại · (từ → đến) · SL · đơn · lý do · người làm. Sự kiện đổi trạng thái tô điểm cam |
| 2.0 | Trạng thái không có sự kiện | Label | - | "Lô chưa có sự kiện nào ngoài lúc nhận hàng." |
| **F** | **Thao tác trạng thái** | | | |
| 1.0 | Nút "Cách ly" | Button | - | Bật khi lô `available` và vai trò QA hoặc WM |
| 2.0 | Nút "Giải phóng" | Button | - | Chỉ hiện khi lô `quarantine` và vai trò QA |
| 3.0 | Nút "Huỷ lô" | Button | - | Kiểu nguy hiểm (viền đỏ); chỉ hiện khi lô `quarantine` và vai trò QA |
| 4.0 | Dòng giải thích quyền | Label | - | Câu ngắn giải thích vì sao nút ẩn / tắt theo vai trò và trạng thái |
| **G** | **Hộp thoại xác nhận đổi trạng thái** | | | |
| 1.0 | Tiêu đề | Label | - | "Cách ly lô {lot}?" / "Giải phóng lô {lot}?" / "Huỷ lô {lot}?" |
| 2.0 | Tóm tắt chuyển trạng thái | Label | - | Nhãn từ → đến + hệ quả (Huỷ: "{qty} sẽ bị loại khỏi tồn. Thao tác không hoàn tác được.") |
| 3.0 | Ô "Lý do" | Text box | Có | Textarea, focus sẵn khi mở |
| 4.0 | Cảnh báo phân bổ mở | Label | - | Chỉ hiện khi D-1 có dòng; nội dung theo loại chuyển (mục 6) |
| 5.0 | Nút xác nhận | Button | - | "Xác nhận cách ly" / "Xác nhận giải phóng" / "Xác nhận huỷ lô" (kiểu nguy hiểm) |
| 6.0 | Nút "Huỷ bỏ" | Button | - | Đóng hộp thoại, không gửi gì; Esc tương đương |
| 7.0 | Vùng lỗi trong hộp thoại | Label | - | Ẩn khi không có lỗi |

> - `Item Type`: `Label` · `Image` · `Text box` · `Button`.
> - `Required`: `Có` · `Không` · `-` (item không nhận nhập liệu).

### 4.2 Validation

| ID | Type | Min | Max | Default | Ghi chú |
|---|---|---|---|---|---|
| G-3 | String | 1 | 500 | *(trống)* | `trim` trước khi kiểm. Rỗng → M_01 ("Lý do") tại G-7, không gọi API. Quá 500 → M_03 ("Lý do", 1, 500). Không chặn ký tự đặc biệt; hiển thị lại luôn escape HTML |

> **Cố ý không validate:** không bắt chọn "mã lý do" chuẩn ở 0.1.0 (hồ sơ sai lệch E7 sẽ cung cấp mã lý do và tệp đính kèm — xem Q2).

### 4.3 Data Mapping

| ID | Data Source | API ID | API URL | Key / Param | Ghi chú |
|---|---|---|---|---|---|
| A-2 … A-4, B-1 … B-9 | API | `INV-2` | `GET /api/v1/lots/{lotId}` | `lot.*`, `lot.sku.*`, `lot.supplier.*`, `lot.band_version.*` | |
| C-1 … C-3 | API | `INV-2` | `GET /api/v1/lots/{lotId}` | `lot.sku.trace_lane`, `lot.rice_origin`, `lot.beef_individual_id` | |
| C-4 | API | `INV-2` | `GET /api/v1/lots/{lotId}` | `inbound_check.*` | Bản ghi `inbound_checks` tạo ra lô |
| D-1, D-3, G-4 | API | `INV-2` | `GET /api/v1/lots/{lotId}` | `open_allocations[]` (`order_id`, `customer`, `requested_date`, `qty`, `order_status`) | Từ `order_line_allocations` của đơn chưa xuất |
| D-2 | API | `INV-2` | `GET /api/v1/lots/{lotId}` | `shipments[]` | Từ `shipment_history` theo `lot_id`, đã loại dòng bị đảo |
| E-1 | API | `INV-2` | `GET /api/v1/lots/{lotId}` | `events[]` (`event_type`, `from_status`, `to_status`, `qty`, `order_id`, `reason`, `actor`, `created_at`) | `lot_events`, sắp mới nhất trước |
| F-1 … F-3 | API | `INV-2` | `GET /api/v1/lots/{lotId}` | `lot.status`, `allowed_transitions[]` | Máy chủ tính sẵn chuyển hợp lệ cho người đang xem — client không tự suy |
| G-3 | API | `INV-3` | `POST /api/v1/lots/{lotId}/status-changes` | `reason` | |
| G-5 | API | `INV-3` | `POST /api/v1/lots/{lotId}/status-changes` | `to_status`, `expected_status` | `expected_status` = A-3 lúc mở hộp thoại, chống ghi đè ([`INV_3_API.md`](../../system-design/api-design/inventory/INV_3_API.md)) |

> - `API ID` / `API URL` tra ở [`_common/api-list.md`](../../_common/api-list.md). `INV-2` là API đọc, không có BM-52 riêng; các khoá trên là hợp đồng tối thiểu màn hình cần.

---

## 5. Event

| ID | Given (Pre-condition) | When (Trigger/Action) | Then (Result) | Note |
|---|---|---|---|---|
| **Initializing Process（初期処理）** | | | | |
| - | Vai trò WM, WS, QA, AUD | Mở `/inventory/{lotId}` | 1. Skeleton theo bố cục 2 cột<br>2. Gọi `INV-2`<br>3. Hiện A–E; hiện F-1 … F-3 theo `allowed_transitions`<br>4. D-3 hiện nếu lô cách ly và có phân bổ mở | |
| - | `INV-2` trả 404 | Mở màn hình | Thay nội dung bằng M_06 và liên kết về `INVENTORY_LIST` | Mã lô sai hoặc không có quyền xem |
| **Standard Process（通常処理）** | | | | |
| F-1 | Lô `available`, vai trò QA/WM | Bấm "Cách ly" | Mở hộp thoại G (tiêu đề cách ly). Có phân bổ mở → G-4: "Lô đang phân bổ cho {đơn} ({qty}). Phân bổ được giữ nguyên nhưng kiểm xuất sẽ bị chặn (M_24) tới khi QA giải phóng." | |
| F-2 | Lô `quarantine`, vai trò QA | Bấm "Giải phóng" | Mở hộp thoại G (tiêu đề giải phóng). Có phân bổ mở → G-4: "Sau khi giải phóng, các đơn {đơn} kiểm xuất lại bình thường." | |
| F-3 | Lô `quarantine`, vai trò QA | Bấm "Huỷ lô" | Mở hộp thoại G (tiêu đề huỷ, nút G-5 kiểu nguy hiểm). Có phân bổ mở → G-4: "Huỷ lô sẽ trả {qty} về cho đơn {đơn}; đơn quay lại "Chờ phân bổ"." | |
| G-5 | G-3 hợp lệ | Bấm nút xác nhận | 1. Khoá G-5, G-6, hiện spinner<br>2. Gọi `INV-3` (`to_status`, `reason`, `expected_status`)<br>3. 200 → đóng hộp thoại, toast M_10, gọi lại `INV-2` (A-3, B-6, D, E cập nhật)<br>4. Response có `released_allocations[]` → toast thêm dòng "Đã trả phân bổ: {đơn} ({qty})" | |
| G-6 | - | Bấm "Huỷ bỏ" / Esc / bấm ra ngoài | Đóng hộp thoại, giữ nguyên nội dung G-3 cho lần mở tiếp trong cùng phiên màn hình | |
| D-1 | - | Bấm mã đơn | Mở `ORDER_ALLOCATION` của đơn (vai trò WM); vai trò khác chỉ thấy chữ, không liên kết | |
| **Error Handling（エラー制御）** | | | | |
| G-3 | G-3 rỗng sau `trim` | Bấm nút xác nhận | G-7 hiện M_01 ("Lý do"), viền đỏ G-3, không gọi API | |
| G-3 | G-3 > 500 ký tự | Gõ / dán | G-7 hiện M_03 ("Lý do", 1, 500); G-5 tắt | |
| G-5 | Đang gọi `INV-3` | 409 `BLOCKED` `BR_INVALID_STATUS_TRANSITION` | G-7 hiện M_34 (`{from}`, `{to}` từ `details`), mở khoá G-6; đồng thời gọi lại `INV-2` để làm mới nút F | Ví dụ: lô đã huỷ |
| G-5 | Đang gọi `INV-3` | 409 `STALE` | Đóng hộp thoại G, hiện dialog M_07 theo `common-spec.md`; "Tải lại" gọi `INV-2` | Người khác vừa đổi trạng thái lô |
| G-5 | Đang gọi `INV-3` | 403 `FORBIDDEN` | Đóng hộp thoại, toast M_05, gọi lại `INV-2` để ẩn nút không còn quyền | Ví dụ: vai trò đã bị đổi |
| G-5 | Đang gọi `INV-3` | 400 `INVALID` | G-7 hiện M_01 / M_03 theo `details.field` | |

> - Mã message tra ở [`_common/error-codes.md`](../../_common/error-codes.md).
> - 401 / 5xx / mất mạng theo [`_common/common-spec.md`](../../_common/common-spec.md).

---

## 6. Other Notes

**Phân quyền hiển thị**

| Vai trò | Vào màn hình | F-1 Cách ly | F-2 Giải phóng | F-3 Huỷ lô | Ghi chú |
|---|---|---|---|---|---|
| QA | Có | Khi lô `available` | Khi lô `quarantine` | Khi lô `quarantine` | |
| WM | Có | Khi lô `available` | Ẩn | Ẩn | F-4: "Chỉ QA được giải phóng / huỷ lô cách ly." |
| WS | Có | Ẩn | Ẩn | Ẩn | role-list: WS không tự giải phóng hàng cách ly. Cách ly lúc nhận hàng do `RECEIVE_INBOUND` tự làm, không qua màn này |
| AUD | Có (chỉ đọc) | Ẩn | Ẩn | Ẩn | AUD không sửa dữ liệu |
| ADM, DSP, DRV, CS | Không | — | — | — | 403 theo `common-spec.md` |

Ẩn nút chỉ là tiện dụng; máy chủ kiểm lại vai trò và chuyển hợp lệ ở `INV-3` (NFR-SEC-02).

**Chuyển trạng thái hợp lệ (C4, FR-INV-05)**

| Từ \ Đến | `available` | `quarantine` | `scrapped` |
|---|---|---|---|
| `available` | — | QA, WM | ✕ (phải cách ly trước) |
| `quarantine` | QA | — | QA |
| `scrapped` | ✕ | ✕ | — (trạng thái cuối) |

**Lô cách ly đang có phân bổ** — quyết định của bộ spec (chi tiết ở `CHANGE_LOT_STATUS_TECH.md` §5):

| Chuyển | Phân bổ mở của lô |
|---|---|
| `available → quarantine` | **Giữ nguyên**. Kiểm xuất (`OUT-4`) chặn với `BR_LOT_NOT_AVAILABLE` / M_24, như prototype đã chứng minh |
| `quarantine → available` | Giữ nguyên, kiểm xuất lại bình thường |
| `quarantine → scrapped` | **Trả phân bổ** trong cùng giao dịch: đánh dấu giải phóng (`released_at`) các dòng `order_line_allocations` của đơn chưa xuất (ghi `lot_events` `allocation_released`), đơn `allocated` quay về `created` để WM phân bổ phần thiếu |

**Quy tắc liên quan**

| Mã | Nội dung | Ảnh hưởng |
|---|---|---|
| C4 | Chỉ chuyển trạng thái hợp lệ; lịch sử bất biến; lô cách ly không phân bổ, không picking | Section F, G, E |
| `spec-conventions.md` §2 | WS không giải phóng hàng cách ly; AUD không sửa | Bảng phân quyền |
| `spec-conventions.md` §5 | `lot_events`, `shipment_history` chỉ ghi thêm | Section E, D-2 không có thao tác sửa / xoá |
| DR-HIST-01 | Lịch sử giao bất biến, sửa bằng sự kiện đảo | D-2 ẩn dòng đã bị đảo và dòng đảo; chỉ hiện kết quả hiệu lực |
| BR-TRACE-01 / 02, DR-LOT-01 | Nguồn gốc gạo, mã cá thể bò 10 chữ số | C-2, C-3 (chỉ đọc; nhập ở `INBOUND_CHECK`) |
| A4 / BR-TEMP-01 | Giao dịch giữ phiên bản dải nhiệt đã dùng | B-9 |

**Ranh giới**

- Truy xuất ở đây chỉ **một bước** trước / sau. Truy xuất nhiều bước, ca thu hồi (E6, E9) không thuộc màn này.
- Màn hình không chỉnh số lượng, vị trí (C2 — ngoài phạm vi LAB-4).

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | Khi QA cách ly lô đang được phân bổ, có muốn **tự trả phân bổ ngay** (để WM phân bổ lô khác kịp giờ xe) thay vì giữ và chặn ở kiểm xuất? Bản này giữ phân bổ vì cách ly thường tạm thời | F-1, G-4, `CHANGE_LOT_STATUS` | BrSE → khách (QA Yuki) | 2026-12-13 | open |
| Q2 | Giải phóng / huỷ có bắt buộc gắn hồ sơ sai lệch (E7, mã lý do, tệp) từ phase 1 không? Prototype và bản này chỉ bắt buộc lý do dạng chữ | G-3 | BrSE | 2026-12-13 | open |
