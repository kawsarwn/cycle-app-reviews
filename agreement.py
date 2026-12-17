"""Per-category agreement between the owner's human check and the model's labels.

Human check: data/humancheck_filled.csv (73 of the 200 rows labelled by the owner; she chose
which rows, so they are not a random sample; see PLAN.md).
For each category: does the review carry it (yes/no) for owner and for model.
Reports percent agreement, Cohen's kappa, and counts. Threshold from PLAN.md: kappa 0.6.
Kappa is only judged where owner or model used the category at least MIN_CASES times;
otherwise the category is "too few to judge".
"""
import csv
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).parent
THRESHOLD = 0.6
MIN_CASES = 10


def cohen_kappa(a, b):
    """Cohen's kappa for two equal-length lists of booleans. None if undefined."""
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    if pe == 1:
        return None
    return (po - pe) / (1 - pe)


def bootstrap_kappa(owner, model, category, n=5000, seed=20261213):
    """95% bootstrap interval for one category's kappa: resample reviews with replacement."""
    import random
    rng = random.Random(seed)
    ids = sorted(owner)
    a = [category in owner[i] for i in ids]
    b = [category in model[i] for i in ids]
    ks = []
    for _ in range(n):
        ix = [rng.randrange(len(ids)) for _ in ids]
        k = cohen_kappa([a[j] for j in ix], [b[j] for j in ix])
        if k is not None:
            ks.append(k)
    ks.sort()
    return ks[int(0.025 * len(ks))], ks[int(0.975 * len(ks)) - 1]


def read_owner(path=ROOT / "data" / "spotcheck_filled.xlsx"):
    ws = load_workbook(path, data_only=True)["Spotcheck"]
    hdr = [c.value for c in ws[1]]
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        r = dict(zip(hdr, row))
        if r["review_id"]:
            out[r["review_id"]] = {c for c in (r["cat_1"], r["cat_2"]) if c}  # duplicate cat_1==cat_2 counts once
    return out


def read_human(path=ROOT / "data" / "humancheck_filled.csv"):
    """Rows the owner labelled (cat_1 filled); unlabelled rows are left out."""
    out = {}
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            cats = {c.strip() for c in (r["cat_1"], r["cat_2"]) if c and c.strip()}
            if r["review_id"] and r["cat_1"].strip():
                out[r["review_id"]] = cats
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
        enough = max(sum(a), sum(b)) >= MIN_CASES
        status = "too few to judge" if not enough else ("ok" if k is not None and k >= THRESHOLD else "low confidence")
        rows.append({"category": c, "owner_n": sum(a), "model_n": sum(b),
                     "both_n": sum(x and y for x, y in zip(a, b)),
                     "pct_agree": po, "kappa": k, "status": status,
                     "low_confidence": status != "ok"})
    return rows


if __name__ == "__main__":
    import re
    cats = re.findall(r"^\| `([a-z_]+)` \|", (ROOT / "CODEBOOK.md").read_text(), re.M)
    owner, model = read_human(), read_model()
    ids = sorted(owner)
    exact = sum(owner[i] == model[i] for i in ids)
    overlap = sum(bool(owner[i] & model[i]) for i in ids)
    print(f"reviews {len(ids)}; identical label sets {exact} ({exact/len(ids):.1%}); "
          f"share at least one category {overlap} ({overlap/len(ids):.1%})")
    print(f"{'category':20} {'owner':>5} {'model':>5} {'both':>5} {'agree':>7} {'kappa':>6}")
    for r in agreement(owner, model, cats):
        k = "n/a" if r["kappa"] is None else f"{r['kappa']:.2f}"
        if r["status"] == "too few to judge":
            k = "-"
        print(f"{r['category']:20} {r['owner_n']:5} {r['model_n']:5} {r['both_n']:5} {r['pct_agree']:7.1%} {k:>6}  {r['status']}")
