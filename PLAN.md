# PLAN: cycle-app-reviews

**Question.** What problems hurt people who use cycle-tracking and wearable apps most, by app and by category?

**Status:** Step 4 (analysis). Every `DECISION` line below is in the owner's own words.

## 1. Apps

Proposed by Claude, from the project brief. IDs found by web search on 2026-12-08 (direct store access is blocked from this environment, see §6).

| App | App Store ID | Google Play ID | Source (App Store) | Source (Google Play) |
|---|---|---|---|---|
| Oura | 1043837948 | com.ouraring.oura | https://apps.apple.com/us/app/oura/id1043837948 | https://play.google.com/store/apps/details?id=com.ouraring.oura&hl=en_US |
| Natural Cycles | 765535549 | com.naturalcycles.cordova | https://apps.apple.com/us/app/natural-cycles-fertility-app/id765535549 | https://play.google.com/store/apps/details?id=com.naturalcycles.cordova&hl=en |
| Clue | 657189652 | com.clue.android | https://apps.apple.com/us/app/clue-period-cycle-tracker/id657189652 | https://play.google.com/store/apps/details?id=com.clue.android |
| Flo | 1038369065 | org.iggymedia.periodtracker | https://apps.apple.com/us/app/flo-cycle-period-tracker/id1038369065 | https://play.google.com/store/apps/details?id=org.iggymedia.periodtracker&hl=en_US |
| WHOOP | 933944389 | com.whoop.android | https://apps.apple.com/us/app/whoop/id933944389 | https://play.google.com/store/apps/details?id=com.whoop.android&hl=en_CA |
| Lively (Lively Cycle, LLC) | 6447674634 | com.app.lively_app | https://apps.apple.com/us/app/lively-period-tracker-cycle/id6447674634 | https://play.google.com/store/apps/details?id=com.app.lively_app&hl=en_US |

Look-alike apps to avoid: "Period Tracker: Natural Cycles" (id1064911742, a different developer), "Oura Research" (com.ouraring.edge, study participants only), and several unrelated apps named "Lively" (e.g. id6749562172, a social/live-streaming app).

DECISION (apps), in the owner's words: "Add Lively to the list as well." / "That's the right lively. If we're gonna use flow, FLO, then lively, we can use that as well."
Note: Flo and Lively are phone apps; Oura and WHOOP are wearables; Natural Cycles and Clue are apps that also read wearable data.

## 2. Scope

Scope (from the decisions below):
- Store region: US and Canada (App Store `us` and `ca` feeds; Google Play `country="us"` and `country="ca"`, `lang="en"`).
- Time window: reviews dated in the 12 months before the collection date.
- Collect: all star ratings (1 to 5), so the share of negative reviews can be reported.
- Analyse: 1 to 3 star reviews only.

Known limit to decide on: Apple's public RSS feed only returns the most recent reviews (a capped number of pages), so for busy apps it may not reach back a full 12 months. Collection will report how far back each feed actually goes, and will not fill gaps another way.

DECISION (scope), in the owner's words: "for the scope, pick US and Canada. And well, first let's evaluate whether we can consider all of stores available. Pick last 12 months, collect all star ratings, analyze 1 to 3 stars."
DECISION (3 stars), in the owner's words: "the 3-star reviews can count as negative."
DECISION (countries), in the owner's words: "I mean A, as in all countries. But if it's too much, then we can stay with North America, so US and Canada, English only."
Claude's assessment (2026-12-08): all countries is too much for this project. Apple's feed is per country (~150 storefronts), many reviews are not in English, and the owner hand-labels the spot check in English, so non-English reviews would need a translation step that adds its own errors. Following the owner's fallback: US and Canada, English only. Non-English reviews (e.g. French in Canada) are dropped and their count is reported.

## 3. Codebook

See [CODEBOOK.md](CODEBOOK.md). Drafted from general product knowledge before any review was read. Up to 2 categories per review. Each label row records the codebook version.

DECISION (codebook edits), in the owner's words: "If you are unsure between two categories, show me them and I will decide. And that's it." → CODEBOOK v1.0.

## 4. Spot check

- After labelling, a random 10% sample of labelled reviews goes into `spotcheck.csv`, **without** the model's labels.
- The random seed is fixed and written here before the sample is drawn.
- The owner hand-labels the sample blind against the same codebook.
- Agreement is reported per category. Proposed measure: for each category, percent agreement on "has this category / doesn't", plus Cohen's kappa, with the count of reviews in the sample that carry that category.
- Categories below the threshold are reported as **low-confidence**.

DECISION (agreement measure), in the owner's words: "okay, on question 4" (agreed to Claude's suggestion: percent agreement plus Cohen's kappa, per category).
DECISION (threshold), in the owner's words: "we can go through the spot check later". Claude suggested kappa 0.6. The threshold is written here **before** the two label sets are compared, so it can't be chosen to fit the result.
DECISION (threshold, 2026-12-15), in the owner's words: "0.6 is fine". A category whose Cohen's kappa is below 0.6 is reported as low-confidence. Set before the owner has opened `data/spotcheck.csv`.
DECISION (owner-decided reviews in the spot check), in the owner's words: "a, leave them out." Reviews with `decided_by = owner` are excluded from the spot-check draw.
Seed: `20261213` (today's date, set 2026-12-13 before the draw). Pool: every row of `data/labels.csv` with `decided_by = model` at draw time (7,515). Sample: 10%, rounded half up = 752 reviews, drawn by `make_spotcheck.py` with Python `random.Random(20261213).sample` over the pool sorted by review id. File: `data/spotcheck.csv` (gitignored, holds review text). Columns: review id, app, store, rating, title, text, and empty `owner_categories` / `owner_note` for the owner to fill. No model labels in the file.
DECISION (spot-check format, 2026-12-15), in the owner's words: "add category options so I dont have to write it down each time". `make_spotcheck_xlsx.py` turns the same 752 rows (same order) into `data/spotcheck.xlsx` (gitignored) with dropdowns `cat_1` (required) and `cat_2` (optional), filled from the CODEBOOK category list. The owner returns this file; `cat_1;cat_2` is the owner's label.

## 5. Steps

1. PLAN.md + CODEBOOK.md + .gitignore committed before any review is downloaded.
2. Collection: Apple customer-reviews RSS feed; `google-play-scraper` for Google Play. Respect rate limits; if a source refuses or limits us, stop and report. Drop reviewer names on load. Keep: review id, app, store, date, rating, title, text. Raw data in `data/raw/` (gitignored).
3. Labelling of 1 to 3 star reviews in batches → `data/labels.csv` (gitignored; columns: review id, categories, codebook version, decided_by). Then `spotcheck.csv`.
4. Analysis after the spot check: share of negative reviews per category per app, with counts; agreement per category; `run_all.py` reproduces every README number; pytest on small fake data; README.

## 5b. Collection log

- 2026-12-08: first App Store run. Oura US: 10 pages, 500 reviews. Oura Canada page 2: HTTP 403 from Apple. Stopped as planned; nothing saved (script bug: it discarded rows on stop). A single manual re-request of that page was answered normally, so the refusal was temporary.
DECISION (after the 403), in the owner's words: "a, go slower and fix the save bug". Option (a) was: 10 seconds between requests; after a refusal wait 60 seconds and retry that request once; if refused again, stop for good and report. The script's identity (User-Agent) is not changed. Same rule for Google Play. Rows collected before a stop are saved.

- 2026-12-10: App Store run complete, no refusals: 4,440 reviews (12 app/country feeds). The feed's 500-review cap means busy apps reach back only weeks to months (e.g. Flo US: 2026-11-04 to 2026-12-09), so App Store coverage of the 12-month window differs by app.
- 2026-12-10: Google Play probe (one page of 200 per app per country) returned identical reviews for `us` and `ca` for all 6 apps.
DECISION (Google Play countries), in the owner's words: "a, collect google play once". Collected with `country="us"`, `lang="en"`, labelled `us+ca` (not separable).
- 2026-12-10: Google Play run complete, no refusals: 19,400 reviews, 18,731 in the 12-month window (5,922 rated 1 to 3). Collection stopped per app once a page passed the cutoff, so the share in the window is high by design. Flo is 13,200 of the 19,400.

## 5c. Labelling log

- 2026-12-13: language detection (owner: "okay on language detection"): lingua-language-detector; reviews under 20 characters kept as English. Owner chose to label all ("a, label all").
- 2026-12-13: the detector dropped 154 reviews; Claude read all 154 and found 20 clearly English ones it had misread (e.g. "Impossible to cancel!"). Owner: "put back the English ones". They are listed in `lang_overrides.csv`. Hinglish and mixed-language reviews were not put back. Result: 7,528 reviews to label, 134 dropped as non-English.
- 2026-12-13: after the first batch of 60, owner: "add the three new categories" → CODEBOOK v1.1 (`ux_navigation`, `ai_assistant`, `customer_support`). Batch 1 relabelled under v1.1.
- 2026-12-13: after about 1,330 labels, owner on two recurring cases: "Data loss is bugs_crashes, Flori ai_assistant only if AI mentioned" → CODEBOOK v1.2. Earlier labels re-checked against both rules.
- 2026-12-13: one batch of 90 (b013) was first saved without Claude re-reading the review text after a context reset. Those 90 labels were deleted and the batch was labelled again from the text.
- 2026-12-15: owner confirmed Claude's reading of the Flori rule ("Flori reading is correct") and decided on the themes Claude listed inside `other` (age limits, straight-only partner mode, sexual content, missing condition options, can't edit period dates, too many updates, no offline use, abortion content): "no new categories". They stay in `other`; codebook stays v1.2.
- 2026-12-15: owner on Claude's working rule for wearables (data missing with no stated cause → `pairing_sync`; device itself stops recording → `battery_hardware`): "keep the missing data rule". Added to CODEBOOK owner rules; labels already follow it.
- 2026-12-15: owner resolved the last 10 unsure reviews: "1a 2b 3b 4a 5b 6b 7a 8a 9b 10b" (stored with `decided_by = owner`). All 7,528 reviews labelled: 7,515 by Claude, 13 by the owner. The spot-check pool (Claude's labels only) is unchanged.
- 2026-12-15 (see the CORRECTION below: this file was filled in by another AI tool, not by the owner): owner returned the spot check (`data/spotcheck_filled.xlsx`, all 752 rows filled, all categories valid; 15 rows had the same category in cat_1 and cat_2, counted once). First-pass agreement by `agreement.py`, written here before anything else is decided:

```
reviews 752; identical label sets 377 (50.1%); share at least one category 516 (68.6%)
category             owner model  both   agree  kappa
pairing_sync            31    31    17   96.3%   0.53  LOW CONFIDENCE
prediction_accuracy     52    67    32   92.7%   0.50  LOW CONFIDENCE
trust_explanation        4     6     1   98.9%   0.19  LOW CONFIDENCE
notifications           24   106    23   88.8%   0.32  LOW CONFIDENCE
battery_hardware        19    24    11   97.2%   0.50  LOW CONFIDENCE
subscription_price     441   300   283   76.7%   0.55  LOW CONFIDENCE
privacy                  9    19     8   98.4%   0.56  LOW CONFIDENCE
onboarding              20    49    15   94.8%   0.41  LOW CONFIDENCE
bugs_crashes            49   109    40   89.6%   0.46  LOW CONFIDENCE
ux_navigation           31    42    14   94.0%   0.35  LOW CONFIDENCE
ai_assistant            11    21     5   97.1%   0.30  LOW CONFIDENCE
customer_support        19    46    16   95.6%   0.47  LOW CONFIDENCE
other                   65   152    64   88.2%   0.53  LOW CONFIDENCE
```
Every category is below the 0.6 threshold. Owner gave 2 categories on 23 reviews, the model on 220. The largest difference: the owner chose `subscription_price` on 158 reviews where the model did not; 85 of those 158 contain no word about money, paying, price, subscription or cancelling.
- 2026-12-15: owner chose option (b), in the owner's words: "send me my subscription_price labels to re-check". `make_recheck_xlsx.py` writes the 441 spot-check reviews where the owner chose `subscription_price` (selected by the owner's labels only, not the model's, so the re-check stays blind) to `data/recheck_subscription.xlsx`, with the owner's first answers pre-filled. The first-pass file and numbers above are kept; agreement will be reported for both passes.
- 2026-12-15: the re-check came back (`data/recheck_subscription_checked.xlsx`): same 441 ids and text, all categories valid, 85 rows changed, plus an added "Recheck record" sheet and 56 notes the owner had not been asked for. Claude asked who made the changes. Owner: "i made another ai tool to do it.." and then "the first check was ai too".
- CORRECTION (2026-12-15): both the first pass (752 rows) and the re-check were filled in by another AI tool, not by the owner. Every agreement number above compares Claude with another AI. None of it is a human check and none of it goes in the README as one. The two files stay gitignored in `data/` as a record. For the record only (AI vs AI, after the AI re-check): identical label sets 429 of 752 (57.0%), at least one shared category 586 (77.9%), 7 of 13 categories at kappa 0.6 or above. Not affected: the owner's codebook rules, "no new categories", and the 10 unsure reviews, which the owner typed in this chat.
DECISION (human check), in the owner's words: "human check with the first 200 reviews". The human check is the first 200 rows of `data/spotcheck.csv` in file order, which are the first 200 reviews `random.Random(20261213).sample` drew, so the sample is still random and reproducible. Built with `python make_spotcheck_xlsx.py --first 200 --out data/humancheck.xlsx` (gitignored): flo 91, clue 33, oura 32, whoop 27, natural_cycles 10, lively 7. The owner labels it herself, with no AI tool. Kappa threshold stays 0.6. With 200 reviews, rare categories appear only a few times, so their kappa says little; how to report those is still to be decided with the owner.
- 2026-12-15: the first upload of `humancheck.xlsx` was byte-identical to the blank file (nothing filled in). The owner then uploaded `humancheck.numbers` ("i did as much as i can this is all u have"), read with `numbers-parser` and saved as `data/humancheck_filled.csv` (gitignored). Same 200 ids in the same order; all categories valid; 73 rows labelled, 8 with a cat_2, 3 notes. The 73 are not the first 73: the owner chose which rows to do (per 25-row block: 24, 12, 11, 7, 2, 6, 9, 2). Labelled reviews are longer (median 242 characters vs 150 for skipped ones), and Claude had put `subscription_price` on 49% of them vs 28% of the skipped ones. So the 73 are not a random sample. Agreement by `agreement.py` logic on the 73, written here before anything else is decided:

```
reviews 73; identical label sets 31 (42.5%); share at least one category 56 (76.7%)
category             owner model  both   agree  kappa
pairing_sync             4     3     3   98.6%   0.85
prediction_accuracy     10    10     7   91.8%   0.65
trust_explanation        6     2     0   89.0%  -0.04
notifications            1     9     1   89.0%   0.18
battery_hardware         5     4     2   93.2%   0.41
subscription_price      37    36    31   84.9%   0.70
privacy                  0     0     0  100.0%    n/a
onboarding               1     6     1   93.2%   0.27
bugs_crashes             8    16     7   86.3%   0.51
ux_navigation            3     3     2   97.3%   0.65
ai_assistant             1     3     0   94.5%  -0.02
customer_support         0     2     0   97.3%   0.00
other                    5     6     2   90.4%   0.31
```
How to use this result is still to be decided with the owner.
DECISION (human check use), in the owner's words: "use the 73 with limits". The README reports the 73 as a human check of reviews the owner chose, not a random sample (longer and more about money than the skipped ones), and small.
DECISION (minimum cases), in the owner's words: "10 is fine". A category gets a kappa only if the owner or the model used it at least 10 times in the 73; otherwise it is reported as "too few to judge". Result: `subscription_price` 0.70 and `prediction_accuracy` 0.65 (at or above 0.6), `bugs_crashes` 0.51 (low confidence), the other 10 categories too few to judge. `agreement.py` now reads `data/humancheck_filled.csv`.
DECISION (Step 4 analysis), in the owner's words: "1a 2a 3a 4a". (1a) Share = the share of an app's 1 to 3 star English reviews that carry the category. (2a) A review with two categories counts in both, so an app's shares can add up to more than 100%. (3a) App Store and Google Play are pooled per app for the main result, with a per-store table beside it. (4a) The main table shows all 13 categories, each marked with its human-check status: confirmed (kappa 0.6 or above), low confidence, or too few to judge.
- 2026-12-15: `analysis.py` and `run_all.py` written; `run_all.py` reproduces every README number and writes aggregate tables (counts only, no review text) to `results/`, which is committed. Funnel matches the collection log: 23,840 collected, 22,000 in the window, 7,662 rated 1 to 3, 7,528 labelled, 134 non-English. `pytest` (8 tests, made-up data) passes. README drafted.
DECISION (All apps column, 2026-12-16), in the owner's words: "keep the all apps column". It pools every review, so Flo (about half of the negative reviews) weighs most; the README says so.
- 2026-12-17: validation pass (`/data:validate-data`): raw ids unique, labels match the 7,528 reviews one to one, shares and kappa recomputed independently and match. Found: "about four times" for `prediction_accuracy` depends on store mix (Google Play about 2 to 3.5 times, App Store about 4 to 6 times); kappa on 73 reviews has wide 95% bootstrap ranges (seed 20261213, 5,000 resamples); "device failing" was the wrong word for `bugs_crashes`.
DECISION (README fixes), in the owner's words: "Make README fixes". README now says "2 to 6 times" with per-store numbers, shows the kappa ranges, and says "app and ring not working".
- 2026-12-13: labelling finished: 7,518 labelled (7,515 by Claude, 3 by the owner) + 10 waiting for the owner in `data/unsure.csv`.
- 2026-12-13: batches b001 to b016 had been shown to Claude cut at about 230 to 300 characters. Claude re-read the rest of all 566 longer reviews from those batches and changed 14 labels where the end of the review added a second problem (e.g. support not answering, a paywall, an AI mention).
- 2026-12-13: Claude had not been using `pairing_sync` for one Flo review about partner answers not reaching the partner; changed from `bugs_crashes` to `pairing_sync` (the codebook lists partner-app sync under `pairing_sync`).

## 6. Open issues

- Network: `itunes.apple.com` and `play.google.com` were added to this project's cloud environment on 2026-12-08 for Step 2.

## 7. Out of scope

- Nothing about Clair Health's own product, which isn't public.
- No claims about how common a problem is among all users: reviews are self-selected and skew negative.
