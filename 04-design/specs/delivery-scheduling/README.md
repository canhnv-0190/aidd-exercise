# Feature `delivery-scheduling` — Lập lịch giao, giờ lái 2024 (F1–F7)

Tài liệu của feature (theo QC-01: một tên feature dùng chung ở cả 3 nơi):

| Loại | Tài liệu | ID |
|---|---|---|
| SPEC | [Lịch trình tài xế (PWA)](screen-specification/DRIVER_SCHEDULE_SPEC.md) | SPEC-DLV-002 |
| SPEC | [Lập tuyến giao (điều phối)](screen-specification/ROUTE_PLANNING_SPEC.md) | SPEC-DLV-001 |
| TECH | [Tối ưu tuyến giao (job nền)](technical-design/OPTIMIZE_ROUTES_TECH.md) | SPEC-DLV-004 |
| TECH | [Kiểm tra giờ lái độc lập (validator)](technical-design/VALIDATE_DRIVER_HOURS_TECH.md) | SPEC-DLV-003 |
| API | [API tạo phương án tuyến (chạy job tối ưu)](../system-design/api-design/delivery-scheduling/DLV_1_API.md) | SPEC-DLV-005 |
| API | [API phát hành phương án tuyến có phiên bản](../system-design/api-design/delivery-scheduling/DLV_4_API.md) | SPEC-DLV-006 |

Wireframe: [DRIVER_SCHEDULE](../_common/wireframes/DRIVER_SCHEDULE.html) · [ROUTE_PLANNING](../_common/wireframes/ROUTE_PLANNING.html)

Dùng chung: [api-list](../_common/api-list.md) · [error-codes](../_common/error-codes.md) · [COLDCHAIN_DB](../system-design/database-design/COLDCHAIN_DB.md) · [COLDCHAIN_DESIGN](../_common/COLDCHAIN_DESIGN.md)
