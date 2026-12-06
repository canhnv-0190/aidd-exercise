"""One-time items priced separately (migration, training, hypercare) and option items outside the base total."""
from openpyxl.styles import Font

from .input_one_time_and_options import ONE_TIME, OPTIONS
from .sheet_styles import HOURS_FMT, SUB_FILL, TOTAL_FILL, YEN_FMT, header, style_row, title, widths

ROLES = ["BE", "FE", "QA", "Design", "Infra", "BrSE", "PM"]
SHEET = "Migration-Training"


def write_one_time_options(wb):
    """Write the sheet; return {group: hours-cell} plus 'TOTAL', each an absolute reference for the Summary."""
    ws = wb.create_sheet(SHEET)
    title(ws, "Hạng mục một lần tách giá riêng (RFP S5-02) và hạng mục tùy chọn (S3-05)",
          "Giờ công nhập trực tiếp theo vai trò; không cộng thêm % PM / BrSE.")
    header(ws, 3, ["Nhóm", "Công việc", "Tham chiếu RFP"] + ROLES + ["Cộng (h)"])
    first_role_col, total_col = 4, 4 + len(ROLES)
    letter = lambda c: ws.cell(row=1, column=c).column_letter
    r, refs = 4, {}
    groups = list(dict.fromkeys(g for g, *_ in ONE_TIME))
    for group in groups:
        start = r
        for g, task, ref, hours in (row for row in ONE_TIME if row[0] == group):
            ws.cell(row=r, column=1, value=g)
            ws.cell(row=r, column=2, value=task)
            ws.cell(row=r, column=3, value=ref)
            for i, role in enumerate(ROLES):
                if role in hours:
                    ws.cell(row=r, column=first_role_col + i, value=hours[role])
            ws.cell(row=r, column=total_col, value=f"=SUM({letter(first_role_col)}{r}:{letter(total_col - 1)}{r})")
            style_row(ws, r, 1, total_col, fmt={c: HOURS_FMT for c in range(first_role_col, total_col + 1)})
            r += 1
        ws.cell(row=r, column=2, value=f"Cộng {group}")
        for c in range(first_role_col, total_col + 1):
            ws.cell(row=r, column=c, value=f"=SUM({letter(c)}{start}:{letter(c)}{r - 1})")
        style_row(ws, r, 1, total_col, fill_=SUB_FILL, bold=True, fmt={c: HOURS_FMT for c in range(first_role_col, total_col + 1)})
        refs[group] = f"'{SHEET}'!${letter(total_col)}${r}"
        r += 1
    subtotal_rows = [int(v.split("$")[-1]) for v in refs.values()]
    ws.cell(row=r, column=2, value="TỔNG hạng mục một lần")
    for c in range(first_role_col, total_col + 1):
        ws.cell(row=r, column=c, value="=" + "+".join(f"{letter(c)}{x}" for x in subtotal_rows))
    style_row(ws, r, 1, total_col, fill_=TOTAL_FILL, bold=True, fmt={c: HOURS_FMT for c in range(first_role_col, total_col + 1)})
    refs["TOTAL"] = f"'{SHEET}'!${letter(total_col)}${r}"
    refs["ROLE_ROW"] = (r, {role: f"'{SHEET}'!${letter(first_role_col + i)}${r}" for i, role in enumerate(ROLES)})

    r += 3
    ws.cell(row=r, column=1, value="Hạng mục tùy chọn – KHÔNG cộng vào giá cơ bản").font = Font(bold=True, size=12)
    header(ws, r + 1, ["Hạng mục", "Tham chiếu RFP", "MD ước tính", "Chi phí (¥)", "Ghi chú"])
    for i, (item, ref, md, note) in enumerate(OPTIONS, start=r + 2):
        ws.cell(row=i, column=1, value=item)
        ws.cell(row=i, column=2, value=ref)
        ws.cell(row=i, column=3, value=md if md is not None else "Chưa ước tính")
        if md is not None:
            ws.cell(row=i, column=4, value=f"=C{i}*COST_MD")
        ws.cell(row=i, column=5, value=note)
        style_row(ws, i, 1, 5, fmt={4: YEN_FMT})
    widths(ws, {"A": 22, "B": 70, "C": 20, "D": 8, "E": 8, "F": 8, "G": 8, "H": 8, "I": 8, "J": 8, "K": 10})
    return refs
