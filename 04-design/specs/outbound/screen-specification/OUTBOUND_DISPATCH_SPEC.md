---
id: SPEC-OUT-005
title: Kiểm xuất trên máy cầm tay (出荷検品)
type: ui
screen_id: OUTBOUND_DISPATCH
feature: outbound
feature_id: OUT
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-OUT-006, SPEC-OUT-007, D6, FR-OUT-04, FR-OUT-05, BR-TEMP-02]
---

# OUTBOUND_DISPATCH — Kiểm xuất trên máy cầm tay (出荷検品)

> Biểu mẫu: **BM-2-901-51 v2.1** — Screen Specification · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add New | Khởi tạo từ function list D6, RFP FR-OUT-04/05, prototype LAB-2 `outbound/[orderId]` | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Layout

**Design:** [OUTBOUND_DISPATCH — wireframe 5 khung 390px](../../_common/wireframes/OUTBOUND_DISPATCH.html) (mở `?clean` để ẩn huy hiệu)

![OUTBOUND_DISPATCH layout](./assets/OUTBOUND_DISPATCH_layout.png)

![OUTBOUND_DISPATCH annotated](./assets/OUTBOUND_DISPATCH_annotated.png)

> - Ảnh chụp tự động từ wireframe HTML bằng Chrome headless (`_common/wireframes/README.md`), không vẽ tay. Một trang chứa 5 khung điện thoại 390px đặt cạnh nhau = 5 bước của cùng một màn hình (cùng route, đổi bước bằng state client).
> - Khung ②, ③, ⑤ cố ý vẽ ở trạng thái lỗi (quét sai M_27, nhiệt xe ngoài dải M_28, lô cách ly M_24) để reviewer thấy cách hiển thị chặn.

---

## 3. Description

Màn hình cho **nhân viên kho (WS)** — hoặc quản lý kho (WM) thay ca — làm bước kiểm cuối trước khi hàng rời kho (D6, 出荷検品 / 積込検品), trên máy cầm tay dùng chung, khổ 390px, thao tác bằng máy quét mã vạch và găng tay.

Luồng 4 bước trên cùng một route `/outbound/dispatch`:

1. **Chọn đơn** (section A) — đơn đã phân bổ (`allocated`) theo ngày giao; quét phiếu đơn hoặc chạm thẻ đơn.
2. **Quét lô** (section B) — quét **từng lô đã phân bổ** (`order_line_allocations`, một dòng đơn có thể có nhiều lô) và xác nhận số lượng. Khớp/sai hiện ngay trên máy (kiểm tại client từ danh sách phân bổ); máy chủ kiểm lại lần nữa khi xác nhận.
3. **Xe & seal** (section C) — chọn xe, chọn khoang cho **từng dải nhiệt có trong đơn**, nhập nhiệt khoang đo được (có gợi ý dải), nhập số seal. Bấm "Xác nhận xuất kho" → gọi `OUT-4` một lần duy nhất với toàn bộ dữ liệu.
4. **Kết quả** (section D) — `PASSED` (đơn chuyển `dispatched`, lịch sử giao đã ghi) hoặc `BLOCKED` (kèm danh sách lý do; bản ghi kiểm vẫn được lưu để truy vết, đơn giữ `allocated`).

Màn hình **không** tự quyết đạt/chặn: kết quả cuối cùng do máy chủ trả (xử lý chi tiết: [`DISPATCH_ORDER_TECH.md`](../technical-design/DISPATCH_ORDER_TECH.md)). Kiểm ở client chỉ để báo sớm cho người dùng.

Đi tới: bước D "Đơn tiếp theo" → quay lại bước A. Không điều hướng sang màn hình khác (WS không có quyền ở `ORDER_ALLOCATION`, `LOT_DETAIL` thao tác).

---

## 4. View

**Đánh ID:** section là chữ (`A`, `B`, `C`…), item trong section là số (`1.0`, `2.0`…). Ba bảng dưới đây và mục 5 trỏ tới item bằng `{section}-{số}` — ví dụ `B-2`.

### 4.1 Danh sách item

| ID | Item Name | Item Type | Required | Note |
|---|---|---|---|---|
| **A** | **Bước 1 — Chọn đơn** | | | |
| 1.0 | Thanh trên: nút quay lại, tiêu đề "Kiểm xuất (出荷検品)", tên kho | Label | - | Nút quay lại ở bước A = về menu mobile |
| 2.0 | Ô quét / nhập mã đơn | Text box | Không | Tự focus khi mở; nhận chuỗi từ máy quét (kết thúc bằng Enter) hoặc bàn phím |
| 3.0 | Danh sách thẻ đơn đã phân bổ | Label | - | Mỗi thẻ: mã đơn, khách (mã + tên), ngày giao, số dòng, số lô, nhãn dải nhiệt có trong đơn. Chạm thẻ = chọn đơn |
| 4.0 | Bộ lọc ngày giao | Text box | Có | Date picker, mặc định hôm nay (JST) |
| **B** | **Bước 2 — Quét lô** | | | |
| 1.0 | Thẻ thông tin đơn | Label | - | Mã đơn, khách, ngày giao, số dòng, số lô |
| 2.0 | Ô quét mã lô | Text box | Có | Tự focus lại sau mỗi lần quét; chữ mono cỡ 16px |
| 3.0 | Danh sách lô cần quét | Label | - | Một hàng / một `allocation`: mã lô, SKU, vị trí kệ, dải, hạn dùng, trạng thái quét (`Chưa quét` · `✓ Khớp` khung xanh · `✗ Quét sai` khung đỏ) |
| 4.0 | Ô số lượng xác nhận (từng lô) | Text box | Có | Số nguyên; hiện "SL x / y" với y = số lượng phân bổ |
| 5.0 | Khung lỗi quét sai | Label | - | Ẩn khi không lỗi. Khung đỏ, mở đầu `BR_SCAN_MISMATCH` rồi câu M_27 |
| 6.0 | Tiến độ quét | Label | - | "n / N lô đã quét khớp" + thanh tiến độ |
| 7.0 | Nút "Tiếp: Xe & nhiệt độ" | Button | - | Cố định cuối màn hình, cao ≥ 48px. Disabled khi còn lô chưa khớp; nhãn hiện "(còn k lô)" |
| 8.0 | Nút "Xoá lần quét sai" | Button | - | Chỉ hiện khi có hàng `✗ Quét sai`; xoá mã quét + SL của hàng đó |
| **C** | **Bước 3 — Xe, khoang, nhiệt, seal** | | | |
| 1.0 | Chọn xe | Text box | Có | Quét QR dán trên xe hoặc chọn từ danh sách xe đang hoạt động |
| 2.0 | Chọn khoang (mỗi dải nhiệt trong đơn một ô) | Text box | Có | Danh sách khoang của xe đã chọn, hiện kèm dải của khoang; chỉ liệt kê khoang có dải đúng dải hàng |
| 3.0 | Ô nhiệt khoang xe (°C) (mỗi khoang một ô) | Text box | Có | Bàn phím số, cho phép dấu âm, 1 chữ số thập phân |
| 4.0 | Gợi ý dải | Label | - | "Dải 冷蔵: 0.0 – 5.0°C (biên tính là đạt) · bản ngưỡng hiệu lực {ngày}". Lấy theo bản ngưỡng hiệu lực hôm nay |
| 5.0 | Cảnh báo nhiệt ngoài dải (client) | Label | - | Ẩn khi trong dải. Khung đỏ `BR_VEHICLE_TEMP_OUT_OF_BAND` + M_28 |
| 6.0 | Ô số seal | Text box | Có | Quét mã seal hoặc nhập tay |
| 7.0 | Tóm tắt | Label | - | Tổng số lô, tổng số lượng, số khoang |
| 8.0 | Nút "Xác nhận xuất kho" | Button | - | Cố định cuối màn hình, cao ≥ 48px |
| **D** | **Bước 4 — Kết quả** | | | |
| 1.0 | Banner kết quả | Label | - | `PASSED`: khung xanh "✓ ĐẠT — ĐÃ XUẤT KHO". `BLOCKED`: khung đỏ "✗ BỊ CHẶN — KHÔNG ĐƯỢC XUẤT" + "Đơn vẫn ở trạng thái Đã phân bổ" |
| 2.0 | Danh sách lý do chặn | Label | - | Chỉ khi `BLOCKED`. Mỗi lý do một khung đỏ: mã lý do + câu M_xx đã điền tham số |
| 3.0 | Thông tin bản ghi kiểm | Label | - | Mã bản ghi kiểm (mỗi khoang một mã), thời điểm, người kiểm, xe/seal, nhiệt từng khoang |
| 4.0 | Nút "Đơn tiếp theo" (PASSED) / "Về danh sách đơn" (BLOCKED) | Button | - | Về bước A, xoá state của đơn vừa kiểm |
| 5.0 | Hướng dẫn xử lý khi bị chặn | Label | - | Theo lý do: lô cách ly → báo WM phân bổ lại; nhiệt xe → hạ nhiệt rồi kiểm lại; quét sai → lấy đúng lô |

> - `Item Type`: `Label` · `Image` · `Text box` · `Button`.
> - `Required`: `Có` · `Không` · `-` (item không nhận nhập liệu).

### 4.2 Validation

| ID | Type | Min | Max | Default | Ghi chú |
|---|---|---|---|---|---|
| A-2 | String | 1 | 30 | *(trống)* | `trim`, chữ hoa. Không có đơn trùng mã trong danh sách đang hiển thị → M_06 |
| A-4 | Date `YYYY-MM-DD` | — | — | hôm nay (JST) | Sai định dạng → M_02 |
| B-2 | String | 1 | 40 | *(trống)* | `trim`, chữ hoa. So với `lot_id` các allocation **chưa khớp**: trùng một lô → gán vào hàng đó; không trùng lô nào → hàng đầu tiên chưa khớp có cùng SKU (hoặc hàng đầu tiên chưa khớp) chuyển `✗ Quét sai`, hiện B-5 với M_27 |
| B-4 | Integer | 1 | 99999 | *(trống)* | Phải **bằng** số lượng phân bổ của lô đó. Khác → hàng giữ `✗`, hiện `BR_QTY_MISMATCH` + M_39 (`{scanned}`, `{expected}`, `{lot}`) |
| C-1 | String | 1 | 20 | *(trống)* | Mã xe phải có trong danh sách xe hoạt động. Không có → M_06 |
| C-2 | Integer | 1 | 9 | khoang duy nhất khớp dải (nếu chỉ có 1) | Bắt buộc mỗi dải một khoang (M_01). Xe không có khoang dải đó → hiện M_48 ngay ở ô này, chặn bấm C-8 |
| C-3 | Decimal(4,1) | -40.0 | 40.0 | *(trống)* | Ngoài -40…40 → M_03 (lỗi gõ). Trong khoảng nhưng ngoài dải → **chỉ cảnh báo** C-5 (M_28), vẫn cho bấm C-8 để máy chủ ghi bản ghi BLOCKED làm bằng chứng — xem mục 6 |
| C-6 | String | 1 | 20 | *(trống)* | `trim`; chỉ `A–Z a–z 0–9 -`. Rỗng → M_29; sai ký tự → M_02 |

> **Cố ý KHÔNG validate ở màn hình này:**
> - Không kiểm trạng thái lô (cách ly/huỷ) và 日付逆転 ở client — dữ liệu có thể đổi sau khi mở màn hình; chỉ máy chủ kiểm, trong transaction có khoá dòng.
> - Không chặn C-8 khi nhiệt ngoài dải (C-5): bản ghi `BLOCKED` của lần kiểm là bằng chứng HACCP cần lưu (D6 "ngoài ngưỡng → sai lệch, chặn xuất").

### 4.3 Data Mapping

| ID | Data Source | API ID | API URL | Key / Param | Ghi chú |
|---|---|---|---|---|---|
| A-3, A-4 | API | `OUT-1` | `GET /api/v1/orders?date=&status=` | `date` = A-4, `status=allocated` | WS chỉ đọc đơn đã phân bổ (api-list) |
| B-1, B-3 | API | `OUT-2` | `GET /api/v1/orders/{orderId}/allocation-candidates` | `orderId` | Dùng phần **phân bổ hiện tại** của response (`allocation_id`, `line_id`, `lot_id`, `qty`, `location`, `expiry_date`, `band`). WS chỉ đọc phân bổ đã xác nhận (api-list) |
| C-1, C-2 | API | `MST-1` | `GET /api/v1/vehicles?active=true` | `active=true` | Xe + khoang nhiệt; máy chủ vẫn kiểm lại khi gọi `OUT-4` |
| C-4 | API | `MST-2` | `GET /api/v1/temperature-bands?date=` | `date` = hôm nay (JST) | Ngưỡng 3 dải hiệu lực (`min_c`, `max_c`, `band_version_id`) — chỉ để gợi ý; máy chủ quyết định ở `OUT-4` |
| B-2, B-4 | API | `OUT-4` | `POST /api/v1/orders/{orderId}/dispatch-checks` | `scans[].allocation_id`, `scans[].scanned_lot_id`, `scans[].qty` | Gửi lúc bấm C-8 |
| C-1 | API | `OUT-4` | (như trên) | `vehicle_id` | |
| C-2, C-3 | API | `OUT-4` | (như trên) | `compartments[].band`, `compartments[].compartment_no`, `compartments[].vehicle_temp_c` | Mỗi dải trong đơn đúng một phần tử |
| C-6 | API | `OUT-4` | (như trên) | `seal_no` | Gửi bản đã `trim` |
| C-8 | API | `OUT-4` | (như trên) | header `Idempotency-Key` | UUID v4 sinh **một lần** khi vào bước C; giữ nguyên khi bấm lại do mạng lỗi; sinh mới khi người dùng sửa dữ liệu sau BLOCKED |
| D-1 … D-3 | API | `OUT-4` | (như trên) | response `result`, `dispatch_checks[]`, `error.details.failures[]` | Hợp đồng: [`OUT_4_API.md`](../../system-design/api-design/outbound/OUT_4_API.md) |
| A-1 | Cookie | — | — | phiên | Tên kho, vai trò từ `AUTH-4` (đã nạp ở khung chung) |

> - `API ID` / `API URL` tra ở [`_common/api-list.md`](../../_common/api-list.md) — không tự khai API mới trong file spec.

---

## 5. Event

| ID | Given (Pre-condition) | When (Trigger/Action) | Then (Result) | Note |
|---|---|---|---|---|
| **Initializing Process（初期処理）** | | | | |
| - | Vai trò WS hoặc WM | Mở `/outbound/dispatch` | 1. Gọi `OUT-1` với `date` = hôm nay, `status=allocated`<br>2. Hiển thị A-3 theo thứ tự ngày giao tăng dần, rồi mã đơn<br>3. Focus A-2 | Skeleton thẻ đơn khi đang tải (chung) |
| - | Không có đơn `allocated` cho ngày chọn | Tải xong | Trạng thái rỗng "Không có đơn chờ kiểm xuất ngày {date}" | |
| **Standard Process（通常処理）** | | | | |
| A-4 | - | Đổi ngày giao | Gọi lại `OUT-1` với `date` mới | |
| A-2 | - | Quét/nhập mã đơn + Enter | Có trong A-3 → như chạm thẻ đơn; không có → M_06 dưới A-2 | |
| A-3 | - | Chạm thẻ đơn | 1. Gọi `OUT-2` lấy phân bổ hiện tại<br>2. Sang bước B, mọi hàng B-3 ở `Chưa quét`, focus B-2 | |
| B-2 | Còn hàng chưa khớp | Quét mã lô khớp một allocation chưa khớp | 1. Hàng đó chuyển `✓ Khớp` (khung xanh), focus B-4 của hàng đó<br>2. Ẩn B-5 nếu đang hiện<br>3. Cập nhật B-6 | Âm báo ngắn "bíp" khi khớp |
| B-2 | Còn hàng chưa khớp | Quét mã lô không khớp allocation nào | 1. Hàng được gán chuyển `✗ Quét sai` (khung đỏ)<br>2. Hiện B-5: `BR_SCAN_MISMATCH` + M_27 (`{scanned}` = mã vừa quét, `{expected}` = lô phân bổ của hàng)<br>3. Hiện B-8; B-7 vẫn disabled | Âm báo dài + rung; không gọi API |
| B-2 | Mã quét trùng lô đã `✓ Khớp` | Quét lại | Không đổi trạng thái; hiện "Lô {lot} đã quét" (thông tin, không phải lỗi) | Chống đếm 2 lần |
| B-4 | Hàng `✓ Khớp` | Nhập số lượng | Bằng số phân bổ → giữ `✓`; khác → hàng `✗`, hiện `BR_QTY_MISMATCH` + M_39 | |
| B-8 | Có hàng `✗ Quét sai` | Bấm | Xoá mã quét và SL của hàng đó → `Chưa quét`; ẩn B-5; focus B-2 | |
| B-7 | Mọi hàng `✓ Khớp` với SL đúng | Bấm "Tiếp" | 1. Sang bước C<br>2. Sinh `Idempotency-Key` mới<br>3. Mỗi dải nhiệt trong đơn hiện một khối C-2/C-3/C-4 | |
| C-1 | - | Quét QR / chọn xe | Nạp danh sách khoang của xe vào các ô C-2; dải nào chỉ có 1 khoang khớp → tự chọn | Nguồn dữ liệu: `MST-1` |
| C-2 | Xe không có khoang cùng dải hàng | Chọn xe xong | Ô C-2 của dải đó hiện M_48 (`{vehicle}`, `{band}`); C-8 disabled | |
| C-3 | - | Rời ô nhiệt (blur) | So với dải C-4 (biên tính là đạt): ngoài dải → hiện C-5 với M_28; trong dải → ẩn C-5 | Chỉ cảnh báo, không chặn C-8 |
| C-8 | Đủ C-1, C-2, C-3, C-6 hợp lệ về định dạng | Bấm "Xác nhận xuất kho" | 1. Disable C-8, hiện spinner<br>2. Gọi `OUT-4` với toàn bộ `scans`, `vehicle_id`, `compartments`, `seal_no`, header `Idempotency-Key`<br>3. `201` → sang bước D, banner `PASSED`, D-3 từ `dispatch_checks[]`<br>4. `409 BLOCKED` → sang bước D, banner `BLOCKED`, D-2 từ `error.details.failures[]`, D-5 theo lý do đầu tiên | Chống bấm 2 lần (chung) + idempotency key |
| D-4 | `PASSED` | Bấm "Đơn tiếp theo" | Xoá state đơn; về bước A, gọi lại `OUT-1` (đơn vừa xuất không còn trong danh sách) | |
| D-4 | `BLOCKED` | Bấm "Về danh sách đơn" | Như trên; đơn vẫn hiện trong A-3 (`allocated`) | Kiểm lại = làm lại từ bước B với key mới |
| **Error Handling（エラー制御）** | | | | |
| C-8 | Đang gọi `OUT-4` | `409 BLOCKED` reason `BR_SCAN_MISMATCH` | Bước D; D-2 hiện M_27 từng allocation sai (máy chủ phát hiện khác client, vd. phân bổ đã đổi) | |
| C-8 | Đang gọi `OUT-4` | `409 BLOCKED` reason `BR_QTY_MISMATCH` | Bước D; D-2 hiện M_39 từng allocation lệch số lượng | |
| C-8 | Đang gọi `OUT-4` | `409 BLOCKED` reason `BR_LOT_NOT_AVAILABLE` | Bước D; D-2 hiện M_24 (`{lot}`, `{status}` = "Cách ly"/"Đã huỷ"); D-5: "Đưa lô về khu -Q, báo WM phân bổ lại" | Ca đã chứng minh ở prototype: lô cách ly sau phân bổ bị chặn khi xuất |
| C-8 | Đang gọi `OUT-4` | `409 BLOCKED` reason `BR_DATE_REVERSAL` | Bước D; D-2 hiện M_21; D-5: "Báo WM — cần phân bổ lại hoặc ngoại lệ có duyệt" | Lịch sử giao thay đổi sau lúc phân bổ |
| C-8 | Đang gọi `OUT-4` | `409 BLOCKED` reason `BR_BAND_MISMATCH` / `BR_COMPARTMENT_BAND` | Bước D; D-2 hiện M_25 / M_48 | |
| C-8 | Đang gọi `OUT-4` | `409 BLOCKED` reason `BR_VEHICLE_TEMP_OUT_OF_BAND` | Bước D; D-2 hiện M_28 từng khoang ngoài dải; D-5: "Hạ nhiệt khoang rồi kiểm lại" | |
| C-8 | Đang gọi `OUT-4` | `409 BLOCKED` reason `BR_SEAL_MISSING` | Bước D; D-2 hiện M_29 | Client đã chặn rỗng; chỉ xảy ra khi bỏ qua client |
| C-8 | Đang gọi `OUT-4` | `409 STALE` (đơn đã xuất bởi người khác / phân bổ đổi) | Dialog M_07 (chung); "Tải lại" → về bước A | |
| C-8 | Đang gọi `OUT-4` | `409 DUPLICATE` (key đang được xử lý ở request khác) | Giữ bước C, toast M_12 (`{field}` = "Yêu cầu kiểm xuất"), bật lại C-8 sau 3 giây | Hiếm: bấm lại khi request đầu chưa trả |
| C-8 | Đang gọi `OUT-4` | `400 INVALID` | Giữ bước C; hiện M_01/M_02/M_03 tại ô trong `error.details.field` | |
| C-8 | Đang gọi `OUT-4` | `404 NOT_FOUND` (xe / khoang không tồn tại) | Hiện M_06 tại C-1/C-2 | |
| C-8 | Đang gọi `OUT-4` | Mất mạng / quá thời gian | Toast M_08; giữ nguyên dữ liệu và **giữ nguyên** `Idempotency-Key`; bấm lại an toàn (máy chủ trả lại kết quả cũ nếu đã xử lý) | Kho lạnh hay mất Wi-Fi |

> - Mã message tra ở [`_common/error-codes.md`](../../_common/error-codes.md). Sự kiện chung (401, 403, khoá phiên 5 phút máy dùng chung, skeleton, chống bấm 2 lần) ở [`_common/common-spec.md`](../../_common/common-spec.md), không lặp lại.

---

## 6. Other Notes

**Hiển thị theo vai trò**

| Vai trò | Vào màn hình | Bước A–C | Bấm C-8 (gọi `OUT-4`) | Ghi chú |
|---|---|---|---|---|
| WS | Có | Có | Có | Người dùng chính, máy dùng chung |
| WM | Có | Có | Có | Thay ca / kiểm lại |
| QA, DSP, CS, AUD, ADM, DRV | Không — trang 403 (M_05) | — | — | QA xem kết quả kiểm qua lịch sử lô; AUD qua `OUT-5` |

**Quy tắc nghiệp vụ chi phối (không mô tả lại — nơi ở chính thức ghi bên phải)**

| Quy tắc | Ảnh hưởng tới màn hình | Nguồn |
|---|---|---|
| 3 dải nhiệt có phiên bản, **biên tính là trong dải** (5.0°C với 冷蔵 là đạt, 5.1°C là vượt) | C-4, C-5 | `spec-conventions.md` §3 |
| So dải SKU / khoang xe / nhiệt đo khi xuất; lệch → chặn | C-2, C-3, D-2 | BR-TEMP-02, D6 |
| Lô cách ly / đã huỷ không được rời kho; WS không giải phóng cách ly | D-2, D-5 | `spec-conventions.md` §2, M_24 |
| 日付逆転禁止 — so với hạn lớn nhất đã giao cho cùng khách × SKU | D-2 | `spec-conventions.md` §3 |
| `dispatch_checks`, `shipment_history` chỉ ghi thêm; chỉ ghi `shipment_history` khi `PASSED` | D-1, D-3 | `spec-conventions.md` §5 |
| Nút chính cố định cuối màn, cao ≥ 48px; khoá phiên sau 5 phút | B-7, C-8, D-4 | `common-spec.md` §1–2 |

**Tiền đề**

- Đơn đã được WM phân bổ ở `ORDER_ALLOCATION` (`OUT-3`). Số lượng đã trừ khỏi `lots.qty_available` lúc phân bổ (giữ hàng); kiểm xuất chỉ xác nhận, không trừ lần hai — xem `DISPATCH_ORDER_TECH.md` §5.
- Đơn nhiều dải nhiệt (vd. `ORD-1005`: CHI-001 冷蔵 + AMB-003 常温) cần một khoang cho mỗi dải. Prototype LAB-2 chỉ có **một** ô nhiệt cho cả đơn nên đơn trộn dải luôn bị chặn — bản này sửa bằng khối C-2/C-3 theo từng dải.
- Quét sai ở client **không** ghi bản ghi; chỉ lần bấm C-8 mới tạo `dispatch_checks` (PASSED hoặc BLOCKED).

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | `OUT-1` (WM, DSP) và `OUT-2` (WM, mục đích "ứng viên phân bổ") không cho WS đọc đơn + phân bổ hiện tại. Thêm WS vào quyền đọc `OUT-1`/`OUT-2`, hay cấp API mới "chi tiết đơn để kiểm xuất" trong `api-list.md`? → **Đã giải quyết:** api-list cho WS đọc `OUT-1` (đơn đã phân bổ) và `OUT-2` (phân bổ đã xác nhận) | A-3, B-1, B-3 | Tech Lead | 2026-12-13 | resolved |
| Q2 | Chưa có API đọc danh sách xe / khoang (`vehicles`, `vehicle_compartments`) cho C-1, C-2 → **Đã giải quyết:** `MST-1` | C-1, C-2 | Tech Lead | 2026-12-13 | resolved |
| Q3 | Chưa có API đọc bản ngưỡng hiệu lực (`temperature_band_versions`) cho gợi ý C-4. Đề xuất `OUT-2` trả kèm → **Đã giải quyết:** `MST-2` | C-4, C-5 | Tech Lead | 2026-12-13 | resolved |
| Q4 | Có cần đo và nhập **nhiệt hàng** (sản phẩm) ngoài nhiệt khoang xe? FR-OUT-05 ghi "nhiệt xe, nhiệt hàng, seal, giờ"; bản này chỉ có nhiệt khoang | C-3 | BrSE → khách | 2026-12-13 | open |
| Q5 | Số lượng sai (B-4) đang dùng M_27/M_03 vì `error-codes.md` chưa có thông báo riêng cho lệch số lượng. Có cần mã riêng? → **Đã giải quyết:** `BR_QTY_MISMATCH` / M_39 | B-4, D-2 | BrSE | 2026-12-13 | resolved |
| Q6 | Phiếu giao (D6 "phiếu giao") — in từ màn này sau `PASSED` hay ở hệ thống khác? Chưa có trong phạm vi bản này | D-4 | BrSE → khách | 2026-12-13 | open |
