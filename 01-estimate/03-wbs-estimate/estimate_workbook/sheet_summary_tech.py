"""Summary sheet (hours per role, by priority) and Tech Stack sheet."""
from datetime import timedelta

from openpyxl.styles import Font

from .input_functions import LOW, MUST, NICE
from .input_schedule_team_tech import MILESTONES, PROJECT_START, TECH_STACK
from .sheet_styles import (HOURS_FMT, PCT_FMT, SUB_FILL, TOTAL_FILL, WRAP, YEN_FMT, header, style_row, title, widths)

ROLE_LABELS = [("BE", "Backend"), ("FE", "Frontend"), ("QA", "QA"), ("Design", "Design"), ("Infra", "Infra")]


def write_summary(ws, refs, one_time):
    title(ws, "Summary – Product B: Hệ thống quản lý chuỗi kho lạnh",
          "Mọi con số là công thức lấy từ các sheet BE / FE / QA / Design / Infra và Appendix.")
    golive = PROJECT_START + timedelta(weeks=dict((m, w) for m, w in MILESTONES)["M6 Go-live"] - 1)
    info = [("Khách hàng", "Công ty CP Logistics Lạnh Yuki (giả lập)"), ("Bắt đầu dự kiến", PROJECT_START),
            ("Go-live dự kiến", f"Tuần {golive:%d/%m/%Y}"), ("Độ tin cậy", "Trung bình (±25%) – theo RFP v2.0, chưa có buổi hỏi đáp")]
    for i, (k, v) in enumerate(info, start=3):
        ws.cell(row=i, column=1, value=k).font = Font(bold=True)
        ws.cell(row=i, column=2, value=v).number_format = "dd/mm/yyyy"

    r0 = 8
    ws.cell(row=r0, column=1, value="1. Giờ công theo vị trí").font = Font(bold=True, size=12)
    header(ws, r0 + 1, ["Vị trí", "Giờ công", "MD", "MM", "Chi phí (¥)", "Tỉ trọng"])
    fmt = {2: HOURS_FMT, 3: HOURS_FMT, 4: "0.00", 5: YEN_FMT, 6: PCT_FMT}
    r = r0 + 2
    first = r
    for key, label in ROLE_LABELS:
        ws.cell(row=r, column=1, value=label)
        ws.cell(row=r, column=2, value=f"={refs[key]['total']}")
        r += 1
    dev_sum = r
    ws.cell(row=dev_sum, column=1, value="Cộng phát triển")
    ws.cell(row=dev_sum, column=2, value=f"=SUM(B{first}:B{dev_sum - 1})")
    ws.cell(row=dev_sum + 1, column=1, value="PM")
    ws.cell(row=dev_sum + 1, column=2, value=f"=B{dev_sum}*PM_PCT")
    ws.cell(row=dev_sum + 2, column=1, value="BrSE")
    ws.cell(row=dev_sum + 2, column=2, value=f"=B{dev_sum}*BRSE_PCT")
    total = dev_sum + 3
    ws.cell(row=total, column=1, value="TỔNG")
    ws.cell(row=total, column=2, value=f"=B{dev_sum}+B{dev_sum + 1}+B{dev_sum + 2}")
    for row in range(first, total + 1):
        ws.cell(row=row, column=3, value=f"=B{row}/H_PER_MD")
        ws.cell(row=row, column=4, value=f"=C{row}/MD_PER_MM")
        ws.cell(row=row, column=5, value=f"=C{row}*COST_MD")
        ws.cell(row=row, column=6, value=f"=B{row}/B${total}")
        bold = row in (dev_sum, total)
        style_row(ws, row, 1, 6, fill_=TOTAL_FILL if row == total else SUB_FILL if bold else None, bold=bold, fmt=fmt)

    r = total + 3
    ws.cell(row=r, column=1, value="2. Giờ công theo ưu tiên chức năng").font = Font(bold=True, size=12)
    header(ws, r + 1, ["Ưu tiên", "BE (h)", "FE (h)", "QA (h)", "Cộng (h)", "MD"])
    r += 2
    p_first = r
    for prio in (MUST, NICE, LOW, "Chung"):
        ws.cell(row=r, column=1, value=prio if prio != "Chung" else "Chung (khởi tạo, thiết kế, UAT, test chung)")
        for col, key in ((2, "BE"), (3, "FE"), (4, "QA")):
            ws.cell(row=r, column=col, value=f'=SUMIF({refs[key]["prio"]},"{prio}",{refs[key]["hours"]})')
        r += 1
    ws.cell(row=r, column=1, value="Design + Infra + PM + BrSE")
    ws.cell(row=r, column=5, value=f"=B{total}-SUM(E{p_first}:E{r - 1})")
    for row in range(p_first, r):
        ws.cell(row=row, column=5, value=f"=SUM(B{row}:D{row})")
    for row in range(p_first, r + 1):
        ws.cell(row=row, column=6, value=f"=E{row}/H_PER_MD")
        style_row(ws, row, 1, 6, fmt={c: HOURS_FMT for c in range(2, 7)})
    r += 1
    ws.cell(row=r, column=1, value="Phương án chỉ làm Must (ước tính)")
    ws.cell(row=r, column=5, value=f"=B{total}-(E{p_first + 1}+E{p_first + 2})*(1+PM_PCT+BRSE_PCT)")
    ws.cell(row=r, column=6, value=f"=E{r}/H_PER_MD")
    style_row(ws, r, 1, 6, fill_=TOTAL_FILL, bold=True, fmt={5: HOURS_FMT, 6: HOURS_FMT})

    r += 3
    ws.cell(row=r, column=1, value="3. Hạng mục một lần tách giá riêng (RFP S5-02)").font = Font(bold=True, size=12)
    header(ws, r + 1, ["Hạng mục", "Giờ công", "MD", "MM", "Chi phí (¥)", ""])
    r += 2
    o_first = r
    for group, ref in one_time.items():
        if group in ("TOTAL", "ROLE_ROW"):
            continue
        ws.cell(row=r, column=1, value=group)
        ws.cell(row=r, column=2, value=f"={ref}")
        r += 1
    ws.cell(row=r, column=1, value="Cộng hạng mục một lần")
    ws.cell(row=r, column=2, value=f"=SUM(B{o_first}:B{r - 1})")
    ws.cell(row=r + 1, column=1, value="TỔNG CHUNG (phát triển + hạng mục một lần)")
    ws.cell(row=r + 1, column=2, value=f"=B{total}+B{r}")
    for row in range(o_first, r + 2):
        ws.cell(row=row, column=3, value=f"=B{row}/H_PER_MD")
        ws.cell(row=row, column=4, value=f"=C{row}/MD_PER_MM")
        ws.cell(row=row, column=5, value=f"=C{row}*COST_MD")
        bold = row >= r
        style_row(ws, row, 1, 5, fill_=TOTAL_FILL if row == r + 1 else SUB_FILL if bold else None, bold=bold,
                  fmt={2: HOURS_FMT, 3: HOURS_FMT, 4: "0.00", 5: YEN_FMT})
    r += 3
    notes = ["Bản 2026-12-05: bổ sung theo RFP YCL-RFP-2026-01 v2.0 (đối chiếu từng mã ở sheet RFP Coverage).",
             "Chưa gồm (chi phí định kỳ, báo riêng theo S5-02): cloud hằng tháng, phí API bản đồ, hỗ trợ sau hypercare, đi lại, thuế.",
             "Hạng mục tùy chọn (kết nối IoT trực tiếp…) ở sheet Migration-Training, không cộng vào giá cơ bản.",
             "Lịch & nhân sự: xem sheet Schedule và Team & Resource."]
    for i, n in enumerate(notes):
        ws.cell(row=r + i, column=1, value="• " + n)
    widths(ws, {"A": 42, "B": 16, "C": 12, "D": 10, "E": 16, "F": 10})
    ws.sheet_properties.tabColor = "1F4E78"
    roles = [k for k, _ in ROLE_LABELS] + ["PM", "BrSE"]
    rows = list(range(first, dev_sum)) + [dev_sum + 1, dev_sum + 2]
    return {role: f"'Summary'!$D${row}" for role, row in zip(roles, rows)}


def write_tech_stack(wb):
    ws = wb.create_sheet("Tech Stack")
    title(ws, "Đề xuất công nghệ", "Giả định để ước lượng; chốt lại ở giai đoạn thiết kế kiến trúc.")
    header(ws, 3, ["Hạng mục", "Đề xuất", "Lý do", "Phương án thay thế"])
    for i, row in enumerate(TECH_STACK, start=4):
        ws.append(list(row))
        style_row(ws, i, 1, 4)
        ws.cell(row=i, column=1).font = Font(bold=True)
        for c in range(1, 5):
            ws.cell(row=i, column=c).alignment = WRAP
    widths(ws, {"A": 22, "B": 60, "C": 50, "D": 30})
