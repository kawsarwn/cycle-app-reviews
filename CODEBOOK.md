# CODEBOOK

**Version:** v1.2 (two owner rules added 2026-12-13, see Changelog). v1.1 was approved by the owner: "approved, commit v1.1 and start labelling".
**Written:** 2026-12-08, from general product knowledge, before any review was downloaded or read.

## Rules

- Label only 1 to 3 star reviews.
- A review gets **1 or 2** categories. If more fit, pick the 2 the reviewer spends the most words on.
- Label what the reviewer **complains about**, not what they praise.
- Non-English reviews are dropped before labelling (see PLAN.md §2). If the text is empty or has no clear complaint, use `other`.
- Do not guess beyond the text.
- If unsure between two categories, do not pick one: show the review and the two candidate categories to the owner, and the owner decides. Owner's words: "If you are unsure between two categories, show me them and I will decide." These reviews are marked `decided_by = owner` in labels.csv.

## Owner rules for recurring cases (v1.2)

- **Data lost after reinstalling the app or moving to a new phone** → `bugs_crashes`, not `pairing_sync`. Owner's words: "Data loss is bugs_crashes". (`pairing_sync` stays for data that fails to move between the device or another service and the app.)
- **Flo's battery mascot "Flori"** → `ai_assistant` only when the reviewer mentions AI (e.g. "AI", "chatbot", "intelligence"); otherwise `ux_navigation`. Owner's words: "Flori ai_assistant only if AI mentioned". Mascot notifications still also get `notifications`. Owner confirmed this reading on 2026-12-15: "Flori reading is correct".
- **Wearable data missing, no cause given by the reviewer** → `pairing_sync`; **the ring/band itself stops recording** → `battery_hardware`. Claude's working rule during labelling, kept by the owner on 2026-12-15: "keep the missing data rule".

## Categories

| Code | Definition (one line) | Include | Exclude |
|---|---|---|---|
| `pairing_sync` | The app and the device or another service fail to connect or move data. | Ring/strap/band won't pair; data doesn't sync or syncs late; lost data after sync; Apple Health / Google Fit / partner-app sync broken. | App crashes unrelated to syncing (→ `bugs_crashes`); device physically broken or battery (→ `battery_hardware`). |
| `prediction_accuracy` | Period, ovulation, fertile-window or other predictions and scores are wrong. | Period came on a different day than predicted; wrong fertile days; sleep/readiness/recovery score doesn't match how they feel; wrong temperature reading as measured. | Complaints that the result isn't *explained* (→ `trust_explanation`); missing data from sync failures (→ `pairing_sync`). |
| `trust_explanation` | The user doesn't understand or trust why the app says what it says. | "Why did it change my prediction?"; scores feel like a black box; contradictory messages; doubts the science; feels misled by claims. | A specific prediction that was simply wrong with no "why" (→ `prediction_accuracy`); data selling/sharing worries (→ `privacy`). |
| `notifications` | Alerts and reminders are too many, too few, wrong, or can't be controlled. | Spammy pushes; missing reminders; wrong-time alerts; can't turn off; upsell pushes. | Marketing emails about paying (→ `subscription_price`) unless the complaint is about the alerts themselves. |
| `battery_hardware` | The physical device fails or disappoints. | Battery life; charging problems; sizing/fit; ring/strap/band breaks, scratches, irritates skin; replacements and warranty for the device. | Pairing/sync (→ `pairing_sync`); price of the device itself (→ `subscription_price`). |
| `subscription_price` | Cost, paywalls or billing feel unfair. | Membership fee; features moved behind paywall; hard to cancel; unexpected charge; refund problems; device + subscription total too high. | Wanting more features without a price complaint (→ `other`); refund refused by support (→ `subscription_price;customer_support`). |
| `privacy` | Worries about how personal or health data is collected, shared or kept. | Data selling/sharing; reproductive data and legal risk; account deletion; tracking/ads; "anonymous mode" doubts. | General distrust of the science (→ `trust_explanation`). |
| `onboarding` | Getting started is hard or confusing. | Setup, account creation, sign-in loops, first sizing kit, first-cycle calibration wait, confusing first screens. | Later bugs after setup works (→ `bugs_crashes`). |
| `bugs_crashes` | The app itself misbehaves. | Crashes; freezes; buttons not working; logged data disappears inside the app; slow loading; bad update broke features. | Device–app connection problems (→ `pairing_sync`). |
| `ux_navigation` | The app is hard to find your way around or to use. | Cluttered or confusing screens; too many taps to log something; can't find a feature or setting; redesign moved things; layout/orientation problems; not accessible (e.g. not ADHD-friendly). | A feature that is broken or errors (→ `bugs_crashes`); trouble only during first setup (→ `onboarding`). |
| `ai_assistant` | The built-in AI assistant, advisor or chatbot is unhelpful or unwanted. | AI advisor/coach gives generic, wrong or made-up answers; forgets context; can't be turned off; AI pop-ups. | Scores or predictions (→ `prediction_accuracy`, `trust_explanation`); a support chatbot used to reach the company (→ `customer_support`). |
| `customer_support` | Contact with the company is slow, unhelpful or refuses help. | Slow or no replies; bot gatekeeping before a human; refused refund, replacement or warranty; issue unresolved after contact. | The underlying problem itself still gets its own category (e.g. a battery the company won't replace → `battery_hardware;customer_support`). |
| `other` | A real complaint that fits none of the above, or no clear complaint. | Missing feature requests; missing language; content/tone of articles; design taste; empty. | Anything that fits a category above. |

## Changelog

- v0.1 (2026-12-08): first draft by Claude for owner review.
- v1.0 (2026-12-08): non-English reviews dropped before labelling (follows PLAN.md §2); unsure cases go to the owner. Owner on the rest: "And that's it."
- v1.1 (2026-12-13, approved): added `ux_navigation`, `ai_assistant`, `customer_support`, taken out of `other`. Reason: in the first labelled batch (60 Oura App Store reviews), many complaints about navigation, the AI assistant and support fell into `other`. Owner's words: "add the three new categories". Batch 1 is relabelled under v1.1 so every label uses one codebook version. Note for the README: this change was made after reading 60 reviews, so it is not fully independent of the data.
- v1.2 (2026-12-13): two owner rules for recurring cases (data loss; Flori), added after about 1,330 reviews were labelled. Owner's words: "Data loss is bugs_crashes, Flori ai_assistant only if AI mentioned". Claude read this as option (c) of the question asked: `ai_assistant` when AI is mentioned, otherwise `ux_navigation`. Earlier labels were checked against both rules: 14 Flori labels moved from `ai_assistant` (13 to `ux_navigation`, 1 that was not about Flori to `notifications;prediction_accuracy`); no earlier data-loss label needed changing; 3 unsure reviews resolved by the owner as `bugs_crashes`. All labels now carry v1.2.
- 2026-12-15: no change of version. Owner, on the recurring themes inside `other`: "no new categories". Missing-data rule for wearables written into the owner rules: "keep the missing data rule". No labels change.
