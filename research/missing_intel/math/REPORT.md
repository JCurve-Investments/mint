# Track A: is an expected-value formula wrong in MINT, and does fixing it pay?

23 Dec 2026. Paper only. Development data, 2020-01..2025-06, already heavily seen: every result is HISTORICAL. Rules were
pushed before any outcome (PREREG.md, commit 0dc2343). Numbers: results.json, out/*.json. Rerun: ev_rule.py, checks.py,
check_hybrid.py, intraday_check.py (the last needs 1h Binance Vision zips in /tmp/mi1/math/bv).

**After review (../review/REVIEW.md).** Answer 3 was reworded. The analysis code `ev_rule.py` was not in the pre-registration commit and was saved again seconds
after its first output appeared; what changed was not recorded. The reviewer's separate code reproduces A1-A4. Base rule C was chosen on this same period, which flatters it.

## Answer
1. **The formula is wrong.** (2p-1)·E|r| leaves out 2p(1-p)(W-L). At 21 sessions it gives +2.0% for a Bitcoin trend trade when
   the true average is +5.8%; for gold, +0.6% against +1.5%.
2. **It has never moved money in the exact written form.** It ran in one reporting line and in a branch of u3.py that is switched
   off. Its relative, "keep the trade if p >= 0.5", did decide trades in U3-ML and does decide them in the SH-2 shadow.
3. **Fixing it did not help.** The corrected formula does not help because its probability is worse than the past win rate. With the past win rate it
   simply reproduces the base rule. 0 of 4 tests pass and all four point estimates are negative.
4. **Bitcoin: the corrected rule collapses to the plain trend rule** (keeps 96.2% of its days). It adds no intelligence.
5. **The deeper fault is p itself.** It predicts worse than simply using the past win rate. No payoff formula can rescue it.

## The four registered tests (alpha per year of the difference, on buy-and-hold; one-sided raw p)
| Test | Alpha, 90% range | p | Costs x2 | Smallest detectable |
|---|---|---|---|---|
| A1 BTC corrected - U3-ML | -3.8% [-11.6, +4.0] | 0.81 | -2.7% | 11.9% |
| A2 BTC corrected - base C | -1.1% [-4.0, +1.1] | 0.75 | -1.0% | 3.9% |
| A3 gold corrected - U3-ML | -1.9% [-5.4, +1.5] | 0.82 | -0.8% | 5.2% |
| A4 gold corrected - base C | -4.2% [-7.6, -0.4] | 0.97 | -5.5% | 5.5% |

| Total return / Sharpe / max drawdown | BTC | Gold |
|---|---|---|
| Base rule C | +573% / 1.33 / -37% | +48% / 0.72 / -16% |
| U3-ML, p >= 0.5 (reproduces the published figures) | +617% / 1.43 / -32% | +13% / 0.35 / -16% |
| **Corrected** | +516% / 1.28 / -37% | +10% / 0.24 / -24% |
| Buy and hold | +845% / 0.97 / -78% | +64% / 0.62 / -30% |
| Hold at the corrected rule's exposure | +217% / 0.97 / -42% | +25% / 0.62 / -13% |

The sample can only see large effects, so "no benefit shown" is not "proved harmful", except that gold is clearly not helped.
Sensitivities (volatility-scaled payoffs, 3-year window, medians, funding in the cost, ridge regression): none beats C or U3-ML
on either asset with a range above zero. The frozen variant beats C on BTC by +2.7% [-2.1, +8.2]: not registered, not a lead.

## Does the example mix units? Yes
44% / +10.4% / -3.3% are per EPISODE (80 BTC episodes, median length 4 days, range 1-126) and are already scaled by position size.
The model's p is about a fixed 21 sessions at full size. Correct arithmetic in the example: +2.68% per episode, break-even p 24.3%;
the shortcut would say -0.80%. In the model's own units (scored base-on days):
| 21 sessions | Win rate | W | L | Average | Break-even p after cost |
|---|---|---|---|---|---|
| BTC (1,134 overlapping days, about 54 independent) | 58.2% | 15.7% | 8.0% | +5.78% | 34.5% (known-at-the-time estimates: 32.7-35.4%) |
| Gold (987, about 47) | 58.2% | 4.3% | 2.2% | +1.54% | 38.1% (39.5-46.2%) |
So 0.5 was too strict, as suspected, but the win rate at this horizon is 58%, not 44%.

## What changed, day by day (full lists: out/changed_days_<asset>_vs_<reference>.csv)
| Against | Days | Episodes (winning) | Direction | Next-day return x size | Net in the simulator |
|---|---|---|---|---|---|
| BTC U3-ML | 100 | 18 (7) | all re-entered | -10.8% | -13.2% |
| BTC base C | 44 | 2 (0) | all dropped | -12.2% | -9.3% |
| Gold U3-ML | 340 | 83 (40) | all re-entered | +3.2% | -1.5% (extra funding 5.4%, trading cost 2.9% lower) |
| Gold base C | 233 | 40 (14) | all dropped | -26.6% | -30.0% |
Percentages are sums over 5.5 years, not per year. The simulator holds a different position on more days than the target changes
because of the 0.1 no-trade band. BTC: 6-8 Nov 2022 (FTX) alone cost 12.5 points of the re-entries, so A1 hangs on one event: without it the re-entries sum to +1.7%.
The BTC gap to C is one 43-day exit, 12 Apr-24 May 2020 (-11.0), plus one day in Jan 2023.

## Why the right formula does not help
p loses to the past win rate on Brier score: BTC -0.024 [90% -0.047, -0.004], gold -0.023 [-0.035, -0.012]. Its correlation with
the 21-session return is -0.06 (BTC) and -0.16 (gold). BTC trades with p < 0.35 won 85% of the time (47 days, mostly spring 2020);
gold trades with p > 0.65 won 37%. U3-ML's better BTC headline therefore came from which days it happened to skip, not from skill.

## Where each formula lives
Worktree paths under research/, main paths marked M (commit fc86bdc). "R" = report only.
| File:line | Role | Probability / horizon / units | Costs | Verdict |
|---|---|---|---|---|
| hybrid/ARCHITECTURE.md:41 | design text | calibrated p, holding period | subtracted once | **Wrong formula**, never built |
| hybrid/quant/intraday.py:108 | R | walk-forward p(up), 4-24h, fraction | 0.18% as hurdle and in P&L (correct, not double) | **Wrong formula**, small here |
| v3/unified/u3.py:164-166 | selection | p_up over h | 2(fee+slip) | Same shortcut. **Never ran**: components.json has direction pass=false |
| v3/unified/u3.py:240, 270 | selection | p(21-session return > c), then p >= 0.5 | c in label; funding and volatility slippage missing | **Payoffs ignored; live in results** |
| v3/shadow/shadow.py:296-297 | selection | same | same | **Same flaw, live shadow** |
| hybrid/engine/hybrid.py:242-270 | selection | mean 5-session return, not p | c on entry; funding missing | Correct form |
| timemachine/engine.py:97-98, 116, 141, 217 | forecast, size, learning | score, not p; 20 sessions | full cost in validation | Correct; t-stats allow for overlap |
| timemachine/sim.py:131-148 | accounting | daily | fee, slip, vol slip, funding once each | Correct |
| v2/p1/shock.py:111, v2/p2/phase2.py | R, size | signed 5-session return; vol target | 0.18% once | Correct |
| stage1/backtest.py:227, 255 | selection | p > 0.5 + margin, margin picked on past net return | in the net | Payoff-blind, tuned on money; ended as no-trade evidence |
| hybrid/quant/daily.py:190 | size | (1-p_crash)/(1-average) | none | Heuristic, not an expected value; failed its test |
| timemachine/study.py carry_btc; hybrid/carry/carry2.py:128-130 (branch ee9zkn) | selection | yield, no p | 60 days of yield vs 1.08% round trip | Coherent; assumes the yield lasts 60 days |
| M forecast.py:133-140 | forecast | average of past-event share and lens scores of 0.25/0.5/0.75 | none | **A score called a probability** |
| M forecast.py:113-121 | forecast | size from events that agreed only | none | W given a win, shown as "expected move" |
| M forecast.py:298-331 | R | hit + partial / decided | none | **Flattering scale** (below) |
| M paper/signals.py:66, strategies.py:37, selector.py:31 | selection | p floor 0.55; target >= 3x cost, separately | hurdle only | **p and payoff never combined** (below) |
| M paper/engine.py:312, unified.py:142, :258 | size | stop distance; p not used | fee buffer | Coherent. The 50% cap binds whenever the stop is under 2%, so real risk is under the stated 1% |
| M paper/unified_learn.py:68-81, 272-280 | forecast, selection | mean net % of the standard trade | 0.18% in the target | Correct form |
| M paper/gates.py:217 | R | p x target - (1-p) x stop - 0.18 | once | Right formula, wrong p; ignores time exits |
| M paper/evaluate.py:56, 136, 226 | R | HIT vs MISS | see below | Two small faults |
| M paper/forecast_quality.py:52-78 | R | hit rate vs shuffled directions | none | Correct; says nothing about money |
| M paper/btc_forward.py:106, 360, 508-520 | size, selection, R | none | real fees | Correct. Carry's 5%/yr entry needs about 79 days to repay a 1.08% round trip |

## Other errors, ranked by money effect
Items 7 and 10 were found by reading the code; every other item has a check in checks.py or check_hybrid.py.
**Confirmed bugs or mistakes**
1. *Meta-label p has no skill* and is used anyway (above). Money: gold U3-ML earned about 5.2%/yr less than C (simple average). First fits rest on 417
   overlapping rows, about 19 independent ones, and the ridge penalty treats them as 417.
2. *Paper floors admit trades that lose even if MINT's p is right.* Stop >= target, so break-even is at least 0.5 + cost/(2 x target).
   At the 3x-cost hurdle that is 66.7%. The 0.55 floor there means -0.126% per trade; 0.65 means -0.018%. p = 0.55 needs a target of
   10x cost. Found by arithmetic; I did not read live outcomes (Track B's job).
3. *p and the payoff describe different events.* p is about MINT's HIT (half the forecast move, held 2 hours); the trade needs the full
   move before the stop. With no edge, a target of one window-sigma is reached 30% of the time, stopped 31%, timed out 39%. So
   gates.py:217 cannot be read as money.
4. *Skill gate opens on noise.* hybrid.py:232 treats 250 overlapping 5-session labels as independent. With no skill it opens 20% of the
   time, not 5%. Actual opening was 2.5-19%, i.e. no more than noise.
5. *Funding is missing from the label and hurdle.* BTC 0.58% per 21 sessions against c = 0.16%; gold 0.42% against 0.24%. Flips
   1.2% and 4.8% of labels. The P&L does charge it.
6. *Accuracy counts PARTIAL as right.* On pure coin-flip prices main's judge scores 58%, not 50%. The page's "lazy guess" is judged the
   same way, so the comparison is fair; the headline number is not.
7. *Fade trades filed under the wrong p* (evaluate.py:226): portfolio C bets against the forecast but carries the forecast's p.
8. *Look-ahead in the gold drawdown brake* (hybrid.py:249): uses a return not known for one more session. Effect so far: zero days,
   zero return, because the brake never fired differently. Must be fixed before forward use.
9. *REGIME prior not converted* (hybrid.py:204, sd/sd = 1). Gold +51.1% becomes +50.9%.
10. *evaluate.py:56* adds slippage to costs but divides by a gross figure that already has slippage taken out. Report only.

**Design choices, not bugs**
- The label is a 21-session hold; the trade ends when the trend flips (BTC: before 21 sessions on 51% of days). They agree in sign 77% (BTC)
  and 75% (gold) of the time.
- Threshold-then-hold: p is re-decided daily with a full round-trip hurdle. On gold this churns: costs 1.7%/yr against 0.4% for C.
- Fixed weights imply free daily rebalancing: 0.07%/yr (BTC), 0.03%/yr (gold).
- "Alpha" and diagnostics are arithmetic sums: C on BTC is 38.9%/yr arithmetic, 41.5% compound. Label them.

**Checked and fine:** annualisation (gold Sharpe 0.719 on the calendar panel, 0.720 per session); no cost counted twice in P&L; label timing in
u3.py and shadow.py uses only known outcomes.

## Intraday line
Rebuilt from hourly Binance bars and the published probabilities: 806 / 940 / 820 trades against the published 805 / 940 / 820 (4/8/12h);
daily 508 against 498 (different warm-up).
| Horizon | Shortcut: trades, net per trade | Corrected | Added trades earned |
|---|---|---|---|
| 4h | 806, +6.8 bp [-3.3, +16.1] | 1,271, +3.0 bp [-3.7, +10.1] | 477 at -5.9 bp |
| 8h | 940, -10.2 bp | 1,447, -12.8 bp | 509 at -18.2 bp |
| 12h | 820, -24.6 bp | 1,405, -16.4 bp | 591 at -6.6 bp |
| 24h | 508, +25.0 bp [-5.8, +43.4] | 1,195, +3.5 bp [-11.0, +20.7] | 705 at -13.6 bp |
Up and down moves are nearly equal in size here (ratio 1.04-1.17), so the correction mainly adds a small long tilt, and the added trades
lose at every horizon. No conclusion drawn from this line changes. Every changed row is in out/intraday_changed_*.csv.

## SH-2
**Affected.** It uses p >= 0.5 for both its frozen and learning versions, so it will skip Bitcoin trend trades with p between roughly 0.34 and
0.50 that its own payoffs say are worth taking. In U3-ML's walk-forward history (a close relative, not SH-2's own frozen model) that was 100 of 1,143 trend days (8.7%). I changed nothing: it
is hash-locked, and its log holds no decisions yet in this branch. The correction did not earn money historically, so there is no case
for restarting it. SH-2 remains a fair test of the rule as written, not of expected value.

## Recommendation
Correct the formula in ARCHITECTURE.md and treat p >= 0.5 as a named flaw. Do not adopt the corrected rule. Any future filter should first
show that p beats the past win rate; without that, the payoff formula only decides how closely the filter copies the base rule.
