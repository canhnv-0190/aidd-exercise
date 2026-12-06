# AIDD — Cấu trúc dự án theo vòng đời

```
01-estimate  →  02-prototype  →  03-project-setup  →  04-design  →  05-tasks-progress  →  06-monitoring-kpi
 Ước lượng       Chạy thật        Đưa vào dự án        Wireframe      Task + tiến độ        Đo KPI
                 (PoC)            thực tế              Kiến trúc
                                                       Thiết kế chi tiết
```

| Thư mục | Mục đích | Đầu ra chính |
|---|---|---|
| `01-estimate/` | Thu yêu cầu, lập function list, WBS, ước lượng, báo giá | `function-list.md`, `estimate.xlsx`, proposal |
| `02-prototype/` | Prototype chạy thật để kiểm chứng giả thuyết, giảm rủi ro | Demo chạy được, báo cáo đánh giá Go/No-go |
| `03-project-setup/` | Khởi động dự án thật: charter, đội, môi trường, chuyển prototype sang code chính | Charter, RACI, môi trường dev/stg/prod |
| `04-design/` | Wireframe → kiến trúc → thiết kế chi tiết | Wireframe, ADR, screen/API/DB spec |
| `05-tasks-progress/` | Backlog, task detail, sprint, báo cáo tiến độ, rủi ro & Q&A | Task list, báo cáo ngày/tuần/tháng |
| `06-monitoring-kpi/` | Định nghĩa KPI, dashboard, cảnh báo, báo cáo KPI, cải tiến | KPI sheet, dashboard, retro |
| `src/` | Mã nguồn chính thức của sản phẩm | — |
| `docs/` | Tài liệu sống của codebase (kiến trúc, coding standard, changelog) | — |
| `plans/` | Kế hoạch triển khai từng tính năng + báo cáo agent (`plans/reports/`) | — |
| `templates/` | Mẫu dùng chung (báo cáo tuần, task, ADR, KPI…) | — |

## Quy ước
- Đặt tên file kebab-case, có ngày khi là bản ghi theo thời điểm: `2026-12-04-weekly-report.md`.
- Mỗi giai đoạn có README ghi **đầu vào / đầu ra / điều kiện qua bước**. Chỉ chuyển giai đoạn khi đạt điều kiện.
- Code prototype ở `02-prototype/02-source/` là code thử — **không** copy thẳng vào `src/`; xem `03-project-setup/04-prototype-to-production/`.
