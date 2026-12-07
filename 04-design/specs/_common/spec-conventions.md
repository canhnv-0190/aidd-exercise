# Quy ước chung của bộ spec Product B

> File mới tạo cho LAB-4 (không có trong spec-standard). Mọi spec trong `specs/` bám theo file này để mã, tên bảng,
> tên API và ngưỡng nghiệp vụ khớp nhau giữa các feature.

## 1. Feature, màn hình, mã tài liệu

| Feature (thư mục) | Mã frontmatter | Màn hình (Screen ID) | Technical design (FUNC_ID) | Nguồn LAB-1 |
|---|---|---|---|---|
| `auth` | `SPEC-AUTH-nnn` | `LOGIN` | — | A1 |
| `dashboard` | `SPEC-DASH-nnn` | `DASHBOARD` | — | G1 (rút gọn) |
| `inbound` | `SPEC-INB-nnn` | `INBOUND_CHECK` | `RECEIVE_INBOUND` | B1, B2, B3 |
| `inventory` | `SPEC-INV-nnn` | `INVENTORY_LIST`, `LOT_DETAIL` | `CHANGE_LOT_STATUS` | C1, C3, C4 |
| `outbound` | `SPEC-OUT-nnn` | `ORDER_ALLOCATION`, `OUTBOUND_DISPATCH` | `ALLOCATE_ORDER`, `DISPATCH_ORDER` | D1–D4, D6, A10 |
| `temperature` | `SPEC-TMP-nnn` | `ALARM_QUEUE` | `IMPORT_LOGGER_FILE` | E1, E2, E4 |
| `delivery-scheduling` | `SPEC-DLV-nnn` | `ROUTE_PLANNING`, `DRIVER_SCHEDULE` | `VALIDATE_DRIVER_HOURS`, `OPTIMIZE_ROUTES` | F1–F7 |
| dùng chung | `SPEC-SYS-nnn` | — | — | — |

- Feature folder tiếng Anh kebab-case. Mỗi feature có `README.md` link các tài liệu của nó.
- Đường dẫn theo QC-01 0.32.0: `specs/{feature}/screen-specification/{SCREEN_ID}_SPEC.md`, ảnh ở
  `specs/{feature}/screen-specification/assets/{SCREEN_ID}_layout.png` và `_annotated.png`;
  `specs/{feature}/technical-design/{FUNC_ID}_TECH.md`; `specs/system-design/api-design/{feature}/{API_ID}_API.md`
  (API_ID viết dạng file `OUT-3` → `OUT_3_API.md`); DB dùng chung ở `specs/system-design/database-design/COLDCHAIN_DB.md`.
- Frontmatter: `version: "0.1.0"`, `updated: 2026-12-06`, `updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"`.
  Cột `Approve` để trống (khách chưa duyệt).
- Ngôn ngữ: tiếng Việt; thuật ngữ nghiệp vụ Nhật giữ nguyên (賞味期限, 消費期限, 日付逆転, 車上/軒先…). Nhãn giao diện
  tiếng Việt trong spec; bản tiếng Nhật qua i18n (NFR: Nhật + Việt).

## 2. Vai trò (RBAC — `01-estimate/02-function-list/role-list.md`)

`ADM` quản trị · `WM` quản lý kho · `WS` nhân viên kho (máy dùng chung) · `QA` chất lượng/HACCP · `DSP` điều phối ·
`DRV` tài xế (thiết bị quản lý) · `CS` CSKH · `AUD` kiểm toán (chỉ đọc). Quy tắc cứng: người đề xuất không tự duyệt;
WS không giải phóng hàng cách ly; DSP không bỏ qua ràng buộc cứng; AUD không sửa dữ liệu.

## 3. Ngưỡng và quy tắc nghiệp vụ dùng chung (không được tự đổi trong spec feature)

**Ba dải nhiệt** (A4, có phiên bản theo ngày hiệu lực; giao dịch lưu `band_version_id` đã dùng):

| Mã | Tên | Dưới | Trên |
|---|---|---|---|
| `AMBIENT` | 常温 · thường | 15°C | 25°C |
| `CHILLED` | 冷蔵 · mát | 0°C | 5°C |
| `FROZEN` | 冷凍 · đông | — | -18°C |

Biên được tính là **trong dải** (5.0°C với CHILLED là đạt; 5.1°C là vượt).

**Hạn dùng.** `USE_BY` (消費期限): lô có hạn ≤ ngày giao yêu cầu → chặn cứng. `BEST_BEFORE` (賞味期限): chỉ cảnh báo, chặn theo khung hạn.

**Khung hạn giao** (A10, BR-DELWIN-01): `ONE_THIRD` / `ONE_HALF` → hạn chót giao = ngày sản xuất + floor(thời hạn × 1/3 hoặc 1/2),
thời hạn = hạn dùng − ngày sản xuất (ngày); `LABEL_DATE_ONLY` → chỉ cần chưa quá hạn ghi nhãn; hợp đồng chưa có quy tắc → **không phân bổ**,
chuyển business review.

**日付逆転禁止** (D3, D4): so hạn dùng của lô định giao với **hạn dùng lớn nhất đã giao cho cùng khách × SKU** trong
`shipment_history` (bất biến). Lô có hạn **nhỏ hơn** → chặn. Bằng → cho phép. Không mượn lịch sử của khách khác.
Mốc = `max(expiry_date)` của các dòng `SHIPPED` / `OPENING_BALANCE` chưa bị đảo (prototype lấy lần giao gần nhất theo thời gian — đổi có chủ đích, chỉ khác khi đã có ngoại lệ). Kiểm ở cả phân bổ (OUT-3) và kiểm xuất (OUT-4).
Ngoại lệ phải có WM duyệt, người đề xuất ≠ người duyệt, lưu `date_reversal_exceptions`.

**Thứ tự loại lô khi phân bổ** (D2): 消費期限 → dải nhiệt → cách ly → khung hạn → 日付逆転 → còn lại xếp FEFO (hạn sớm trước, cùng hạn thì nhận trước).

**Cận hạn (hiển thị):** còn ≤ 7 ngày tới hạn dùng → tô nền đỏ nhạt, số ngày đỏ đậm trên `INVENTORY_LIST` (giả định, chờ khách chốt).

**Thứ tự khoá dòng chung** (tránh deadlock giữa phân bổ, kiểm xuất, đổi trạng thái lô): `delivery_orders` (theo `order_id`) → advisory lock khách × SKU → `lots` (theo `lot_id` tăng dần). Tồn bị trừ lúc phân bổ (OUT-3); kiểm xuất không trừ lần nữa.

**Giờ lái 2024** (F1 — 改善基準告示 sửa đổi, hiệu lực 2024-04-01; lưu `driving_rule_versions`, tuyến phát hành gắn phiên bản đã dùng):

| Mã quy tắc | Nội dung | Ngưỡng |
|---|---|---|
| `R_ANNUAL_BINDING` | Thời gian ràng buộc (拘束時間) năm | ≤ 3.300h (thỏa thuận lao động: ≤ 3.400h) |
| `R_MONTHLY_BINDING` | Ràng buộc tháng | ≤ 284h (thỏa thuận: ≤ 310h, tối đa 6 tháng/năm; tháng vượt 284h không quá 3 tháng liên tiếp) |
| `R_DAILY_BINDING` | Ràng buộc ngày | cơ bản ≤ 13h, tối đa 15h; > 14h tối đa 2 lần/tuần (mục tiêu) |
| `R_REST` | Nghỉ giữa 2 ca (休息期間) | cơ bản ≥ 11h liên tục, tối thiểu 9h |
| `R_DRIVING_2DAY` | Giờ lái trung bình 2 ngày | ≤ 9h/ngày |
| `R_DRIVING_2WEEK` | Giờ lái trung bình 2 tuần | ≤ 44h/tuần |
| `R_CONTINUOUS` | Lái liên tục (連続運転) | ≤ 4h, sau đó nghỉ tổng ≥ 30 phút (mỗi lần ≥ ~10 phút) |
| `R_OVERTIME_ANNUAL` | Làm thêm giờ năm (労基法) | ≤ 960h |
| `R_ESTIMATE_24H` | Ước tính tuyến (F3) | Ước tính quá 24h → không phát hành |

Sự cố bất khả kháng (F8, 予期し得ない事象): ghi riêng, **không ghi đè** `route_violations`. 告示 cho phép loại thời gian xử lý sự cố (có bản ghi khách quan) khỏi ràng buộc ngày, trung bình 2 ngày và lái liên tục — vì vậy báo cáo tuân thủ hiển thị **cả kết quả thô lẫn kết quả sau khi loại trừ** khoảng thời gian sự cố đã được DSP duyệt.

`R_ANNUAL_BINDING` và `R_OVERTIME_ANNUAL` lưu trong phiên bản quy tắc nhưng v0.1 **không** sinh vi phạm (cần dữ liệu chấm công cả năm). Các ngoại lệ của 告示 (đường dài 16h/nghỉ 8h, nghỉ chia, 2 tài xế, phà) chưa hỗ trợ — validator áp mức thường, chặt hơn luật. Ngưỡng đã đối chiếu trang MHLW https://driver-roudou-jikan.mhlw.go.jp/truck/notice; cách tính trung bình 2 ngày / 2 tuần cần đối chiếu thêm 解釈通達 基発1223第3号.

**Cảnh báo nhiệt** (E4): các bản ghi ngoài dải liên tiếp của cùng logger gộp thành 1 cảnh báo (first/last/peak/count);
hạn review lần đầu = **lúc import file xong (`logger_uploads.processed_at`) + 15 phút** — không tính từ `first_at` vì CSV được upload sau ca, tính từ `first_at` thì mọi cảnh báo quá hạn ngay khi tạo (`first_at` vẫn lưu cho báo cáo HACCP); quá hạn → đánh dấu quá hạn, gửi mail relay. File trùng hash SHA-256 → từ chối, không tạo bản ghi.

## 4. Danh sách API và mã lỗi

- API: [`api-list.md`](./api-list.md) — spec màn hình chỉ dùng API ID có trong danh sách này.
- Mã lỗi / thông báo: [`error-codes.md`](./error-codes.md) — không tự chế mã mới trong spec feature.
- Sự kiện dùng chung mọi màn hình: [`common-spec.md`](./common-spec.md).

## 5. Bảng dữ liệu (tên vật lý — chi tiết ở `COLDCHAIN_DB.md`)

Master: `users`, `user_roles`, `temperature_band_versions`, `skus`, `customers`, `delivery_points`, `suppliers`,
`customer_sku_agreements`, `warehouse_locations`, `logger_devices`, `vehicles`, `vehicle_compartments`, `drivers`,
`driving_rule_versions`.
Giao dịch: `inbound_appointments`, `inbound_lines`, `inbound_checks`, `lots`, `lot_events`, `delivery_orders`, `order_lines`,
`order_line_allocations`, `date_reversal_exceptions`, `dispatch_checks`, `shipment_history`, `logger_uploads`,
`temperature_readings` (partition theo tháng), `alarms`, `alarm_reviews`, `route_plans`, `routes`, `route_stops`,
`route_violations`, `driver_work_events`, `force_majeure_incidents`, `audit_events`.

Bảng sự kiện (`lot_events`, `shipment_history`, `inbound_checks`, `dispatch_checks`, `alarm_reviews`, `driver_work_events`,
`audit_events`) **chỉ ghi thêm**; sửa = ghi sự kiện đảo có người duyệt.

## 6. Wireframe

- Mỗi màn hình một file `specs/_common/wireframes/{SCREEN_ID}.html`, dùng chung `wireframe.css`, chỉ màu xám + 1 màu nhấn.
- Mỗi item có huy hiệu `<span class="tag">A-2</span>` khớp đúng ID ở mục 4 của screen spec.
- Chụp ảnh bằng Chrome headless (xem `wireframes/README.md`): `?clean` ẩn huy hiệu → `{SCREEN_ID}_layout.png`;
  không tham số → `{SCREEN_ID}_annotated.png`.
- Màn hình desktop rộng 1440px; màn mobile (`INBOUND_CHECK`, `OUTBOUND_DISPATCH`, `DRIVER_SCHEDULE`) khung 390px.
- Dữ liệu mẫu trong wireframe lấy từ seed prototype (SKU `CHI-002`, khách `CUS-003`…), không dùng dữ liệu thật.
