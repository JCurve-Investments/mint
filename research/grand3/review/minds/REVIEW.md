# Review of learner, macro and portfolio (Round III, 25 December 2026)
Paper only, nothing priced after June 2025. Everything below comes from my own code, written from the words of the plans. Errors in brackets. One point = 1% a year at a 10% swing. I took these from the teams: for the learner, the return series of the four families that are not share anomalies; for macro, the market panel; for the portfolio, `daily.csv` and the trend weights.

## Verdicts
| Claim | Verdict | My figure |
|---|---|---|
| T1, share by filter | **Stands smaller** | 1.57 (.37) by their measure; **.95 (.35) at HOLD's own swing** |
| Share by 3-year average | **Stands smaller** | 1.10 (.36); **.56 (.33) at HOLD's swing**; since 2003 .99 (.23) |
| T3, stop filter | **Falls as a pass** | .43 (.27) with their gap, **.00 (.27) without it**; stays a monitor |
| Use of T1 for MINT's engines | **None** | Sharing across 20 families at equal swing: -.02 (.53) and -.41 (.54) |
| MONITOR.md, 39 months | **Number stands; text not ready to freeze** | 41 months (25 to 64) |
| MIX3 | **Stands as an unproven lead** | .47 (.24 to .28); .04 without 2008 and 2022 |
| AGREE-1 | **Stands as a lead, narrower** | +2.4 (.9 to 1.0); +.060 R (.033) |
| No target predictable enough for MINT | **Stands as "not reached"; "hard limit" is too strong** | Need .14 to .24; error of a link on MINT's trades .09 |
| Portfolio table | **Stands** | Every figure I recomputed agrees |
| MINT + 200-day at 62% = CORE | **Stands, with a caveat** | 15.9 / 5.7 against 16.2 / 5.7 |
| Largest company loss 55 / 50 / 38 | **Stands** as peak weights | Same; custodian names not checked |
| Frontier | **Stands** | 8.0 and 2.9; 6.6; 4.8 |

## 1. Learner
- **The gain is partly a bigger bet.** Sharing makes the book swing 15 to 16% more than HOLD. At equal swing about 60% (filter) and half (3 years) is left. The team did report equal swing, but scaled up to 10% (1.86), not at the book's real 4.6%.
- **It is half factor momentum.** After HOLD, 12-month factor momentum and share momentum, the filter keeps .69 (.25) and the 3-year rule .44 (.27). Sharing by the last year, the form in the papers, has faded: 1.33 (.45) in all, .33 (.31) since 2003. Three years has not (1.13 (.24)), but five years gives .79 (.29), so the look-back matters.
- **By period (their measure):** filter 1.68, 1.84 and 1.25 (.28) for to 1989, 1990 to 2002 and since 2003; .88 (.39) since 2015. After publication only: 2.04 (1.33) and .92 (1.05), so not proven on what could be traded.
- **Dependence:** errors already come from calendar blocks of all families together, which is right. All share anomalies as one single family: 2.12 (.55), but .26 (.53) since 2015.
- **Costs:** at twice the switching cost 1.08 (.37) and .61 (.36); at four times .10 and -.35. Trading 21 days later: 1.20 and .82. I found no lookahead in the scaling, the admission or the two-day delay. The library picks and signs its anomalies with hindsight, which lifts HOLD and the sharing rules alike.
- **T3 rests on one detail.** The gap between leaving and returning is only mentioned in PLAN.md; its size is in the code alone. Any gap from half to four times theirs gives .37 to .43.
- **For MINT:** T1 shares money *inside* a family of like incomes. MINT has one income per family, so the fitting test is sharing *across* families, and that gains nothing at equal swing. **Do not move MINT's money by this rule.**
- **Monitor.** State on 30 June 2025: belief 1.01, chance of zero or less 5%, as reported. Missing from the text: the first day (after 180 days), which file and T-bill series, the shortest record for crash orders, where SHRIX's expected loss comes from, and a code fingerprint. **A real flaw:** the "forward part alone" starts from the empty prior (chance of zero or less 46%). It turns "doubtful" within weeks and calls MINT dead within a year in 11% of histories if it is as good as before, and in 33% if half as good. Show no word for that line in the first two years.

## 2. Macro
- **Time stamps are clean.** Surveys count from 16:00 on their release day and trade at the next close; OECD rates of month m wait until the end of m+1; first prints are used. My clues match theirs (links .997 and 1.000), my MIX3 .999. A week's delay: .48.
- **MIX3:** by calendar year 1.7 points (1.2) at its own swing. It fails correction for 14 tests.
- **AGREE-1:** my rebuild gives the same 53,370 trades. Moved clues, 400 times: p .005 (R) and .002 (money). The size gain is not hidden MIX3: 2.1 (.9) is left after MIX3, the S&P 500 and plain trend.
- **What shrinks it:** the registered p of .038 becomes about .4 after correction, and the money figure was not registered. The gain sits in share indexes and funds (+2.7 (.8), 103 of 182 sides); currencies +1.1 (1.4), industrial goods -.6 (1.2), bonds -.1 (.9). Within the same quarter *and* class the difference is +.021 R (.050).
- **RULE.md is not exactly the test.** It says clue on the *entry* day; the test used the *signal* day (2% of signs differ, same result). It leaves out the 250-day start, the stale-price filter and the scaling of the money line. The code stops at June 2025 and has no live feed.
- **Paper test?** Only as a free log after those repairs. By its own sum it needs over ten years to say anything, and it gives MINT nothing.
- **Prediction for MINT:** with 60 draws a cell instead of 12, net profit needs a link of about .14, not .09; direction and chance of profit about .22 to .24. MINT's 519 Bitcoin trades are only 128 separate spells, so a link of .15 could not be seen there.

## 3. Portfolio
- **All of these agree** for MINT, MINT + 200-day, CORE, GROWTH and SPREAD: return, fall, Sharpe, Sortino, Calmar, worst year (-9.8, -4.6, -2.3, -3.6, -.3), recovery (558, 646, 324, 500, 649 days), 1% tail.
- **CORE against 62%:** at equal swing CORE leads by .6 (1.1) since 2020 and trails by 1.5 since 2022 (12.4 against 14.6 a year at equal fall). At Round II's levels it leads by 1.6. The rival keeps 31% on the exchange, CORE 10%: worth .2 points a year at a 1% failure rate, .6 at 3%. But CORE can have 38% with one coin custodian. **Fair wording: the same market result within the error; CORE buys less exchange risk, not more return.**
- **Company map:** the weights are the highest possible, not the usual (CORE's coin custodian 21% on average). If CORE's exchange were Coinbase, one name could hold 48%. The SEC site refused me, so who keeps which fund's assets is unchecked.
- **30/1:** smooth income needs Sharpe 8.0, with fat tails 9.4. "3.0 with rare wins" means 12 wins a year of about 2.5% of the account each, and even then only 32% of histories reach both goals. The 6.6 mix would hold its 1% in 53% of reshuffled histories, the 4.8 mix in 63%.

**Code:** `code/` t1, t1b, monitor, macro, agree1, need, port, port2, shares, frontier; results in `out/`.
