# specs — Bộ thiết kế Product B (chuỗi kho lạnh) · LAB-4

Bộ thiết kế phát triển từ prototype LAB-2:
- Repo: `02-prototype/02-source/product-b-prototype`.
- URL: https://product-b-prototype-nine.vercel.app.

Nội dung gồm wireframe chi tiết, kiến trúc, ADR, database design, screen spec, technical design và API design cho các màn hình cốt lõi.
Đây là đầu vào để LAB-5 chia task.

**Thứ tự đọc gợi ý:**
1. [PREMISE.md](./PREMISE.md): hướng đi đã chốt và các giả định.
2. [COLDCHAIN_DESIGN.md](./_common/COLDCHAIN_DESIGN.md): kiến trúc.
3. [Wireframe](./_common/wireframes/index.html): mở bằng trình duyệt.
4. README của từng feature.
5. [AI-report.md](./AI-report.md): cách dùng AI để làm bộ này.

## 1. Cấu trúc thư mục

Layout theo **spec-standard của công ty, bản hiện hành**:
- Repo `sun-asterisk-internal/spec-standards`, pin `9cd03bc738bbdd00c935623488e32faa27bee6ba`; quy chuẩn thư mục QC-01 0.32.0, RMP 0.68.0.
- Thư mục chia theo feature trước; tài liệu DB và API nằm dưới `system-design/`.

```
specs/
├── README.md                 ← file này (mới, theo đề bài)
├── PREMISE.md                ← tiền đề sau LAB-1 (mới, theo đề bài)
├── AI-report.md              ← báo cáo dùng AI (mới, theo đề bài)
├── _index.md                 ← index spec theo feature (quy ước QC-01)
├── _templates/               ← template + sample của spec-standard (KẾ THỪA, giữ nguyên byte)
├── _common/                  ← tài liệu dùng chung
│   ├── COLDCHAIN_DESIGN.md   ← kiến trúc hệ thống (template System Design kế thừa)
│   ├── api-list.md · error-codes.md · common-spec.md · api-conventions.md   ← file chung mà template trỏ tới
│   ├── spec-conventions.md   ← quy ước + ngưỡng nghiệp vụ dùng chung (mới)
│   ├── build-spec-indexes.py ← sinh _index.md và README feature từ frontmatter (mới)
│   ├── adr/                  ← 8 Architecture Decision Record (mới)
│   └── wireframes/           ← 10 wireframe HTML + index + CSS + script chụp ảnh (mới)
├── system-design/
│   ├── database-design/      ← COLDCHAIN_DB.md (BM-2-901-50) + ảnh ERD + _index.md
│   └── api-design/{feature}/ ← 9 API Design (BM-2-901-52) + _index.md
└── {feature}/                ← auth · dashboard · inbound · inventory · outbound · temperature · delivery-scheduling
    ├── README.md             ← link tài liệu của feature (QC-01)
    ├── screen-specification/ ← {SCREEN_ID}_SPEC.md (BM-2-901-51) + assets/{SCREEN_ID}_layout.png, _annotated.png
    └── technical-design/     ← {FUNC_ID}_TECH.md (BM-2-901-53)
```

## 2. Kế thừa từ spec-standard và phần mới tạo

### 2.1 Template kế thừa nguyên văn (`_templates/`)

Các file dưới đây được copy byte-for-byte từ bộ spec-standard đóng gói trong Takumi kit. Mã SHA-256 đã đối chiếu khớp với `provenance.md` của kit; **không sửa**.

| File | Biểu mẫu | Nguồn |
|---|---|---|
| `BM-2-901-50-database-design-template.md` + `sample-AUTH_DATABASE.md` | Database Design | pin `9cd03bc` |
| `BM-2-901-51-screen-specification-template.md` + `sample-LOGIN_SPEC.md` | Screen Specification | pin `9cd03bc` |
| `BM-2-901-52-api-design-template.md` + `sample-AUTH_LOGIN_API.md` | API Design | pin `9cd03bc` |
| `BM-2-901-53-detail-design-template.md` + `sample-AUTH_LOGIN_DETAIL.md` | Technical (Detail) Design | pin `9cd03bc` |
| `BM-2-901-54-function-specifications-template.md` + `sample-AUTH_FUNCTIONS.md` | Function Specifications | pin `9cd03bc` (copy để đủ bộ, **không dùng** — xem 2.4) |
| `system-design-template.md` | System Design: phần mở rộng, không phải 1 trong 6 biểu mẫu | pin `46de562` (supplementary) |

### 2.2 Tài liệu viết theo template kế thừa

Giữ đúng các mục và bảng của template; chỉ điền nội dung.

| Biểu mẫu | Tài liệu | Số lượng |
|---|---|---|
| System Design | [`_common/COLDCHAIN_DESIGN.md`](./_common/COLDCHAIN_DESIGN.md): thành phần, luồng dữ liệu, tích hợp EV1–EV7, quy tắc A1–A10, NFR N1–N9 | 1 |
| BM-2-901-50 Database Design | [`system-design/database-design/COLDCHAIN_DB.md`](./system-design/database-design/COLDCHAIN_DB.md): 36 bảng, 4 sơ đồ ER (Mermaid + PNG) | 1 |
| BM-2-901-51 Screen Specification | `{feature}/screen-specification/*_SPEC.md`: item, validation, data mapping, event, bảng phân quyền hiển thị | 10 |
| BM-2-901-53 Technical Design | `{feature}/technical-design/*_TECH.md`: luồng xử lý từng bước, bảng quyết định, ví dụ số | 7 |
| BM-2-901-52 API Design | `system-design/api-design/{feature}/*_API.md` | 9 |

Danh sách đầy đủ: [`_index.md`](./_index.md), [`database-design/_index.md`](./system-design/database-design/_index.md), [`api-design/_index.md`](./system-design/api-design/_index.md).

### 2.3 File dùng chung theo quy ước spec-standard (template trỏ tới, nội dung do dự án viết)

| File | Template nào trỏ tới |
|---|---|
| [`_common/api-list.md`](./_common/api-list.md) | BM-51 mục 4.3 ("tra API ID ở `_common/api-list.md`") |
| [`_common/error-codes.md`](./_common/error-codes.md) | BM-51 mục 5, BM-52 |
| [`_common/common-spec.md`](./_common/common-spec.md) | BM-51 mục 5 (event dùng chung mọi màn hình) |
| [`_common/api-conventions.md`](./_common/api-conventions.md) | BM-52 |
| `_index.md` (3 file), `{feature}/README.md` (7 file) | QC-01: index theo loại tài liệu, README feature link các tài liệu |

### 2.4 Mới tạo thêm theo yêu cầu đề bài (spec-standard không có)

| File / thư mục | Vì sao thêm |
|---|---|
| `README.md`, `PREMISE.md`, `AI-report.md` | Đề bài LAB-4 yêu cầu |
| [`_common/adr/`](./_common/adr/README.md): 8 ADR | Đề bài yêu cầu ADR; spec-standard không có biểu mẫu ADR. Dùng dạng rút gọn: Bối cảnh · Quyết định · Phương án · Hệ quả |
| [`_common/wireframes/`](./_common/wireframes/README.md): 10 file HTML + `index.html` + `wireframe.css` + `capture-wireframe-screenshots.sh` | Đề bài yêu cầu wireframe chi tiết. BM-51 chỉ yêu cầu ảnh layout trong `assets/`; ảnh PNG ở `assets/` được chụp tự động từ HTML |
| [`_common/spec-conventions.md`](./_common/spec-conventions.md) | Nguồn duy nhất cho mã feature, đường dẫn, vai trò, **ngưỡng nghiệp vụ** (3 dải nhiệt, khung hạn, 日付逆転, giờ lái 2024) để các tài liệu viết song song không lệch nhau |
| `_common/build-spec-indexes.py` | Sinh lại `_index.md` và README feature từ frontmatter, tránh index lệch với tài liệu |

**Chỗ khác so với spec-standard (ghi rõ để reviewer biết là cố ý):**

| Chỗ khác | Lý do |
|---|---|
| Không viết BM-2-901-63 Requirement Document (`requirements/REQ-{Story}-*.md`) | Mã REQ phải là số Story (GitHub Issue) mà LAB-5 mới tạo. Yêu cầu hiện dùng function list LAB-1 |
| BM-2-901-54 Function Specifications: N/A | Biểu mẫu tuỳ chọn (ISS-38 còn mở). Chữ ký hàm NestJS sẽ chốt khi code |
| Đặt `specs/` trong repo bài tập (`04-design/specs/`), không phải Management Repository riêng | Ngoại lệ đặt chỗ (documentation prefix) cho bài lab |
| Technical design đặt tên `_TECH.md` thay cho `_DETAIL.md` như trong template | Theo QC-01 0.32.0: QC thắng gợi ý đường dẫn trong template |
| Wireframe vẽ bằng HTML thay cho Figma / Draw.io | Không có Figma cho bài lab. Vẫn không vẽ bằng Excel, đúng điều cấm của BM-51 |
| Mọi tài liệu `draft`, cột Approve trống | Bản nháp AI; khách chưa duyệt (RMP: chỉ khách hàng phê duyệt) |

## 3. Bộ thiết kế phản ánh ràng buộc của khách ở đâu

| Ràng buộc trong tài liệu khách | Thể hiện ở |
|---|---|
| 3 dải nhiệt: 常温 15–25°C, 冷蔵 0–5°C, 冷凍 ≤ -18°C; mỗi công ty tự công bố ngưỡng | `spec-conventions.md` §3. Bảng `temperature_band_versions` có phiên bản theo ngày hiệu lực (ADR-004). Dùng ở `RECEIVE_INBOUND_TECH`, `DISPATCH_ORDER_TECH`, `IMPORT_LOGGER_FILE_TECH` |
| 賞味期限 vs 消費期限 xử lý khác nhau | `ALLOCATE_ORDER_TECH` (消費期限 chặn cứng; 賞味期限 theo khung hạn 1/3, 1/2). Nhãn trên `INBOUND_CHECK`, `INVENTORY_LIST` |
| 日付逆転禁止 so theo lịch sử giao từng khách, không so tĩnh | ADR-003. `ALLOCATE_ORDER_TECH` và `DISPATCH_ORDER_TECH` kiểm ở 2 thời điểm. `shipment_history` chỉ ghi thêm. Wireframe `ORDER_ALLOCATION` có ca CUS-003 / CHI-002 |
| Truy xuất bắt buộc chỉ với gạo và bò | `INBOUND_CHECK_SPEC` (trường điều kiện), `RECEIVE_INBOUND_TECH` (mã bò đúng 10 chữ số) |
| HACCP: ghi chép tuân thủ, review cảnh báo | `ALARM_QUEUE_SPEC`, `IMPORT_LOGGER_FILE_TECH` (gộp cảnh báo, review ≤ 15 phút, mail quá hạn), bảng sự kiện chỉ ghi thêm |
| Giới hạn giờ lái xe tải từ 2024 (改善基準告示) | `spec-conventions.md` §3 (bảng `R_*`, đã đối chiếu trang MHLW). `VALIDATE_DRIVER_HOURS_TECH` (validator độc lập, ADR-006). `ROUTE_PLANNING`: vi phạm cứng thì không phát hành. `DRIVER_SCHEDULE`: ghi giờ làm |
| Phân quyền 8 vai trò, tách người lập / duyệt | ADR-007, mục 6 của mỗi screen spec, cột vai trò trong `api-list.md` |

## 4. Số liệu

| Hạng mục | Số lượng |
|---|---|
| Màn hình có wireframe + screen spec | 10 |
| Technical design | 7 |
| API Design chi tiết / API trong danh sách | 9 / 35 |
| Bảng dữ liệu | 36 |
| ADR | 8 |
| Ảnh (wireframe layout + annotated, ERD) | 24 |

## 5. Việc còn mở (chuyển LAB-5 và vòng thiết kế sau)

- Câu hỏi khách còn Open (qa.md #1–#11) đang được thay bằng giả định ở `PREMISE.md` §4. Mỗi tài liệu có bảng "Câu hỏi mở" riêng.
- Chưa có spec chi tiết cho:
  - master A2–A9;
  - C2, D5, D7;
  - E3, E5, E7–E10;
  - F8, F9;
  - G1, G3, G4;
  - màn duyệt ngoại lệ 日付逆転 (OUT-6).
- Cách tính trung bình giờ lái 2 ngày / 2 tuần phải đối chiếu 解釈通達 基発1223第3号 trước khi chốt validator.
- Sơ đồ sequence trong technical design hiện chỉ có dạng Mermaid, chưa xuất ảnh.
- Kết quả rà chéo độc lập ([báo cáo](../../plans/reports/261206-lab4-spec-cross-review.md)) còn chờ quyết định:
  - QA / AUD có được mở `ORDER_ALLOCATION` chỉ đọc không: spec trả 403, api-list cho đọc OUT-2 nhưng không cho OUT-1.
  - API đã có nhưng chưa có nút / bộ lọc trên màn hình: OUT-7 (giải phóng phân bổ), DLV-7 (huỷ job tối ưu), DLV-8 (báo sự cố, F8), bộ lọc nhà cung cấp / loại hạn của INV-1.
  - Chu kỳ `ALARM_QUEUE` hỏi TMP-4; mã lý do "không xếp được trong thời gian giải"; R_ANNUAL_BINDING / R_OVERTIME_ANNUAL chưa có mã thông báo (cố ý ở v0.1, cần khách xác nhận).
  - Chức năng chưa spec: B1 (lịch hẹn nhập), D1 (nhập đơn tay / ERP), E2 (quản lý logger), F1 (màn quản trị phiên bản quy tắc giờ lái). Phủ một phần: B2, D3, D4, D6.
  - INV-2 cần lọc `released_at IS NULL` khi lấy phân bổ mở — chưa có API design để ghi.
  - Các sửa về khoá / 日付逆転 trong `DISPATCH_ORDER_TECH.md` cần Tech Lead ký duyệt.
