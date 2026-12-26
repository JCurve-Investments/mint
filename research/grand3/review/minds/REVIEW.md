# Review of learner, macro and portfolio (Round III, 25 December 2026)
Paper only, no price after June 2025. My own code, from the words of the plans. Errors in brackets. One point = 1% a year at a 10% swing. Taken from the teams: return series of the four families that are not share anomalies, the macro market panel, `daily.csv` and trend weights.

| Claim | Verdict | My figure |
|---|---|---|
| T1, share by filter | **Stands smaller** | 1.57 (.37) their way; **.95 (.35) at HOLD's own swing** |
| Share by 3-year average | **Stands smaller** | 1.10 (.36); **.56 (.33) at HOLD's swing** |
| T3, stop filter | **Falls as a pass** | .43 (.27); **.00 (.27) without a gap found only in the code** |
| T1 for MINT's engines | **No use** | Across 20 families, equal swing: filter -.02 (.53), 3-year -.41 (.54) |
| MONITOR.md, 39 months | **Number stands, text not ready to freeze** | 41 months (25 to 64) |
| MIX3 | **Stands as an unproven lead** | .47 (.24 to .28); .04 without 2008 and 2022 |
| AGREE-1 | **Stands smaller, as a lead** | +2.4 (.9 to 1.0) |
| No target predictable enough for MINT | **Stands as "not reached"** | "Hard limit" is too strong |
| Portfolio table; losses 55 / 50 / 38 | **Stands** | Same; custodian names not checked |
| MINT + 200-day at 62% = CORE | **Stands, with a caveat** | 15.9 / 5.7 against 16.2 / 5.7 |
| Frontier | **Stands** | Sharpe 8.0 and 2.9; 6.6; 4.8 |

## 1. Learner
- **Partly a bigger bet.** Sharing swings 15% more than HOLD. The team's equal-swing figure (1.86) is scaled up to 10%; the book really swings 4.6%.
- **About half is factor momentum.** After HOLD, 12-month factor momentum and share momentum, .69 (.25) is left for the filter and .44 (.27) for 3 years. Sharing by the last year, the form in the papers, faded: .33 (.31) since 2003. Three years did not (1.13 (.24)); five years gives .79 (.29).
- **Periods, filter:** 1.68 to 1989, 1.84 to 2002, 1.25 (.28) since 2003, .88 (.39) since 2015. After publication only: 2.04 (1.33); 3 years .92 (1.05). Not proven on what could be traded.
- **Dependence and costs.** Errors rightly come from calendar blocks of all families. All share anomalies as one family: 2.12 (.55), but .26 (.53) since 2015. Double switching cost: 1.08 and .61; four times: .10 and -.35. I found no lookahead in the rules. The library picks its anomalies with hindsight, which lifts HOLD and the rules alike.
- **T3** since 2003: .84 (.24) with the gap, .40 (.26) without.
- **For MINT.** T1 shares money *inside* a family of like incomes. MINT has one income per family, so the fitting test is *across* families, and that gains nothing. Do not move MINT's money by this rule.
- **Monitor.** State on 30 June 2025 agrees: 1.01, 5%. The text lacks the first day (180 days of history), the source file, the shortest record for crash orders, the source of SHRIX's expected loss, and a code fingerprint. **Flaw:** the "forward part alone" starts from an empty record. It says "doubtful" within weeks and calls MINT dead within a year in 11% of histories if it is as good as before, 33% if half as good. Print no word for that line in the first two years.

## 2. Macro
- **Time stamps are clean.** My clues for A1 and A3 link 1.000 and .997 with theirs, MIX3 .999. A week's delay leaves .48.
- **AGREE-1:** same 53,370 trades. Moved clues, 400 times: p .005 (R) and .002 (money). After MIX3, the S&P 500 and plain trend, 2.1 (.9) is left.
- **What shrinks it.** The registered p of .038 is about .4 after correction for 14 tests, and the money figure was not registered. The gain sits in share indexes and funds (+2.7 (.8), 103 of 182 sides); currencies +1.1 (1.4), industrial goods -.6 (1.2). Within the same quarter *and* class: +.021 R (.050).
- **RULE.md is not exactly the test.** It says clue on the *entry* day, the test used the *signal* day (2% of signs differ, same result). It leaves out the 250-day start, the stale-price filter and the scaling of the money line. The code ends at June 2025 and has no live feed.
- **Paper test?** Only as a free log after these repairs. It needs over ten years to say anything and gives MINT nothing.
- **Prediction.** With 60 draws instead of 12, net profit needs a link of about .14, not .09. MINT's 519 Bitcoin trades are 128 separate spells, so a measured link has an error of .09: the need could hardly be seen there.

## 3. Portfolio
- **Agree for all five books:** return, fall, Sharpe, Sortino, Calmar, worst year, recovery, 1% tail.
- **CORE against 62%.** At equal swing CORE leads by .6 (1.1) since 2020 and trails by 1.5 since 2022. At Round II's levels it leads by 1.6 at equal fall. The rival keeps 31% on the exchange, CORE 10%: worth .2 points a year at a 1% failure rate, .6 at 3%. But CORE can have 38% with one coin custodian. **Fair wording: same market result within the error; CORE buys less exchange risk, not more return.**
- **Company map.** Weights are the highest possible (CORE's coin custodian: 21% on average). If CORE's exchange were Coinbase, one name could hold 48%. The SEC site refused me.
- **30/1.** Fat tails raise 8.0 to 9.4. "3.0 with rare wins" means 12 wins a year of about 2.5% of the account each, and only 32% of such histories reach both goals. The 6.6 mix keeps its 1% in 53% of reshuffled histories, the 4.8 mix in 63%.

**Code** in `code/`, results in `out/`.
