"""BE and FE estimate sheets: Implement + UT + Fix bug (ratios from Appendix) + risk buffer, per function."""
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

from .input_functions import BE_COMMON, FE_COMMON, FUNCTIONS
from .sheet_styles import HOURS_FMT, INPUT_FILL, SUB_FILL, TOTAL_FILL, header, style_row, title, widths

COLS = ["ID", "Hạng mục", "Ưu tiên", "Base (MD)", "Hệ số phức tạp", "Hệ số domain", "Implement (h)",
        "UT (h)", "Fix bug (h)", "Mức rủi ro", "Buffer (h)", "Tổng (h)", "Tổng (MD)"]
NUM_FMT = {c: HOURS_FMT for c in (7, 8, 9, 11, 12, 13)}


def _dev_rows(role):
    """Yield (group, id, name, base, complexity, domain, apply_ut, risk or None=lookup)."""
    for fid, group, name, _, _, _, be, fe, _, _ in FUNCTIONS:
        if role == "BE" and be:
            yield group, fid, name, be[0], be[1], be[2], True, None
        elif role == "FE" and fe:
            yield group, fid, name, fe[0], fe[1], 1.0, True, None
    for cid, name, base, cx, apply_ut, risk in (BE_COMMON if role == "BE" else FE_COMMON):
        yield "Chung", cid, name, base, cx, 1.0, apply_ut, risk


def write_dev_sheet(wb, role):
    ws = wb.create_sheet(role)
    ut, fix = f"{role}_UT", f"{role}_FIX"
    title(ws, f"Estimate {role} – Implement, Unit test, Fix bug",
          f"UT = Implement × {ut}, Fix bug = Implement × {fix}, Buffer theo mức rủi ro (Appendix). Ô xanh lá: được sửa.")
    header(ws, 4, COLS)
    r, first, group_now = 5, None, None
    for group, rid, name, base, cx, dom, apply_ut, risk in _dev_rows(role):
        if group != group_now:
            ws.cell(row=r, column=2, value=group).font = Font(bold=True)
            style_row(ws, r, 1, 13, fill_=SUB_FILL)
            group_now, r = group, r + 1
        first = first or r
        ws.cell(row=r, column=1, value=rid)
        ws.cell(row=r, column=2, value=name)
        ws.cell(row=r, column=3, value=f'=IFERROR(VLOOKUP($A{r},FUNC_TABLE,6,FALSE),"Chung")')
        for col, v in ((4, base), (5, cx), (6, dom)):
            ws.cell(row=r, column=col, value=v)
        ws.cell(row=r, column=7, value=f"=D{r}*E{r}*F{r}*H_PER_MD")
        if apply_ut:
            ws.cell(row=r, column=8, value=f"=G{r}*{ut}")
            ws.cell(row=r, column=9, value=f"=G{r}*{fix}")
        ws.cell(row=r, column=10, value=risk or f'=IFERROR(VLOOKUP($A{r},FUNC_TABLE,8,FALSE),"Thấp")')
        ws.cell(row=r, column=11, value=f"=(G{r}+H{r}+I{r})*VLOOKUP(J{r},RISK_TABLE,2,FALSE)")
        ws.cell(row=r, column=12, value=f"=G{r}+H{r}+I{r}+K{r}")
        ws.cell(row=r, column=13, value=f"=L{r}/H_PER_MD")
        style_row(ws, r, 1, 13, fmt=NUM_FMT)
        for col in (4, 5, 6):
            ws.cell(row=r, column=col).fill = INPUT_FILL
        r += 1
    last = r - 1
    ws.cell(row=r, column=2, value=f"TỔNG {role}")
    for col in (7, 8, 9, 11, 12, 13):
        letter = get_column_letter(col)
        ws.cell(row=r, column=col, value=f"=SUM({letter}{first}:{letter}{last})")
    style_row(ws, r, 1, 13, fill_=TOTAL_FILL, bold=True, fmt=NUM_FMT)
    widths(ws, {"A": 7, "B": 58, "C": 13, "D": 10, "E": 10, "F": 10, "G": 12, "H": 10, "I": 10,
                "J": 12, "K": 10, "L": 11, "M": 10})
    ws.freeze_panes = "C5"
    return {"total": f"'{role}'!$L${r}", "prio": f"'{role}'!$C${first}:$C${last}", "hours": f"'{role}'!$L${first}:$L${last}"}
