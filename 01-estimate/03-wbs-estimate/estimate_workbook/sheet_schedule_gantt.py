"""Schedule sheet: weekly Gantt from PHASES, holidays and milestones; shared week/month helpers."""
from datetime import timedelta

from openpyxl.styles import Font

from .input_schedule_team_tech import HOLIDAY_WEEKS, MILESTONES, PHASES, PROJECT_START, TOTAL_WEEKS
from .sheet_styles import BORDER, CENTER, HEAD_FILL, fill, header, title, widths

HOLIDAY_FILL = "BFBFBF"


def week_monday(week):
    return PROJECT_START + timedelta(weeks=week - 1)


def write_week_header(ws, row, first_col):
    """Month band (row), week number (row+1), Monday date (row+2). Returns {week: column}."""
    cols, month_start = {}, None
    for w in range(1, TOTAL_WEEKS + 1):
        col = first_col + w - 1
        cols[w] = col
        monday = week_monday(w)
        for r, value in ((row + 1, f"W{w}"), (row + 2, monday.strftime("%d/%m"))):
            c = ws.cell(row=r, column=col, value=value)
            c.font, c.fill, c.alignment, c.border = Font(bold=True, color="FFFFFF", size=9), HEAD_FILL, CENTER, BORDER
        if w in HOLIDAY_WEEKS:
            ws.cell(row=row + 1, column=col).fill = fill("7F7F7F")
        if month_start is None or week_monday(month_start).month != monday.month:
            if month_start is not None:
                _month_cell(ws, row, cols[month_start], col - 1, week_monday(month_start))
            month_start = w
    _month_cell(ws, row, cols[month_start], cols[TOTAL_WEEKS], week_monday(month_start))
    return cols


def _month_cell(ws, row, c1, c2, day):
    if c2 > c1:
        ws.merge_cells(start_row=row, start_column=c1, end_row=row, end_column=c2)
    c = ws.cell(row=row, column=c1, value=f"Tháng {day.month}/{day.year}")
    c.font, c.fill, c.alignment = Font(bold=True, color="FFFFFF"), fill("2F5597"), CENTER


def shade_holidays(ws, cols, first_row, last_row):
    for w, label in HOLIDAY_WEEKS.items():
        for r in range(first_row, last_row + 1):
            cell = ws.cell(row=r, column=cols[w])
            if cell.value is None:
                cell.fill = fill(HOLIDAY_FILL)
        ws.cell(row=last_row + 1, column=cols[w], value=label).font = Font(size=8, italic=True)


def write_schedule(wb):
    ws = wb.create_sheet("Schedule")
    title(ws, f"Lịch dự kiến – bắt đầu {PROJECT_START:%d/%m/%Y}",
          "Độ dài theo số estimate và đội hình ở sheet Team & Resource. Cột xám: tuần nghỉ (Tết – team VN; GW – khách JP).")
    header(ws, 6, ["Giai đoạn", "Phụ trách", "Bắt đầu", "Kết thúc"])
    cols = write_week_header(ws, 4, 5)
    r = 7
    for name, owner, start, end, color in PHASES:
        ws.cell(row=r, column=1, value=name)
        ws.cell(row=r, column=2, value=owner)
        ws.cell(row=r, column=3, value=week_monday(start)).number_format = "dd/mm/yyyy"
        ws.cell(row=r, column=4, value=week_monday(end) + timedelta(days=4)).number_format = "dd/mm/yyyy"
        for w in range(start, end + 1):
            ws.cell(row=r, column=cols[w]).fill = fill(color)
        for c in range(1, cols[TOTAL_WEEKS] + 1):
            ws.cell(row=r, column=c).border = BORDER
        r += 1
    ws.cell(row=r, column=1, value="Mốc (milestone)").font = Font(bold=True)
    for label, w in MILESTONES:
        r += 1
        ws.cell(row=r, column=1, value=label)
        ws.cell(row=r, column=3, value=week_monday(w) + timedelta(days=4)).number_format = "dd/mm/yyyy"
        c = ws.cell(row=r, column=cols[w], value="◆")
        c.alignment, c.font = CENTER, Font(bold=True, color="C00000", size=12)
    shade_holidays(ws, cols, 7, r)
    widths(ws, {"A": 40, "B": 18, "C": 11, "D": 11})
    widths(ws, {c: 6 for c in cols.values()})
    ws.freeze_panes = "E7"
    return ws
