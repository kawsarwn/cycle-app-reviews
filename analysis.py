"""Step 4: per-app category shares (PLAN.md, owner decision "1a 2a 3a 4a").

- Share = reviews of an app (1 to 3 stars, English) that carry the category / all such reviews of that app.
- A review with two categories counts in both, so an app's shares can sum to more than 100%.
- Stores are pooled per app for the main table; a per-store table sits beside it.
- Each category carries its human-check status from agreement.py.

All functions take plain Python data so tests can feed them small fake inputs.
"""
from collections import defaultdict
from datetime import datetime

POOLED = "both"


def category_shares(reviews, labels, categories, by_store=False):
    """reviews: iterable of dicts with review_id, app, store.
    labels: {review_id: set of categories}. Reviews without a label are skipped.
    Returns rows: app, store, n_reviews, category, count, share."""
    groups = defaultdict(list)
    for r in reviews:
        if r["review_id"] not in labels:
            continue
        key = (r["app"], r["store"] if by_store else POOLED)
        groups[key].append(labels[r["review_id"]])
    rows = []
    for (app, store), sets in sorted(groups.items()):
        n = len(sets)
        for c in categories:
            k = sum(c in s for s in sets)
            rows.append({"app": app, "store": store, "n_reviews": n, "category": c,
                         "count": k, "share": k / n})
    return rows


def top_categories(rows, app, n=3, exclude=("other",)):
    """The n largest categories for one app in pooled rows (ties broken by name)."""
    mine = [r for r in rows if r["app"] == app and r["category"] not in exclude]
    return sorted(mine, key=lambda r: (-r["count"], r["category"]))[:n]


def funnel(raw_rows, cutoff_iso, labelled_ids):
    """Counts per store: collected, in 12-month window, rated 1 to 3, English and labelled.
    raw_rows: dicts with review_id, store, date (ISO, UTC), rating."""
    cut = {k: datetime.fromisoformat(v) for k, v in cutoff_iso.items()}
    out = {}
    for r in raw_rows:
        s = out.setdefault(r["store"], {"collected": 0, "in_window": 0, "rated_1_to_3": 0, "labelled": 0})
        s["collected"] += 1
        if datetime.fromisoformat(r["date"]) >= cut[r["store"]]:
            s["in_window"] += 1
            if int(r["rating"]) <= 3:
                s["rated_1_to_3"] += 1
                if r["review_id"] in labelled_ids:
                    s["labelled"] += 1
    for s in out.values():
        s["dropped_non_english"] = s["rated_1_to_3"] - s["labelled"]
    return out
