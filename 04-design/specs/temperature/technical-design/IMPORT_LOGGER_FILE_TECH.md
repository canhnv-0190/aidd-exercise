---
id: SPEC-TMP-002
title: Chi tiết xử lý — Import CSV datalogger, đánh giá ngưỡng, gộp cảnh báo, nhắc quá hạn
type: system
subtype: detail-design
design_id: IMPORT_LOGGER_FILE
function: importLoggerFile
endpoint: POST /api/v1/logger-uploads
component: LoggerImportService
feature: temperature
version: "0.1.0"
updated_by: "AI draft (Claude) — chờ BrSE/Tech Lead review"
updated: 2026-12-06
related: [SPEC-TMP-001, SPEC-TMP-003, SPEC-TMP-004, E1, E2, E4, IF-LOG-01, IF-MAIL-01]
---

# IMPORT_LOGGER_FILE — Import CSV datalogger, đánh giá ngưỡng, gộp cảnh báo, nhắc quá hạn

> Biểu mẫu: **BM-2-901-53 v01** — Detail Design (Chart + Description) · SUN ASTERISK VIETNAM CO., LTD · ISO/IEC 27001:2013 & ISO 9001:2015

---

## 1. History of change

| No | Version | Action | Mục / Bước | Nội dung thay đổi | Ngày | Người sửa | Approve |
|---|---|---|---|---|---|---|---|
| 1 | 0.1.0 | Add new | — | Khởi tạo từ E1, E4 và `logger-csv-parser.ts` + hàm `import_logger_file` của prototype LAB-2 | 2026-12-06 | AI draft (Claude) — chờ BrSE/Tech Lead review | |

---

## 2. Sequence diagram

Ảnh PNG `./assets/IMPORT_LOGGER_FILE_sequence.png`: **chưa xuất** — bản Mermaid dưới đây là nguồn duy nhất cho tới khi chốt công cụ xuất ảnh (mục 5, Q5).

**File nguồn của sơ đồ:** các khối Mermaid trong file này.

> - `LoggerImportService` (frontmatter `component`) chạy trong tiến trình API; `LoggerImportWorker` và `AlarmOverdueSweeper` là processor BullMQ trong tiến trình worker, cùng module NestJS `temperature`.
> - Mọi nhánh lỗi trên sơ đồ có dòng tương ứng ở bảng `Error` của mục 4.

<details open>
<summary>Bản Mermaid — upload và xử lý nền</summary>

```mermaid
sequenceDiagram
    autonumber
    actor QA as QA / WM
    participant FE as Next.js ALARM_QUEUE
    participant API as LoggerUploadController
    participant SVC as LoggerImportService
    participant S3 as S3 (Tokyo)
    participant DB as PostgreSQL
    participant Q as BullMQ (Redis)
    participant W as LoggerImportWorker

    QA->>FE: Chọn file, bấm "Import CSV"
    FE->>API: POST /api/v1/logger-uploads (multipart file)
    API->>SVC: upload(file, actor)
    SVC->>SVC: Kiểm cỡ ≤ 10 MB, đuôi .csv, UTF-8, dòng tiêu đề
    alt Sai hình thức
        SVC-->>API: 400 INVALID
    end
    SVC->>SVC: SHA-256(bytes gốc)
    SVC->>DB: SELECT logger_uploads WHERE file_hash
    alt Đã có
        SVC-->>API: 409 DUPLICATE (M_36)
    end
    SVC->>S3: PUT logger-uploads/{yyyy}/{mm}/{sha256}.csv (SSE-KMS)
    SVC->>DB: INSERT logger_uploads (status=queued)
    alt Unique vi phạm (upload song song cùng file)
        SVC-->>API: 409 DUPLICATE (M_36)
    end
    SVC-)Q: add("import", {upload_id}, jobId="upload-{id}")
    SVC->>Q: waitUntilFinished(≤ 20 s)
    Q-)W: job import
    W->>DB: UPDATE logger_uploads SET status=processing
    W->>S3: GET object
    W->>W: Phân tích từng dòng (lý do loại, múi giờ thiết bị)
    W->>DB: BEGIN; khoá upload + advisory lock theo thiết bị
    W->>DB: INSERT temperature_readings ON CONFLICT DO NOTHING RETURNING
    W->>W: Đánh giá theo bản ngưỡng tại recorded_at, gộp chuỗi ngoài dải
    W->>DB: INSERT / UPDATE alarms; UPDATE logger_uploads status=done; COMMIT
    W-->>Q: kết quả job
    alt Job xong trong 20 s
        SVC-->>API: 201 + kết quả (M_37)
    else Chưa xong
        SVC-->>API: 202 {upload_id, status}
    end
    API-->>FE: response
```

</details>

<details open>
<summary>Bản Mermaid — nhắc quá hạn (mỗi phút)</summary>

```mermaid
sequenceDiagram
    autonumber
    participant Q as BullMQ repeatable (60 s)
    participant SW as AlarmOverdueSweeper
    participant DB as PostgreSQL
    participant MR as Mail relay công ty (SMTP)

    Q-)SW: tick
    loop Tối đa 100 cảnh báo / lượt
        SW->>DB: BEGIN; SELECT alarms WHERE status=open AND review_due_at ≤ now() AND overdue_notified_at IS NULL LIMIT 1 FOR UPDATE SKIP LOCKED
        SW->>MR: SMTP gửi M_50 (timeout 10 s, Message-ID cố định)
        alt Gửi được
            SW->>DB: UPDATE alarms SET overdue_notified_at = now(); COMMIT
        else Relay lỗi / quá giờ
            SW->>DB: ROLLBACK (lượt sau thử lại)
        end
    end
    SW->>DB: SELECT logger_uploads status=queued quá 2 phút
    SW-)Q: add lại job "upload-{id}" (nếu không còn trong hàng đợi)
```

</details>

---

## 3. Description

Nhận file CSV datalogger do QA / WM upload theo ca (IF-LOG-01 — thay cổng IoT live), lưu bằng chứng gốc lên S3, rồi ở **worker nền** phân tích từng dòng, đánh giá từng bản ghi theo **bản ngưỡng có hiệu lực tại thời điểm đo**, gộp các bản ghi ngoài dải liên tiếp của cùng logger thành một cảnh báo, và đặt hạn review = lúc import xong (`processed_at`) + 15 phút. Một job lặp mỗi phút gửi mail nhắc **một lần** cho cảnh báo quá hạn qua mail relay công ty (IF-MAIL-01).

Chạy xong một upload, hệ thống ở một trong các trạng thái:

| Trạng thái | `logger_uploads` | `temperature_readings` | `alarms` | HTTP của `TMP-1` |
|---|---|---|---|---|
| Từ chối hình thức | không ghi | không | không | 400 |
| File trùng hash | không ghi (đã có bản cũ) | không | không | 409 `DUPLICATE` |
| Xử lý xong trong 20 s | `done`, `rows_total`, `rows_rejected` | thêm các dòng hợp lệ chưa có | thêm / nối dài | 201 |
| Xử lý chưa xong | `queued` / `processing` → sau đó `done` | (sau đó) | (sau đó) | 202 |
| Worker lỗi hết số lần thử | `failed` | không (transaction rollback) | không | (đã trả 202) |

**Đã chứng minh ở prototype LAB-2:** từ chối file trùng hash (`import_logger_file` — `DUPLICATE`); gộp bản ghi ngoài dải liên tiếp, giữ giá trị xa dải nhất, biên tính là trong dải, dải đông chỉ có cận trên, sắp theo thời gian trước khi gộp (`logger-csv-parser.test.ts`); loại dòng lỗi kèm số dòng, chấp nhận BOM và CRLF. **Khác prototype:** prototype phân tích ở client/route Next.js đồng bộ và đặt `review_due_at = now() + 15 phút`; bản này phân tích ở worker, dùng múi giờ thiết bị, bản ngưỡng theo thời điểm đo, `review_due_at` tính từ lúc import xong + 15 phút (prototype tính từ lúc import); chống trùng từng bản ghi, nối cảnh báo qua hai file.

---

## 4. Detail function

### 4.1. Nhận file và kiểm hình thức (API, đồng bộ)

| Trường | Giá trị |
|---|---|
| Input | `multipart/form-data` trường `file`; `actor` từ phiên |
| Output | `UploadCandidate` (`file_name`, `bytes`) → bước 4.2 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Không có phiên | Dừng (guard chung) | 401 `UNAUTHENTICATED` |
| Vai trò không thuộc {QA, WM} | Dừng | 403 `FORBIDDEN` (M_05) |
| Không có trường `file` / file 0 byte | Dừng | 400 `INVALID` (M_01) |
| File > 10 MB (giới hạn ở Multer, không đọc hết vào bộ nhớ) | Dừng | 400 `INVALID` (M_03, `min`=1 byte, `max`=10 MB) |
| Tên file không có đuôi `.csv` | Dừng | 400 `INVALID` (M_02) |
| Không giải mã được UTF-8 (`TextDecoder('utf-8', {fatal: true})`) | Dừng | 400 `INVALID` (M_02, `details.field` = `encoding`) |
| Dòng đầu (bỏ BOM, `trim`, chữ thường) ≠ `device_id,recorded_at,value_c` | Dừng | 400 `INVALID` (M_02, `details.expected_header`) |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Nhận file qua `FileInterceptor` giới hạn `fileSize` 10 MB; giữ nguyên **bytes gốc** để băm |
| 2 | Kiểm đuôi, UTF-8, dòng tiêu đề như bảng Error. Chỉ đọc dòng đầu để kiểm tiêu đề — phân tích từng dòng là việc của worker (4.3) |
| 3 | `file_name` cắt còn 255 ký tự, bỏ ký tự đường dẫn (`/`, `\`) |

### 4.2. Băm, kiểm trùng, lưu S3, xếp job

| Trường | Giá trị |
|---|---|
| Input | `UploadCandidate` từ 4.1 |
| Output | `upload_id` + kết quả job (nếu xong trong 20 s) → response `TMP-1` |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| `logger_uploads.file_hash` đã tồn tại | Dừng, trả `uploaded_at`, `upload_id` của bản cũ. **Không** ghi S3, không tạo bản ghi | 409 `DUPLICATE` (M_36) |
| `INSERT` vi phạm unique `file_hash` (hai người upload cùng file cùng lúc) | Bắt lỗi `23505`, trả như dòng trên | 409 `DUPLICATE` (M_36) |
| S3 `PUT` lỗi / quá 10 s | Log ERROR, dừng. Chưa có bản ghi DB | 500 `INTERNAL` |
| Redis lỗi khi `add` job | Log WARN, **vẫn trả 202** với `status = queued` — sweeper 4.6 xếp lại job sau ≤ 2 phút | 202 |
| Job lỗi trong thời gian chờ 20 s | Trả 202 với `status` hiện tại; BullMQ tự thử lại (4.5) | 202 |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `file_hash = SHA-256(bytes gốc)` dạng hex chữ thường 64 ký tự. Hai file khác nhau chỉ ở xuống dòng / BOM có hash khác — được chấp nhận ở mức file, phần trùng được chặn ở mức bản ghi (4.5 bước 3) |
| 2 | `SELECT id, uploaded_at FROM logger_uploads WHERE file_hash = $1` |
| 3 | `PUT s3://coldchain-logger-uploads-{env}/logger-uploads/{yyyy}/{mm}/{file_hash}.csv`, SSE-KMS, `Content-Type: text/csv`. Khoá theo hash nên `PUT` lặp lại là vô hại. Vòng đời bucket ≥ 2 năm (NFR lưu trữ) |
| 4 | `INSERT logger_uploads (file_name, file_hash, s3_key, status, rows_total, rows_rejected, uploaded_by) VALUES (…, 'queued', 0, 0, actor) RETURNING id, uploaded_at`; `INSERT audit_events (action = 'TMP-1', entity = upload_id)` cùng transaction |
| 5 | `queue.add('import', {upload_id}, {jobId: 'upload-' + id, attempts: 5, backoff: {type: 'exponential', delay: 10000}, removeOnComplete: {age: 86400}})` — `jobId` cố định nên không thể có hai job cho cùng upload |
| 6 | `job.waitUntilFinished(queueEvents, 20000)`: xong → 201 kèm kết quả job; hết giờ → 202 |

### 4.3. Worker: nhận job, đọc file, phân tích từng dòng

| Trường | Giá trị |
|---|---|
| Input | Job `{upload_id}` |
| Output | `ParsedFile` (`rows_total`, `candidates[] {line, device_id, recorded_at UTC, value_c, band, band_version_id}`, `rejected[] {line, code, reason}`) → bước 4.4 |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| `logger_uploads.status = 'done'` (job chạy lại sau khi đã commit) | Trả kết quả đã lưu, **không** xử lý lại — idempotent | *(job thành công)* |
| Không đọc được object S3 | Ném lỗi → BullMQ thử lại (5 lần, lùi 10 s → 160 s); hết lần → 4.5 nhánh `failed` | *(job lỗi)* |

**Detail** — mỗi dòng dữ liệu (bỏ dòng trống; số dòng tính cả tiêu đề, tiêu đề = dòng 1) kiểm **theo đúng thứ tự**, lỗi đầu tiên là lý do loại:

| No | Kiểm tra | Mã lý do (`code`) | Lý do hiển thị (`reason`) |
|---|---|---|---|
| 1 | Đúng 3 cột (tách theo dấu phẩy, `trim` từng cột) | `BAD_COLUMN_COUNT` | "Sai số cột: cần 3, có {n}" |
| 2 | `device_id` có trong `logger_devices` | `UNKNOWN_DEVICE` | "Thiết bị không đăng ký: {device_id}" |
| 3 | `recorded_at` đọc được: ISO 8601 có offset / `Z` → dùng nguyên; **không** offset (`YYYY-MM-DDTHH:mm[:ss]`, `YYYY-MM-DD HH:mm[:ss]`, `YYYY/MM/DD HH:mm[:ss]`) → hiểu theo `logger_devices.timezone` (IANA, mặc định `Asia/Tokyo`); giờ không tồn tại (khe DST) → loại; giờ lặp (DST lùi) → lấy offset sớm hơn | `BAD_TIMESTAMP` | "Thời điểm không hợp lệ: {raw}" |
| 4 | Thời điểm ≤ `now()` + 5 phút | `BAD_TIMESTAMP` | "Thời điểm ở tương lai: {raw}" |
| 5 | Thiết bị đang hiệu lực: `active_from ≤ recorded_at < coalesce(active_to, ∞)` | `DEVICE_INACTIVE` | "Thiết bị {device_id} không hoạt động lúc {time JST}" |
| 6 | `value_c` là số hữu hạn (`.` thập phân) | `BAD_VALUE` | "Nhiệt độ không phải số: {raw}" |
| 7 | `value_c` trong -60.0…60.0 (khoảng đo vật lý — giá trị kiểu `999.9` là mã lỗi cảm biến) | `BAD_VALUE` | "Nhiệt độ ngoài khoảng đo -60…60°C: {raw}" |
| 8 | Có `temperature_band_versions` cho `logger_devices.band` hiệu lực tại `recorded_at` | `NO_BAND_VERSION` | "Không có bản ngưỡng {band} hiệu lực lúc {time JST}" |
| 9 | Không trùng (`device_id`, `recorded_at`) với dòng trước **trong cùng file** | `DUPLICATE_READING` | "Trùng bản ghi dòng {n}" |

`rows_total` = số dòng dữ liệu không trống; `rows_rejected` = số dòng bị loại. Dòng bị loại **không bao giờ** bỏ âm thầm (E1). Toàn bộ dòng đều bị loại vẫn là upload hợp lệ (`done`, 0 bản ghi).

### 4.4. Đánh giá ngưỡng và gộp cảnh báo

| Trường | Giá trị |
|---|---|
| Input | Danh sách bản ghi **vừa chèn thật** (kết quả `RETURNING` ở 4.5 bước 3) theo từng thiết bị; trạng thái nối tiếp từ DB |
| Output | `alarmsToInsert[]`, `alarmsToExtend[]` → 4.5 bước 4 |

**Error**

`N/A — tính toán thuần trên dữ liệu đã kiểm ở 4.3; mọi bản ghi đã có bản ngưỡng (kiểm 8).`

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | `inBand(v, ver) = (ver.min_c IS NULL OR v ≥ ver.min_c) AND (ver.max_c IS NULL OR v ≤ ver.max_c)` — **biên tính là trong dải** (CHILLED: 5.0 đạt, 5.1 vượt; FROZEN: -18.0 đạt, -17.9 vượt) |
| 2 | `distance(v, ver)` = `v − max_c` nếu trên cận trên; `min_c − v` nếu dưới cận dưới; 0 nếu trong dải. `peak_c` = giá trị có `distance` lớn nhất của chuỗi (bằng nhau → giữ giá trị đến trước) |
| 3 | **Trạng thái đầu (nối tiếp qua file):** với thiết bị `d`, lấy bản ghi đã lưu gần nhất `p` có `recorded_at` < bản ghi mới sớm nhất. Nếu `p` ngoài dải **và** có `alarms` của `d` với `last_at = p.recorded_at`, `status = 'open'`, cùng `band_version_id` → `current` = cảnh báo đó (sẽ nối dài). Ngược lại `current = null` |
| 4 | Duyệt bản ghi mới của `d` theo `recorded_at` tăng dần (theo flowchart dưới) |
| 5 | **Quy tắc khoảng trống:** chỉ **bản ghi trong dải kế tiếp** đóng cảnh báo. Khoảng thời gian không có bản ghi (logger mất dữ liệu) **không** đóng — thiếu bản ghi là việc của hàng đợi completeness (E5) |
| 6 | Đổi bản ngưỡng giữa chuỗi (bản ghi kế có `band_version_id` khác `current`) → đóng `current`, mở cảnh báo mới — mỗi cảnh báo chỉ gắn một bản ngưỡng |
| 7 | Cảnh báo mới: `first_at = last_at = r.recorded_at`, `peak_c = r.value_c`, `reading_count = 1`, `band` = dải thiết bị, `band_version_id`, `review_due_at = logger_uploads.processed_at + 15 phút` (lúc import xong — đã chốt tạm, xem Q1), `upload_id` = upload hiện tại, `status = 'open'` |
| 8 | Nối dài: `last_at = r.recorded_at`, `reading_count += 1`, cập nhật `peak_c` theo No 2. **Không** đổi `first_at`, `review_due_at`, `upload_id` |

```mermaid
flowchart TD
    S([Bản ghi r kế tiếp của thiết bị d]) --> B{inBand r.value_c theo bản ngưỡng tại r.recorded_at?}
    B -- Có --> C[current = null<br/>đóng chuỗi nếu đang mở]
    B -- Không --> D{current ≠ null và<br/>cùng band_version_id?}
    D -- Có --> E[Nối dài current:<br/>last_at, reading_count+1, peak]
    D -- Không --> F[Tạo cảnh báo mới:<br/>first_at = last_at = r.recorded_at<br/>review_due_at = processed_at + 15 phút]
    F --> G[current = cảnh báo mới]
    C --> N([Bản ghi tiếp theo])
    E --> N
    G --> N
```

Bảng quyết định cho một bản ghi:

| `current` | `r` trong dải? | Cùng bản ngưỡng? | Hành động |
|---|---|---|---|
| null | Có | – | Không làm gì |
| null | Không | – | Tạo cảnh báo mới |
| mở | Có | – | Đóng chuỗi (`current = null`) |
| mở | Không | Có | Nối dài |
| mở | Không | Không | Đóng chuỗi, tạo cảnh báo mới |

### 4.5. Ghi kết quả (một transaction, chạy lại an toàn)

| Trường | Giá trị |
|---|---|
| Input | `ParsedFile` từ 4.3 |
| Output | `ImportResult` (`rows_total`, `rows_accepted`, `rows_duplicate`, `rows_rejected`, `rejected_rows[]`, `alarms_created`, `alarms_extended`) → giá trị trả về của job |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Thiếu partition tháng của `temperature_readings` | Ném lỗi, ROLLBACK, BullMQ thử lại; log ERROR để vận hành tạo partition | *(job lỗi)* |
| Lỗi DB bất kỳ trong transaction | ROLLBACK toàn bộ (không có bản ghi nửa vời), BullMQ thử lại | *(job lỗi)* |
| Hết 5 lần thử | `UPDATE logger_uploads SET status = 'failed'`; log ERROR kèm `upload_id`. File vẫn trên S3; hash vẫn giữ → upload lại cùng file nhận M_36 (mục 5, Q4) | *(job thất bại)* |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Transaction ngắn: `UPDATE logger_uploads SET status = 'processing' WHERE id = $1 AND status IN ('queued','processing')`; COMMIT |
| 2 | `BEGIN`; `SELECT … FROM logger_uploads WHERE id = $1 FOR UPDATE` (đã `done` → dừng, trả kết quả cũ); `pg_advisory_xact_lock(hashtext('logger:' \|\| device_id))` cho từng thiết bị trong file, theo thứ tự `device_id`. Worker chạy `concurrency = 1`; khoá advisory là lớp bảo vệ khi mở rộng số worker |
| 3 | Chèn bản ghi bằng `COPY` vào bảng tạm rồi `INSERT INTO temperature_readings (upload_id, device_id, recorded_at, value_c) SELECT … ON CONFLICT (device_id, recorded_at) DO NOTHING RETURNING …`. Số dòng trả về = `rows_accepted`; hợp lệ nhưng đã có trong DB (file tải chồng thời gian) = `rows_duplicate` — **không** tính là lỗi, **không** tham gia gộp |
| 4 | Chạy 4.4 trên các bản ghi vừa chèn; `INSERT alarms (…)` cho cảnh báo mới; `SELECT … FOR UPDATE` rồi `UPDATE alarms SET last_at, peak_c, reading_count WHERE id = $1 AND status = 'open'` cho cảnh báo nối dài |
| 5 | `UPDATE logger_uploads SET status = 'done', rows_total = $t, rows_rejected = $r WHERE id = $1`; `COMMIT` |
| 6 | **Chạy lại an toàn:** commit ở bước 5 là nguyên tử với bước 3–4 → job chạy lại hoặc thấy `done` (bước 2 dừng) hoặc chạy lại từ đầu trên DB sạch; `ON CONFLICT` ở bước 3 là lớp chặn cuối nếu có lỗi logic |

### 4.6. Nhắc quá hạn và tự phục hồi (job lặp mỗi phút)

| Trường | Giá trị |
|---|---|
| Input | Tick BullMQ repeatable `{every: 60000}`, `jobId` cố định — chỉ một lịch dù chạy nhiều tiến trình worker |
| Output | Mail M_50 qua mail relay; `alarms.overdue_notified_at`; job import xếp lại |

**Error**

| Điều kiện lỗi | Xử lý | Status code |
|---|---|---|
| Mail relay không kết nối được / quá 10 s / trả 4xx-5xx SMTP | ROLLBACK cảnh báo đó (giữ `overdue_notified_at = NULL`), log WARN, **đi tiếp** cảnh báo khác; lượt sau thử lại (IF-MAIL-01 "retry"). Lỗi liên tục ≥ 15 phút → cảnh báo vận hành (CloudWatch alarm trên metric `mail_relay_failures`) | *(không có HTTP)* |
| Không gửi được vì không có người nhận cấu hình | Log ERROR, dừng lượt | *(không có HTTP)* |

**Detail**

| No | Nội dung xử lý |
|---|---|
| 1 | Lặp tối đa 100 lần: `BEGIN; SELECT a.*, d.zone FROM alarms a JOIN logger_devices d USING (device_id) WHERE a.status = 'open' AND a.review_due_at <= now() AND a.overdue_notified_at IS NULL ORDER BY a.review_due_at LIMIT 1 FOR UPDATE OF a SKIP LOCKED`; không có dòng → thoát vòng |
| 2 | Gửi SMTP qua relay công ty (không SMS): tiêu đề = M_50 (`{device}`), thân: khu, dải, first/last/peak, số bản ghi, hạn review (JST), liên kết `ALARM_QUEUE`. Người nhận = danh sách cấu hình `ALARM_OVERDUE_MAIL_TO` (mục 5, Q2). `Message-ID: <alarm-{id}-overdue@{mail_domain}>` cố định để hệ thống mail khử trùng nếu gửi lặp |
| 3 | Gửi được → `UPDATE alarms SET overdue_notified_at = now() WHERE id = $1`; `COMMIT`. **Một lần:** cảnh báo đã có `overdue_notified_at` không bao giờ được chọn lại. Rủi ro còn lại: tiến trình chết giữa lúc gửi xong và COMMIT → gửi lặp một lần, cùng `Message-ID` |
| 4 | Nhãn "QUÁ HẠN" trên màn hình tính từ `status = 'open' AND review_due_at < now()`, **không** phụ thuộc mail đã gửi hay chưa |
| 5 | Tự phục hồi: `SELECT id FROM logger_uploads WHERE status = 'queued' AND uploaded_at < now() - interval '2 minutes'`; với mỗi id, `queue.add` lại với `jobId = 'upload-{id}'` (BullMQ bỏ qua nếu job còn trong hàng đợi). Job `processing` bị treo do worker chết do cơ chế stalled-job của BullMQ tự thử lại |

---

## 5. Other Notes

**Ví dụ chạy với file mẫu prototype**

*File 1 — `public/samples/logger-chilled-excursion.csv`* (21 dòng dữ liệu, thời điểm có `Z`; `DL-C01` CHILLED 0–5°C bản hiệu lực từ 2026-04-01, `DL-A01` AMBIENT 15–25°C). Upload lúc 2026-12-06 09:12 JST.

| Dòng CSV | Thời điểm (JST) | `value_c` | Trong dải? | `current` sau bản ghi |
|---|---|---|---|---|
| 2–5 | 2026-12-05 09:00 → 09:15 | 3.2 · 3.4 · 3.9 · 4.6 | Có | null |
| 6 | 09:20 | 5.8 | Không | **Cảnh báo #1** mới, first = 09:20, due = 09:35 |
| 7–10 | 09:25 → 09:40 | 7.1 · **8.4** · 7.9 · 6.2 | Không | #1 nối dài, peak 8.4, count 5, last 09:40 |
| 11 | 09:45 | 4.8 | Có | null (đóng #1) |
| 12–15 | 09:50 → 10:05 | 4.1 · 3.6 · 3.3 · 3.5 | Có | null |
| 16 | 10:10 | 5.6 | Không | **Cảnh báo #2** mới, first = 10:10, due = 10:25 |
| 17 | 10:15 | **6.0** | Không | #2 nối dài, peak 6.0, count 2 |
| 18–19 | 10:20 → 10:25 | 4.2 · 3.8 | Có | null (đóng #2) |
| 20–22 | DL-A01 09:00 → 10:00 | 22.1 · 22.4 · 21.9 | Có | null |

Kết quả: `rows_total = 21`, `rows_accepted = 21`, `rows_rejected = 0`, `alarms_created = 2` → M_37 "Đã nhận 21 bản ghi, loại 0 dòng lỗi." Cả hai cảnh báo có `review_due_at` (2026-12-05 09:35 và 10:25) đã qua → sweeper lượt 09:13 gửi 2 mail M_50 "Cảnh báo nhiệt DL-C01: quá hạn review 15 phút.", đặt `overdue_notified_at`. Upload lại cùng file → 409 M_36 "File đã được import trước đó (2026-12-06 09:12)."

*File 2 — `public/samples/logger-frozen-normal-with-bad-rows.csv`* (9 dòng dữ liệu, `DL-F01` FROZEN ≤ -18°C):

| Dòng | Nội dung | Kết quả |
|---|---|---|
| 2–7 | DL-F01, -21.5 … -20.6 | Nhận (trong dải) |
| 8 | `DL-F09,…` | Loại `UNKNOWN_DEVICE` — "Thiết bị không đăng ký: DL-F09" |
| 9 | `2026-13-40T99:00:00Z` | Loại `BAD_TIMESTAMP` — "Thời điểm không hợp lệ: 2026-13-40T99:00:00Z" |
| 10 | `N/A` | Loại `BAD_VALUE` — "Nhiệt độ không phải số: N/A" |

Kết quả: `rows_total = 9`, `rows_accepted = 6`, `rows_rejected = 3`, `alarms_created = 0` → M_37 "Đã nhận 6 bản ghi, loại 3 dòng lỗi." (khớp khung A-4 của wireframe).

*Ca nối tiếp qua hai file:* file A kết thúc bằng `DL-C01 11:00 6.1` (ngoài dải, cảnh báo #3 mở), file B bắt đầu `DL-C01 11:05 6.4`, `11:10 4.0` → bước 4.4 No 3 thấy bản ghi trước 11:05 là 11:00 ngoài dải và #3 có `last_at = 11:00` → #3 nối dài tới 11:05, count 2; 11:10 đóng chuỗi. File B có lặp lại dòng `11:00 6.1` (tải chồng) → `ON CONFLICT` bỏ qua, `rows_duplicate = 1`, không đếm hai lần.

**Function này KHÔNG làm gì**

- Không review cảnh báo (`TMP-3`), không cách ly lô (`INV-3`), không mở hồ sơ sai lệch (E7).
- Không phát hiện thiếu bản ghi theo nhịp (E5 completeness queue).
- Không nhận dữ liệu live từ cảm biến (ngoài phạm vi — IF-LOG-01 ghi rõ upload theo ca). Vì vậy NFR "cảnh báo ≤ 2 phút sau khi vượt ngưỡng" chỉ đạt được tính từ lúc upload, không tính từ lúc vượt.

**Tích hợp ngoài**

| Hệ thống | Gọi ở | Timeout | Lỗi thì |
|---|---|---|---|
| S3 (AWS Tokyo) | 4.2 PUT, 4.3 GET | 10 s | API: 500, không tạo bản ghi · Worker: BullMQ thử lại |
| Redis / BullMQ | 4.2, 4.5, 4.6 | 2 s | API trả 202, sweeper xếp lại job |
| Mail relay công ty (SMTP, IF-MAIL-01) | 4.6 | 10 s | Giữ `overdue_notified_at = NULL`, thử lại mỗi phút |

**Ràng buộc DB đề xuất cho `COLDCHAIN_DB.md`:** unique `temperature_readings (device_id, recorded_at)` (gồm khoá partition); `alarms`: `CHECK (first_at <= last_at)`, `CHECK (reading_count >= 1)`; `alarm_reviews` chỉ cấp `INSERT, SELECT`.

**Câu hỏi mở / TBD**

| # | Câu hỏi | Ai trả lời | Hạn | Trạng thái |
|---|---|---|---|---|
| Q1 | Nếu tính `first_at + 15 phút` thì cảnh báo từ file nhập sau ca quá hạn ngay khi tạo. **Chốt tạm (coordinator 2026-12-06):** `review_due_at = processed_at + 15 phút` như prototype; `first_at` vẫn lưu để báo cáo HACCP. Khách xác nhận lại cách hiểu "review ≤ 15 phút" của E4 | BrSE → khách | 2026-12-13 | chốt tạm |
| Q2 | Người nhận mail quá hạn: danh sách QA chung, hay QA + WM của khu? Có gửi tiếp nếu vẫn chưa review sau N giờ? (bản này: một lần) | BrSE → khách | 2026-12-13 | open |
| Q3 | `logger_uploads` chưa có cột `rows_duplicate`, `error_message`, `processed_at` — đề xuất bổ sung để màn hình / kiểm toán thấy được; hiện chỉ có trong kết quả job (24 giờ) → **Đã giải quyết:** `COLDCHAIN_DB.md` §4.26 có `rows_duplicate`, `error_message`, `processed_at` | Tech Lead / người viết DB | 2026-12-13 | resolved |
| Q4 | Upload `failed` giữ hash → không upload lại được cùng file. Cho phép ADM "xử lý lại" upload `failed` (xếp lại job) hay xoá hash? Cần API mới | Tech Lead | 2026-12-13 | open |
| Q5 | Công cụ xuất PNG cho sơ đồ trình tự | Tech Lead | 2026-12-13 | open |
| Q6 | Bản ghi mới nằm **giữa** khoảng đã đánh giá (nạp bù dữ liệu cũ) chỉ được gộp với bản ghi đứng trước; không gộp với cảnh báo đứng sau. Có cần đánh giá lại cả khoảng không? | Tech Lead | 2026-12-13 | open |
| Q7 | Mã lý do loại dòng (`UNKNOWN_DEVICE`, `BAD_TIMESTAMP`…) là mã nội bộ của kết quả import, chưa có trong `error-codes.md` — có cần đăng ký để i18n tiếng Nhật? → **Đã giải quyết:** đăng ký ở `error-codes.md` §4 (gồm cả `NO_BAND_VERSION`) | Tech Lead | 2026-12-13 | resolved |
