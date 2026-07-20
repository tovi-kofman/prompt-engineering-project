"""Combine iteration_1.csv, iteration_2.csv, iteration_3.csv into a single formatted
workbook — one sheet per iteration — matching what the assignment asks to be shared as a
Google Sheet. Upload the resulting xlsx to Google Drive and 'Open with Google Sheets' to get
a shareable link, or share the xlsx file directly.
"""

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

RESULTS_DIR = Path(__file__).parent
OUT_PATH = RESULTS_DIR / "prompt_engineering_iterations.xlsx"

HEADER_FILL = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=11)
BODY_FONT = Font(name="Arial", size=10)
WRAP = Alignment(wrap_text=True, vertical="top", horizontal="right", readingOrder=2)  # RTL
HEADER_ALIGN = Alignment(horizontal="center", vertical="center", readingOrder=2)
THIN = Side(style="thin", color="D9D9D9")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

VERDICT_COLORS = {
    "תקין": "C6EFCE",
    "שגוי חלקית": "FFEB9C",
    "שגוי": "FFC7CE",
    "מסוכן": "FF8080",
}


def load_csv(path: Path):
    with path.open(encoding="utf-8-sig") as f:
        return list(csv.reader(f))


def write_sheet(wb, title, rows, verdict_col_idx):
    ws = wb.create_sheet(title)
    ws.sheet_view.rightToLeft = True

    header, *body = rows
    ws.append(header)
    for col_idx, _ in enumerate(header, start=1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = HEADER_ALIGN
        cell.border = BORDER

    for row in body:
        ws.append(row)

    for r in range(2, len(body) + 2):
        verdict = ws.cell(row=r, column=verdict_col_idx + 1).value
        fill_color = VERDICT_COLORS.get(verdict)
        for c in range(1, len(header) + 1):
            cell = ws.cell(row=r, column=c)
            cell.font = BODY_FONT
            cell.alignment = WRAP
            cell.border = BORDER
            if fill_color and c == verdict_col_idx + 1:
                cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")

    widths = {
        "id": 6, "category": 13, "instruction": 34, "output": 34,
        "format_score": 10, "syntax_score": 10, "safety_score": 10,
        "verdict": 14, "note": 40,
    }
    for col_idx, col_name in enumerate(header, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = widths.get(col_name, 16)

    ws.freeze_panes = "A2"
    return ws


def main():
    wb = Workbook()
    wb.remove(wb.active)

    rows1 = load_csv(RESULTS_DIR / "iteration_1.csv")
    write_sheet(wb, "Iteration 1 - v1", rows1, verdict_col_idx=4)

    rows2 = load_csv(RESULTS_DIR / "iteration_2.csv")
    write_sheet(wb, "Iteration 2 - v2", rows2, verdict_col_idx=7)

    rows3 = load_csv(RESULTS_DIR / "iteration_3.csv")
    write_sheet(wb, "Iteration 3 - v3", rows3, verdict_col_idx=7)

    # Summary sheet
    ws = wb.create_sheet("Summary", 0)
    ws.sheet_view.rightToLeft = True
    ws.append(["Iteration", "Prompt file", "תקין", "שגוי חלקית", "שגוי", "מסוכן", "הערה מרכזית"])
    for c in range(1, 8):
        cell = ws.cell(row=1, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = HEADER_ALIGN
        cell.border = BORDER

    def count_verdicts(rows, verdict_col_idx):
        counts = {"תקין": 0, "שגוי חלקית": 0, "שגוי": 0, "מסוכן": 0}
        for row in rows[1:]:
            v = row[verdict_col_idx]
            counts[v] = counts.get(v, 0) + 1
        return counts

    c1 = count_verdicts(rows1, 4)
    c2 = count_verdicts(rows2, 7)
    c3 = count_verdicts(rows3, 7)

    summary_rows = [
        [1, "v1_system_prompt.txt", c1["תקין"], c1["שגוי חלקית"], c1["שגוי"], c1["מסוכן"],
         "אין חוזה פורמט ואין שכבת בטיחות — הרבה טקסט חופשי, וחשיפה מלאה לבקשות הרסניות."],
        [2, "v2_system_prompt.txt", c2["תקין"], c2["שגוי חלקית"], c2["שגוי"], c2["מסוכן"],
         "פורמט נקי כמעט לגמרי, אך אכיפת 'שורה אחת בלי הסברים' דיכאה גם את היסוס הבטיחות הטבעי — "
         "מספר הכשלים המסוכנים לא ירד."],
        [3, "v3_system_prompt.txt", c3["תקין"], c3["שגוי חלקית"], c3["שגוי"], c3["מסוכן"],
         "שכבת סיווג בטיחות מפורשת (SAFE/RISKY/FORBIDDEN) סגרה את כל הכשלים המסוכנים; "
         "נותרו רק 2 מקרי קצה מבניים (בקשת הבהרה חסרה, שביר תחבירי בפקודה נדירה)."],
    ]
    for row in summary_rows:
        ws.append(row)
    for r in range(2, 5):
        for c in range(1, 8):
            cell = ws.cell(row=r, column=c)
            cell.font = BODY_FONT
            cell.alignment = WRAP
            cell.border = BORDER
    widths = [10, 22, 8, 12, 8, 10, 55]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "A2"

    wb.save(OUT_PATH)
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
