---
id: SPEC-INV-001
title: Tồn kho theo lô
type: ui
screen_id: INVENTORY_LIST
feature: inventory
feature_id: INV
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-INV-002, SPEC-INV-003, SPEC-INV-004, SPEC-OUT-001]
---

# INVENTORY_LIST — Tồn kho theo lô

> Biểu mẫu: **BM-2-901-51 v2.1** — Screen Specification · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add New | Khởi tạo từ function list C1, C3, C4 và màn `/inventory` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Layout

**Design:** [Wireframe INVENTORY_LIST — Desktop 1440](../../_common/wireframes/INVENTORY_LIST.html)

![INVENTORY_LIST layout](./assets/INVENTORY_LIST_layout.png)

![INVENTORY_LIST annotated](./assets/INVENTORY_LIST_annotated.png)

> - Wireframe HTML low-fidelity (thay cho Figma ở giai đoạn LAB-4), ảnh chụp tự động bằng `capture-wireframe-screenshots.sh`.
> - Dữ liệu trên ảnh lấy từ seed prototype, mốc ngày 2026-12-06 (lô `LOT-AMB001-A` ở trạng thái cách ly theo kịch bản của [`LOT_DETAIL_SPEC.md`](./LOT_DETAIL_SPEC.md)).
> - Màn hình không có modal riêng. Thao tác đổi trạng thái lô nằm ở `LOT_DETAIL` (bản prototype đặt nút ngay trên bảng — bản thật bỏ để mọi đổi trạng thái đều đi qua màn có đủ ngữ cảnh: phân bổ mở, lịch sử sự kiện).

---

## 3. Description

Màn tra cứu tồn kho theo **lô** (C1). Người dùng lọc theo SKU, dải nhiệt, trạng thái, hạn dùng, vị trí; bảng mặc định sắp theo hạn dùng tăng dần (FEFO) để thấy ngay lô sắp hết hạn. Mỗi dòng hiển thị dải nhiệt, loại hạn (賞味期限 / 消費期限 — C3), số ngày còn tới hạn và trạng thái lô (C4); lô còn ≤ 7 ngày tô nền đỏ.

Người dùng: WM, WS, QA (xem và lọc), AUD (chỉ xem). Bấm mã lô → **Chi tiết lô** (`LOT_DETAIL`) để xem truy xuất, lịch sử sự kiện và (QA/WM) đổi trạng thái lô.

Vào từ menu "Tồn kho", từ thẻ "Lô cách ly" / "Cận hạn" của `DASHBOARD` (mở sẵn bộ lọc qua query string, ví dụ `?status=quarantine`).

---

## 4. View

**Đánh ID:** section là chữ (`A`, `B`, `C`…), item trong section là số (`1.0`, `2.0`…). Ba bảng dưới đây và mục 5 trỏ tới item bằng `{section}-{số}` — ví dụ `A-2`.

### 4.1 Danh sách item

| ID | Item Name | Item Type | Required | Note |
|---|---|---|---|---|
| **A** | **Bộ lọc** | | | |
| 1.0 | SKU | Text box | Không | Ô chọn có gợi ý (combobox) theo mã hoặc tên SKU (VI/JA). Placeholder "Tất cả SKU (gõ mã / tên để tìm)" |
| 2.0 | Dải nhiệt | Text box | Không | Danh sách chọn: Tất cả · 常温 thường · 冷蔵 mát · 冷凍 đông |
| 3.0 | Trạng thái | Text box | Không | Chọn nhiều: Khả dụng · Cách ly · Đã huỷ. Mặc định: Khả dụng + Cách ly |
| 4.0 | Hạn dùng đến ngày | Text box | Không | Bộ chọn ngày `YYYY-MM-DD`; lọc lô có hạn ≤ ngày này |
| 5.0 | Vị trí | Text box | Không | Tiền tố mã vị trí, ví dụ `C-02` → mọi vị trí bắt đầu bằng `C-02` |
| 6.0 | Chỉ lô cận hạn (≤ 7 ngày) | Button | - | Checkbox. Bật → tự đặt A-4 = hôm nay + 7 và khoá A-4 |
| 7.0 | Nút "Tìm" | Button | - | Áp dụng bộ lọc; Enter trong ô bất kỳ = bấm Tìm |
| 8.0 | Nút "Xoá lọc" | Button | - | Đưa mọi ô về mặc định và tìm lại |
| **B** | **Tóm tắt theo kết quả lọc** | | | |
| 1.0 | Thẻ "Số lô" | Label | - | Số lô trong kết quả + tổng tồn khả dụng |
| 2.0 | Thẻ "Lô cận hạn (≤ 7 ngày)" | Label | - | Số lô còn ≤ 7 ngày, tách theo 消費期限 / 賞味期限; số tô đỏ khi > 0 |
| 3.0 | Thẻ "Lô cách ly" | Label | - | Số lô `quarantine` trong kết quả |
| **C** | **Danh sách lô** | | | |
| 1.0 | Mã lô | Label | - | Liên kết → `LOT_DETAIL` |
| 2.0 | SKU | Label | - | Mã + tên tiếng Việt (tooltip tên tiếng Nhật) |
| 3.0 | Dải | Label | - | Nhãn dải nhiệt của SKU theo quy ước màu ở `common-spec.md` §3, luôn kèm chữ |
| 4.0 | Hạn dùng | Label | - | `YYYY-MM-DD`. Tiêu đề cột bấm được để đảo chiều sắp xếp (mặc định tăng dần) |
| 5.0 | Loại hạn | Label | - | Nhãn `消費` (消費期限 — hạn an toàn) hoặc `賞味` (賞味期限 — hạn ngon nhất); tooltip chú thích tiếng Việt |
| 6.0 | Còn (ngày) | Label | - | `expiry_date − hôm nay (JST)`; âm = đã quá hạn, hiện "Quá hạn n ngày" |
| 7.0 | Tồn / nhận | Label | - | `qty_available / qty_received` |
| 8.0 | Vị trí | Label | - | `location_code` |
| 9.0 | Trạng thái | Label | - | Khả dụng (xanh lá) · Cách ly (cam) · Đã huỷ (xám) |
| 10.0 | Tô nền cận hạn | Label | - | Cả dòng nền đỏ nhạt, số ở C-6 đỏ đậm khi C-6 ≤ 7 (kể cả đã quá hạn) |
| 11.0 | Chú thích dưới bảng | Label | - | Giải thích màu nền và lý do lô tồn 0 / đã huỷ bị ẩn |
| 12.0 | Số dòng hiển thị | Label | - | "Hiển thị n / n lô" |
| **D** | **Trạng thái khác** | | | |
| 1.0 | Skeleton | Label | - | Theo `common-spec.md` §2 — khung bảng xám khi tải lần đầu |
| 2.0 | Trạng thái rỗng | Label | - | "Không có lô nào khớp bộ lọc. Thử bỏ bớt điều kiện hoặc bấm "Xoá lọc"." |
| 3.0 | Lỗi bộ lọc | Label | - | Khung đỏ phía trên bảng, hiện M_02 khi A-4 sai định dạng |

> - `Item Type`: `Label` · `Image` · `Text box` · `Button`.
> - `Required`: `Có` · `Không` · `-` (item không nhận nhập liệu).

### 4.2 Validation

| ID | Type | Min | Max | Default | Ghi chú |
|---|---|---|---|---|---|
| A-1 | String | 0 | 20 | *(trống = tất cả)* | Chỉ cho chọn SKU có trong master; gõ tự do không khớp → không gửi tham số, hiện "Không tìm thấy SKU" trong danh sách gợi ý |
| A-2 | Enum | - | - | *(tất cả)* | `AMBIENT` · `CHILLED` · `FROZEN` |
| A-3 | Enum[] | 0 | 3 | `available,quarantine` | `available` · `quarantine` · `scrapped`. Bỏ hết = tất cả trạng thái |
| A-4 | Date | 2000-01-01 | 2099-12-31 | *(trống)* | Định dạng `YYYY-MM-DD`; sai → M_02 ("Hạn dùng đến ngày"), không gọi API. Cho phép ngày quá khứ (tra lô đã quá hạn) |
| A-5 | String | 0 | 20 | *(trống)* | Chỉ chữ hoa, số, dấu `-` (`^[A-Z0-9-]*$`, tự chuyển chữ hoa); sai → M_02 ("Vị trí") |

> **Cố ý không validate:** không bắt buộc ô nào — mở màn hình không lọc là ca dùng chính. Không kiểm "A-4 phải ≥ hôm nay" vì QA cần tra lô đã quá hạn.

### 4.3 Data Mapping

| ID | Data Source | API ID | API URL | Key / Param | Ghi chú |
|---|---|---|---|---|---|
| A-1 | API | `INV-1` | `GET /api/v1/lots` | `sku` | `sku_id`. Danh sách gợi ý lấy từ master SKU (cache phía client theo phiên) |
| A-2 | API | `INV-1` | `GET /api/v1/lots` | `band` | |
| A-3 | API | `INV-1` | `GET /api/v1/lots` | `status` | Nhiều giá trị nối bằng dấu phẩy |
| A-4, A-6 | API | `INV-1` | `GET /api/v1/lots` | `expiry_before` | A-6 bật → hôm nay (JST) + 7 |
| A-5 | API | `INV-1` | `GET /api/v1/lots` | `location` | So khớp tiền tố phía máy chủ |
| C-1 | API | `INV-1` | `GET /api/v1/lots` | `items[].lot_id` | |
| C-2 | API | `INV-1` | `GET /api/v1/lots` | `items[].sku.sku_id`, `items[].sku.name_vi`, `items[].sku.name_ja` | |
| C-3 | API | `INV-1` | `GET /api/v1/lots` | `items[].sku.temperature_band` | |
| C-4, C-6 | API | `INV-1` | `GET /api/v1/lots` | `items[].expiry_date` | C-6 tính ở client theo ngày JST |
| C-5 | API | `INV-1` | `GET /api/v1/lots` | `items[].sku.expiry_type` | `USE_BY` → 消費 · `BEST_BEFORE` → 賞味 |
| C-7 | API | `INV-1` | `GET /api/v1/lots` | `items[].qty_available`, `items[].qty_received` | |
| C-8 | API | `INV-1` | `GET /api/v1/lots` | `items[].location_code` | |
| C-9 | API | `INV-1` | `GET /api/v1/lots` | `items[].status` | |
| B-1 … B-3 | API | `INV-1` | `GET /api/v1/lots` | `items[]` | Tính ở client trên kết quả trả về |

> - `API ID` / `API URL` tra ở [`_common/api-list.md`](../../_common/api-list.md). INV-1 là API đọc đơn giản, không có file BM-52 riêng.
> - Bảng `lots` + `skus` + `warehouse_locations` (`COLDCHAIN_DB.md`). Lô `qty_available = 0` không trả về trừ khi `status` chứa `scrapped`.

---

## 5. Event

| ID | Given (Pre-condition) | When (Trigger/Action) | Then (Result) | Note |
|---|---|---|---|---|
| **Initializing Process（初期処理）** | | | | |
| - | Vai trò WM, WS, QA hoặc AUD | Mở màn hình không có query string | 1. Hiện skeleton (D-1)<br>2. Gọi `INV-1` với `status=available,quarantine`<br>3. Hiện bảng sắp theo hạn tăng dần, cùng hạn thì theo ngày nhận tăng dần<br>4. Tính B-1 … B-3 | |
| - | Mở từ `DASHBOARD` với `?status=quarantine` hoặc `?near_expiry=1` | Mở màn hình | Điền sẵn A-3 hoặc bật A-6 theo tham số rồi gọi `INV-1` như trên | Tham số lạ bị bỏ qua |
| **Standard Process（通常処理）** | | | | |
| A-1 | - | Gõ ≥ 1 ký tự | Lọc danh sách gợi ý SKU theo mã / tên VI / tên JA; tối đa 20 gợi ý | Không gọi `INV-1` cho tới khi bấm Tìm |
| A-6 | - | Bật checkbox | A-4 = hôm nay + 7, khoá A-4; tắt → mở khoá, xoá A-4 | |
| A-7 | Bộ lọc hợp lệ | Bấm "Tìm" hoặc Enter | 1. Cập nhật query string của URL (để chia sẻ / quay lại giữ bộ lọc)<br>2. Gọi `INV-1` với các tham số khác rỗng<br>3. Thay bảng và B-1 … B-3 | Giữ bảng cũ, hiện spinner nhỏ ở nút trong khi chờ |
| A-8 | - | Bấm "Xoá lọc" | Đưa A-1 … A-6 về mặc định, gọi lại như khởi tạo | |
| C-4 | Đã có dữ liệu | Bấm tiêu đề cột Hạn dùng | Đảo chiều sắp xếp ở client, không gọi lại API | Chỉ cột Hạn dùng sắp xếp được trong 0.1.0 |
| C-1 | - | Bấm mã lô | Chuyển sang `LOT_DETAIL` (`/inventory/{lotId}`) | Nút Back trả về đúng bộ lọc nhờ query string |
| C-10 | Kết quả có lô C-6 ≤ 7 | Hiển thị | Tô nền đỏ nhạt cả dòng, C-6 chữ đỏ đậm; lô quá hạn hiện "Quá hạn n ngày" | Áp dụng cho cả 消費 và 賞味; chặn xuất do màn phân bổ quyết, màn này chỉ hiển thị |
| D-2 | `INV-1` trả `items = []` | Hiển thị | Ẩn bảng, hiện D-2; B-1 … B-3 hiện 0 | |
| **Error Handling（エラー制御）** | | | | |
| A-4, A-5 | Giá trị sai định dạng | Bấm "Tìm" | Hiện D-3 với M_02 (`{field}` = tên ô), viền đỏ ô lỗi, không gọi API | |
| - | Đang gọi `INV-1` | API trả 400 `INVALID` | Hiện D-3 với M_02 theo `details.field` máy chủ trả | Phòng client và máy chủ lệch quy tắc |

> - Mã message tra ở [`_common/error-codes.md`](../../_common/error-codes.md).
> - 401 / 403 / 5xx / mất mạng / skeleton theo [`_common/common-spec.md`](../../_common/common-spec.md), không lặp lại ở đây.

---

## 6. Other Notes

**Phân quyền hiển thị**

| Vai trò | Vào màn hình | Thấy cột / item | Ghi chú |
|---|---|---|---|
| WM | Có | Tất cả | |
| WS | Có | Tất cả | Màn desktop; WS trên máy cầm tay dùng `INBOUND_CHECK` / `OUTBOUND_DISPATCH` |
| QA | Có | Tất cả | |
| AUD | Có | Tất cả, chỉ đọc | Màn này không có thao tác ghi nào |
| ADM, DSP, DRV, CS | Không | — | Menu không hiện; mở URL trực tiếp → trang 403 (M_05) theo `common-spec.md`. Khớp vai trò của `INV-1` ở `api-list.md` |

**Quy tắc liên quan — nơi ở chính thức nằm chỗ khác**

| Mã | Nội dung | Ảnh hưởng tới màn hình |
|---|---|---|
| C1 | Tra cứu tồn theo SKU / lô / hạn / dải / trạng thái / vị trí | Bộ lọc A. `INV-1` đã có tham số `supplier`, `expiry_type`, `page`, `sort` (Q2 đã giải quyết) nhưng bộ lọc nhà cung cấp / loại hạn **chưa vẽ** trên màn hình bản này — cần bổ sung item A + wireframe |
| C3 / BR-EXP-01 | Mỗi SKU khai 賞味 hoặc 消費 | Cột C-5. Màn này chỉ hiển thị; chặn cứng 消費期限 thực hiện ở `ALLOCATE_ORDER` |
| C4 / FR-INV-05 | Trạng thái lô và lịch sử bất biến | Cột C-9; đổi trạng thái ở `LOT_DETAIL` → [`CHANGE_LOT_STATUS_TECH.md`](../technical-design/CHANGE_LOT_STATUS_TECH.md) |
| `spec-conventions.md` §3 | Ba dải nhiệt, quy tắc hạn dùng | Nhãn C-3, C-5 |

**Tiền đề và ranh giới**

- Ngày "hôm nay" và C-6 tính theo giờ JST của trình duyệt đã đồng bộ với đồng hồ đầu trang; máy chủ không trả "số ngày còn lại".
- Ngưỡng cận hạn **7 ngày** là giá trị hiển thị tạm (hằng số cấu hình phía frontend `NEAR_EXPIRY_DAYS`), không phải quy tắc nghiệp vụ trong `spec-conventions.md` §3 — xem Q1.
- Màn hình không xuất CSV (báo cáo "tồn theo hạn / cận hạn" thuộc G1).
- So với prototype LAB-2 (`src/app/(app)/inventory/page.tsx`): thêm lọc SKU / hạn / vị trí, cột loại hạn và số ngày còn, tô cận hạn; **bỏ** nút QA trên bảng.

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ảnh hưởng tới | Người trả lời | Hạn | Trạng thái |
|---|---|---|---|---|---|
| Q1 | Ngưỡng "cận hạn" là bao nhiêu ngày, có khác theo dải nhiệt / loại hạn không (vd. 消費 3 ngày, 賞味 30 ngày)? `spec-conventions.md` §3 nay đặt 7 ngày (giả định, chờ khách chốt) | A-6, B-2, C-10 | BrSE → khách | 2026-12-13 | open |
| Q2 | `INV-1` chưa có tham số `supplier`, `expiry_type`, `page`, `sort`. C1 yêu cầu lọc theo nhà cung cấp và loại hạn; số lô có thể lên vài nghìn. Bổ sung vào `api-list.md`? → **Đã giải quyết:** `api-list.md` khai `INV-1` có `supplier`, `expiry_type`, `page`, `sort`. Còn việc: thêm bộ lọc vào mục 4 + wireframe | A, C-12 | Tech Lead | 2026-12-13 | resolved |
