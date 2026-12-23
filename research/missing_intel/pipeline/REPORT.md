# MI-1 Track B: where MINT's news pipeline loses its value

23 Dec 2026. **Already seen, small sample.** This audits decisions MINT already made (17 Nov - 23 Dec 2026, main `fc86bdc41`). It tests
and tunes no strategy, and nothing here is evidence for a new one. Ranges are 90%, resampling whole news episodes
(one asset, forecasts within 2 hours). Reproduce: `python3 forensics.py` (20 s). Numbers: `results.json`. Rows: `table.csv`.

**After review (../review/REVIEW.md).** Answers 1 and 6 were reworded. **Holdout note:** the campaign exception covers MINT's own Nov-Dec 2026 record. This track also
scored the frozen Bitcoin trend rule and buy-and-hold over 17 Nov - 23 Dec 2026, and its file of MINT's own prices starts 10 Oct. The rule was flat (0.0%), but those
weeks must now be treated as seen. `gates.py:217` uses the right formula with a probability that describes a different event; no decision reads it.

## 1. Answer
1. **Against perfect foresight, most of the gap is direction** (-$35 to -$51 of $71 depending on order). A coin flip would lose $66 at the same
   step, so this shows no direction skill; it does not locate a repairable fault. In the order used here, of the $71.23 per $10,000 forecast that perfect foresight could have made, the direction
   step loses $47.23, exits $14.02, costs $7.02 and detection delay $5.66. What is left is -$2.71 [-7.83, +2.61].
2. **MINT's direction is not distinguishable from a coin flip or from "always down".** Same timing and exits: +0.14% per trade over a
   coin flip [-0.06, +0.34]; -0.01% against always down [-0.11, +0.09].
3. **The four trial portfolios lost $750.91 on 38 trades [-1,309, -148], but that is 19 events and 16 episodes.** $171.64 was cost.
   On the same events they did 0.74% per trade worse than random entries [-1.47, -0.17] and the same as random selectors (-0.01%, [-0.27, +0.30]).
4. **Learning has changed no decision.** UB and UG have scored 26 forecasts and traded none.
5. **UB's only weight that could trigger a trade was learned from later information** (bug 1). With the facts known at the time it vanishes.
6. **MINT deleted 125 of its 471 live forecasts (27%)** when it merged headlines. Half (63) pointed the opposite way to the forecast that was kept, and
   74 were made more than a day apart from it. They were separate forecasts and should have been kept; 109 had been alerted and 4 traded.

## 2. Sample
| | Bitcoin | Gold | All |
|---|---|---|---|
| Live forecasts scored (14 more pending) | 163 | 294 | 457 |
| Episodes, 2-hour rule | 103 | 124 | 227 |
| Forecast windows that do not overlap | 24 | 20 | **44** |
| Share saying "down" | 88% | 61% | 71% |

Windows overlap heavily, so the 2-hour rule overstates independence. By asset-week there are 12 clusters. The headline ranges barely
change (net -0.02% [-0.28, +0.27]; over a coin flip +0.14% [-0.14, +0.45]).

Every forecast gets the gate journal's standard trade: MINT's side, target = forecast size, stop = max(forecast, one swing), 0.18% cost.
Deleted forecasts are absent from the journal, so they are replayed on MINT's own 5-minute/hourly prices. On rows with both, that replay
matches the journal (correlation 0.89; it reads 0.07% high per trade).

## 3. Loss by stage
**Order used:** delay, direction, exits, cost. Another order gives other splits; the stages are not additive causes. The ceiling is hindsight.

| Stage | Counterfactual | All 457 forecasts: change, % per trade | Dollars per $10,000 forecast | 38 real A-D trades, total $ |
|---|---|---|---|---|
| Ceiling | Enter at publication, true direction, hold to window end, free | 2.30 | +71.23 | +1,775 |
| News to detection | Enter at the decision instead | -0.11 [-0.18, -0.03] | -5.66 | -110 [-561, +357] |
| Interpretation and prediction | MINT's direction instead of the true one | **-1.47 [-1.87, -1.14]** | **-47.23** | **-1,997 [-2,820, -1,187]** |
| Size, target, stop | MINT's exits instead of holding | -0.56 [-0.92, -0.24] | -14.02 | -248 [-912, +394] |
| Execution | Real costs | -0.18 | -7.02 | -172 [-214, -137] |
| **Net** | | **-0.02 [-0.23, +0.19]** | **-2.71** | **-751** |

The exit loss comes from the November crash, when targets cut off large falls. Before 9 Dec, net was +0.18% per forecast [-0.07, +0.43];
from 9 Dec, when paper trading began, it was -0.41% [-0.82, -0.01].

**One change at a time**, everything else as it was (forecasts skipped earn 0):

| Counterfactual | All forecasts, change % per forecast | A-D, change $ |
|---|---|---|
| Zero cost | +0.18 | +172 [+137, +214] |
| Publication price, same exit | +0.05 [-0.05, +0.14] | +44 [-409, +527] |
| Perfect direction, same exits | +1.27 [+1.00, +1.58] | +2,072 [+1,476, +2,757] |
| Perfect size, MINT's direction | +0.63 [+0.31, +1.00] | +151 [-378, +612] |
| Trade only if EV > 0 at a calibrated probability | -0.03 [-0.13, +0.07] | +580 [+42, +1,091] |
| Trade only if EV > 0 at MINT's stated probability | +0.05 [-0.10, +0.20] | +835 [+375, +1,289] |
| Without repeated news | -0.00 [-0.11, +0.10] | -145 [-497, +149] |
| Without repeats and non-events | +0.04 [-0.12, +0.20] | not computed |
| Random direction, same timing and exits | -0.14 [-0.34, +0.06] | +460 [+18, +975] (portfolio F) |

- **The two EV gates are not findings.** They help A-D mostly by trading less while everything lost, and do nothing over all forecasts.
- "Calibrated" = the running hit rate known at that time, per asset, shrunk to 50%.

### What each stage looks like
- **Detection.** Median age at decision: Bitcoin 8 minutes, gold 91. Median share of the move already done: Bitcoin 5%, gold 22%, nearly all
  before detection; detection to forecast takes 15 seconds.
- **New or repeated.** 209 of 457 were repeats (reader or auditor labels, or MINT's own later merge). Repeats earned 0.00%, new items -0.02%.
- **Interpretation.** Better reading did not pay here. Where MINT's direction matched the labelled sign (137), the window direction was right
  58% of the time; where it contradicted the sign (34), 59%. In 158 cases the news had no direction and MINT was forced to call one (55%).
- **Size.** Bitcoin: 2.50% stated against 2.41% realised (medians). Gold: 1.06% against 0.52%, so gold targets are about twice too far.
- **Decision.** Since 9 Dec, forecasts the filter accepted averaged -0.67%, rejected ones -0.30%. A was blocked from 26 of 42 entries because it already
  held the asset; those would have averaged -1.00%, so the block did not cost money.

### Same period, conventional (descriptive only)
| | 17 Nov - 23 Dec | 9 - 23 Dec |
|---|---|---|
| Bitcoin 30-day momentum, sized as in u3.py | 0.0% (flat every day) | 0.0% |
| Hold Bitcoin / hold gold | -27.6% / -7.4% | -3.4% / -4.9% |
| MINT A / B / C / D (equity now) | | -2.4% / -2.9% / -0.7% / -1.2% |
| Live buy-and-hold 50/50 (G) | | -4.4% |

Gold SMA50>SMA200 is **not computed**: MINT's own record starts 10 Oct and rule 3 bars other prices. The SH shadow log has that rule flat on 22 Dec.

## 4. Calibration
| Direction right | Stated | Happened | Brier | Base-rate Brier | Skill | AUC |
|---|---|---|---|---|---|---|
| Window end, all | 55.4% | 54.9% | 0.264 | 0.248 | -0.067 [-0.112, -0.035] | 0.444 [0.391, 0.495] |
| Window end, Bitcoin | 58.1% | 57.7% | 0.259 | 0.244 | -0.059 [-0.141, +0.002] | 0.473 [0.385, 0.563] |
| Window end, Gold | 54.0% | 53.4% | 0.267 | 0.249 | -0.075 [-0.130, -0.040] | 0.417 [0.353, 0.478] |
| 24 hours, all | 55.5% | 50.1% | 0.269 | 0.250 | -0.076 [-0.136, -0.032] | 0.451 [0.389, 0.519] |

| Stated band | n | Right at window end | Target hit first |
|---|---|---|---|
| under 50% | 131 | 57% | 32% |
| 50-55% | 78 | 67% | 46% |
| 55-60% | 105 | 55% | 34% |
| 60-65% | 74 | 38% | 42% |
| 65-70% | 23 | 57% | 52% |
| 70% and over | 46 | 54% | 63% |

The average is right; the ranking is useless or slightly backwards. One exception: the probability does rank "target hit first" for Bitcoin
(AUC 0.67 [0.59, 0.74]). It is one of 12 cells looked at, mostly from the crash, so it is a lead and no more.

## 5. Learning
- **Path:** journal -> `unified_learn.step` -> `learning.json` candidates -> validation -> a person adds the id to `approved`. Today both
  `learning.json` files are empty, `approved` is empty and `auto_adopt` is false. **Decisions changed by learning: 0.**
- **The initial models cannot trade in practice.** Both start at -0.18%. UB needs about 4 sources (465 of 471 forecasts had 1 when made). UG
  needs a prior move of 10.5 times the forecast, the wrong way. Best live expected value: UB -0.21%, UG -0.16%.
- **Timing.** First candidate 17 Jan 2027. At current rates (Bitcoin 2.6-2.9 episodes a day, gold 3.0-3.1) the earliest verdicts are 30 Jan - 2 Feb
  (Bitcoin) and 26-28 Jan (gold), plus approval.
- **The test is weak at that size.** With a true +0.5% edge on every trade, a Bitcoin candidate passes 23% of the time (15% if it trades a
  quarter of forecasts). 80% power needs about 338 Bitcoin episodes, roughly 4 months. Gold is quieter: 85%, with 80% power at about 29 episodes.
- **It cannot learn to stop.** Validation needs the candidate's own value above zero (`unified_learn.py:314`), so a "never trade" candidate
  (value exactly 0) is always rejected, even when the model in use loses money. Confirmed by running `validate`.

## 6. Check geometry
| | A | B | C | D | U |
|---|---|---|---|---|---|
| Trades / episodes | 15 / 14 | 9 / 9 | 3 / 3 | 11 / 10 | 4 / 3 |
| Mean target / stop, % | 2.73 / 4.32 | 1.48 / 4.72 | 0.76 / 3.81 | 1.33 / 4.30 | 1.46 / 2.90 |
| Hit rate needed (target or stop, with costs) | 62.8% | 77.7% | 83.0% | 77.8% | 68.3% |
| Hit rate needed at the payoffs that occurred | 56.3% | 68.7% | 87.6% | 67.9% | 91.8% |
| Hit rate achieved | 40.0% | 33.3% | 66.7% | 54.5% | 50.0% |
| Net $ | -266.94 | -293.95 | -67.49 | -122.53 | -185.92 |

- **Yes, the live decision leaves out payoff asymmetry.** A-D have no expected value at all: they check probability >= 55% and size >= 3x cost
  (`config.json`, `strategies.py`). At MINT's own stated probability, 28 of 38 trades had negative expected value when opened.
- UB and UG predict net profit from outcomes that include the geometry, but the target-to-stop ratio is not an input and its nearest proxy
  (`forecast_vs_noise`) has weight 0. So the asymmetry enters only on average.
- The journal computes the correct value (`gates.py:217`, `ex_ante_ev_pct`), but no decision reads it.
- B is worst by design: it waits for part of the move, which shrinks the target, and keeps the full-window stop.
- Geometry raises the bar; it does not create the loss. At a coin flip the same exits earn +0.02% before costs.

## 7. Bugs and stale paths (main `fc86bdc41`)
1. **The learner trains on information from after the forecast.** `gates.py:208` counts every source on the event when the record is written, not
   when the forecast was made; live scoring counts only earlier ones (`signals.py`, `orgs`). `supervisor.py:422-423` also moves `earliest_report`
   back, which changes news age and "move already done" (`gates.py:162`). Affected: 75 source counts and 17 report times of 339.
   *Reproduction:* `fit_asset` on the builder's rows returns UB's exact weights (sources +0.0742, move done -0.0102). With decision-time facts the
   sources weight is 0, and UB's would-be trades fall from 7 of 147 to 0.
2. **Forecasts are deleted after the fact.** `supervisor.py:332-378` (`tidy_memory`) merges and removes events a median 6.5 hours after the
   forecast. 122 of the 125 never reach the journal that says it holds "EVERY MINT forecast". They were 49% "up"; the survivors are 23%. They did not
   flatter the site score (61.3% deleted, 58.5% surviving). They did cause duplicate alerts, and five trades on 4 events now lack a source record.
3. **The site score drifts as prices age out.** `forecast.py:212-214` re-judges every event against a 30-day price file, so older verdicts become
   `no_price`: 46 live forecasts so far (38 on 21 Dec). Those that dropped out scored 75.7%, so the score falls without any new forecast being
   wrong: on full prices the surviving live forecasts score 58.5%, and those still judged 55.5%. The site function returns 53.0% today.
4. **Alert and trade can disagree.** A second AI call writes the alert's own direction (`decision.py:456` uses it only when the first is unclear).
   In 27 of 171 surviving alerts it is the opposite of the traded forecast, on 4 traded events.
5. **Reaction is measured from a price after the news.** For news over 6 hours old, `marketdata.py:108` falls back to hourly candles and `price_at`
   (`:34`) returns that hour's close, up to 60 minutes later. Example BTC-20261216-05: engine +5.19%, from publication +4.35%, from the hour's close
   +5.25%. It feeds D's selector and C's fade. I found no decision it flipped.
6. **Documentation mismatch.** `research/split/REPORT.md:26` says a learning proposal every 14 days; the code says 28 (`unified_learn.py:37`).

## 8. Earlier audits, re-checked
- Trade audit (18 Dec): all four portfolio totals and counts reproduce exactly (29 trades, -$252.7).
- R2 study (20 Dec): reproduces on the same rows (+0.40% Bitcoin, -0.11% gold). With three more days Bitcoin is +0.04% [-0.53, +0.57].
- Intelligence audit (21 Dec): surviving forecasts still look the same (55.1% right at 24 hours, AUC 0.471). **With the deleted ones it is 50.1%.**

## 9. Limits
- 44 non-overlapping windows, one falling market. The real-trade results rest on 16 episodes.
- Portfolios A-D share events, so their totals are one result seen four ways, not four.
- Labels come from the V2 reader and auditors (same model family). 128 scored forecasts have no usable sign label, mostly deleted ones.
- Hourly prices before 5 Dec blur moves shorter than an hour, so the pre-December detection share is approximate.
- Opposite-side and perfect-size results are replays on coarser prices, not recorded fills.
- Open positions (A, B and D are each short gold) are excluded from trade totals and included in equity.

Files: `forensics.py`, `table.csv` (471 forecasts, 42 trades), `results.json`, `extract_removed.py`, `inputs/`.
