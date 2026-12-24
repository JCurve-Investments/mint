# P4 Learning: plan (written before any outcome of this study was computed)

**Questions.** (1) Which kinds of change can an adaptive learner survive? (2) With the same inputs, learner and money rule, does the learning target matter? (3) Does an adaptive learner beat its frozen copy on markets and years it has not seen? Then: which cause of failure is best supported?

**Contact with data.** The panel and all its years were used by earlier studies (RESOLVE-153 trained on it). So a pass here is at best a lead under the standard. Nothing dated 2025-07-01 or later is read; the file is cut on load and asserted.

## Part 1. Made-up worlds (no real data)
- Daily returns, 25 years, 252 days, daily volatility 1.5%, Student-t(4) shocks, shared shock with correlation 0.3. Clue 1 is trend-like (persistent, half-life 42 days, correlated 0.3 across markets); clues 2 to 5 are noise of the same kind. Daily link of clue 1: .02, .03, .05, and .10 as strong control. Decisions every 21 sessions, 5 bp a side.
- Worlds: constant; fades (straight line to zero over years 8 to 16); reverses (year 14); switches on/off (random, mean 3 years each); noise only; costs doubled and correlation raised to 0.7 from year 14 with a constant clue.
- Learners, all ridge on the same five clues, pooled over markets, updated each 21 sessions with outcomes already known: frozen after year 8; expanding; rolling 5 years; forgetting (Bayesian, half-life 3 years); mixture of experts (frozen, expanding, forgetting at 1 and 3 years, do-nothing; weights from past net profit with a 2% yearly-scale restart share); change detector (expanding, but a clue whose last 3 years of own profit fall 2 errors below what its weight promises is switched off, and its history restarts).
- Money rule: holding = forecast in volatility units / 0.10, cut at ±2, zero if the forecast gain is under a round-trip cost; equal risk per market. Judged on years 8 to 25: net reward for risk (Sharpe; 0 if never active), share of perfect-knowledge Sharpe, average holding in the noise world ("false activity").
- Main grid 40 markets, 60 repeats; need map: 5, 20, 80 markets with 5, 10, 20 years of history, constant clue, judged on the next 5 years. "Enough" = at least half the Sharpe of knowing the true link.
- **Must pass before real data:** false activity in the noise world at most 10% of that learner's activity in the constant .03 world AND noise-world net Sharpe above -0.10. If not, the pre-set correction is applied to all learners: each weight is multiplied by max(0, 1 - 4/t²), t from period-clustered errors (correlated markets count once). Round 3, if needed, raises 4 to 9.
- **Choice of the adaptive learner for part 3:** highest mean net Sharpe over the five worlds with a clue and links .02/.03/.05, among those that pass. Frozen is not eligible.

## Part 2. Six targets, one panel
- **Markets.** shares, funds, indexes, spot currencies, TLT. Left out: all "=F" futures (contract jumps cannot be dated here; they return as a neighbour with moves cut at ±25%), USDTRY (carry), ^IRX/^VIX/DX (not tradable), GLD (MINT's own). One-day jumps above 35% (12% for currencies) undone the next day become missing. Shares are today's survivors, which flatters being long: hence the version without the common factor.
- **Timing.** Every 21 weekdays: clues from closes up to day t, trade at the close of t+1, hold to the close of t+22. Returns above T-bills (^IRX; not for currencies). 5 bp a side, 4 for currencies.
- **Inputs (8).** move over 5, 21, 63, 126, 252 sessions in own volatility; distance to the 1-year high; short/long volatility; volatility against its own year. All cut at ±3.
- **Targets.** T1 direction (±1). T2 return / volatility (cut ±3). T3 net return: raw return with a round-trip cost taken off towards zero. T4 chance that the 21-session trend trade makes money after costs (the current objective). T5 upside minus downside: 90% plus 10% quantile forecast of the scaled return. T6 trend continuation: scaled return in the direction of the 21-session trend. T4 and T6 see the same inputs turned to the trend's direction, and their forecast is turned back.
- **Learners.** Ridge (penalty 5% of rows; quantiles by reweighting) refit each January; boosted trees (depth 3, 100 rounds, rate .05, min leaf 500, fixed seed) refit every 3 years.
- **Money rule, same for all.** z = forecast / its training root-mean-square around its natural zero; abstain if |z|<0.5; cut ±2; divided by volatility; costs on changes. Judged as Sharpe, so at equal risk.
- **Split.** Half the markets in each class (fixed seed 11) train; the other half are judged. Judged from Jan 2005 to June 2025; every fit uses only outcomes finished before it.
- **Two versions.** A: as is. B (main): the common factor (equal-risk mean of all markets, trailing beta) removed from outcomes, clues taken relative to the day's average, hedge costs charged.
- **Baselines.** Always long at equal risk; sign of the 21-session move at equal risk.
- **Errors.** Blocks of three 21-session periods, all markets together, 4,000 draws.

## Part 3
T2, ridge moments, version B, same split, using the learner chosen in part 1 unchanged; its frozen copy is the same learner stopped at December 2004.

## Confirmatory tests (three; one-sided 5%, Holm here and in the whole study)
- **L1 wrong objective?** Version B, ridge: the best of T1, T2, T3, T5, T6 beats T4 in Sharpe (largest t of five, corrected by the redraws).
- **L2 any information?** Version B, ridge: the plain average of the six books has a net Sharpe above zero.
- **L3 adaptive beats frozen?** Part 3, difference in Sharpe above zero.

**Power, by arithmetic.** 20.5 years give one Sharpe an error of about .22; a difference between books correlated .8 about .14. 80% power needs a Sharpe of about .55 (L2) and a gap of .35 (L1, L3; more for L1's best of five). A gap of .1 would be found under 20% of the time: for such small gains these tests are exploratory and a miss reads "cannot tell" unless the range excludes +.2.

**Neighbours, all shown.** version A; trees; swapped halves; penalty x0.1 and x10; abstain at 0 and 1; doubled costs; futures included; before/after 2015; for L3 all six learners.

## Which cause? (descriptive)
Planted clue: a made-up ninth input with monthly link .01, .02, .03, .05, .07 added to real outcomes (10 repeats): how often is it found, what share of its perfect Sharpe is kept? Placebo: clues shifted in time by a random number of years. Ceiling: best linear weights fitted with hindsight on the judged rows, less the same number under the placebo. Perfect skill: the same rule knowing the outcome's sign. Rules for reading: *weak information* if the pipeline finds a planted .03 but the hindsight ceiling is below .03; *wrong objective* if L1 passes; *weak mechanism* if the ceiling is clearly above what learners keep, or planted clues are missed; *plain uncertainty* = share of outcome variance no input explains.

## Amendments
1. (13:24) The first commit of this plan was silently refused by the sparse checkout, so the first made-up-world run (no correction) finished before the plan was committed. The text was not changed in between. No real data had been read beyond row counts and bad-tick checks.
2. (after part 1, before any real result) Without the correction every learner failed the false-activity rule (39% to 66%). At the first correction (4) frozen, expanding and the change detector pass; rolling, forgetting and the mixture still lose too much in the noise world. At 9 only the mixture fails. **The change detector scores highest among passing learners at both 4 and 9**, so it is the learner for L3, at hurdle 4 (the first level it passes); 9 and 0 are neighbours.
3. Part 3 uses the part 1 holding rule (forecast/0.10, cut ±2, abstain under round-trip cost), because the learner was chosen with it.
4. (after all real results; descriptive only) The hindsight ceiling in the real panel is a monthly link near .025, which is about .006 a day, three to eight times weaker than the made-up worlds of part 1. One extra run of the same worlds at .0063 with 190 markets (20 repeats, new seed) shows what the learners do at the strength that is really there.
5. Daily prices whose plain and dividend-adjusted moves disagree by more than 12 points on a move above 12% (spin-off errors such as DHR 2016) count as no move. Added after the first look at the largest moves, before any target or learner was run on real outcomes.
6. (written with the report) Clarifications of what was run: L2's "average of the six books" is the average of the six holdings, so offsetting trades cost nothing; the placebo used 24 fixed shifts (24 to 161 periods), not random ones; the planted clue has correlation 0.3 across markets, which version B then removes, so its bets are more independent than real trends. Item 5 was recorded late, with item 4.
