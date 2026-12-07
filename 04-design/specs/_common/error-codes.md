# Bảng mã lỗi và thông báo — Product B

> File dùng chung theo quy ước của BM-2-901-51/52. Spec feature chỉ dùng mã có ở đây.
> Prototype LAB-2 đã dùng 4 tiền tố lỗi từ hàm DB (`INVALID`, `FORBIDDEN`, `BLOCKED`, `DUPLICATE` — `src/lib/api/api-responses.ts`);
> hệ thống thật giữ cùng cách ánh xạ HTTP và thêm mã lý do nghiệp vụ.

## 1. Mã lỗi API (`error.code`)

Response lỗi: `{ "error": { "code": "BLOCKED", "reason": "BR_DATE_REVERSAL", "message_id": "M_21", "details": {...} } }`

| Mã | HTTP | Khi nào |
|---|---|---|
| `INVALID` | 400 | Thiếu trường, sai định dạng, sai kiểu |
| `UNAUTHENTICATED` | 401 | Chưa đăng nhập / phiên hết hạn |
| `FORBIDDEN` | 403 | Vai trò không được làm thao tác này, hoặc tự duyệt đề xuất của mình |
| `NOT_FOUND` | 404 | Không có bản ghi (hoặc không có quyền xem — trả 404 để không lộ sự tồn tại) |
| `BLOCKED` | 409 | Vi phạm quy tắc nghiệp vụ — luôn kèm `reason` ở mục 2 |
| `DUPLICATE` | 409 | Trùng khoá nghiệp vụ (mã lô, file logger cùng hash, idempotency key) |
| `STALE` | 409 | Dữ liệu đã đổi từ lúc mở màn hình (tồn đã bị phân bổ, tuyến đã phát hành bản mới) |
| `EXTERNAL_UNAVAILABLE` | 502 | Dịch vụ ngoài lỗi / quá thời gian (bản đồ, IdP, mail relay) |
| `INTERNAL` | 500 | Lỗi không lường trước — log kèm correlation ID |

## 2. Mã lý do nghiệp vụ (`reason`, đi với `BLOCKED` hoặc kết quả kiểm tra)

| Reason | Nghiệp vụ | Thông báo |
|---|---|---|
| `BR_USE_BY_EXPIRED` | 消費期限 ≤ ngày giao yêu cầu | M_20 |
| `BR_DATE_REVERSAL` | 日付逆転: hạn lô < hạn lớn nhất đã giao cho khách × SKU | M_21 |
| `BR_DELIVERY_WINDOW` | Quá hạn chót theo khung hạn 1/3, 1/2 | M_22 |
| `BR_NO_WINDOW_RULE` | Hợp đồng khách – SKU chưa chốt quy tắc khung hạn | M_23 |
| `BR_LOT_NOT_AVAILABLE` | Lô đang cách ly / đã huỷ | M_24 |
| `BR_BAND_MISMATCH` | Dải nhiệt lô / vị trí / khoang xe không khớp SKU | M_25 |
| `BR_INSUFFICIENT_QTY` | Không đủ tồn khả dụng | M_26 |
| `BR_SCAN_MISMATCH` | Quét sai lô so với phân bổ | M_27 |
| `BR_VEHICLE_TEMP_OUT_OF_BAND` | Nhiệt khoang xe ngoài dải khi xuất | M_28 |
| `BR_SEAL_MISSING` | Thiếu số seal | M_29 |
| `BR_INBOUND_TEMP_OUT_OF_BAND` | Nhiệt hàng nhập ngoài dải → **cách ly** (không phải lỗi) | M_30 |
| `BR_PACKAGE_DAMAGED` | Bao bì hỏng → **từ chối nhận** | M_31 |
| `BR_TRACE_RICE_MISSING` | Thiếu nguồn gốc gạo | M_32 |
| `BR_TRACE_BEEF_FORMAT` | Mã cá thể bò không đúng 10 chữ số | M_33 |
| `BR_INVALID_STATUS_TRANSITION` | Chuyển trạng thái lô không hợp lệ | M_34 |
| `BR_SELF_APPROVAL` | Người đề xuất tự duyệt | M_35 |
| `BR_DRIVER_CONTINUOUS` | Lái liên tục > 4h chưa nghỉ đủ 30 phút | M_40 |
| `BR_DRIVER_DAILY_BINDING` | Ràng buộc ngày > 13h (cứng > 15h) | M_41 |
| `BR_DRIVER_REST` | Nghỉ giữa 2 ca < 11h (cứng < 9h) | M_42 |
| `BR_DRIVER_DRIVING_2DAY` | Giờ lái TB 2 ngày > 9h | M_43 |
| `BR_DRIVER_DRIVING_2WEEK` | Giờ lái TB 2 tuần > 44h/tuần | M_44 |
| `BR_DRIVER_MONTHLY_BINDING` | Ràng buộc tháng > 284h (hoặc mức thỏa thuận) | M_45 |
| `BR_ROUTE_ESTIMATE_OVER_24H` | Ước tính tuyến quá 24h | M_46 |
| `BR_TIME_WINDOW` | Đến điểm giao ngoài khung giờ nhận | M_47 |
| `BR_COMPARTMENT_BAND` | Đơn cần dải nhiệt mà xe không có khoang | M_48 |
| `BR_CAPACITY_EXCEEDED` | Tải trọng / sức chứa khoang xe không đủ | M_49 |
| `BR_POINT_NO_COORDINATES` | Điểm giao chưa có toạ độ, không tính được quãng đường | M_51 |
| `BR_EVENT_ORDER` | Sự kiện ca sai thứ tự (vd. kết thúc nghỉ khi chưa bắt đầu nghỉ) | M_52 |
| `BR_LOCATION_INVALID` | Vị trí cất không tồn tại / đang đóng / là khu cách ly khi nhận hàng đạt | M_38 |
| `BR_QTY_MISMATCH` | Số lượng quét khi xuất khác số lượng phân bổ | M_39 |

Mức độ: quy tắc giờ lái có **mức cứng** (chặn phát hành) và **mức cảnh báo** (cho phát hành, hiển thị vàng). Chi tiết ở
`delivery-scheduling/technical-design/VALIDATE_DRIVER_HOURS_TECH.md`.

## 3. Thông báo hiển thị (`message_id`)

| ID | Loại | Nội dung (VI) |
|---|---|---|
| M_01 | Lỗi | Vui lòng nhập {field}. |
| M_02 | Lỗi | {field} không đúng định dạng. |
| M_03 | Lỗi | {field} phải trong khoảng {min} – {max}. |
| M_04 | Lỗi | Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại. |
| M_05 | Lỗi | Bạn không có quyền thực hiện thao tác này. |
| M_06 | Lỗi | Không tìm thấy dữ liệu. |
| M_07 | Lỗi | Dữ liệu đã thay đổi. Vui lòng tải lại màn hình. |
| M_08 | Lỗi | Không kết nối được máy chủ. Vui lòng thử lại. |
| M_09 | Lỗi | Dịch vụ {service} đang lỗi. Vui lòng thử lại sau. |
| M_10 | Thành công | Đã lưu. |
| M_11 | Xác nhận | Bạn có chắc muốn {action}? |
| M_12 | Lỗi | {field} đã tồn tại. |
| M_20 | Chặn | Lô {lot} quá 消費期限 ({expiry}) so với ngày giao {date}. |
| M_21 | Chặn | 日付逆転: lô {lot} hạn {expiry} cũ hơn lô đã giao cho {customer} (hạn {last_expiry}). |
| M_22 | Chặn | Lô {lot} quá hạn chót giao theo quy tắc {rule} ({deadline}). |
| M_23 | Chặn | Hợp đồng {customer} – {sku} chưa có quy tắc khung hạn. Chuyển business review. |
| M_24 | Chặn | Lô {lot} đang {status}, không thể xuất. |
| M_25 | Chặn | Dải nhiệt không khớp: cần {band}. |
| M_26 | Chặn | Không đủ tồn: cần {need}, còn {available}. |
| M_27 | Chặn | Mã lô quét {scanned} không khớp lô phân bổ {expected}. |
| M_28 | Chặn | Nhiệt khoang xe {temp}°C ngoài dải {band}. |
| M_29 | Lỗi | Vui lòng nhập số seal. |
| M_30 | Cảnh báo | Nhiệt {temp}°C ngoài dải {band}. Lô được nhận nhưng chuyển CÁCH LY chờ QA. |
| M_31 | Cảnh báo | Bao bì không đạt. Dòng hàng bị TỪ CHỐI, không tạo lô. |
| M_32 | Lỗi | Hàng gạo bắt buộc nhập nguồn gốc. |
| M_33 | Lỗi | Mã cá thể bò phải đúng 10 chữ số. |
| M_34 | Chặn | Không thể chuyển lô từ {from} sang {to}. |
| M_35 | Chặn | Người đề xuất không được tự duyệt. |
| M_36 | Lỗi | File đã được import trước đó ({uploaded_at}). |
| M_37 | Cảnh báo | Đã nhận {rows} bản ghi, loại {rejected} dòng lỗi. |
| M_38 | Chặn | Vị trí {location} không dùng được ({cause}). |
| M_39 | Chặn | Số lượng quét {scanned} khác số lượng phân bổ {expected} của lô {lot}. |
| M_40 | Vi phạm | Tài xế {driver}: lái liên tục {hours}h chưa nghỉ đủ 30 phút ({from}–{to}). |
| M_41 | Vi phạm | Tài xế {driver}: thời gian ràng buộc ngày {hours}h vượt {limit}h. |
| M_42 | Vi phạm | Tài xế {driver}: nghỉ giữa 2 ca {hours}h, cần ≥ {limit}h. |
| M_43 | Vi phạm | Tài xế {driver}: giờ lái trung bình 2 ngày {hours}h vượt 9h. |
| M_44 | Vi phạm | Tài xế {driver}: giờ lái trung bình 2 tuần {hours}h/tuần vượt 44h. |
| M_45 | Vi phạm | Tài xế {driver}: ràng buộc tháng dự kiến {hours}h vượt {limit}h. |
| M_46 | Chặn | Tuyến {route} ước tính quá 24h, không thể phát hành. |
| M_47 | Vi phạm | Điểm {point}: dự kiến đến {eta}, ngoài khung giờ nhận {window}. |
| M_48 | Chặn | Xe {vehicle} không có khoang {band}. |
| M_49 | Chặn | Xe {vehicle} vượt sức chứa khoang {band}: {load} / {capacity}. |
| M_51 | Chặn | Điểm giao {point} chưa có toạ độ. |
| M_52 | Lỗi | Thao tác {event} không hợp lệ ở trạng thái ca hiện tại. |
| M_50 | Cảnh báo | Cảnh báo nhiệt {device}: quá hạn review 15 phút. |

## 4. Mã loại dòng khi import CSV logger (`rejected[].reason`)

Không phải lỗi API — file vẫn import, dòng lỗi được liệt kê kèm số dòng (E1).

| Mã | Khi nào |
|---|---|
| `BAD_COLUMN_COUNT` | Sai số cột |
| `UNKNOWN_DEVICE` | Mã logger không có trong `logger_devices` |
| `DEVICE_INACTIVE` | Logger ngoài thời gian hiệu lực vận hành |
| `BAD_TIMESTAMP` | Thời điểm không đúng định dạng / không quy đổi được theo múi giờ thiết bị |
| `BAD_VALUE` | Giá trị nhiệt không phải số hoặc ngoài khoảng đo vật lý (-60…60°C) |
| `NO_BAND_VERSION` | Không có bản ngưỡng dải nhiệt hiệu lực tại thời điểm đo |
| `DUPLICATE_READING` | Trùng (device_id, recorded_at) với dòng trước **trong cùng file** |

Bản ghi hợp lệ nhưng đã có trong DB (file tải chồng thời gian) **không** phải dòng lỗi: đếm vào `rows_duplicate` (xem `IMPORT_LOGGER_FILE_TECH.md`).
