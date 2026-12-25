# Bids, Round III: plan (25 December 2026, before any outcome below was joined to a price)
Paper only. Nothing dated 1 July 2025 or later enters a research number. The live recorder (`live/record.py`) reads later data; its records are kept apart and no number of theirs is used here.
**Already open:** every week of the Kalshi tape to June 2025 for contracts with a day in the name outside Financials and coins. So Kalshi can only be used to develop; results there are leads.
**Unopened, shown before use:**
1. *Polymarket.* No file of Rounds I and II holds its trades. Source: the public on-chain record, day files 2022-11-21 to 2025-06-30 (Hugging Face, ieshuaganocry/polymarket-onchain-trades, CC BY 4.0). Outcomes only from settlement rows inside those day files, so all settled by 30 June 2025. Seen so far: counts of fills, no result.
2. *Kalshi Financials* July 2024 to June 2025: Round II fetched outcomes for a fixed 10% of events only; the other 90% are unopened. Seen so far: nothing.

## Registered tests (three, joined to the Round III count)
**B1. Rule N, frozen form, on Polymarket, half A** (events with even hash; about 720 fills on 360 events). Yes/No markets with a day in the question or address, coins and financial words left out; order = trades of one side in one second; bid for No 40 cents under the lower of (100 less the median of the last five orders, 100 less the last price), an hour at a time, last at 17:00 UTC of the named day; filled only by buying through our price, half of what goes through within the hour, at most 100; held to settlement; no fee (none was charged there then).
Pass: by count above zero, one-sided p < .01, error the larger of clusters by day and by event; and by size above zero. Fail: by count below zero, or p > .10. Otherwise inconclusive. Error expected 2.5 to 3 cents, so +16 cents would be 5 to 6 errors, +7 cents 80% power.
Shown beside it, no verdict: markets with two named sides (both sides bid), both by size, one cent worse, prints over 50 cents away void, by half-year.
**B2. The remedy for size, chosen on Kalshi, on Polymarket half B** (odd hash, about 720 fills; stays closed until FROZEN.md is committed). Statistic: difference in dollars per dollar of waiting cash, and in cents by size, between the remedy and rule N at the same cap; pass: difference above zero, one-sided p < .025, days resampled. Rule N itself on half B is reported as a second replication, not a new test.
**B3. When is a runaway real news? Prediction, on the 90% of Kalshi Financials events never opened:** there an outside price moves all the time, so a price jump is news far more often. Prediction: rule N by size is lower there than in the other classes in the same year by at least 5 cents. Pass: difference below zero, one-sided p < .025. It is a test of the mechanism and cannot add income.
B1's p, B2's p and B3's p are Holm-corrected together; both rounds' counts are shown.

## Development on Kalshi (leads)
Order: mechanism tables first (who, size, hour, sweep, return, sibling, cancellable share); then three to five cycles, each aimed at a named cause: (1) take full part of the volume or several levels; (2) sibling guard and event as unit of risk; (3) size by predicted win, by predicted net cents, by predicted dollars, trained on the past only (expanding by quarter), with calibration and abstaining; (4) what is left. Features must be known when the bid is set. Baselines: rule N at cap 100, and size by a constant.
**Controls.** Outcomes redrawn with the last price as chance (must give about nothing when bought at the last price, and the size model must find nothing); a planted effect of 10 cents tied to one feature must be found by the model.
**Forward record:** FORWARD_DESIGN.md.
