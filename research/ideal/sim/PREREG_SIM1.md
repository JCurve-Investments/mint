# SIM-1: MINT simulator, pass marks fixed before results (23 Dec 2026)
Stage 1 of the Ideal MINT plan. Paper only. Data up to 2025-06-30 only; the holdout is never loaded. A diagnosis tool:
nothing here is evidence that MINT will make real money. AP has not yet picked the loss limit, so 10% and 20% are both reported.

## Systems tested
- CORE: per asset, trend rule x volatility sizing x drawdown brake (HYB-1 rule with the skill gate closed), 0.1 trade band,
  HYB-1 costs and funding. Bitcoin uses EWMA volatility here (range-HAR needs intraday highs/lows, absent from made-up prices).
- Account: Bitcoin CORE and gold CORE at 50/50, rebalanced daily. Benchmark: 50/50 buy and hold.
- LEARNER: the unmodified HYB-1 stack, skill gate and position code (hybrid.py), used in part D.

## A. Can the simulator be trusted? (all must pass, otherwise B-C are not interpreted)
- A1 rerunning the real engine gives the published results (BTC HYBF +556%, Sharpe 1.37, worst fall -28.0%; gold REGIME Sharpe 0.76, -15.9%).
- A2 the fast many-path code equals the original engine code on the real price path (largest daily net-return difference < 1e-9).
- A3 history sits inside the made-up histories: real 2020-01..2025-06 CORE account CAGR, volatility and worst fall lie inside the 5-95% band
  of 1,000 resampled 5.5-year paths; volatility clustering (lag-1 autocorrelation of absolute BTC returns) also inside the band.
## B. Real periods: descriptive table of the nominated models and CORE.
## C. Altered economies and shocks
Joint Bitcoin, gold and funding history resampled in whole-week blocks (geometric, mean 4 weeks), 300 warm-up days + 365 scored
days, 4,000 paths per economy, seed 20261223. Economies: as history; half drift; no drift; reversed drift; volatility x1.5; choppy
(1-week blocks); long trends (13-week blocks); mean-reverting flat year; gold tied to Bitcoin; costs x2.
Shocks are injected on the day MINT is most invested (or, for the rally, least) and paired with the same path without the shock.
- Survive mark: worst fall within the limit in >= 95% of years in each economy; no single shock costs more than the limit (median path; 95th percentile also shown).
- These marks rank weaknesses; Stage 1 does not require CORE to pass them (Stage 2 does).
- Clue value: for each look-alike shock pair, the result with a perfect clue compared with MINT's rule.
## D. Hidden patterns (decides whether MINT's learning needs fixing)
Made-up Bitcoin-like prices on the real 2014-2025 calendar, 200 runs per case, 8 irrelevant features plus one that may be planted.
- D0 nothing planted. D1 daily clue, correlation about 0.10 with the next 5-day return. D2 the same at 0.20.
- D3 cause clue: about 24 shocks a year; the clue says whether the move continues or reverses over 10 days and is right about 65% of the time.
"MINT found it" = its skill gate is open on at least 50% of decision days in the final two years.
PASS = found in >= 80% of D1 and D3 runs, and "found" in <= 5% of D0 runs. Fraction of days open under D0 is also reported (nominal 5%).
## Review
A separate reviewer reads code and results and tries to refute them. Fixes to bugs are allowed and disclosed; pass marks do not move.
## Amendment 1 (23 Dec 2026, after part A, before any B, C or D result)
- First part-A run: A2 differed on the last two days only (funding on a weekend with no price yet; fixed in fast.py). A3 passed on CAGR,
  volatility and worst fall but failed on volatility clustering (real 0.125, band 0.135-0.257): worlds built from 2014-2025 are MORE clustered
  than the 2020-25 window they were compared with. Generator fix: worlds are now built from the same 2020-01..2025-06 window. The mark is
  unchanged. Worlds from the full 2014-2025 history are kept as a sensitivity check for every economy.
- Look-alike pairs, fixed now: bad news = Bitcoin -10%, gold -4% in a day, then 20 days of an extra -1.0%/-0.4% a day (continues) or
  +1.0%/+0.4% (reverses); good news = the mirror image at +12%/+4%, injected when MINT is least invested. Other shocks: Bitcoin -40% in a
  day; Bitcoin -30% with gold -10%; bad news that continues with orders blocked for 5 days; Bitcoin funding at 100% a year for 30 days.
  Exchange failure is arithmetic, not simulated.
- D3: 10-day follow-through set so the clue calls the direction of the next 10 days right 65% of the time.
## Amendment 2 (23 Dec 2026, after an independent review; pass marks unchanged)
- fast.realised() booked gold P&L a flat 2 days after the decision; the true gap is the second-next gold close (4-5 days over weekends). Fixed; A-C rerun.
- D3 as first run told the learner up or down. The registered clue says continue or reverse, which must be combined with the shock's direction. The faithful
  case is added as D3b and is the one judged; D3 is still reported.
- Part D now also reports how often a plain one-clue-at-a-time test finds the clue on the same data (two-sided 5%, corrected for the number of clues).
- Worlds renamed: 1-week blocks = "no memory", 13-week blocks no longer called "long trends" (their trends are no stronger than history).
- Known and kept: the gold drawdown brake sees one close ahead, as in the original engine (4.61% vs 4.64% a year).
## Check, 23 Dec 2026: the gold brake's timing (raised by the outside audit AP shared; confirmed)
`fast.simulate` lets the gold brake see the return to the next close. `v1.leg` doesn't have the fault, so version 1's results are unaffected. `check_brake.py` compares the two in four economies: typical years move by at most 0.14 points and the share of years within 20% by at most 0.1. (The comparison also differs in when trade costs enter the Bitcoin brake.) No SIM-1 verdict changes, so `fast.simulate` is left as it was scored. New work uses `v1.leg`.
