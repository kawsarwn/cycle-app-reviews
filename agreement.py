"""Per-category agreement between the owner's blind spot check and the model's labels.

For each category: does the review carry it (yes/no) for owner and for model.
Reports percent agreement, Cohen's kappa, and counts. Threshold from PLAN.md: kappa 0.6.
"""
import csv
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).parent
THRESHOLD = 0.6


def cohen_kappa(a, b):
    """Cohen's kappa for two equal-length lists of booleans. None if undefined."""
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    if pe == 1:
        return None
    return (po - pe) / (1 - pe)


def read_owner(path=ROOT / "data" / "spotcheck_filled.xlsx"):
    ws = load_workbook(path, data_only=True)["Spotcheck"]
    hdr = [c.value for c in ws[1]]
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        r = dict(zip(hdr, row))
        if r["review_id"]:
            out[r["review_id"]] = {c for c in (r["cat_1"], r["cat_2"]) if c}  # duplicate cat_1==cat_2 counts once
    return out


def read_model(path=ROOT / "data" / "labels.csv"):
    with open(path, newline="", encoding="utf-8") as f:
        return {r["review_id"]: set(r["categories"].split(";")) for r in csv.DictReader(f)}


def agreement(owner, model, categories):
    ids = sorted(owner)
    rows = []
    for c in categories:
        a = [c in owner[i] for i in ids]
        b = [c in model[i] for i in ids]
        po = sum(x == y for x, y in zip(a, b)) / len(ids)
        k = cohen_kappa(a, b)
        rows.append({"category": c, "owner_n": sum(a), "model_n": sum(b),
                     "both_n": sum(x and y for x, y in zip(a, b)),
                     "pct_agree": po, "kappa": k,
                     "low_confidence": k is None or k < THRESHOLD})
    return rows


if __name__ == "__main__":
    import re
    cats = re.findall(r"^\| `([a-z_]+)` \|", (ROOT / "CODEBOOK.md").read_text(), re.M)
    owner, model = read_owner(), read_model()
    ids = sorted(owner)
    exact = sum(owner[i] == model[i] for i in ids)
    overlap = sum(bool(owner[i] & model[i]) for i in ids)
    print(f"reviews {len(ids)}; identical label sets {exact} ({exact/len(ids):.1%}); "
          f"share at least one category {overlap} ({overlap/len(ids):.1%})")
    print(f"{'category':20} {'owner':>5} {'model':>5} {'both':>5} {'agree':>7} {'kappa':>6}")
    for r in agreement(owner, model, cats):
        k = "n/a" if r["kappa"] is None else f"{r['kappa']:.2f}"
        flag = "  LOW CONFIDENCE" if r["low_confidence"] else ""
        print(f"{r['category']:20} {r['owner_n']:5} {r['model_n']:5} {r['both_n']:5} {r['pct_agree']:7.1%} {k:>6}{flag}")
