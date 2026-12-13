"""Step 3a: build the set of reviews to label.

Keeps reviews that are (1) in the 12-month window of each collection run,
(2) rated 1 to 3 stars, (3) English. Writes data/to_label.csv (gitignored)
and prints the counts dropped at each step.

Language rule (owner: "okay on language detection"): lingua-language-detector,
all languages. Reviews shorter than SHORT_CHARS characters are kept as English,
because detectors guess badly on a few words.
Owner: "put back the English ones": reviews in lang_overrides.csv were dropped by
the detector, read by hand, and are clearly English, so they are kept.
"""

import json
import os

import pandas as pd

from config import RAW_DIR

SHORT_CHARS = 20
OUT = "data/to_label.csv"
OVERRIDES = "lang_overrides.csv"


def load_store(store):
    df = pd.read_csv(os.path.join(RAW_DIR, f"{store}.csv"), keep_default_na=False,
                     dtype={"review_id": str, "title": str, "text": str})
    df["date"] = pd.to_datetime(df["date"], utc=True, format="ISO8601")
    with open(os.path.join(RAW_DIR, f"{store}_log.json")) as f:
        cutoff = pd.Timestamp(json.load(f)["cutoff_utc"])
    return df, cutoff


def english_mask(texts, detector):
    from lingua import Language

    keep = []
    for t in texts:
        t = t.strip()
        if len(t) < SHORT_CHARS:
            keep.append(True)
        else:
            keep.append(detector.detect_language_of(t) == Language.ENGLISH)
    return pd.Series(keep, index=texts.index)


def main():
    from lingua import LanguageDetectorBuilder

    detector = LanguageDetectorBuilder.from_all_languages().build()
    overrides = set(pd.read_csv(OVERRIDES, dtype=str)["review_id"])
    parts, report = [], []
    for store in ["apple", "play"]:
        df, cutoff = load_store(store)
        n0 = len(df)
        df = df[df["date"] >= cutoff]
        n1 = len(df)
        df = df[df["rating"] <= 3]
        n2 = len(df)
        full = (df["title"].str.strip() + " " + df["text"].str.strip()).str.strip()
        detected = english_mask(full, detector)
        put_back = (~detected) & df["review_id"].isin(overrides)
        df = df[detected | put_back]
        n3 = len(df)
        report.append({"store": store, "collected": n0, "in_window": n1,
                       "rated_1_to_3": n2, "detector_dropped": int((~detected).sum()),
                       "put_back_by_hand": int(put_back.sum()), "english": n3,
                       "dropped_non_english": n2 - n3})
        parts.append(df)
    out = pd.concat(parts, ignore_index=True)
    out["date"] = out["date"].dt.strftime("%Y-%m-%d")
    out.to_csv(OUT, index=False)
    print(pd.DataFrame(report).to_string(index=False))
    print()
    print(out.groupby(["app", "store", "country"]).size().to_string())
    print("total to label:", len(out))


if __name__ == "__main__":
    main()
