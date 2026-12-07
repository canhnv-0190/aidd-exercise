# Feature `temperature` — HACCP & nhiệt độ (E1, E2, E4)

Tài liệu của feature (theo QC-01: một tên feature dùng chung ở cả 3 nơi):

| Loại | Tài liệu | ID |
|---|---|---|
| API | [API upload CSV datalogger](../system-design/api-design/temperature/TMP_1_API.md) | SPEC-TMP-003 |
| API | [API review cảnh báo nhiệt](../system-design/api-design/temperature/TMP_3_API.md) | SPEC-TMP-004 |
| SPEC | [Hàng đợi cảnh báo nhiệt và import CSV datalogger](screen-specification/ALARM_QUEUE_SPEC.md) | SPEC-TMP-001 |
| TECH | [Chi tiết xử lý — Import CSV datalogger, đánh giá ngưỡng, gộp cảnh báo, nhắc quá hạn](technical-design/IMPORT_LOGGER_FILE_TECH.md) | SPEC-TMP-002 |

Wireframe: [ALARM_QUEUE](../_common/wireframes/ALARM_QUEUE.html)

Dùng chung: [api-list](../_common/api-list.md) · [error-codes](../_common/error-codes.md) · [COLDCHAIN_DB](../system-design/database-design/COLDCHAIN_DB.md) · [COLDCHAIN_DESIGN](../_common/COLDCHAIN_DESIGN.md)
