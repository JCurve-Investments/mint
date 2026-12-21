# BRK-1 pre-registration: forced-flow / calendar structure + power and learnability (21 Dec 2026)

Thread: "Close gap to desired MINT" (first-principles breakthrough). Branch `claude/project-thread-c02dwl`.
Written and pushed **before** any data below was downloaded or looked at in this thread.

## 0. Why this test (first-principles reason, and how it differs from DO_NOT_REPEAT)
Every MINT route that tried to predict direction from *public information* failed (DO_NOT_REPEAT B, D1-D15): public news
is priced within about a minute. Every route that passed harvested a *structural* source: trend premium, carry,
volatility clustering, cost reduction. A structural source of return that needs no information advantage is
**forced, predictable flow**: payroll/pension/fund rebalancing around month-end, session hand-offs between Asia,
Europe and the US, weekend liquidity. None of these is on the do-not-repeat list (the only intraday work so far was
event windows around releases). Published priors exist (turn-of-month effect in equities, gold "night vs day" session
asymmetry, crypto intraday seasonality), so these are not data-mined ideas.

Closest listed failure: D5 (market-state classifiers at 6-24 h: short-horizon returns are noise; break-even hit rate
56-72 % because of costs). Change that addresses it: we do **not** trade the effect as a new stand-alone strategy. A
pass is only used as (a) a zero-extra-cost **execution-timing** rule for trades the book makes anyway, or (b) a tilt
whose net value is shown after 0.175 % round-trip costs. The economic gate below is part of the pass rule.

## 1. Data (free; holdout cut enforced in code: nothing dated >= 2025-07-01 is kept)
- Binance Vision spot 1-hour klines BTCUSDT 2017-09-01 .. 2025-06-30 (UTC), PAXGUSDT 2020-09-01 .. 2025-06-30.
- Yahoo GC=F daily 2000-09-01 .. 2019-12-31 (gold sample A: seen for trend/MA/real-yield/dollar/COT/shock ideas,
  **fresh for calendar ideas**).
- Hourly return r_h = log(close_h / close_{h-1}); a session return is the sum of its hourly returns; hours with no
  trades (PAXG) are kept (return 0 across the gap is absorbed by the next traded hour).

Sessions (UTC, fixed now): Asia 00-08, Europe 08-14, US 14-21, Late 21-24.

## 2. Tests (6, Holm within this track)
| id | asset | hypothesis | sample split | statistic |
|---|---|---|---|---|
| S1 | BTC | One session has a higher mean return than the all-hours mean | discovery 2017-09..2021-12 picks the session with the highest mean per hour; confirmation 2022-01..2025-06 tests that same session | one-sided, day-block bootstrap (5,000) of session mean/hr minus all-hours mean/hr in confirmation |
| S2 | gold (PAXG) | Literature direction: Asia session (00-08) mean/hr > US session (14-21) mean/hr | full 2020-09..2025-06 (no discovery step: direction fixed by literature) | one-sided, day-block bootstrap |
| S3b | BTC | Turn of month (last calendar day + first 3 calendar days) daily mean > other days | full 2017-09..2025-06 | one-sided, month-block bootstrap |
| S3g | gold | Turn of month (last trading day + first 3 trading days) daily mean > other days | GC=F 2000-09..2019-12 (primary); PAXG 2020-09..2025-06 reported only | one-sided, month-block bootstrap |
| S4 | BTC | Weekend (Sat+Sun UTC) daily mean differs from weekday mean | full 2017-09..2025-06 | two-sided, week-block bootstrap |
| S5 | BTC | Execution timing: for the BTC 1-month TSMOM long-flat rule (sign of trailing 30-day return, evaluated daily), rebalancing at the best discovery hour beats rebalancing at 00:00 UTC | discovery 2017-09..2021-12 picks the hour (0-23); confirmation 2022-01..2025-06 | one-sided, day-block bootstrap of daily P&L difference (same turnover, same costs) |

Pass rule per test: Holm-adjusted p < 0.05 **and** the economic gate below. Placebo (S1, S5): the same pipeline run on
200 random hour/session relabellings of the confirmation sample must give a p-value below the observed one in fewer than
5 % of relabellings.

**Economic gate** (only for statistical passes): as an overlay on the existing book, estimated net contribution
>= +1.0 %/yr after 0.175 % round-trip cost for any trade the rule adds (execution timing adds none), in both halves of
the sample with the same sign.

## 3. Track P: power and learnability (analytical, no hypothesis test, no new data)
- P1: for every live forward test (FWD-HYB, SH-1/2, FWD-CARRY, options shadow, news-reader shadow) compute the years of
  forward data needed for 80 % power to detect the effect it showed historically, from its historical daily P&L
  difference volatility. Output: "earliest honest verdict date" per test.
- P2: an anytime-valid sequential monitor (confidence sequence for the mean daily P&L difference) that permits an
  *early* verdict without inflating false positives. **Proposal only**: live prereg files and rules hashes are not
  touched; adopting it needs AP's approval as a new, separate monitor.
- P3: learnability: number of observations needed to estimate (a) next-day volatility to +-10 % and (b) a 5 %/yr alpha
  at the strategy's tracking error, to justify which parameters a self-learning loop may update.

## 4. What this cannot show
Historical results here are labelled historical (DO_NOT_REPEAT G5). Even a pass is a lead for a forward shadow,
not proven future performance. The holdout (>= 2025-07-01) is not opened.
