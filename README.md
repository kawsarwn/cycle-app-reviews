# What hurts people who use cycle-tracking and wearable apps?

I read what people complain about in their 1 to 3 star reviews of six apps, and counted which problems come up most, by app and by category.

**Apps:** Flo, Clue, Natural Cycles, Lively (cycle apps); Oura and WHOOP (wearables).
**Data:** App Store (US and Canada) and Google Play (English), reviews from 10 Dec 2025 to 9 Dec 2026.
**Size:** 23,840 reviews collected; 7,528 English reviews rated 1 to 3 stars were labelled.

## Main findings

- **Price and paywalls are the biggest complaint for the cycle apps.** `subscription_price` is in 60% of Lively's negative reviews, 56% of Natural Cycles', 46% of Flo's and 35% of Clue's. This category passed the human check (kappa 0.70).
- **The wearables have a different problem mix.** For Oura, the top categories are `bugs_crashes` (25%), `prediction_accuracy` (19%), `pairing_sync` (19%) and `battery_hardware` (18%). WHOOP is spread out: `subscription_price` 22%, `prediction_accuracy` 21%, `bugs_crashes` 20%.
- **Wrong predictions and scores come up about four times as often for Natural Cycles, Oura and WHOOP as for Flo and Clue.** `prediction_accuracy` is about 20% for the first three and about 5% for Flo and Clue. This category passed the human check (kappa 0.65).
- **WHOOP stands out on its AI assistant:** `ai_assistant` is 10% of its negative reviews, against 3% or less for the other apps. (Too few cases in the human check to confirm the category.)

Read the "Human check" column before trusting a row. Only two categories are confirmed.

## Share of negative reviews per category

Each cell: share of that app's negative reviews (1 to 3 stars, English) that mention the problem, with the count in brackets.
A review can have up to two categories and then counts in both, so a column adds up to more than 100%.
App Store and Google Play are combined.

| Category | Human check | Flo | Clue | Oura | WHOOP | Lively | Natural Cycles | All apps |
|---|---|---|---|---|---|---|---|---|
| `pairing_sync` | too few to judge | <1% (12) | 1% (11) | 19% (212) | 9% (63) | 2% (6) | 10% (28) | 4% (332) |
| `prediction_accuracy` | confirmed | 5% (208) | 5% (73) | 19% (214) | 21% (141) | 3% (9) | 20% (55) | 9% (700) |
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

"All apps" puts every review together, so Flo (half of all negative reviews) weighs most.
Full tables, including App Store and Google Play separately: [`results/`](results/).

Negative reviews per store:

| App | App Store | Google Play |
|---|---|---|
| Flo | 569 | 3,232 |
| Clue | 325 | 1,034 |
| Oura | 305 | 812 |
| WHOOP | 221 | 447 |
| Lively | 68 | 235 |
| Natural Cycles | 190 | 90 |

## How it was done

1. **Collect.** Apple's public review feed (US and Canada) and the `google-play-scraper` package, with pauses between requests. Reviewer names were dropped on load. Only review id, app, store, date, rating, title and text were kept.
2. **Filter.** Reviews from the last 12 months, rated 1 to 3 stars (3 stars count as negative), in English. 134 non-English reviews were dropped.
3. **Codebook.** 13 categories, written before any review was read and adjusted by the project owner during labelling. See [CODEBOOK.md](CODEBOOK.md).
4. **Label.** Every review got one or two categories. 7,515 labels were made by an AI model (Claude). The project owner decided the 13 reviews the model was unsure about.
5. **Human check.** The owner labelled reviews from a random sample herself, without seeing the model's labels. Agreement per category was measured with Cohen's kappa. A category counts as **confirmed** at kappa 0.6 or above, and needs at least 10 cases to be judged at all.

Every step and decision is logged in [PLAN.md](PLAN.md), with the owner's decisions in her own words.

## Human check

The owner labelled 73 reviews by hand. The model and the owner gave exactly the same categories on 31 of them (42.5%), and shared at least one category on 56 (76.7%).

| Category | Owner | Model | Both | Kappa | Result |
|---|---|---|---|---|---|
| `subscription_price` | 37 | 36 | 31 | 0.70 | confirmed |
| `prediction_accuracy` | 10 | 10 | 7 | 0.65 | confirmed |
| `bugs_crashes` | 8 | 16 | 7 | 0.51 | low confidence: the model uses it about twice as often |
| the other 10 categories | | | | | too few to judge (under 10 cases) |

One clear warning sign: in the 73, the owner chose `notifications` once and the model nine times. The model also tagged upsell pop-ups as `notifications`. So the high `notifications` shares for Clue and Flo are probably too high.

## Limits

- **Reviews are self-selected and skew negative.** They show what people complain about, not how common a problem is among all users.
- **Most labels come from an AI model.** Only 2 of 13 categories were confirmed by a human, and the check was small.
- **The human check is small and not random.** It covers 73 of a random 200. The owner chose which of the 200 to label, and her 73 are longer and more about money than the ones she skipped.
- **An earlier "spot check" was not a human check.** Both earlier passes were filled in by another AI tool. They are kept in PLAN.md as a record and are not used here.
- **The App Store feed is capped.** Apple returns at most 500 recent reviews per country, so for busy apps the App Store part covers less than 12 months (for Flo, the earliest negative App Store review in the data is from 31 January 2026; see `results/coverage.csv`). Google Play covers the full year and is most of the data.
- **Google Play is not split by country.** It returned the same English reviews for the US and Canada, so it was collected once.
- **The sample is uneven.** Flo has 3,801 negative reviews; Natural Cycles has 280 and Lively 303.
- **Only English.**

## Reproduce

The raw reviews and labels are not in this repository (they hold review text). With them in `data/`:

```bash
pip install openpyxl pytest
python run_all.py   # prints every number above and writes results/
pytest -q           # tests on small made-up data
```

Collection and labelling scripts: `collect.py`, `prepare.py`, `label_tool.py`, `make_spotcheck.py`, `make_spotcheck_xlsx.py`, `agreement.py`.
