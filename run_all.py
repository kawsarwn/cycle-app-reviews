"""Reproduce every number in the README from the local data files.

Needs (gitignored, not in the repo): data/raw/{apple,play}.csv and *_log.json,
data/to_label.csv, data/labels.csv, data/humancheck_filled.csv.
Writes aggregate tables (counts only, no review text) to results/ and prints them.
"""
import csv
import json
import re
from pathlib import Path

import agreement
from analysis import category_shares, funnel, top_categories
from make_chart import draw

ROOT = Path(__file__).parent
DATA = ROOT / "data"
OUT = ROOT / "results"


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.4f}" if isinstance(v, float) else v) for k, v in r.items()})


def main():
    OUT.mkdir(exist_ok=True)
    cats = re.findall(r"^\| `([a-z_]+)` \|", (ROOT / "CODEBOOK.md").read_text(), re.M)
    labels = agreement.read_model()
    reviews = read_csv(DATA / "to_label.csv")

    # 1. Collection funnel
    raw, cutoffs, coverage = [], {}, []
    for store in ("apple", "play"):
        raw += read_csv(DATA / "raw" / f"{store}.csv")
        cutoffs[store] = json.loads((DATA / "raw" / f"{store}_log.json").read_text())["cutoff_utc"]
    fun = funnel(raw, cutoffs, set(labels))
    print("== Collection funnel")
    fun_rows = [{"store": s, **v} for s, v in fun.items()]
    fun_rows.append({"store": "total", **{k: sum(v[k] for v in fun.values()) for k in fun_rows[0] if k != "store"}})
    for r in fun_rows:
        print(r)
    write_csv(OUT / "funnel.csv", fun_rows)
    by_feed = {}
    for r in reviews:
        by_feed.setdefault((r["app"], r["store"]), []).append(r["date"])
    for (app, store), d in sorted(by_feed.items()):
        coverage.append({"app": app, "store": store, "n_reviews": len(d), "earliest": min(d), "latest": max(d)})
    write_csv(OUT / "coverage.csv", coverage)

    # 2. Labels
    decided = {}
    for r in read_csv(DATA / "labels.csv"):
        decided[r["decided_by"]] = decided.get(r["decided_by"], 0) + 1
    two = sum(len(s) == 2 for s in labels.values())
    print(f"\n== Labels: {len(labels)} reviews; decided_by {decided}; with two categories {two}")

    # 3. Human check
    human = agreement.read_human()
    ids = sorted(human)
    exact = sum(human[i] == labels[i] for i in ids)
    overlap = sum(bool(human[i] & labels[i]) for i in ids)
    agr = agreement.agreement(human, labels, cats)
    status = {r["category"]: r["status"] for r in agr}
    print(f"\n== Human check: {len(ids)} reviews; identical {exact}; at least one shared {overlap}")
    for r in agr:
        if r["status"] != "too few to judge":
            r["kappa_lo"], r["kappa_hi"] = agreement.bootstrap_kappa(human, labels, r["category"])
        else:
            r["kappa_lo"] = r["kappa_hi"] = ""
        print(r)
    write_csv(OUT / "agreement.csv", agr)

    # 4. Shares per app (pooled) and per app and store
    pooled = category_shares(reviews, labels, cats)
    for r in pooled:
        r["check_status"] = status[r["category"]]
    write_csv(OUT / "shares_by_app.csv", pooled)
    write_csv(OUT / "shares_by_app_store.csv", category_shares(reviews, labels, cats, by_store=True))
    all_apps = [{**r, "app": "all"} for r in reviews]
    overall = category_shares(all_apps, labels, cats)
    for r in overall:
        r["check_status"] = status[r["category"]]
    write_csv(OUT / "shares_all_apps.csv", overall)

    print("\n== Share of negative reviews per category, pooled stores")
    apps = sorted({r["app"] for r in pooled})
    print(f"{'category':20} {'status':17}" + "".join(f"{a:>15}" for a in apps + ["all"]))
    for c in cats:
        cells = [next(r for r in pooled if r["app"] == a and r["category"] == c) for a in apps]
        cells.append(next(r for r in overall if r["category"] == c))
        print(f"{c:20} {status[c]:17}" + "".join(f"{x['share']:>8.1%} {x['count']:>5}" for x in cells))
    print(f"{'n reviews':38}" + "".join(f"{next(r for r in pooled if r['app'] == a)['n_reviews']:>15}" for a in apps)
          + f"{overall[0]['n_reviews']:>15}")
    print("\n== prediction_accuracy share per store")
    split = category_shares(reviews, labels, cats, by_store=True)
    for a in apps:
        print(a, {r["store"]: f"{r['share']:.1%} of {r['n_reviews']}" for r in split
                  if r["app"] == a and r["category"] == "prediction_accuracy"})
    print("\n== Top 3 per app (excluding other)")
    for a in apps:
        print(a, [(r["category"], r["count"], f"{r['share']:.1%}") for r in top_categories(pooled, a)])
    print("\n== Chart:", draw(OUT / "shares_by_app.csv", OUT / "top_problems.png"))


if __name__ == "__main__":
    main()
