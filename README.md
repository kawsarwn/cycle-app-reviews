# What hurts people who use cycle-tracking and wearable apps?

I read the 1 to 3 star reviews of six cycle-tracking and wearable apps and counted which problems come up most, per app and per category.

**Apps:** Flo, Clue, Natural Cycles, Lively (cycle apps); Oura and WHOOP (wearables).
**Data:** App Store (US and Canada) and Google Play (English), reviews from 10 Dec 2025 to 9 Dec 2026.
**Size:** I collected 23,840 reviews and labelled the 7,528 that are in English and rated 1 to 3 stars.

## Main findings

- **Cycle-app users complain most about price and paywalls.** `subscription_price` appears in 60% of Lively's negative reviews, 56% of Natural Cycles', 46% of Flo's and 35% of Clue's. My human check confirmed this category (kappa 0.70).
- **Oura reviewers write about the app and ring not working more than about price.** Their top categories: `bugs_crashes` 25%, `prediction_accuracy` 19%, `pairing_sync` 19%, `battery_hardware` 18%. Price comes up in 12%. WHOOP reviewers split three ways: `subscription_price` 22%, `prediction_accuracy` 21%, `bugs_crashes` 20%.
- **Natural Cycles, Oura and WHOOP get 2 to 6 times as many wrong-prediction complaints as Flo and Clue.** `prediction_accuracy` sits near 20% for those three and near 5% for Flo and Clue. The gap holds in both stores but its size depends on the store: on Google Play it is 12 to 18% against 5 to 6%, on the App Store 23 to 27% against 4 to 6%. My human check confirmed this category (kappa 0.65), with a wide margin of error (see below).
- **WHOOP's AI assistant draws 10% of its negative reviews.** No other app goes above 3% on `ai_assistant`. My human check had too few cases to confirm this category.

Check the "Human check" column before you trust a row. Two categories are confirmed.

![Cycle-app reviewers complain most about price; Oura's about the app and ring not working. Top 5 problems per app. Dark blue bars are confirmed by the human check; light blue bars are not.](results/top_problems.png)

## Share of negative reviews per category

Each cell shows the share of that app's negative reviews (1 to 3 stars, English) that mention the problem, with the count in brackets. A review with two categories counts in both, so a column can add up to more than 100%. The table combines App Store and Google Play.

| Category | Human check | Flo | Clue | Oura | WHOOP | Lively | Natural Cycles | All apps |
|---|---|---|---|---|---|---|---|---|
| `pairing_sync` | too few to judge | <1% (12) | 1% (11) | 19% (212) | 9% (63) | 2% (6) | 10% (28) | 4% (332) |
| `prediction_accuracy` | confirmed, but weak | 5% (208) | 5% (73) | 19% (214) | 21% (141) | 3% (9) | 20% (55) | 9% (700) |
| `trust_explanation` | too few to judge | <1% (1) | <1% (3) | 2% (26) | 3% (23) | <1% (1) | 4% (11) | 1% (65) |
| `notifications` | too few to judge | 15% (587) | 32% (436) | 2% (25) | 6% (38) | 4% (11) | 1% (4) | 15% (1,101) |
| `battery_hardware` | too few to judge | 0% (0) | 0% (0) | 18% (205) | 6% (39) | 0% (0) | 3% (9) | 3% (253) |
| `subscription_price` | confirmed | 46% (1,754) | 35% (472) | 12% (130) | 22% (146) | 60% (181) | 56% (157) | 38% (2,840) |
| `privacy` | too few to judge | 3% (126) | 3% (38) | 1% (16) | 1% (7) | 1% (2) | 3% (9) | 3% (198) |
| `onboarding` | too few to judge | 8% (323) | 4% (57) | 2% (21) | 2% (16) | 17% (52) | 7% (20) | 6% (489) |
| `bugs_crashes` | low confidence | 12% (445) | 8% (115) | 25% (281) | 20% (136) | 20% (62) | 5% (15) | 14% (1,054) |
| `ux_navigation` | too few to judge | 4% (134) | 7% (98) | 8% (95) | 13% (85) | 4% (11) | 7% (19) | 6% (442) |
| `ai_assistant` | too few to judge | 1% (35) | 1% (13) | 2% (24) | 10% (66) | 1% (4) | 3% (8) | 2% (150) |
| `customer_support` | too few to judge | 3% (124) | 3% (37) | 11% (120) | 14% (92) | 4% (12) | 9% (24) | 5% (409) |
| `other` | too few to judge | 26% (984) | 24% (332) | 15% (164) | 14% (96) | 16% (47) | 15% (42) | 22% (1,665) |
| **Negative reviews** | | 3,801 | 1,359 | 1,117 | 668 | 303 | 280 | 7,528 |

The "All apps" column pools every review, so Flo, with half of all negative reviews, weighs most. [`results/`](results/) holds the full tables, including each store on its own.

Negative reviews per store:

| App | App Store | Google Play |
|---|---|---|
| Flo | 569 | 3,232 |
| Clue | 325 | 1,034 |
| Oura | 305 | 812 |
| WHOOP | 221 | 447 |
| Lively | 68 | 235 |
| Natural Cycles | 190 | 90 |

## How I did it

I built this project with Claude, an AI model. Claude wrote the scripts and made most of the labels; I made the decisions and did the human check.

1. **Collect.** I pulled reviews from Apple's public review feed (US and Canada) and with the `google-play-scraper` package, pausing between requests. I dropped reviewer names on load and kept only review id, app, store, date, rating, title and text.
2. **Filter.** I kept reviews from the last 12 months, rated 1 to 3 stars (3 stars count as negative), in English. That removed 134 non-English reviews.
3. **Codebook.** Claude drafted 13 categories before reading any review, and I adjusted them during labelling. See [CODEBOOK.md](CODEBOOK.md).
4. **Label.** Claude gave each review one or two categories: 7,515 reviews in all. I decided the 13 reviews it was unsure about.
5. **Human check.** I labelled reviews from a random sample myself, without seeing Claude's labels, and measured agreement per category with Cohen's kappa. A category counts as **confirmed** at kappa 0.6 or above, and needs at least 10 cases before I judge it.

[PLAN.md](PLAN.md) logs every step and decision, with my decisions in my own words.

## Human check

I labelled 73 reviews by hand. Claude and I gave the same categories on 31 of them (42.5%) and shared at least one category on 56 (76.7%).

| Category | Me | Claude | Both | Kappa | 95% range | Result |
|---|---|---|---|---|---|---|
| `subscription_price` | 37 | 36 | 31 | 0.70 | 0.52 to 0.86 | confirmed |
| `prediction_accuracy` | 10 | 10 | 7 | 0.65 | 0.33 to 0.88 | confirmed, but weak |
| `bugs_crashes` | 8 | 16 | 7 | 0.51 | 0.23 to 0.75 | low confidence: Claude uses it twice as often |
| the other 10 categories | | | | | | too few to judge (under 10 cases) |

With only 73 reviews, kappa comes with a wide margin. The 95% range comes from resampling the 73 reviews 5,000 times. For `prediction_accuracy` the low end sits far below 0.6, so treat "confirmed" there as a first sign, not proof.

Watch the `notifications` numbers. In the 73, I chose `notifications` once and Claude chose it nine times. Claude also tagged upsell pop-ups as `notifications`. I expect the Clue and Flo shares run too high.

## Limits

- **Reviews are self-selected and skew negative.** They show what people complain about, not how common problems are among all users.
- **An AI model made most labels.** A human confirmed 2 of 13 categories, on a small check.
- **The human check is small and not random.** I labelled 73 of a random 200 and chose which ones. My 73 are longer and more about money than the ones I skipped.
- **The earlier "spot check" doesn't count.** Another AI tool filled in both earlier passes. PLAN.md keeps them as a record; this README doesn't use them.
- **The stores mix different time periods.** Google Play reviewers complain more about bugs in all six apps, and App Store reviewers more about predictions in four of six. For Flo and Clue, App Store reviewers also complain far more about notifications (Flo: 42% against 11%). Natural Cycles is 68% App Store and Flo 15%, so store mix shifts the combined numbers. `results/shares_by_app_store.csv` has each store on its own.
- **Apple caps its feed.** It returns at most 500 recent reviews per country, so for busy apps the App Store data covers less than 12 months. For Flo, the earliest negative App Store review dates from 31 January 2026 (see `results/coverage.csv`). Google Play covers the full year and supplies most of the data.
- **Google Play doesn't split by country.** It returned the same English reviews for the US and Canada, so I collected it once.
- **The apps differ in size.** Flo has 3,801 negative reviews; Lively has 303 and Natural Cycles 280.
- **English only.**

## Reproduce

This repository leaves out the raw reviews and labels because they contain review text. With them in `data/`:

```bash
pip install openpyxl matplotlib pytest
python run_all.py   # prints every number above, writes results/ and draws the chart
pytest -q           # tests on small made-up data
```

Collection and labelling scripts: `collect.py`, `prepare.py`, `label_tool.py`, `make_spotcheck.py`, `make_spotcheck_xlsx.py`, `agreement.py`.
