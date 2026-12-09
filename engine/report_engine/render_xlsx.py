"""Draw report JSON as Excel in Chris's shared layout (taken from his 12/08 reports).

Banner image rows 1-3, title row 4 (Calibri 16 bold), "All active deals as of" row 5,
then per section: a teal bar (#0A4049, white bold, merged across the table) and grey
column headers (#D9D9D9), with wrapped rows below.
"""
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.drawing.image import Image
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from .hard_rules import landlord_copy

ASSETS = Path(__file__).parent / "assets"
TEAL = PatternFill("solid", fgColor="FF0A4049")
GREY = PatternFill("solid", fgColor="FFD9D9D9")
THIN = Side(style="thin", color="FFBFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WIDTHS = {"dealName": 30, "leadName": 30, "name": 30, "buyer": 30, "tenant": 30, "contact": 30,
          "comment": 90, "comments": 90, "sizeRange": 20, "transactionType": 22, "suite": 25, "sf": 18,
          "stage": 25, "source": 18}


def _fmt_date(iso):
    d = date.fromisoformat(iso)
    return f"{d:%B} {d.day}, {d.year}"


def render(report, path, audience="landlord"):
    rep = landlord_copy(report) if audience == "landlord" else report
    blank = rep["layout"].get("blankText", "TBD")
    hide = rep["layout"].get("hideEmptySections", True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Activity Report"
    width = max([len(s["columns"]) for s in rep["sections"] if s["columns"]] or [7])

    banner = ASSETS / "banner.png"
    if banner.exists():
        img = Image(str(banner))
        img.width, img.height = 350, 50  # same display size as Chris's template
        ws.add_image(img, "A1")
    for r, h in ((1, 20.1), (2, 20.1), (3, 5.1), (4, 21.0)):
        ws.row_dimensions[r].height = h

    ws.cell(4, 1, rep["title"]).font = Font(name="Calibri", size=16, bold=True)
    ws.merge_cells(start_row=4, start_column=1, end_row=4, end_column=width)
    ws.cell(5, 1, f"All active deals as of: {_fmt_date(rep['asOf'])}").font = Font(name="Calibri", size=11)
    ws.merge_cells(start_row=5, start_column=1, end_row=5, end_column=width)

    row = 6
    col_widths = {}
    for s in rep["sections"]:
        if s["source"] in ("metrics", "outlook", "dataGaps"):
            continue  # drawn by later versions; JSON still carries them
        if hide and not s["rows"]:
            continue
        n = max(len(s["columns"]), 1)
        c = ws.cell(row, 1, s["title"])
        c.font = Font(name="Calibri", size=11, bold=True, color="FFFFFFFF")
        for i in range(1, n + 1):
            ws.cell(row, i).fill = TEAL
        ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=n)
        row += 1
        for i, col in enumerate(s["columns"], 1):
            h = ws.cell(row, i, col["label"])
            h.font = Font(name="Calibri", size=11, bold=True, color="FF000000")
            h.fill = GREY
            h.border = BOX
            col_widths[i] = max(col_widths.get(i, 0), WIDTHS.get(col["key"], 20))
        row += 1
        for r in s["rows"]:
            if r.get("_hidden"):
                ws.row_dimensions[row].hidden = True
            for i, col in enumerate(s["columns"], 1):
                v = r.get(col["key"])
                cell = ws.cell(row, i, blank if v in (None, "") else v)
                cell.font = Font(name="Calibri", size=11)
                cell.alignment = Alignment(wrap_text=True, vertical="top")
                cell.border = BOX
            row += 1
        row += 1
    for i, w in col_widths.items():
        ws.column_dimensions[chr(64 + i)].width = w
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToHeight = 0
    wb.save(path)
    return path


def to_pdf(xlsx_path, out_dir=None):
    """Convert with LibreOffice (headless). Returns the PDF path."""
    import subprocess
    out_dir = out_dir or str(Path(xlsx_path).parent)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "--outdir", out_dir, str(xlsx_path)],
                   check=True, capture_output=True, timeout=120)
    return str(Path(out_dir) / (Path(xlsx_path).stem + ".pdf"))
