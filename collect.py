"""Step 2: collect reviews into data/raw/.

    python collect.py apple
    python collect.py play

Rules from PLAN.md:
- Apple: the public customer-reviews RSS feed. Google Play: google-play-scraper.
- Slow, polite requests. If a source refuses or limits us, stop and report.
- Reviewer names are dropped on load; only config.FIELDS are written.
"""

import csv
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

from config import APPS, COUNTRIES, FIELDS, PLAY_COUNTRY_LABEL, PLAY_QUERY_COUNTRY, RAW_DIR, WINDOW_DAYS

APPLE_URL = "https://itunes.apple.com/{country}/rss/customerreviews/page={page}/id={app_id}/sortby=mostrecent/json"
APPLE_MAX_PAGES = 10  # the feed's own limit
APPLE_PAUSE_S = 10
PLAY_BATCH = 200
PLAY_PAUSE_S = 10
RETRY_WAIT_S = 60  # after a refusal: wait, retry once, then stop for good
PLAY_MAX_REQUESTS = 2000  # safety guard per app/country; reported if hit


class SourceRefused(Exception):
    """The store refused or limited us twice. We stop instead of working around it."""


def once_more_after_refusal(fetch, what, log):
    """Run fetch(). If refused, wait RETRY_WAIT_S and try exactly once more."""
    try:
        return fetch()
    except Exception as first:
        log.append({"refused": what, "error": repr(first), "action": f"wait {RETRY_WAIT_S}s, retry once"})
        print(f"refused: {what}: {first!r}; waiting {RETRY_WAIT_S}s to retry once", flush=True)
        time.sleep(RETRY_WAIT_S)
        try:
            return fetch()
        except Exception as second:
            raise SourceRefused(f"{what}: refused twice ({second!r})")


def apple_entry_to_row(entry, app, country):
    # 'author' (reviewer name) is deliberately not read.
    return {
        "review_id": "apple_" + entry["id"]["label"],
        "app": app,
        "store": "apple",
        "country": country,
        "date": datetime.fromisoformat(entry["updated"]["label"]).astimezone(timezone.utc).isoformat(),
        "rating": int(entry["im:rating"]["label"]),
        "title": entry["title"]["label"],
        "text": entry["content"]["label"],
    }


def play_review_to_row(r, app, country):
    # 'userName' and 'userImage' are deliberately not read.
    return {
        "review_id": "play_" + r["reviewId"],
        "app": app,
        "store": "play",
        "country": country,
        "date": r["at"].replace(tzinfo=timezone.utc).isoformat(),
        "rating": int(r["score"]),
        "title": "",
        "text": r["content"] or "",
    }


def collect_apple(log, rows):
    for app, ids in APPS.items():
        for country in COUNTRIES:
            got = 0
            for page in range(1, APPLE_MAX_PAGES + 1):
                url = APPLE_URL.format(country=country, page=page, app_id=ids["apple"])
                def fetch(url=url):
                    with urllib.request.urlopen(url, timeout=30) as resp:
                        return json.load(resp)
                data = once_more_after_refusal(fetch, f"apple {app}/{country} page {page}", log)
                entries = data["feed"].get("entry", [])
                if isinstance(entries, dict):  # a page with one entry
                    entries = [entries]
                # The first entry on page 1 can be app metadata, not a review.
                entries = [e for e in entries if "im:rating" in e]
                for e in entries:
                    rows.append(apple_entry_to_row(e, app, country))
                got += len(entries)
                time.sleep(APPLE_PAUSE_S)
                if not entries:
                    break
            log.append({"store": "apple", "app": app, "country": country,
                        "pages": page, "reviews": got})
            print(f"apple {app:15s} {country} pages={page} reviews={got}", flush=True)


def collect_play(log, rows, cutoff):
    from google_play_scraper import Sort, reviews

    for app, ids in APPS.items():
        for country in [PLAY_QUERY_COUNTRY]:
            token, got, requests, reason = None, 0, 0, "end of reviews"
            while True:
                def fetch(token=token):
                    return reviews(ids["play"], lang="en", country=country,
                                   sort=Sort.NEWEST, count=PLAY_BATCH,
                                   continuation_token=token)
                batch, token = once_more_after_refusal(
                    fetch, f"play {app}/{country} request {requests + 1}", log)
                requests += 1
                for r in batch:
                    rows.append(play_review_to_row(r, app, PLAY_COUNTRY_LABEL))
                got += len(batch)
                time.sleep(PLAY_PAUSE_S)
                if not batch:
                    break
                oldest = min(r["at"] for r in batch).replace(tzinfo=timezone.utc)
                if oldest < cutoff:
                    reason = "passed 12-month cutoff"
                    break
                if token is None or getattr(token, "token", "x") is None:
                    break
                if requests >= PLAY_MAX_REQUESTS:
                    reason = "safety guard hit"
                    break
            log.append({"store": "play", "app": app, "country": country,
                        "requests": requests, "reviews": got, "stopped": reason})
            print(f"play  {app:15s} {country} requests={requests} reviews={got} ({reason})", flush=True)


def write_rows(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)


def main(source):
    os.makedirs(RAW_DIR, exist_ok=True)
    started = datetime.now(timezone.utc)
    cutoff = started - timedelta(days=WINDOW_DAYS)
    log, rows, status = [], [], "complete"
    try:
        if source == "apple":
            collect_apple(log, rows)
        else:
            collect_play(log, rows, cutoff)
    except SourceRefused as e:
        status = f"STOPPED: {e}"
        print(status, file=sys.stderr)
    # Save whatever was collected, even after a stop.
    if rows:
        write_rows(rows, os.path.join(RAW_DIR, f"{source}.csv"))
    meta = {"source": source, "started_utc": started.isoformat(),
            "cutoff_utc": cutoff.isoformat(), "status": status,
            "rows_saved": len(rows), "runs": log}
    with open(os.path.join(RAW_DIR, f"{source}_log.json"), "w") as f:
        json.dump(meta, f, indent=2)
    return 0 if status == "complete" else 1


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("apple", "play"):
        sys.exit("usage: python collect.py apple|play")
    sys.exit(main(sys.argv[1]))
