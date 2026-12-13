"""Draw the blind spot-check sample (PLAN.md section 4).

Pool: rows of data/labels.csv with decided_by == "model".
Sample: 10% of the pool, rounded half up, with random.Random(SEED).
Output: data/spotcheck.csv with review text and empty owner columns.
The model's labels are NOT written to the output.
"""
import csv
import math
import random
from pathlib import Path

SEED = 20261213
SHARE = 0.10
DATA = Path(__file__).parent / "data"


def draw(labels_path=DATA / "labels.csv", reviews_path=DATA / "to_label.csv",
         out_path=DATA / "spotcheck.csv", seed=SEED, share=SHARE):
    with open(labels_path, newline="", encoding="utf-8") as f:
        pool = sorted(r["review_id"] for r in csv.DictReader(f) if r["decided_by"] == "model")
    n = math.floor(len(pool) * share + 0.5)
    sample = random.Random(seed).sample(pool, n)
    with open(reviews_path, newline="", encoding="utf-8") as f:
        reviews = {r["review_id"]: r for r in csv.DictReader(f)}
    cols = ["review_id", "app", "store", "rating", "title", "text"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols + ["owner_categories", "owner_note"])
        for rid in sample:
            r = reviews[rid]
            w.writerow([r[c] for c in cols] + ["", ""])
    return len(pool), n


if __name__ == "__main__":
    pool, n = draw()
    print(f"pool {pool}, sample {n} -> data/spotcheck.csv")
