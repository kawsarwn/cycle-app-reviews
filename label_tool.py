"""Step 3b: labelling in batches against CODEBOOK.md.

    python label_tool.py next 100        # print the next 100 unlabelled reviews
    python label_tool.py add FILE        # append labels from FILE to data/labels.csv
    python label_tool.py status          # progress

FILE lines:  review_id<TAB>labels
  labels = "cat1" or "cat1;cat2"            -> decided_by = model
  labels = "?cat1|cat2"                     -> unsure: goes to data/unsure.csv for the owner
"""

import csv
import os
import sys

import pandas as pd

CODEBOOK_VERSION = "v1.1"
CATEGORIES = {"pairing_sync", "prediction_accuracy", "trust_explanation", "notifications",
              "battery_hardware", "subscription_price", "privacy", "onboarding",
              "bugs_crashes", "ux_navigation", "ai_assistant", "customer_support",
              "other"}
TO_LABEL = "data/to_label.csv"
LABELS = "data/labels.csv"
UNSURE = "data/unsure.csv"
LABEL_FIELDS = ["review_id", "categories", "codebook_version", "decided_by"]
UNSURE_FIELDS = ["review_id", "option_a", "option_b"]


def done_ids():
    ids = set()
    for path in (LABELS, UNSURE):
        if os.path.exists(path):
            ids |= set(pd.read_csv(path, dtype=str)["review_id"])
    return ids


def todo():
    df = pd.read_csv(TO_LABEL, dtype=str, keep_default_na=False)
    return df[~df["review_id"].isin(done_ids())]


def cmd_next(n):
    for _, r in todo().head(n).iterrows():
        text = (r["title"] + " | " + r["text"]).strip(" |").replace("\n", " ")
        print(f"{r['review_id']}\t{r['app']}\t{r['rating']}\t{text}")


def parse(path):
    labels, unsure = [], []
    valid_ids = set(pd.read_csv(TO_LABEL, dtype=str)["review_id"])
    seen = done_ids()
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        rid, lab = line.split("\t")
        if rid not in valid_ids:
            raise ValueError(f"unknown review id {rid}")
        if rid in seen:
            raise ValueError(f"already labelled {rid}")
        seen.add(rid)
        if lab.startswith("?"):
            a, b = lab[1:].split("|")
            if not {a, b} <= CATEGORIES or a == b:
                raise ValueError(f"bad unsure pair {lab} for {rid}")
            unsure.append({"review_id": rid, "option_a": a, "option_b": b})
        else:
            cats = lab.split(";")
            if not 1 <= len(cats) <= 2 or not set(cats) <= CATEGORIES or len(set(cats)) != len(cats):
                raise ValueError(f"bad labels {lab} for {rid}")
            labels.append({"review_id": rid, "categories": ";".join(cats),
                           "codebook_version": CODEBOOK_VERSION, "decided_by": "model"})
    return labels, unsure


def append(path, fields, rows):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        w.writerows(rows)


def cmd_add(path):
    labels, unsure = parse(path)  # validates everything before writing anything
    append(LABELS, LABEL_FIELDS, labels)
    append(UNSURE, UNSURE_FIELDS, unsure)
    print(f"added {len(labels)} labels, {len(unsure)} unsure")
    cmd_status()


def cmd_status():
    total = len(pd.read_csv(TO_LABEL, dtype=str))
    nl = len(pd.read_csv(LABELS, dtype=str)) if os.path.exists(LABELS) else 0
    nu = len(pd.read_csv(UNSURE, dtype=str)) if os.path.exists(UNSURE) else 0
    print(f"labelled {nl} + unsure {nu} of {total}; left {total - nl - nu}")


if __name__ == "__main__":
    c = sys.argv[1]
    if c == "next":
        cmd_next(int(sys.argv[2]))
    elif c == "add":
        cmd_add(sys.argv[2])
    else:
        cmd_status()
