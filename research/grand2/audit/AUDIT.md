# Audit of Round I (GRAND-1), 24 December 2026
**Verdict.** The numbers are honest: every headline I recomputed matches. The coverage is not complete. Of 26 items in the brief, 14 were done in depth (3 of them in earlier studies), 8 shallowly and 4 not in Round I. "No high-value test left" (`grand/STATE.json`) is wrong: it covers forecasting daily prices only. Income from *supplying* something (cash in a forced sale, the other side of an overpaid bet) was hardly looked at.

## Numbers checked
| Headline | Stored | Mine | Source |
|---|---|---|---|
| MINT 2020 to Jun 2025 | 24.8 / 12.6 | 24.9 / 12.6 from the review's series; 25.0 / 12.0 by rerunning the engine | `run/review2/first.csv`, `dd.py` |
| 60% MINT + T-bills | 15.7 / 7.0 | 15.75 / 6.96 | same |
| Candidate, exchange | 19.2 / 5.5 | 19.55 / 5.48 (first build; the 100% money cap brings it to 19.2) | same |
| Candidate, US futures | 16.1 / 5.3 | 16.13 / 5.26, reran the reviewer's script | `run/review2/regmix.py` |
| G1 before margin | +2.24, +1.34 since 2022 | +2.24, +1.34 | `run/g1/BTC_usd_spot.csv` |
| Sharpe needed, fall below 1, 3, 5% | 7.9, 4.3, 3.2 | falls of .99, 2.9, 4.95% at those Sharpes, own simulation | - |

## Line by line
Folders are under `research/grand` unless a study name is given (then the project notes or `MINT_idea_ledger.xlsx`).

| Item | Verdict | Where, and what is missing |
|---|---|---|
| **0** Return and fall needed | Depth | `frontier.py` need(), rebuilt in `review/`. Fault 1 below |
| 0 Oracles: direction, bad trades | Depth, Bitcoin only | `frontier.json` oracle; accuracy corrected by review. Gold had none: skipping its falling months gives 28.5% (mine) |
| 0 Oracle: volatility | Depth | 25.8%: worth under 1 point |
| 0 Oracles: execution, regimes | Shallow | "No costs" and "falling months" only; no fill, delay or regime-reader curve |
| 0 Data needed | Shallow | Years to prove a clue (`learn/`); no list of missing data by value |
| **1** Expectations, surprise | Not done, found | `news/REPORT.md` "not tested"; now with the releases team. Older: S5, S6, BACKFILL |
| 1 Persistence | Depth | Leak map 1 min to 24 h, `news/results.json`; 5 days elsewhere (S6-H1) |
| 1 Second-order effects, transmission | Elsewhere, shallow | V2-D1 to D4; Round I has no line of code on either |
| 1 Event interactions | Not done | HYB-1 left a lead on gold (+3.8, uncorrected); not in the 338, never followed |
| 1 News for entry | Depth | N2, N3, reader accuracy; reviewed |
| 1 News for exit, duration, execution | Not done in Round I | Only volatility (`t3.py`). Exit: warnings, V2-JUMPCUT elsewhere, all negative |
| **2** Exact split of the falls | Depth, elsewhere | `dd/phase1/episodes.json`: false starts, failures, give-back, funding, costs, shock days, both-down days |
| 2 Feedback control, dynamic risk budgets | Shallow | No code in Round I. DRAWDOWN-1 tested brakes and cuts, no controller; now with the feasibility team |
| 2 Limited-risk protection | Depth, elsewhere | Put spread, collar, crash exit: harmful |
| 2 200-day rule | Depth | TRACK-3, `review2/` |
| **3** Complementary trend | Depth | `mix.json`; adds nothing since 2020 |
| 3 Non-directional income, relative value | Shallow | Only funding and its US version. Daily closes, legs opened at any price |
| 3 12-month returns, share above 30%, periods up | Depth | `frontier.json` roll. Mine since 2020: MINT 46% of 12-month windows at 30% or more, 18% negative; candidate 32% and 6% |
| 3 Without the best winners | Depth | `review2/`: MINT 4.9% without its best 5 trades |
| **4** Direction, net return, profitability, upside/downside, continuation | Depth, on price inputs | `learn/targets.py`, but on other markets; not on Bitcoin and gold |
| 4 Duration, confidence-adjusted | Not done in Round I | Partly INTEL-1, MI1-E |
| 4 Online, Bayesian, ensembles, abstention, dead signals | Depth | `learn/adapt.py`, `worlds.py`; the detector never fired on real data |
| 4 Regime, reinforcement, meta-learning | Elsewhere, shallow | TM-BANDIT, clone studies. More learners cannot create information |
| 4 Clone worlds | Depth | `learn/worlds.py`, clone studies |
| **5** Forward tests | Shallow, honest | 8 faults found, none repaired (waits for AP); code not rerun; FWD-BRK and FWD-RISK not audited |
| **6** Integration | Shallow | One fixed mix and one yearly rule; every part had been seen |

## Faults
1. **"Sharpe near 8" is a coin flip.** It is set on the *middle* history (`frontier.py`, median). At 7.9 only 49% of 5.5-year histories stay under 1%; 90% needs about 9. The true hurdle is higher than reported.
2. **A finding was left out of the report.** Sizes chosen each January to respect a limit broke it in all six cases at 3, 5 and 10%: 3.2/4.1, 5.9/6.4, 11.2/11.2 (`frontier_yearly_choice`). A limit met in the past does not hold in the next year.
3. `REPORT_GRAND1.md` says "always quote `candidate.json`", then that it reads up to .5 too high.
4. The cost of an exchange failure (G2) had no reviewer (`LEDGER.csv`: "None"), nor did the yearly choice, the chance table or the adaptive learner (`review/REVIEW.md`, "Not checked").
5. Root causes named, no remedy tested: MINT's own exchange risk (only the reserve was moved out); why funding fell ("likely, not proven"); giving profit back (83 of 160 points lost): only skipping trades was priced, not leaving them.
6. Give-back can be closed by arithmetic. A reader of the next ten days' falls needs 60% right to match MINT's reward for risk and 65% to add .3 (`code/size3.py`). The best price link found, .025, is about 51%.

**My own slip.** One Kalshi history query had no date limit; that address returns the newest contracts first. It printed one Bitcoin settlement value of 7 November 2026, inside the locked period. It was not used. Ask that address only by event names dated before July 2025, and give no series name alone.

## Gaps, best first
Coin sizing is rough: 20 to 21 famous coins, 8 chosen months of 2021 and 2022, seen data: clues, not results. "Points" are a year on the whole account.

**1. Deep resting orders in forced selling, 100 contracts.** *Mechanism:* margin calls sell at any price; whoever waits is paid. *Missed:* earlier tests bought hours later or daily; the intraday team's orders stop at .5% and exclude new coins. *Seen:* orders 5% under the last 5-minute close, filled only when crossed, out after 1 hour, Bitcoin hedge, .25% costs: 714 fills on 95 days, +.94% a fill day (.33). 2021 +1.30 (.42), 2022 +.24 (.54); 2022 is below zero without its best 5 days, and single fills lose up to 74% (LUNA). *Test:* depths of 3, 5 and 8%, dead coins kept, 1-minute bars, hedge from the fill minute, at most .5% of the account a coin and 5% together; design 2020 to 2022, choose 2023, one look after. Compare with random fill times. *Data:* Binance files. *Size:* 1% a fill made 8.7% in the 8 sample months; half size, half the effect, ordinary months: 1 to 3 points. *Chance* 20%. *Effort* 1 day. *Not a repeat:* MI1-LEAD-FALLS entered 4 hours later, COIN-LOSERS a day later.

**2. Prediction markets as a source of income.** *Mechanism:* small bettors overpay for long shots; loss is limited to the stake; weather, cities and hours are nearly independent bets. *Missed:* Kalshi was used only as a forecast of US releases. *Test:* (a) price against outcome by price band, daily weather and other daily series, selling long shots at the recorded bid; (b) sets of brackets whose bids add to more than 1 after fees; (c) hourly Bitcoin contracts against a fair value from Binance minutes. Split by date; errors by event day. *Data:* confirmed: settled contracts by event name, hourly bid and ask. New York temperature on 14 Mar 2025 traded 25,000 to 47,000 contracts in three brackets; the hourly Bitcoin contract I read showed 5 against 12 cents, probably too wide. Very slow: strict request limits. *Size:* 5 bets a day at 1% each, .1 to .4 cents left after a .33 cent fee at 5 cents: 5 x 1% x .1 to .4% x 365 = 2 to 7 points; shrunk 1 to 3. *Chance* 20%; AP's access is unknown. *Effort* 1 to 2 days, mostly waiting.

**3. MINT itself without a crypto exchange.** *Mechanism:* a failure takes everything held there; margin only cuts the cost from .8 to .16 points a year at a 1% yearly chance. *Missed:* only the reserve was moved. *Test:* rebuild MINT with coins in own custody or a US fund (.25% fee, New York hours; before 2024 the 16:00 price) and the hedge in CME futures; measure what fewer trading hours cost. *Size:* +.6 less about .1 to .3 = +.3 to +.5, and the chance of a fall above 25% in ten years drops from 12 to 4%. *Chance* 60%. *Effort* half a day. *Not a repeat:* a venue change, no forecast.

**4. When to open and close the reserve's two legs.** *Mechanism:* the contract's premium over the coin swings within minutes and returns. *Missed:* daily closes only; the 30-coin book pays 2.6% a year in costs (23 turns). *Seen:* the gap to a good moment in the day is .05% (middle), .07 to .08% (average) a leg. Bursts above 1% leave +.31% (.08) a day in 2021, +.10 (.20) in 2022, after .34% costs. *Test:* for each open or close wait up to 24 hours for a premium mark set from the past week, spot and contract minutes together. *Size:* 23 changes x .05% x .75 x .4 = .35, half of it reachable: +.2; bursts +.2 to +.5. *Chance* 35%. *Effort* 1 day. *Not a repeat:* gaps between exchanges and funding levels were the old tests.

**5. Closed-end funds bought at an unusual discount, their assets sold.** *Mechanism:* forced and impatient holders sell below value; the gap narrows. *Missed:* GBTC-MOOD used premiums to predict the *assets*, not the gap. *Test:* gap against its own year, weekly, about 100 funds, hedge with matching index funds, dead funds noted. *Data:* Yahoo prices and values (used in RESOLVE-153); refused me today for too many requests. *Size:* a Sharpe of .5 at 10 to 20% of MINT's risk: +.3 to +.8. *Chance* 15%. *Effort* 1 day.

**6. Why funding fell.** *Mechanism:* hedged dollar coins and funds hold the same trade. *Test:* monthly funding and CME basis against their size, with Bitcoin's rise removed, in both directions of time. *Data:* stablecoins.llama.fi (answers), CME trader counts on disk. *Size:* no direct gain; decides if a 40% reserve (.5 to 1 point) deserves its place. *Chance of a clear answer* 40%. *Effort* 2 hours.

**7. Gold event interactions.** *Missed:* a lead that got lost. *Test:* the frozen HYB-1 part on silver, miners and foreign-currency gold. *Size:* +3.8 on gold is 1.9 on the account; shrunk +.1 to +.2. *Chance* 5%. *Effort* half a day.

**Looked at and dropped:** holding through extreme funding payments (-.05% (.14) and +.09% (.13) a day); trend-end and duration forecasts (fault 6); token unlocks and delisting notices (no free source I know of; not searched). Interest on dollar coins needs yields.llama.fi, which this network blocks.
