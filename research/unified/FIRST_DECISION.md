# The Unified Model's first decision: intelligence or bias? (18 Dec 2026)

Decision: 14:13 UTC, short Bitcoin, expected +0.065% after costs. News 294 min old, 1 source, 50% of the forecast move already done.
Contributions: "Bitcoin, not gold" +0.094, one source -0.022, move done -0.008. Script: `first_decision.py`, output `first_decision.json`.

## Verdict
Mostly **statistical bias from one month of data in one market regime**, not demonstrated news intelligence.

1. **The "Bitcoin vs gold" weight is a regime, not a skill.** In the 291 training forecasts (17 Nov to 18 Dec) Bitcoin fell 31%.
   MINT's Bitcoin "down" forecasts won 72% (+0.78% each); gold forecasts lost in both directions. Following a crash pays whatever the news was.
   The effect is fading: Bitcoin-down earned +1.25% in the first half and +0.29% in the second; the weekly average outcome went +0.60, +0.28, +0.11, -0.10, +0.24%.
   The gold weight keeps its sign in every week but shrinks; a 14-day-recency refit keeps only it (-0.044).
2. **The expected profit ignores its own uncertainty.** 400 refits on resampled history: 90% range -0.12% to +0.14%, and only 57-60% of refits expect a profit.
   The model's own evidence makes this a near coin flip; trading costs alone are about 0.18%.
3. **"Expected profit" is really "better than the average forecast".** The starting value (+0.19% per forecast) had no significant evidence, so it was set to 0.
   A score above 0 therefore means "above average", and in this sample the average itself came from the crash.
4. **Old news.** Forecasts on news over 2 h old averaged +0.06% against +0.30% for news under 1 h, but outcomes are so noisy (correlation -0.03) that the
   evidence rule correctly gives it no weight yet. The five most similar past forecasts (Bitcoin, news over 2 h, move 30%+ done) averaged -0.09%.
5. **Walk-forward (weekly refits, next week unseen, 177 forecasts):** taken +0.15% vs skipped -0.15%, but expected-vs-actual correlation only 0.04 and expected
   profits were about twice the realised ones. The split mostly reflects the asset, i.e. the regime.
6. **Interactions (in-sample, 6 tested):** gold x down (weight -0.18, 90% range -0.33 to -0.06) and forecast size x move done (-0.04, -0.10 to -0.01) stand out.
   Both are again consistent with "follow the prevailing trend". Not adopted; re-tested on unseen data.

## What changes (nothing in the live model)
- `paper/unified_review.py` (read-only, hourly): expected vs actual, each fact's contribution, results by market condition, confidence of every trade,
  all strategies over the identical period, reversals and costs, interactions (Holm), missed opportunities, frozen challengers.
- Frozen challengers (`paper/unified_shadow.json`, scored only on forecasts after 18 Dec): P1 trade only at >=80% refit confidence (would have skipped this trade),
  P2 14-day recency refit, P3 news <=60 min, ALL. Adoption needs >=60 unseen outcomes from >=30 episodes, a paired 95% range above 0 and the owner's approval.
- Next candidate to design once data allows: replace the asset flag with a trend-regime feature (e.g. 7-day trend in the trade's direction), so the model follows
  a regime when one exists and stops when it ends, instead of remembering "Bitcoin".
