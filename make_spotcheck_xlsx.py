"""Turn data/spotcheck.csv into an .xlsx with dropdown category columns.

Default: all rows -> data/spotcheck.xlsx.
`python make_spotcheck_xlsx.py --first 200 --out data/humancheck.xlsx` writes only the
first 200 rows of spotcheck.csv, in file order (the order random.Random(SEED).sample drew them).

The owner picks up to two categories per review from dropdowns (cat_1, cat_2).
Category names and meanings are read from CODEBOOK.md, so the lists always match it.
No model labels are written.
"""
import csv
import re
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).parent
FONT = "Arial"
FILL_INPUT = PatternFill("solid", fgColor="FFFF00")


def read_categories(codebook=ROOT / "CODEBOOK.md"):
    cats = []
    for line in codebook.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\| `([a-z_]+)` \| (.*?) \| (.*?) \| (.*?) \|$", line)
        if m:
            cats.append(m.groups())
    return cats


def read_owner_rules(codebook=ROOT / "CODEBOOK.md"):
    text = codebook.read_text(encoding="utf-8")
    block = text.split("## Owner rules", 1)[1].split("\n## ", 1)[0]
    return [l[2:].replace("**", "") for l in block.splitlines() if l.startswith("- ")]


def build(csv_path=ROOT / "data" / "spotcheck.csv", out=ROOT / "data" / "spotcheck.xlsx", first=None):
    cats = read_categories()
    wb = Workbook()

    # Sheet 1: the reviews to label
    ws = wb.active
    ws.title = "Spotcheck"
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if first is not None:
        rows = rows[:first]
    head = ["review_id", "app", "store", "rating", "title", "text", "cat_1", "cat_2", "owner_note"]
    ws.append(head)
    for r in rows:
        ws.append([r["review_id"], r["app"], r["store"], int(r["rating"]), r["title"], r["text"], None, None, None])
    widths = [16, 14, 7, 7, 28, 90, 22, 22, 30]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    for row in ws.iter_rows():
        for c in row:
            c.font = Font(name=FONT, bold=(c.row == 1))
            c.alignment = Alignment(wrap_text=c.column in (5, 6, 9), vertical="top")
    n = len(rows) + 1
    for col in "GHI":
        for r in range(2, n + 1):
            ws[f"{col}{r}"].fill = FILL_INPUT
    ws.freeze_panes = "G2"
    ws.auto_filter.ref = f"A1:I{n}"

    # Sheet 2: categories (dropdown source) and meanings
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
    cs.freeze_panes = "A2"

    dv = DataValidation(type="list", formula1=f"Categories!$A$2:$A${len(cats) + 1}",
                        allow_blank=True, showErrorMessage=True,
                        errorTitle="Not a codebook category",
                        error="Pick a category from the list (see the Categories tab).")
    ws.add_data_validation(dv)
    dv.add(f"G2:H{n}")

    # Sheet 3: how to fill it in
    hs = wb.create_sheet("How to fill in", 0)
    lines = [
        ("How to fill in this spot check", True),
        ("", False),
        ("Edit only the yellow columns on the Spotcheck tab:", False),
        ("  cat_1  pick the main problem from the dropdown (required).", False),
        ("  cat_2  pick a second problem only if one clearly fits; otherwise leave it empty.", False),
        ("  owner_note  optional, anything you want to flag.", False),
        ("Label what the reviewer complains about, not what they praise. No clear complaint: other.", False),
        ("The Categories tab explains each category. Do not look at labels.csv until you are done.", False),
        ("Do this yourself: no AI tool, no copying from another file. A wrong answer of your own is worth more.", True),
        ("", False),
        ("Example (made up, not a row of the sample):", True),
        ("  text: 'Charged me after I cancelled and support never answered.'", False),
        ("  cat_1: subscription_price   cat_2: customer_support   owner_note: (empty)", False),
        ("", False),
        ("Owner rules (from CODEBOOK.md):", True),
    ] + [("  " + r, False) for r in read_owner_rules()]
    for text, bold in lines:
        hs.append([text])
        hs.cell(hs.max_row, 1).font = Font(name=FONT, bold=bold)
    hs.column_dimensions["A"].width = 130
    wb.save(out)
    return len(rows), len(cats)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", type=int, default=None, help="only the first N rows of spotcheck.csv")
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "spotcheck.xlsx")
    a = ap.parse_args()
    n, k = build(out=a.out, first=a.first)
    print(f"{n} reviews, {k} categories -> {a.out}")
