"""Shared cell styles and drawing helpers (titles, header rows, block-diagram boxes)."""
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName

THIN = Side(style="thin", color="808080")
MEDIUM = Side(style="medium", color="404040")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEAD_FILL = PatternFill("solid", fgColor="1F4E78")
SUB_FILL = PatternFill("solid", fgColor="DDEBF7")
TOTAL_FILL = PatternFill("solid", fgColor="FFF2CC")
INPUT_FILL = PatternFill("solid", fgColor="E2EFDA")  # cells the user is expected to edit
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
HOURS_FMT, MD_FMT, PCT_FMT, YEN_FMT = "#,##0.0", "#,##0.0", "0%", "#,##0"


def fill(color):
    return PatternFill("solid", fgColor=color)


def title(ws, text, note=""):
    ws["A1"] = text
    ws["A1"].font = Font(bold=True, size=14, color="1F4E78")
    if note:
        ws["A2"] = note
        ws["A2"].font = Font(italic=True, color="595959")


def header(ws, row, labels, col=1):
    for i, label in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=label)
        c.font, c.fill, c.alignment, c.border = Font(bold=True, color="FFFFFF"), HEAD_FILL, CENTER, BORDER


def style_row(ws, row, first_col, last_col, fill_=None, bold=False, fmt=None):
    for col in range(first_col, last_col + 1):
        c = ws.cell(row=row, column=col)
        c.border, c.alignment = BORDER, WRAP
        if fill_:
            c.fill = fill_
        if bold:
            c.font = Font(bold=True)
        if fmt and col in fmt:
            c.number_format = fmt[col]


def widths(ws, mapping):
    for col, w in mapping.items():
        ws.column_dimensions[col if isinstance(col, str) else get_column_letter(col)].width = w


def define_name(wb, name, sheet, ref):
    wb.defined_names[name] = DefinedName(name, attr_text=f"'{sheet}'!{ref}")


def box(ws, top, left, height, width, text, color, bold=True, border=MEDIUM):
    """Draw a filled, bordered, merged block used as a node in a block diagram."""
    bottom, right = top + height - 1, left + width - 1
    for r in range(top, bottom + 1):
        for c in range(left, right + 1):
            cell = ws.cell(row=r, column=c)
            cell.fill = fill(color)
            cell.border = Border(left=border if c == left else None, right=border if c == right else None,
                                 top=border if r == top else None, bottom=border if r == bottom else None)
    ws.merge_cells(start_row=top, start_column=left, end_row=bottom, end_column=right)
    cell = ws.cell(row=top, column=left, value=text)
    cell.alignment, cell.font = CENTER, Font(bold=bold, size=10)


def arrow(ws, row, col, symbol="▼", span=1):
    if span > 1:
        ws.merge_cells(start_row=row, start_column=col, end_row=row, end_column=col + span - 1)
    c = ws.cell(row=row, column=col, value=symbol)
    c.alignment, c.font = CENTER, Font(bold=True, size=12, color="404040")


def region(ws, top, left, bottom, right, label, color):
    """Light background zone (e.g. VPC) drawn before the boxes inside it."""
    for r in range(top, bottom + 1):
        for c in range(left, right + 1):
            ws.cell(row=r, column=c).fill = fill(color)
    ws.cell(row=top, column=left, value=label).font = Font(bold=True, italic=True, color="404040")
