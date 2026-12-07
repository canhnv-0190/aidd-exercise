# 05 — Tasks & Progress (task detail + báo cáo tiến độ)

| Thư mục | Nội dung |
|---|---|
| `01-backlog/` | Product backlog, user story, Definition of Done |
| `02-task-detail/` | Task chi tiết: mô tả, tiêu chí hoàn thành, estimate, người làm, phụ thuộc |
| `03-sprints/` | `sprint-01/`… : sprint plan, capacity, kết quả, carry-over |
| `04-progress-reports/` | Báo cáo `daily/`, `weekly/`, `monthly/` — % hoàn thành, burndown, blocker |
| `05-risks-issues-qa/` | Risk register, issue log, Q&A với khách, change request |

**Nhịp báo cáo gợi ý:** daily (nội bộ) · weekly (khách) · monthly (quản lý / steering).

## LAB-5 (Product B)

- Báo cáo: [2026-12-07-lab5-tasks-progress-report.md](./2026-12-07-lab5-tasks-progress-report.md)
- Backlog (nguồn duy nhất): `01-backlog/product-b-backlog.tsv` → chạy `python3 05-tasks-progress/tools/render-backlog-markdown.py` để sinh `product-backlog.md`
- Burndown: `python3 05-tasks-progress/tools/render-sprint-burndown.py sprint-01`
- Đẩy lên GitHub: `create-github-issues-from-backlog.py` (issue, sub-issue, milestone) rồi `sync-github-project-board.py` (board, cần quyền `project`)
