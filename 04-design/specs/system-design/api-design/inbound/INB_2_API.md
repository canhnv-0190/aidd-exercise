---
id: SPEC-INB-003
title: API ghi kết quả kiểm hàng nhập
type: system
subtype: api-design
api_id: INB-2
endpoint: /api/v1/inbound/checks
method: POST
media_type: multipart/form-data
feature: inbound
screen_id: [INBOUND_CHECK]
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-INB-001, SPEC-INB-002]
---

# INB-2 — POST /api/v1/inbound/checks

> Biểu mẫu: **BM-2-901-52 v01** — API Design · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | Khởi tạo từ B2, B3, B4; phát triển từ `POST /api/inbound/checks` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. 内容 / Description

Ghi kết quả kiểm **một** dòng hàng nhập và để hệ thống tự quyết định `ACCEPTED` (tạo lô khả dụng) / `QUARANTINED` (tạo lô cách ly ở khu -Q cùng dải) / `REJECTED` (không tạo lô). Được màn hình `INBOUND_CHECK` gọi khi WS / WM bấm "Ghi kết quả kiểm". Ba kết quả nghiệp vụ đều là **thành công** (201) — cách ly và từ chối là kết quả kiểm, không phải lỗi. Lỗi chỉ trả khi request không ghi được (thiếu dữ liệu, thiếu truy xuất, sai vị trí, trùng lô, dòng đã kiểm…).

Xử lý chi tiết từng bước: [`RECEIVE_INBOUND_TECH.md`](../../../inbound/technical-design/RECEIVE_INBOUND_TECH.md). Prototype LAB-2 nhận JSON thuần (không ảnh, không idempotency key) và gọi hàm DB `receive_inbound()`; bản thật nhận multipart để gửi ảnh trong cùng request.

**Xác thực:** Session cookie HttpOnly (sau OIDC, [`LOGIN_SPEC.md`](../../../auth/screen-specification/LOGIN_SPEC.md)). Vai trò được gọi: `WS`, `WM`. Request ghi kèm header `X-CSRF-Token` theo [`_common/api-conventions.md`](../../../_common/api-conventions.md).

---

## 3. Request Params

| No. | Param Type | Key | Data Type | Values | Description | Note |
|---|---|---|---|---|---|---|
| 1 | Header Parameters | `Idempotency-Key` | string | `6f1c2a7e-3b9d-4c55-9a0e-2f4b8d1c7a10` | UUID v4 do client sinh **một lần mỗi lần mở form**; giữ nguyên khi gửi lại sau lỗi mạng. Cùng key + cùng nội dung → trả lại kết quả cũ (200); cùng key + khác nội dung → 409 `DUPLICATE` | |
| 2 | Header Parameters | `X-Correlation-Id` | string | `c0a8-5e21-7f3c-21a9` | Mã truy vết; không gửi thì máy chủ tự sinh và trả lại ở header response | `[optional]` |
| 3 | Form Parameters | `payload` | text | *(JSON — các dòng 4–15)* | Phần JSON của multipart, `Content-Type: application/json`. Các khoá dưới đây nằm trong phần này | |
| 4 | Body Parameters | `line_id` | string | `IL-02-1` | Mã dòng nhập `PENDING`. 1–30 ký tự | |
| 5 | Body Parameters | `lot_id` | string | `LOT-CHI001-261206-01` | Mã lô kho, mẫu `^[A-Z0-9][A-Z0-9-]{2,29}$` (máy chủ chuyển chữ hoa). Bắt buộc khi `package_ok = true`; khi `false` bị bỏ qua | `[optional]` khi `package_ok = false` |
| 6 | Body Parameters | `supplier_lot` | string | `B-0414` | Lô của nhà cung cấp in trên thùng. 1–30 ký tự sau `trim` | |
| 7 | Body Parameters | `qty` | Integer | `30` | Số lượng nhận, đơn vị `package_unit` của SKU. 1–99999. Được phép khác `expected_qty` | |
| 8 | Body Parameters | `production_date` | string | `2026-12-05` | `YYYY-MM-DD`. Từ `2000-01-01` đến hôm nay (JST) | |
| 9 | Body Parameters | `expiry_date` | string | `2026-12-10` | `YYYY-MM-DD`. Là 賞味期限 hoặc 消費期限 tuỳ `skus.expiry_type`. `production_date` ≤ giá trị ≤ `production_date` + 1825 ngày | |
| 10 | Body Parameters | `measured_temp_c` | string | `3.8` | Nhiệt độ đo (°C), số thập phân, làm tròn 1 chữ số (half-up). -60.0 – 60.0. Gửi dạng số JSON hoặc chuỗi số | |
| 11 | Body Parameters | `package_ok` | boolean | `true` | `false` → kết quả `REJECTED`, không tạo lô | |
| 12 | Body Parameters | `location_code` | string | `C-01-03` | Vị trí cất. 1–20 ký tự. Bắt buộc khi `package_ok = true`; phải tồn tại, đang mở, không phải khu cách ly, cùng dải SKU. Khi kết quả `QUARANTINED`, máy chủ bỏ qua giá trị này và chọn vị trí cách ly | `[optional]` khi `package_ok = false` |
| 13 | Body Parameters | `rice_origin` | string | `Niigata, Uonuma` | Nguồn gốc gạo (BR-TRACE-01). 1–100 ký tự sau `trim`. Bắt buộc khi SKU làn `rice` và `package_ok = true`; SKU làn khác → bị bỏ qua | `[optional]` |
| 14 | Body Parameters | `beef_individual_id` | string | `1234567891` | Mã cá thể bò 個体識別番号 (BR-TRACE-02), đúng `^[0-9]{10}$`. Bắt buộc khi SKU làn `beef` và `package_ok = true`; đã gửi thì luôn kiểm mẫu | `[optional]` |
| 15 | Body Parameters | `note` | string | `Thùng ngoài ẩm, hàng bên trong nguyên` | Ghi chú tự do, 0–500 ký tự | `[optional]` |
| 16 | Form Parameters | `photos` | file | `img_0944_1.jpg` | Ảnh hàng / bao bì; lặp phần `photos` tối đa 3 lần. JPEG hoặc PNG (kiểm magic bytes), mỗi tệp ≤ 5 MB | `[optional]` |

> - Mọi param mặc định bắt buộc; `[optional]` ghi ở cột `Note`.
> - `Body Parameters` dòng 4–15 là khoá trong phần JSON `payload` của multipart (dòng 3).
> - `Param Type` / `Data Type` theo bảng ở template BM-2-901-52 và [`_common/api-conventions.md`](../../../_common/api-conventions.md).

---

## 4. Responses

Định dạng lỗi theo [`error-codes.md`](../../../_common/error-codes.md) §1: `{ "error": { "code", "reason", "message_id", "details" } }`.

| No. | Status Code | Description | Example response | Note |
|---|---|---|---|---|
| 1 | 201 | Ghi xong — `ACCEPTED` | <pre>{<br>  "check_id": 1042,<br>  "line_id": "IL-02-1",<br>  "decision": "ACCEPTED",<br>  "reason": null,<br>  "message_id": "M_10",<br>  "lot_id": "LOT-CHI001-261206-01",<br>  "lot_status": "available",<br>  "location_code": "C-01-03",<br>  "measured_temp_c": 3.8,<br>  "band": { "code": "CHILLED", "band_version_id": 3, "min_c": 0.0, "max_c": 5.0 },<br>  "photo_count": 1,<br>  "checked_at": "2026-12-06T09:45:12+09:00"<br>}</pre> | `band` = phiên bản ngưỡng đã dùng (lưu ở `inbound_checks` và `lots`). Header `X-Correlation-Id` |
| 2 | 201 | Ghi xong — `QUARANTINED` (nhiệt ngoài dải) | <pre>{<br>  "check_id": 1043,<br>  "line_id": "IL-01-2",<br>  "decision": "QUARANTINED",<br>  "reason": "BR_INBOUND_TEMP_OUT_OF_BAND",<br>  "message_id": "M_30",<br>  "message_params": { "temp": "7.2", "band": "CHILLED" },<br>  "lot_id": "LOT-CHI002-261206-01",<br>  "lot_status": "quarantine",<br>  "location_code": "C-Q-01",<br>  "measured_temp_c": 7.2,<br>  "band": { "code": "CHILLED", "band_version_id": 3, "min_c": 0.0, "max_c": 5.0 },<br>  "photo_count": 0,<br>  "checked_at": "2026-12-06T09:52:40+09:00"<br>}</pre> | `location_code` là vị trí cách ly do máy chủ chọn, không phải vị trí client gửi |
| 3 | 201 | Ghi xong — `REJECTED` (bao bì không đạt) | <pre>{<br>  "check_id": 1044,<br>  "line_id": "IL-01-1",<br>  "decision": "REJECTED",<br>  "reason": "BR_PACKAGE_DAMAGED",<br>  "message_id": "M_31",<br>  "lot_id": null,<br>  "lot_status": null,<br>  "location_code": null,<br>  "measured_temp_c": 3.1,<br>  "band": { "code": "CHILLED", "band_version_id": 3, "min_c": 0.0, "max_c": 5.0 },<br>  "photo_count": 2,<br>  "checked_at": "2026-12-06T10:03:05+09:00"<br>}</pre> | Không tạo lô; dòng nhập vẫn `DONE` |
| 4 | 200 | Gửi lại cùng `Idempotency-Key` và cùng nội dung | <pre>{<br>  "check_id": 1042,<br>  "line_id": "IL-02-1",<br>  "decision": "ACCEPTED",<br>  "reason": null,<br>  "message_id": "M_10",<br>  "lot_id": "LOT-CHI001-261206-01",<br>  "lot_status": "available",<br>  "location_code": "C-01-03",<br>  "measured_temp_c": 3.8,<br>  "band": { "code": "CHILLED", "band_version_id": 3, "min_c": 0.0, "max_c": 5.0 },<br>  "photo_count": 1,<br>  "checked_at": "2026-12-06T09:45:12+09:00"<br>}</pre> | Đúng nội dung response lần đầu; không ghi thêm gì. Header `Idempotent-Replayed: true` |
| 5 | 400 | Thiếu / sai định dạng / ngoài khoảng | <pre>{<br>  "error": {<br>    "code": "INVALID",<br>    "reason": null,<br>    "message_id": "M_03",<br>    "details": {<br>      "field": "measured_temp_c",<br>      "fields": [<br>        { "field": "measured_temp_c", "message_id": "M_03", "min": "-60.0", "max": "60.0" },<br>        { "field": "supplier_lot", "message_id": "M_01" }<br>      ]<br>    }<br>  }<br>}</pre> | `details.field` = trường đầu tiên lỗi; `fields[]` = mọi trường lỗi. Gồm cả: thiếu `Idempotency-Key`, ảnh sai loại / quá 5 MB / quá 3 tệp |
| 6 | 401 | Chưa đăng nhập / phiên hết hạn | <pre>{<br>  "error": {<br>    "code": "UNAUTHENTICATED",<br>    "reason": null,<br>    "message_id": "M_04",<br>    "details": {}<br>  }<br>}</pre> | Client chuyển LOGIN theo common-spec |
| 7 | 403 | Vai trò không phải WS / WM | <pre>{<br>  "error": {<br>    "code": "FORBIDDEN",<br>    "reason": null,<br>    "message_id": "M_05",<br>    "details": {}<br>  }<br>}</pre> | |
| 8 | 404 | Không có dòng nhập `line_id` | <pre>{<br>  "error": {<br>    "code": "NOT_FOUND",<br>    "reason": null,<br>    "message_id": "M_06",<br>    "details": { "field": "line_id" }<br>  }<br>}</pre> | |
| 9 | 409 | Gạo thiếu nguồn gốc | <pre>{<br>  "error": {<br>    "code": "BLOCKED",<br>    "reason": "BR_TRACE_RICE_MISSING",<br>    "message_id": "M_32",<br>    "details": { "field": "rice_origin", "sku_id": "AMB-001" }<br>  }<br>}</pre> | Không ghi gì (rollback) |
| 10 | 409 | Mã cá thể bò không đúng 10 chữ số | <pre>{<br>  "error": {<br>    "code": "BLOCKED",<br>    "reason": "BR_TRACE_BEEF_FORMAT",<br>    "message_id": "M_33",<br>    "details": { "field": "beef_individual_id", "sku_id": "CHI-001" }<br>  }<br>}</pre> | Không ghi gì |
| 11 | 409 | Vị trí khác dải nhiệt của SKU | <pre>{<br>  "error": {<br>    "code": "BLOCKED",<br>    "reason": "BR_BAND_MISMATCH",<br>    "message_id": "M_25",<br>    "details": { "field": "location_code", "band": "CHILLED", "location_band": "FROZEN" }<br>  }<br>}</pre> | `{band}` trong M_25 = `details.band`. Chỉ xảy ra với kết quả ACCEPTED |
| 12 | 409 | Vị trí không tồn tại / đang đóng / là khu cách ly khi kết quả `ACCEPTED` | <pre>{<br>  "error": {<br>    "code": "BLOCKED",<br>    "reason": "BR_LOCATION_INVALID",<br>    "message_id": "M_38",<br>    "details": { "field": "location_code", "location": "C-09-99", "cause": "closed" }<br>  }<br>}</pre> | `{cause}` = không tồn tại / đang đóng / khu cách ly. Không ghi gì |
| 13 | 409 | Mã lô kho đã tồn tại | <pre>{<br>  "error": {<br>    "code": "DUPLICATE",<br>    "reason": null,<br>    "message_id": "M_12",<br>    "details": { "field": "lot_id", "value": "LOT-CHI001-261206-01" }<br>  }<br>}</pre> | |
| 14 | 409 | `Idempotency-Key` đã dùng cho nội dung khác | <pre>{<br>  "error": {<br>    "code": "DUPLICATE",<br>    "reason": null,<br>    "message_id": "M_12",<br>    "details": { "field": "Idempotency-Key" }<br>  }<br>}</pre> | Lần gửi trước đã ghi thành công (mất phản hồi) rồi nội dung bị sửa. Client hiện `M_07` và tải lại danh sách |
| 15 | 409 | Dòng đã được kiểm / đang bị người khác ghi | <pre>{<br>  "error": {<br>    "code": "STALE",<br>    "reason": null,<br>    "message_id": "M_07",<br>    "details": { "line_id": "IL-02-1" }<br>  }<br>}</pre> | Gồm cả hết `lock_timeout` 3 giây |
| 16 | 500 | Lỗi không lường trước (vd. thiếu phiên bản ngưỡng / khu cách ly trong master) | <pre>{<br>  "error": {<br>    "code": "INTERNAL",<br>    "reason": null,<br>    "message_id": "M_08",<br>    "details": { "correlation_id": "c0a8-5e21-7f3c-21a9" }<br>  }<br>}</pre> | Log ERROR kèm correlation ID. Client hiện M_08 kèm mã |
| 17 | 502 | Lưu ảnh (S3) lỗi / quá thời gian | <pre>{<br>  "error": {<br>    "code": "EXTERNAL_UNAVAILABLE",<br>    "reason": null,<br>    "message_id": "M_09",<br>    "details": { "service": "photo_storage", "correlation_id": "c0a8-5e21-7f3c-21a9" }<br>  }<br>}</pre> | Chưa ghi gì vào DB; gửi lại cùng key an toàn |

> Status code và mã lỗi theo [`error-codes.md`](../../../_common/error-codes.md). Không dùng 413: ảnh quá cỡ trả 400 `INVALID` (giới hạn body ở gateway đặt 20 MB để request đi tới ứng dụng).

---

## 5. Other Notes

- **Ba kết quả nghiệp vụ dùng 201, không dùng 4xx.** `QUARANTINED` / `REJECTED` là dữ liệu HACCP phải lưu (bản ghi CCP nhiệt lúc nhận), nên request thành công. `reason` `BR_INBOUND_TEMP_OUT_OF_BAND` / `BR_PACKAGE_DAMAGED` đi trong body thành công, đúng chú thích "kết quả kiểm tra" ở error-codes §2.
- **Thứ tự kiểm của máy chủ** (quyết định lỗi nào trả khi có nhiều lỗi): định dạng (400) → idempotency → ảnh (502) → dòng nhập (404 / 409 STALE) → làn truy xuất (409 BLOCKED) → kết quả + vị trí (409 BLOCKED / 400) → trùng lô (409 DUPLICATE). Chi tiết: `RECEIVE_INBOUND_TECH.md` mục 4.
- **Tác dụng phụ khi thành công (201):** một giao dịch ghi `inbound_checks` (luôn), `lots` + `lot_events` (khi ACCEPTED / QUARANTINED), `inbound_lines.status = DONE`, `audit_events` (`INBOUND_CHECK_RECORDED`); ảnh lưu S3 (SSE-KMS).
- **Không đọc / ghi** `shipment_history`, không kiểm 日付逆転 / khung hạn (thuộc phân bổ).
- **Hiệu năng:** p95 ≤ 3 giây (RFP NFR-PERF-01 cho thao tác ghi) không tính thời gian upload ảnh trên mạng di động.
- **Câu hỏi mở / TBD:**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | Gửi ảnh trong cùng request (multipart, như bản này) hay tách API upload trước bằng presigned URL? Tách thì cần cấp API ID mới ở `api-list.md` | Tech Lead | 2026-12-11 | open |
| Q2 | Chưa có `_common/api-conventions.md` (Param type, Data type, CSRF, header chung). Bản này theo template BM-52 + error-codes → **Đã giải quyết:** đã có `_common/api-conventions.md` | Tech Lead | 2026-12-11 | resolved |
| Q3 | Reason code riêng cho vị trí không tồn tại / đóng / khu cách ly (đang dùng `INVALID` + `M_02`) → **Đã giải quyết:** `BR_LOCATION_INVALID` / M_38 (409 `BLOCKED`, response No 12) | Tech Lead | 2026-12-11 | resolved |
| Q4 | Nhận / từ chối một phần số lượng theo mã lý do (RFP FR-REC-03) — nếu có sẽ đổi hợp đồng (MAJOR) | Khách (qua BrSE) | 2026-12-18 | open |
