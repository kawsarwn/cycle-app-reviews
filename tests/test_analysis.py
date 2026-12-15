"""Tests on small made-up data (no real reviews)."""
import csv
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import agreement  # noqa: E402
from analysis import category_shares, funnel, top_categories  # noqa: E402

CATS = ["a", "b", "other"]
REVIEWS = [
    {"review_id": "1", "app": "x", "store": "apple"},
    {"review_id": "2", "app": "x", "store": "play"},
    {"review_id": "3", "app": "x", "store": "play"},
    {"review_id": "4", "app": "y", "store": "play"},
    {"review_id": "5", "app": "y", "store": "play"},  # no label: skipped
]
LABELS = {"1": {"a", "b"}, "2": {"a"}, "3": {"other"}, "4": {"b"}}


def cell(rows, app, cat, store="both"):
    return next(r for r in rows if r["app"] == app and r["category"] == cat and r["store"] == store)


def test_two_categories_count_in_both_and_shares_can_pass_100():
    rows = category_shares(REVIEWS, LABELS, CATS)
    assert cell(rows, "x", "a")["count"] == 2
    assert cell(rows, "x", "b")["count"] == 1
    assert cell(rows, "x", "a")["n_reviews"] == 3
    assert cell(rows, "x", "a")["share"] == pytest.approx(2 / 3)
    assert sum(r["share"] for r in rows if r["app"] == "x") == pytest.approx(4 / 3)


def test_unlabelled_reviews_are_left_out():
    rows = category_shares(REVIEWS, LABELS, CATS)
    assert cell(rows, "y", "b")["n_reviews"] == 1
    assert cell(rows, "y", "b")["share"] == 1.0


def test_by_store_splits_and_pooled_equals_sum():
    split = category_shares(REVIEWS, LABELS, CATS, by_store=True)
    assert cell(split, "x", "a", "apple")["count"] == 1
    assert cell(split, "x", "a", "play")["count"] == 1
    assert cell(split, "x", "a", "play")["n_reviews"] == 2
    pooled = category_shares(REVIEWS, LABELS, CATS)
    assert cell(pooled, "x", "a")["count"] == sum(r["count"] for r in split if r["app"] == "x" and r["category"] == "a")


def test_top_categories_excludes_other_and_breaks_ties_by_name():
    rows = category_shares(REVIEWS, LABELS, CATS)
    assert [r["category"] for r in top_categories(rows, "x", n=3)] == ["a", "b"]


def test_funnel_window_rating_and_dropped():
    raw = [
        {"review_id": "1", "store": "apple", "date": "2026-06-01T00:00:00+00:00", "rating": "1"},
        {"review_id": "2", "store": "apple", "date": "2026-06-01T00:00:00+00:00", "rating": "3"},  # not labelled
        {"review_id": "3", "store": "apple", "date": "2026-06-01T00:00:00+00:00", "rating": "4"},
        {"review_id": "4", "store": "apple", "date": "2025-01-01T00:00:00+00:00", "rating": "1"},  # too old
    ]
    f = funnel(raw, {"apple": "2025-12-10T21:29:16.898902+00:00"}, {"1"})["apple"]
    assert f == {"collected": 4, "in_window": 3, "rated_1_to_3": 2, "labelled": 1, "dropped_non_english": 1}


def test_kappa_known_values():
    assert agreement.cohen_kappa([True, True, False, False], [True, True, False, False]) == 1.0
    # po = 0.5, pe = 0.5 -> 0
    assert agreement.cohen_kappa([True, False, True, False], [True, True, False, False]) == 0.0
    assert agreement.cohen_kappa([False, False], [False, False]) is None


def test_agreement_status_uses_min_cases_and_threshold():
    ids = [str(i) for i in range(20)]
    owner = {i: ({"a"} if int(i) < 10 else {"b"}) for i in ids}
    model = dict(owner)
    model["0"] = {"b"}
    rows = {r["category"]: r for r in agreement.agreement(owner, model, ["a", "b", "other"])}
    assert rows["a"]["status"] == "ok"              # 10 cases, kappa 0.9
    assert rows["other"]["status"] == "too few to judge"
    model2 = {i: ({"a"} if int(i) % 2 else {"b"}) for i in ids}
    rows2 = {r["category"]: r for r in agreement.agreement(owner, model2, ["a"])}
    assert rows2["a"]["status"] == "low confidence"


def test_read_human_keeps_only_labelled_rows(tmp_path):
    p = tmp_path / "h.csv"
    with open(p, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["review_id", "app", "store", "rating", "title", "text", "cat_1", "cat_2", "owner_note"])
        w.writerow(["1", "x", "play", "1", "t", "made up", "a ", "b", ""])
        w.writerow(["2", "x", "play", "1", "t", "made up", "", "", ""])
        w.writerow(["3", "x", "play", "2", "t", "made up", "a", "a", "dup"])
    assert agreement.read_human(p) == {"1": {"a", "b"}, "3": {"a"}}
