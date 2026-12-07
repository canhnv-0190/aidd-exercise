---
id: SPEC-OUT-001
title: Phân bổ lô cho đơn xuất
type: ui
screen_id: ORDER_ALLOCATION
feature: outbound
feature_id: OUT
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-OUT-002, SPEC-OUT-003, SPEC-OUT-004, SPEC-INV-002]
---

# ORDER_ALLOCATION — Phân bổ lô cho đơn xuất

> Biểu mẫu: **BM-2-901-51 v2.1** — Screen Specification · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add New | Khởi tạo từ function list D2, D3, D4, C3, A10 và màn `/orders/[orderId]` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Layout

**Design:** [Wireframe ORDER_ALLOCATION — Desktop 1440](../../_common/wireframes/ORDER_ALLOCATION.html)

![ORDER_ALLOCATION layout](./assets/ORDER_ALLOCATION_layout.png)

![ORDER_ALLOCATION annotated](./assets/ORDER_ALLOCATION_annotated.png)

> - Đơn ví dụ `ORD-1001` (CUS-003 Cửa hàng Hikari, giao 2026-12-07) lấy từ seed prototype, ca R-06 của RFP: `LOT-CHI002-A` (hạn 2026-12-19) bị chặn 日付逆転 vì CUS-003 đã nhận CHI-002 hạn 2026-12-21; `LOT-CHI002-B` (hạn 2026-12-26) được gợi ý FEFO.
> - Lô ghi "(minh hoạ)" và dòng `OL-1001-2` (FRO-003) **không có trong seed** — thêm vào ảnh để thể hiện đủ 4 lý do loại và việc chia một dòng qua nhiều lô.
> - Section E gom các trạng thái chặn, hộp thoại và thông báo của màn hình; trên màn thật chúng hiện tại chỗ (E-1, E-2 trong khối dòng; E-3, E-4, E-8 là modal; E-5, E-6 là khung trên đầu trang).

---

## 3. Description

Màn quản lý kho (WM) chọn lô cho từng dòng của một đơn xuất. Với mỗi dòng, hệ thống liệt kê các lô cùng SKU còn tồn và **loại lô theo đúng thứ tự D2**: 消費期限 → dải nhiệt → cách ly → khung hạn (納品期限, BR-DELWIN-01) → 日付逆転; lô còn lại xếp **FEFO** (hạn sớm trước, cùng hạn thì nhận trước). Lô bị loại vẫn hiện, gạch ngang, kèm huy hiệu lý do theo thứ tự trên để người dùng hiểu *vì sao* (giả thuyết H1 của prototype). Hệ thống điền sẵn gợi ý FEFO, cho phép **chia số lượng của một dòng qua nhiều lô**.

Bấm "Xác nhận phân bổ" → `OUT-3` đánh giá lại toàn bộ quy tắc trong một giao dịch có khoá dòng lô (`SELECT … FOR UPDATE`), ghi `order_line_allocations`, trừ tồn, đơn chuyển `allocated`. Chi tiết thuật toán: [`ALLOCATE_ORDER_TECH.md`](../technical-design/ALLOCATE_ORDER_TECH.md).

Khi lô chỉ bị loại bởi 日付逆転, WM được **đề xuất ngoại lệ** (`OUT-6`); một WM khác duyệt (D4). Vào từ danh sách đơn xuất (`OUT-1`), từ `LOT_DETAIL` (bấm mã đơn). Sau khi phân bổ → sang `OUTBOUND_DISPATCH`.

---

## 4. View

**Đánh ID:** section là chữ (`A`, `B`, `C`…), item trong section là số (`1.0`, `2.0`…). Ba bảng dưới đây và mục 5 trỏ tới item bằng `{section}-{số}` — ví dụ `A-2`. Section B lặp lại cho **mỗi dòng đơn**.

### 4.1 Danh sách item

| ID | Item Name | Item Type | Required | Note |
|---|---|---|---|---|
| **A** | **Thông tin đơn** | | | |
| 1.0 | Breadcrumb / liên kết "← Đơn xuất" | Button | - | Về danh sách đơn xuất |
| 2.0 | Tiêu đề "Phân bổ đơn {order_id}" | Label | - | |
| 3.0 | Khách | Label | - | Mã + tên khách |
| 4.0 | Điểm giao | Label | - | Tên điểm giao (`delivery_points.name`) |
| 5.0 | Ngày giao yêu cầu | Label | - | `requested_date` — mốc so 消費期限 và khung hạn |
| 6.0 | Mã ERP | Label | - | `external_ref`; trống hiện "—" (đơn nhập tay) |
| 7.0 | Nhãn trạng thái đơn | Label | - | `created` "Chờ phân bổ" · `allocated` "Đã phân bổ" · `dispatched` "Đã xuất" · `cancelled` "Đã huỷ" |
| **B** | **Khối dòng đơn (lặp mỗi dòng)** | | | |
| 1.0 | Tiêu đề dòng | Label | - | `line_id` · SKU (tên VI + JA) · nhãn dải · nhãn loại hạn · số lượng cần + đơn vị |
| 2.0 | Khung hạn (納品期限) và điều kiện giao | Label | - | `ONE_THIRD` "1/3" · `ONE_HALF` "1/2" · `LABEL_DATE_ONLY` "chỉ cần chưa quá hạn nhãn" + mã hợp đồng + 車上渡し (giao trên xe) / 軒先渡し (giao tận cửa) theo hợp đồng khách – SKU |
| 3.0 | Hạn lớn nhất đã giao (khách × SKU) | Label | - | Ngày + lô + ngày giao; chưa có → "chưa giao lần nào". Liên kết "Xem lịch sử giao" mở popover |
| 4.0 | Tiến độ số lượng | Label | - | "Đã chọn x / y" + nhãn "Đủ" (xanh) / "Thiếu z" (đỏ) / "Thừa z" (đỏ) |
| 5.0 | Nút "Áp dụng gợi ý FEFO" | Button | - | Ghi đè lựa chọn của dòng bằng gợi ý máy chủ |
| 6.0 | Bảng lô được phép (cột chọn) | Button | - | Checkbox mỗi lô; cột: Lô, Ngày SX, Hạn dùng, Hạn chót giao, Nhận lúc, Vị trí, Tồn khả dụng, SL lấy, Đánh giá. Thứ tự FEFO |
| 7.0 | Nhãn "FEFO đề xuất" | Label | - | Trên các lô máy chủ gợi ý; nền dòng xanh nhạt |
| 8.0 | Ô "SL lấy" | Text box | Có (khi lô được chọn) | Số nguyên; tắt khi chưa chọn lô |
| 9.0 | Bảng lô bị loại | Label | - | Tiêu đề "Lô bị loại (n) — không chọn được"; dòng gạch ngang, không có checkbox. Sắp theo lý do đầu tiên (thứ tự D2) rồi FEFO |
| 10.0 | Huy hiệu lý do loại | Label | - | Huy hiệu đỏ đánh số ①…⑤ = lý do **đầu tiên** + câu M_xx; lý do khác hiện huy hiệu viền đứt "+ {lý do}" |
| 11.0 | Cột "Ngoại lệ" | Button | - | Liên kết "Đề xuất ngoại lệ" khi 日付逆転 là lý do **duy nhất**; "Chờ duyệt" / "Bị từ chối" khi đã đề xuất; "—" khi không đủ điều kiện |
| **C** | **Chú giải** | | | |
| 1.0 | Chú giải thứ tự loại lô | Label | - | ① 消費期限 → ② Dải nhiệt → ③ Cách ly → ④ Khung hạn → ⑤ 日付逆転 → FEFO |
| **D** | **Xác nhận** | | | |
| 1.0 | Tóm tắt | Label | - | "x / y dòng đủ số lượng · n lô · tổng q" |
| 2.0 | Nút "Xác nhận phân bổ" | Button | - | Chỉ bật khi mọi dòng "Đủ" và không dòng nào bị chặn (E-1, E-2) |
| 3.0 | Nút "Quay lại danh sách" | Button | - | Có lựa chọn chưa lưu → hỏi M_11 ("rời màn hình, bỏ lựa chọn chưa lưu") |
| **E** | **Trạng thái chặn, hộp thoại, thông báo** | | | |
| 1.0 | Khung "Dòng chưa đủ lô hợp lệ" | Label | - | Khung đỏ trong khối dòng khi tổng tồn lô được phép < SL cần: M_26 + câu M_xx của lô bị loại gần nhất (thường M_21) + liên kết đề xuất ngoại lệ nếu đủ điều kiện |
| 2.0 | Khung "Chưa có quy tắc khung hạn" | Label | - | Thay toàn bộ bảng của dòng: M_23. Không có ngoại lệ |
| 3.0 | Hộp thoại xác nhận | Label | - | M_11 ("phân bổ {n} lô cho đơn {order}"), nút "Huỷ" / "Phân bổ" |
| 4.0 | Hộp thoại dữ liệu đã đổi | Label | - | M_07 theo `common-spec.md` + dòng chi tiết từ `details` (lô, tồn lúc mở, tồn hiện tại) |
| 5.0 | Khung chặn khi xác nhận | Label | - | Khung đỏ đầu trang: mã lý do + M_xx máy chủ trả (`BLOCKED`) |
| 6.0 | Thông báo thành công | Label | - | M_10 + "Đơn chuyển Đã phân bổ" + liên kết "Sang kiểm xuất →" |
| 7.0 | Cảnh báo lô đã phân bổ đang cách ly | Label | - | Khung cam, chỉ ở đơn `allocated` có lô `quarantine`: M_24 + giải thích |
| 8.0 | Hộp thoại đề xuất ngoại lệ 日付逆転 | Text box | Có | Bảng thông tin (khách × SKU, lô / hạn, hạn đã giao lớn nhất, đơn) chỉ đọc + textarea "Lý do đề xuất" + "Huỷ" / "Gửi đề xuất" |

> - `Item Type`: `Label` · `Image` · `Text box` · `Button`.
> - `Required`: `Có` · `Không` · `-` (item không nhận nhập liệu).

### 4.2 Validation

| ID | Type | Min | Max | Default | Ghi chú |
|---|---|---|---|---|---|
| B-8 | Integer | 1 | `min(qty_available của lô, SL còn thiếu của dòng)` | `suggested_qty` từ `OUT-2` (0 = không chọn) | Không phải số nguyên dương → M_02 ("SL lấy"). Vượt max → M_03 ("SL lấy", 1, max) hiện dưới ô |
| B-4 | Integer (tính) | = SL cần | = SL cần | - | Tổng B-8 của dòng phải **bằng** `remaining_qty`. Khác → nhãn "Thiếu" / "Thừa", D-2 tắt (không thông báo lỗi riêng) |
| B-6 | Rule | - | - | - | Một lô xuất hiện ở nhiều dòng cùng đơn: tổng SL lấy của lô ≤ `qty_available` → vượt thì M_26 dưới ô của dòng sau |
| E-8 (lý do) | String | 1 | 500 | *(trống)* | `trim`; rỗng → M_01 ("Lý do đề xuất"); > 500 → M_03 |

> **Cố ý không validate ở client:** quy tắc loại lô (D2) **không** tính ở client — client chỉ hiển thị kết quả `OUT-2` và máy chủ đánh giá lại ở `OUT-3`. Tránh hai nơi cài cùng quy tắc (lỗi #3 của prototype: gọi thẳng hàm DB bỏ qua quy tắc).

### 4.3 Data Mapping

| ID | Data Source | API ID | API URL | Key / Param | Ghi chú |
|---|---|---|---|---|---|
| A-2 … A-7 | API | `OUT-2` | `GET /api/v1/orders/{orderId}/allocation-candidates` | `order.*` | |
| B-1, B-4 | API | `OUT-2` | (như trên) | `lines[].line_id`, `lines[].sku.*`, `lines[].qty`, `lines[].allocated_qty`, `lines[].remaining_qty` | |
| B-2 | API | `OUT-2` | (như trên) | `lines[].window_rule`, `lines[].agreement_id`, `lines[].delivery_term` | |
| B-3 | API | `OUT-2` | (như trên) | `lines[].last_delivered` (`expiry_date`, `lot_id`, `completed_at`) | Popover "Xem lịch sử giao": `OUT-5` `GET /api/v1/shipment-history?customer=&sku=` |
| B-6, B-7, B-8 | API | `OUT-2` | (như trên) | `lines[].candidates[]` (`lot_id`, `production_date`, `expiry_date`, `delivery_deadline`, `received_at`, `location_code`, `qty_available`, `fefo_rank`, `suggested_qty`, `exception`) | |
| B-9, B-10, B-11 | API | `OUT-2` | (như trên) | `lines[].excluded[]` (`reasons[]` theo thứ tự D2, `exception_eligible`, `exception`) | |
| E-1 | API | `OUT-2` | (như trên) | `lines[].shortfall_qty`, `lines[].excluded[0].reasons[0]` | |
| E-2 | API | `OUT-2` | (như trên) | `lines[].line_block` (`reason`, `message_id`, `params`) | |
| E-7 | API | `OUT-2` | (như trên) | `lines[].current_allocations[].lot_status` | |
| D-2 | API | `OUT-3` | `POST /api/v1/orders/{orderId}/allocations` | Header `Idempotency-Key`; body `lines[].line_id`, `lines[].allocations[].lot_id`, `.qty`, `.expected_qty_available` | `expected_qty_available` = `qty_available` lúc tải `OUT-2` → máy chủ phát hiện `STALE` |
| E-8 | API | `OUT-6` | `POST /api/v1/date-reversal-exceptions` | `action=request`, `order_id`, `lot_id`, `reason` | OUT-6 chưa có BM-52 — xem Q3 |

> - `API ID` / `API URL` tra ở [`_common/api-list.md`](../../_common/api-list.md). Hợp đồng chi tiết: [`OUT_2_API.md`](../../system-design/api-design/outbound/OUT_2_API.md), [`OUT_3_API.md`](../../system-design/api-design/outbound/OUT_3_API.md).

---

## 5. Event

| ID | Given (Pre-condition) | When (Trigger/Action) | Then (Result) | Note |
|---|---|---|---|---|
| **Initializing Process（初期処理）** | | | | |
| - | Vai trò WM | Mở `/orders/{orderId}/allocation` | 1. Skeleton khối dòng<br>2. Gọi `OUT-2`<br>3. Mỗi dòng: hiện B-1 … B-3; nếu `line_block` → E-2 thay bảng; ngược lại bảng B-6 (FEFO) và B-9<br>4. Điền sẵn B-8 bằng `suggested_qty`; tính B-4, D-1<br>5. Sinh `Idempotency-Key` (UUID v4) mới cho phiên màn hình | |
| - | `order.status` = `allocated` / `dispatched` / `cancelled` | Mở màn hình | Chế độ chỉ xem: ẩn B-5, B-6 checkbox, B-8 thành chữ, ẩn D-2; hiện `current_allocations` từng dòng. `allocated` + lô cách ly → E-7 | |
| - | `OUT-2` trả 404 | Mở màn hình | Hiện M_06 + liên kết về danh sách đơn | |
| **Standard Process（通常処理）** | | | | |
| B-6 | Đơn `created` | Tích chọn một lô | Bật B-8 của lô, điền `min(qty_available, SL còn thiếu của dòng)`; cập nhật B-4, D-1 | |
| B-6 | - | Bỏ chọn lô | B-8 về trống, tắt; cập nhật B-4, D-1 | |
| B-8 | Lô đã chọn | Sửa số lượng | Kiểm theo 4.2; cập nhật B-4, D-1, trạng thái D-2 | |
| B-5 | - | Bấm "Áp dụng gợi ý FEFO" | Đặt lại B-6, B-8 của dòng theo `suggested_qty` | Không gọi API |
| B-3 | - | Bấm "Xem lịch sử giao" | Gọi `OUT-5` (`customer`, `sku`), popover 10 lần giao gần nhất: ngày, lô, hạn, SL, đơn; dòng đã bị đảo hiện gạch ngang kèm "đã đảo" | |
| B-11 | 日付逆転 là lý do duy nhất, chưa có đề xuất | Bấm "Đề xuất ngoại lệ" | Mở E-8 với thông tin lô / khách / hạn | |
| E-8 | Lý do hợp lệ | Bấm "Gửi đề xuất" | 1. Gọi `OUT-6` (`action=request`)<br>2. Thành công → đóng, toast M_10, B-11 = "Chờ duyệt"<br>3. Gọi lại `OUT-2` | Lô vẫn bị loại cho tới khi WM khác duyệt |
| - | Ngoại lệ đã được duyệt (`exception.status = approved`) | Tải `OUT-2` | Lô chuyển lên bảng B-6, nhãn "Ngoại lệ đã duyệt", không là gợi ý FEFO mặc định trừ khi không còn lô khác đủ SL | |
| D-2 | Mọi dòng "Đủ", không có E-1/E-2 | Bấm "Xác nhận phân bổ" | Mở E-3 (M_11) | |
| E-3 | - | Bấm "Phân bổ" | 1. Khoá D-2, spinner<br>2. Gọi `OUT-3` với `Idempotency-Key` của phiên<br>3. 201 → E-6 (M_10), gọi lại `OUT-2` → chế độ chỉ xem | Bấm 2 lần / mạng chập chờn gửi lại cùng key → máy chủ trả lại kết quả cũ, không phân bổ trùng |
| E-6 | Thành công | Bấm "Sang kiểm xuất →" | Chuyển `OUTBOUND_DISPATCH` của đơn | |
| D-3 | Có lựa chọn chưa lưu | Bấm "Quay lại danh sách" | M_11 ("rời màn hình, bỏ lựa chọn chưa lưu"); đồng ý → về danh sách | |
| **Error Handling（エラー制御）** | | | | |
| E-1 | Tổng tồn lô được phép của dòng < SL cần | Tải `OUT-2` | Hiện E-1 trong khối dòng; D-2 tắt | Ví dụ: chỉ còn `LOT-CHI002-A` bị 日付逆転 |
| E-2 | `line_block.reason = BR_NO_WINDOW_RULE` | Tải `OUT-2` | Hiện E-2 (M_23); D-2 tắt cho cả đơn | Ví dụ `ORD-1004` (CUS-003 × CHI-004, AGR-008 chưa chốt) |
| E-3 | Đang gọi `OUT-3` | 409 `STALE` | Mở E-4 (M_07 + chi tiết lô); "Tải lại" gọi `OUT-2`, sinh `Idempotency-Key` mới, giữ lựa chọn còn hợp lệ | Không có gì được ghi |
| E-3 | Đang gọi `OUT-3` | 409 `BLOCKED` (`BR_USE_BY_EXPIRED`, `BR_BAND_MISMATCH`, `BR_LOT_NOT_AVAILABLE`, `BR_DELIVERY_WINDOW`, `BR_NO_WINDOW_RULE`, `BR_DATE_REVERSAL`) | Hiện E-5 với mã lý do + M_20 / M_25 / M_24 / M_22 / M_23 / M_21 (tham số từ `details`); gọi lại `OUT-2`; sinh `Idempotency-Key` mới | Quy tắc đổi giữa lúc mở và lúc xác nhận (vd. vừa có giao hàng hạn mới hơn cho cùng khách × SKU) |
| E-3 | Đang gọi `OUT-3` | 409 `BLOCKED` `BR_INSUFFICIENT_QTY` | E-5 với M_26 (`need`, `available`); gọi lại `OUT-2` | |
| E-3 | Đang gọi `OUT-3` | 409 `DUPLICATE` | Toast M_12 ("Mã yêu cầu"); gọi lại `OUT-2`, sinh key mới | Chỉ xảy ra khi client dùng lại key với nội dung khác — lỗi lập trình |
| E-3 | Đang gọi `OUT-3` | 400 `INVALID` | E-5 với M_02 / M_03 theo `details.field` | |
| E-8 | Đang gọi `OUT-6` | 409 `BLOCKED` / 400 | Lỗi hiện trong E-8, giữ nội dung đã nhập | |

> - Mã message tra ở [`_common/error-codes.md`](../../_common/error-codes.md).
> - 401 / 403 / 5xx / mất mạng / skeleton theo [`_common/common-spec.md`](../../_common/common-spec.md).

---

## 6. Other Notes

**Phân quyền hiển thị**

| Vai trò | Vào màn hình | Chọn lô / xác nhận (B-6, B-8, D-2) | Đề xuất ngoại lệ (B-11, E-8) | Ghi chú |
|---|---|---|---|---|
| WM | Có | Có (đơn `created`) | Có | Duyệt ngoại lệ do **WM khác** (người đề xuất ≠ người duyệt, M_35) — màn duyệt chưa có, xem Q3 |
| DSP | Không | — | — | `OUT-1` cho DSP xem danh sách đơn nhưng `OUT-2` không cho DSP → 403 (M_05) |
| WS, QA, ADM, DRV, CS, AUD | Không | — | — | 403 theo `common-spec.md`. QA xem phân bổ của lô ở `LOT_DETAIL` D-1 |

**Thứ tự loại lô và công thức** (`spec-conventions.md` §3; thuật toán đầy đủ ở `ALLOCATE_ORDER_TECH.md` §4.4)

| # | Lý do | Điều kiện loại | Reason / Message |
|---|---|---|---|
| ① | 消費期限 | SKU `USE_BY` và `expiry_date ≤ requested_date` | `BR_USE_BY_EXPIRED` / M_20 |
| ② | Dải nhiệt | Dải của vị trí lô (`warehouse_locations`) ≠ dải SKU | `BR_BAND_MISMATCH` / M_25 |
| ③ | Cách ly | `lots.status ≠ available` (lô `scrapped` không vào danh sách) | `BR_LOT_NOT_AVAILABLE` / M_24 |
| ④ | Khung hạn | `ONE_THIRD`/`ONE_HALF`: `requested_date > production_date + floor((expiry_date − production_date) × 1/3 hoặc 1/2)`; `LABEL_DATE_ONLY`: `requested_date > expiry_date` | `BR_DELIVERY_WINDOW` / M_22 |
| ⑤ | 日付逆転 | `expiry_date < max(expiry_date)` trong `shipment_history` cùng khách × SKU, bỏ dòng đã bị đảo. **Bằng → cho phép** | `BR_DATE_REVERSAL` / M_21 |
| — | Hợp đồng chưa có quy tắc | Không có `customer_sku_agreements.window_rule` → chặn **cả dòng**, không đánh giá lô | `BR_NO_WINDOW_RULE` / M_23 |

賞味期限 (`BEST_BEFORE`) không bị chặn bởi ①, chỉ bởi ④ (`spec-conventions.md` §3: chỉ cảnh báo, chặn theo khung hạn).

**Quy tắc liên quan**

| Mã | Nội dung | Ảnh hưởng |
|---|---|---|
| D2 / FR-OUT-02 | Loại theo thứ tự, phân bổ nguyên tử, không phân bổ trùng | B-9, B-10, D-2 |
| BR-FEFO-01 | FEFO, cùng hạn thì FIFO theo giờ nhận | Thứ tự B-6, gợi ý B-7 |
| C3 / BR-DELWIN-01 / A10 | Khung hạn theo hợp đồng khách – SKU; chưa chốt → business review (R-04) | B-2, ④, E-2 |
| D3 / DR-HIST-01 | Lịch sử giao bất biến, sửa bằng sự kiện đảo có người duyệt | B-3 tính trên dòng hiệu lực (bỏ dòng bị đảo) |
| D4 / BR-DATE-01 | 日付逆転 theo khách × SKU, không mượn khách khác, không so với hôm nay; ngoại lệ cần duyệt | ⑤, B-11, E-8 |
| R-06 (fixture RFP) | Ca biên CUS-003 / CHI-002 | Ví dụ trên ảnh; test chấp nhận ở `ALLOCATE_ORDER_TECH.md` §5 |
| C4 | Lô cách ly không phân bổ | ③, E-7 |

**Đã chứng minh ở prototype LAB-2**

- **H1** — màn `/orders/[orderId]` hiện mọi lô kèm toàn bộ lý do; ca CUS-003 / CHI-002 bị chặn (smoke test production, test SQL "CUS-003 blocked from CHI002-A"). Bản thật thêm: hiện lý do **đầu tiên theo thứ tự D2** nổi bật, thêm kiểm dải nhiệt vị trí, chia dòng qua nhiều lô.
- **H2** — hàm `allocate_order` khoá dòng `delivery_orders` và `lots` `FOR UPDATE` rồi mới kiểm tồn; test SQL trên PGlite xác nhận tồn trừ đúng (60 → 40) và đơn đã phân bổ không phân bổ lại. PGlite chạy **một kết nối** nên chưa có test hai phiên song song thật — bản thật bắt buộc có integration test hai giao dịch đồng thời (`ALLOCATE_ORDER_TECH.md` §5). Bản thật thêm `expected_qty_available` → `STALE` rõ ràng thay vì lỗi chung.

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | 日付逆転 so theo khách × SKU hay khách × **điểm giao** × SKU? Bản này theo khách × SKU như `spec-conventions.md` (qa.md #3 còn mở) | ⑤, B-3 | BrSE → khách | 2026-12-13 | open |
| Q2 | Go-live chưa có lịch sử giao → lần giao đầu không có mốc 日付逆転 (qa.md #9). Có nạp "hạn đã giao gần nhất" từ hệ thống cũ không? (`COLDCHAIN_DB.md` đã dành loại dòng `OPENING_BALANCE` trong `shipment_history` cho việc này; quy tắc tính nó như lần giao thật) | B-3, ⑤ | BrSE → khách | 2026-12-13 | open |
| Q3 | `OUT-6` dùng chung cho đề xuất và duyệt nhưng chưa có BM-52 và chưa có màn hình duyệt ngoại lệ trong `spec-conventions.md` §1. Ai thiết kế màn duyệt (WM khác)? | B-11, E-8 | Tech Lead | 2026-12-13 | open |
| Q4 | Có cần cho WM "trả phân bổ" thủ công một đơn `allocated` (vd. lô cách ly lâu ngày) không? `api-list.md` chưa có API này → **Đã giải quyết:** `OUT-7` `POST /api/v1/orders/{orderId}/allocations/{allocationId}/release` (WM, bắt buộc lý do). Nút trên màn hình chưa thiết kế ở bản này | E-7 | BrSE | 2026-12-13 | resolved |
