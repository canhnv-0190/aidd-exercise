# Feature `outbound` — Xuất kho (D1–D4, D6)

Tài liệu của feature (theo QC-01: một tên feature dùng chung ở cả 3 nơi):

| Loại | Tài liệu | ID |
|---|---|---|
| SPEC | [Phân bổ lô cho đơn xuất](screen-specification/ORDER_ALLOCATION_SPEC.md) | SPEC-OUT-001 |
| SPEC | [Kiểm xuất trên máy cầm tay (出荷検品)](screen-specification/OUTBOUND_DISPATCH_SPEC.md) | SPEC-OUT-005 |
| TECH | [Chi tiết xử lý — Phân bổ lô cho đơn xuất](technical-design/ALLOCATE_ORDER_TECH.md) | SPEC-OUT-002 |
| TECH | [Chi tiết xử lý — Kiểm xuất và ghi lịch sử giao](technical-design/DISPATCH_ORDER_TECH.md) | SPEC-OUT-006 |
| API | [API lô ứng viên phân bổ cho đơn xuất](../system-design/api-design/outbound/OUT_2_API.md) | SPEC-OUT-003 |
| API | [API xác nhận phân bổ lô cho đơn xuất](../system-design/api-design/outbound/OUT_3_API.md) | SPEC-OUT-004 |
| API | [API kiểm xuất — quét lô, nhiệt khoang xe, seal → ghi lịch sử giao](../system-design/api-design/outbound/OUT_4_API.md) | SPEC-OUT-007 |

Wireframe: [ORDER_ALLOCATION](../_common/wireframes/ORDER_ALLOCATION.html) · [OUTBOUND_DISPATCH](../_common/wireframes/OUTBOUND_DISPATCH.html)

Dùng chung: [api-list](../_common/api-list.md) · [error-codes](../_common/error-codes.md) · [COLDCHAIN_DB](../system-design/database-design/COLDCHAIN_DB.md) · [COLDCHAIN_DESIGN](../_common/COLDCHAIN_DESIGN.md)
