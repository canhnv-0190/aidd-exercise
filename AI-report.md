# AI report — LAB-5

Công cụ: Claude Code (Opus 5.5) trong VS Code, bộ skill Takumi (`tkm:*`), `gh` CLI. Người làm: B120190.

## 1. Skill đã dùng và cách viết prompt

| Việc | Skill / công cụ | Prompt và cách làm |
|---|---|---|
| Break epic → task → subtask | Claude Code, không skill riêng; script Python tự viết | Prompt nêu đủ đầu vào và luật: "đọc `04-design/specs/` (PREMISE, 17 spec, ADR) và lịch LAB-1; break thành epic → task → subtask; task ≤ 24 giờ, subtask 1–10 giờ; BE / FE / QA tách riêng; mỗi task có link spec và cột 'Hoàn thành khi' lấy từ quy tắc trong spec; phần do luật giờ lái 2024 sinh ra để epic riêng". Đầu ra là **một file TSV** làm nguồn duy nhất; markdown, issue, board đều sinh từ TSV bằng script nên số liệu không lệch nhau |
| Đưa lên GitHub | `gh` CLI + 2 script: `create-github-issues-from-backlog.py`, `sync-github-project-board.py` | Script tạo nhãn, milestone, issue, sub-issue (REST `POST /issues/{n}/sub_issues`), đóng task Done, ghi map id → số issue để chạy lại không tạo trùng. Field Iteration tạo bằng GraphQL `createProjectV2Field` (dataType `ITERATION`) vì `gh project field-create` không tạo được loại này |
| Chấm SWP | `tkm:estimate-swp` (mức `medium`, `--include-closed`) | Chạy theo đúng pipeline của skill: kiểm từng lệnh đọc bằng `tool_policy.py` → đọc 77 issue qua `gh` → `selection.py` chọn 67 task, 10 epic làm container → `orchestration.py` chia 5 lô (14/14/13/13/13) → 5 agent `tkm:estimate-swp-worker` (Sonnet, không có tool, chỉ trả JSON) chấm song song. Prompt cho worker gồm rubric của skill (bảng Scope 1/2/3/5/8/13, Complexity 0/1/2/3/5/8, ma trận SWP, từ vựng signature) và gói dữ liệu từng issue. **Gói dữ liệu đã bỏ** dòng SP / giờ, ghi chú sprint, giờ subtask, trạng thái checkbox, để điểm cũ không kéo điểm mới |
| Duyệt và hiệu chỉnh SWP | `estimate_swp.py validate / select / calibrate / render` | Script chọn 5 issue đại diện (nhỏ nhất, sát trung vị, lớn nhất, lệch xa, độ tin thấp nhất) → hỏi người duyệt → `calibrate --accept-all` → xuất HTML vào `reports/`. Bước đẩy KPI Insight bị bỏ qua vì máy không có `KPI_INSIGHT_TOKEN` |
| Agent ghi SWP lên Project | Script `sync-github-project-board.py` (bổ sung), chạy ngoài skill | Skill SWP chỉ đọc, không được ghi vào tracker. Sau khi báo cáo qua kiểm hợp lệ, SWP cuối được lưu vào `01-backlog/swp-reviewed.tsv` (67 task + 10 epic). Script đọc file này, tạo field số "SWP (đã review)", ghi điểm từng task bằng `gh project item-edit --number`, epic = tổng con; cùng lần đó gán Iteration (`--iteration-id`) và giờ. Cờ `--only "SWP (đã review),Iteration,Ước lượng (h),Còn lại (h)"` để chỉ ghi field mới. Sau đó đọc lại bằng GraphQL để kiểm: 77 item có SWP, tổng epic 366 = tổng task; 67 task có Iteration; không item nào thiếu giờ |
| Quy ra giờ | Claude Code + script kiểm | Giờ ước lượng từ dưới lên theo subtask (lúc break). Script kiểm giờ task = tổng subtask, ≤ 24 giờ. Sau khi có SWP: tính giờ / SWP từng task, đánh dấu task lệch quá 2 lần trung vị (ra T-102, T-918) |
| Báo cáo tiến độ | Claude Code + `render-sprint-burndown.py` | Prompt: "dựng kịch bản Sprint 1 có ít nhất một blocker từ phía khách, một bug phát sinh giữa sprint, một task bị chặn; ghi theo ngày bắt đầu / kết thúc / giờ còn lại". Kịch bản lưu ở `sprint-01-simulation.tsv`; script tính burndown từng ngày và vẽ SVG (máy không có matplotlib nên SVG viết tay). Báo cáo gửi khách viết riêng, không lộ chi phí |
| So với LAB-1 | Claude Code đọc `effort_calculator.py` của LAB-1 | Ghép dòng chức năng LAB-1 vào từng epic, tách chênh lệch thành phần do cách tính (sửa bug, buffer, QA chạy lại) và phần do phạm vi |

## 2. Review đầu ra AI

**Bước có người duyệt**

- Chọn đề bài và luật break (≤ 24 giờ, tách giờ lái riêng); duyệt cấu trúc 10 epic.
- Duyệt 5 issue SWP đại diện: chấp nhận cả 5 (lý do từng issue ở `estimate.md` mục 1).
- Các thao tác ra ngoài: cấp quyền `project` cho `gh`, public repo và Project.
- Đọc lại bản báo cáo gửi khách.

**Lỗi tìm ra và cách sửa**

| Lỗi | Ai / cái gì bắt | Sửa |
|---|---|---|
| TSV lệch cột (dòng subtask thiếu cột, dòng epic thừa cột, cột phụ thuộc rơi vào cột ràng buộc) | Script kiểm khi sinh markdown | Viết script chuẩn hoá, chạy lại kiểm |
| 6 đường dẫn ADR sai tên file | Kiểm từng đường dẫn spec có tồn tại | Sửa bằng `sed`, kiểm lại toàn bộ |
| Mạng ngắt lúc tạo issue #75: issue có trên GitHub nhưng không có trong file map | So số issue trên GitHub với file map | Ghi tay dòng EP-10 vào map rồi chạy lại; script không tạo trùng |
| Body issue chứa SP và giờ do chính AI viết, có thể "mồi" worker chấm theo | Đọc lại luật của skill trước khi gửi | Bỏ các dòng đó khỏi gói dữ liệu gửi worker |
| 2 worker ghi 2 SWP cho ô Scope 1 × Complexity 1 (đúng là 1) | `estimate_swp.py validate` báo `formula-mismatch` | Giữ trục, tính lại điểm từ ma trận; ghi vào caveat của báo cáo |
| Issue làm rõ #80 ghi "đang chọn tính cả phân bổ chưa xuất", trái với điều kiện Done của T-502 | Tự đối chiếu khi viết PREMISE | Sửa #80 về "giữ đúng spec LAB-4", ghi phương án kia kèm ước tính |
| Bản break bỏ sót API OUT-6 (ngoại lệ 日付逆転) | Đối chiếu `api-list.md` với cột spec của backlog khi viết `task-breakdown.md` | Ghi PREMISE S-03, rủi ro R-08, đưa vào bảng chỗ hở |
| Hai câu tự suy diễn không có trong spec (email nhắc quá hạn, "LAB-4 không có spec phiếu giao") | `grep` lại spec trước khi commit | Bỏ câu email; trích đúng câu "chưa có trong phạm vi bản này" của spec |
| Project để private sau khi repo đã public | Kiểm bằng `curl` không đăng nhập | Đặt public bằng `gh`, kiểm lại HTTP 200 |

## 3. Điều đáng chú ý

**Làm tốt**

- Một nguồn TSV cho mọi thứ: backlog markdown, 80 issue, board, burndown cùng một số liệu, chạy lại không tạo trùng.
- Chấm SWP bằng worker không thấy điểm cũ, cộng script kiểm ma trận: hai lỗi số học của AI bị chặn trước khi lên báo cáo.
- Soát chéo giờ / SWP tìm ra chỗ cần xem lại mà chấm tay khó thấy.
- Viết các file nộp buộc phải đối chiếu lại LAB-4, nhờ vậy lộ ra một API bị sót và ba câu hỏi phải gửi khách.

**Cần cải thiện**

- Giờ và SWP chưa hiệu chỉnh bằng dữ liệu đội thật; Sprint 1 là kịch bản.
- Đối chiếu spec → issue nên chạy bằng script ngay lúc break (mỗi API trong `api-list.md` phải có ít nhất một issue), không đợi đến lúc viết báo cáo.
- Chỉ có một tài khoản GitHub thật nên assignee là giả lập qua field "Thành viên".
- Chưa đẩy được SWP lên KPI Insight (thiếu token).

**Ý tưởng**

- Thêm vào `create-github-issues-from-backlog.py` bước kiểm "mỗi endpoint trong api-list và mỗi screen spec có ít nhất một issue", fail nếu thiếu.
- Sau 2–3 sprint thật, dùng giờ thực tế / SWP của đội để quy giờ cho phần chưa break, thay cho ước lượng từ dưới lên.
- Cho skill SWP chạy mức `high` ở các epic rủi ro (EP-05, EP-09) để có người chấm độc lập thứ hai ở chỗ khó.
