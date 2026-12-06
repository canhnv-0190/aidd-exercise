"""Team & Resource sheet: block diagram of the assumed team, weekly FTE plan and monthly MM vs estimate."""
import re
from collections import defaultdict
from datetime import timedelta

from openpyxl.styles import Border, Font
from openpyxl.utils import get_column_letter as _col

from .input_schedule_team_tech import RESOURCE_SEGMENTS, ROLES, TEAM, TEAM_OFF_WEEKS, TOTAL_WEEKS
from .sheet_schedule_gantt import shade_holidays, week_monday, write_week_header
from .sheet_styles import (BORDER, CENTER, MEDIUM, SUB_FILL, TOTAL_FILL, arrow, box, fill, header, style_row,
                           title, widths)

LEVEL_TOP, BOX_H, BOX_W = {0: 4, 1: 10, 2: 15}, {0: 3, 1: 4, 2: 4}, 3
ROLE_COLOR = {"BE": "A9D08E", "FE": "C6E0B4", "QA": "FFD966", "Design": "F4B084", "Infra": "D9D9D9",
              "PM": "8EA9DB", "BrSE": "B4C6E7"}


def _slot_left(slot):
    return 2 + (slot - 1) * 4


def weekly_fte():
    plan = {role: defaultdict(float) for role in ROLES}
    for role, segments in RESOURCE_SEGMENTS.items():
        for start, end, fte in segments:
            for w in range(start, end + 1):
                if w not in TEAM_OFF_WEEKS:
                    plan[role][w] += fte
    return plan


def monthly_md(plan):
    out = {role: defaultdict(float) for role in ROLES}
    for role, weeks in plan.items():
        for w, fte in weeks.items():
            for d in range(5):
                day = week_monday(w) + timedelta(days=d)
                out[role][(day.year, day.month)] += fte
    return out


def _draw_team(ws):
    for label, desc, level, slot, color in TEAM:
        text = label + (f"\n{desc}" if desc else "")
        box(ws, LEVEL_TOP[level], _slot_left(slot), BOX_H[level], BOX_W, text, color)
    arrow(ws, 5, _slot_left(2), "◀──────▶", span=3)
    arrow(ws, 7, _slot_left(3) + 1, "▼")
    for col in range(_slot_left(1) + 1, _slot_left(6) + 2):  # bus line linking PM to level-1 boxes
        ws.cell(row=8, column=col).border = Border(bottom=MEDIUM)
    for _, _, level, slot, _ in TEAM:
        if level in (1, 2):
            arrow(ws, 9 if level == 1 else 14, _slot_left(slot) + 1, "▼")
    people = sum(int(n) for label, *_ in TEAM for n in re.findall(r"(\d+) người", label))
    ws.cell(row=19, column=2, value=f"Tổng {people} người: PM và Infra bán thời gian; BE, Data Lead, FE báo cáo Tech Lead; "
                                    "QA báo cáo QA Lead.").font = Font(italic=True)


def write_team_resource(wb, summary_mm, one_time_role_hours):
    """summary_mm: role -> MM cell of base work; one_time_role_hours: role -> hours cell of one-time items."""
    ws = wb.create_sheet("Team & Resource")
    title(ws, "Cấu trúc đội hình giả định & kế hoạch resource", "Kế hoạch resource bám theo sheet Schedule; so sánh với estimate ở cuối sheet.")
    _draw_team(ws)

    top = 21
    ws.cell(row=top, column=1, value="Kế hoạch resource theo tuần (FTE)").font = Font(bold=True, size=12)
    cols = write_week_header(ws, top + 1, 2)
    plan, r = weekly_fte(), top + 4
    first = r
    for role in ROLES:
        ws.cell(row=r, column=1, value=role).font = Font(bold=True)
        for w in range(1, TOTAL_WEEKS + 1):
            fte = plan[role].get(w)
            c = ws.cell(row=r, column=cols[w], value=fte or None)
            c.alignment, c.border = CENTER, BORDER
            if fte:
                c.fill = fill(ROLE_COLOR[role])
        r += 1
    ws.cell(row=r, column=1, value="Tổng FTE").font = Font(bold=True)
    for w, col in cols.items():
        letter = _col(col)
        c = ws.cell(row=r, column=col, value=f"=SUM({letter}{first}:{letter}{r - 1})")
        c.alignment, c.fill, c.border, c.number_format = CENTER, TOTAL_FILL, BORDER, "0.0#"
    shade_holidays(ws, cols, first, r)

    r += 3
    ws.cell(row=r, column=1, value="Kế hoạch resource theo tháng (MM) so với estimate").font = Font(bold=True, size=12)
    months = sorted({m for role in monthly_md(plan).values() for m in role})
    header(ws, r + 1, ["Vai trò"] + [f"{m:02d}/{y}" for y, m in months] + ["Tổng MM kế hoạch", "MM estimate (gồm hạng mục một lần)", "Chênh lệch"])
    md = monthly_md(plan)
    r += 2
    m_first = r
    last_month_col = 1 + len(months)
    for role in ROLES:
        ws.cell(row=r, column=1, value=role)
        for i, key in enumerate(months, start=2):
            ws.cell(row=r, column=i, value=round(md[role][key] / 20, 2) or None)
        lm = _col(last_month_col)
        ws.cell(row=r, column=last_month_col + 1, value=f"=SUM(B{r}:{lm}{r})")
        extra = f"+{one_time_role_hours[role]}/H_PER_MD/MD_PER_MM" if role in one_time_role_hours else ""
        ws.cell(row=r, column=last_month_col + 2, value=f"={summary_mm[role]}{extra}")
        ws.cell(row=r, column=last_month_col + 3, value=f"={_col(last_month_col + 1)}{r}-{_col(last_month_col + 2)}{r}")
        style_row(ws, r, 1, last_month_col + 3, fmt={c: "0.00" for c in range(2, last_month_col + 4)})
        r += 1
    ws.cell(row=r, column=1, value="Tổng")
    for c in range(2, last_month_col + 4):
        ws.cell(row=r, column=c, value=f"=SUM({_col(c)}{m_first}:{_col(c)}{r - 1})")
    style_row(ws, r, 1, last_month_col + 3, fill_=SUB_FILL, bold=True, fmt={c: "0.00" for c in range(2, last_month_col + 4)})
    widths(ws, {"A": 16})
    widths(ws, {c: 7.5 for c in cols.values()})
    return ws
