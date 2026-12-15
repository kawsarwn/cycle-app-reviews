"""Owner re-check of their own spot-check labels (PLAN.md, option b).

Rows are chosen by the OWNER's labels only (subscription_price in cat_1 or cat_2),
never by the model's labels, so the re-check stays blind. The owner's first answers
are pre-filled and can be changed with the same dropdowns. No model labels are written.
"""
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from make_spotcheck_xlsx import FONT, read_categories, read_owner_rules

ROOT = Path(__file__).parent
TARGET = "subscription_price"


def build(src=ROOT / "data" / "spotcheck_filled.xlsx", out=ROOT / "data" / "recheck_subscription.xlsx"):
    ws_in = load_workbook(src, data_only=True)["Spotcheck"]
    hdr = [c.value for c in ws_in[1]]
    rows = [dict(zip(hdr, r)) for r in ws_in.iter_rows(min_row=2, values_only=True) if r[0]]
    picked = [r for r in rows if TARGET in (r["cat_1"], r["cat_2"])]
    cats = read_categories()

    wb = Workbook()
    hs = wb.active
    hs.title = "How to re-check"
    lines = [
        ("Re-check of your subscription_price labels", True),
        ("", False),
        (f"These are the {len(picked)} reviews where YOU chose subscription_price. They were picked by your labels only.", False),
        ("Your first answers are already filled in (yellow). Read each review again:", False),
        ("  - If your answer still fits the codebook, leave it.", False),
        ("  - If it was a slip, change cat_1 / cat_2 with the dropdowns.", False),
        ("subscription_price means: cost, paywalls or billing feel unfair (fee, paywall, hard to cancel, unexpected charge, refund).", False),
        ("Both your first and your re-checked answers are kept on record.", False),
        ("", False),
        ("Owner rules (from CODEBOOK.md):", True),
    ] + [("  " + r, False) for r in read_owner_rules()]
    for text, bold in lines:
        hs.append([text])
        hs.cell(hs.max_row, 1).font = Font(name=FONT, bold=bold)
    hs.column_dimensions["A"].width = 130

    ws = wb.create_sheet("Recheck")
    head = ["review_id", "app", "store", "rating", "title", "text", "cat_1", "cat_2", "owner_note"]
    ws.append(head)
    for r in picked:
        ws.append([r[h] for h in head])
    for i, w in enumerate([16, 14, 7, 7, 28, 90, 22, 22, 30], 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    fill = PatternFill("solid", fgColor="FFFF00")
    for row in ws.iter_rows():
        for c in row:
            c.font = Font(name=FONT, bold=(c.row == 1))
            c.alignment = Alignment(wrap_text=c.column in (5, 6, 9), vertical="top")
            if c.row > 1 and c.column >= 7:
                c.fill = fill
    ws.freeze_panes = "G2"

    cs = wb.create_sheet("Categories")
    cs.append(["category", "meaning", "includes", "excludes"])
    for c in cats:
        cs.append([x.replace("`", "") for x in c])
    for i, w in enumerate([22, 60, 70, 70], 1):
        cs.column_dimensions[cs.cell(1, i).column_letter].width = w
    for row in cs.iter_rows():
        for c in row:
            c.font = Font(name=FONT, bold=(c.row == 1))
            c.alignment = Alignment(wrap_text=True, vertical="top")

    n = len(picked) + 1
    dv = DataValidation(type="list", formula1=f"Categories!$A$2:$A${len(cats) + 1}", allow_blank=True,
                        showErrorMessage=True, errorTitle="Not a codebook category",
                        error="Pick a category from the list (see the Categories tab).")
    ws.add_data_validation(dv)
    dv.add(f"G2:H{n}")
    wb.save(out)
    return len(picked)


if __name__ == "__main__":
    print(f"{build()} reviews -> data/recheck_subscription.xlsx")
