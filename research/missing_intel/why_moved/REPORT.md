# MI-1 Track C: does knowing why a market moved predict what it does next?
23 Dec 2026. Paper research, free data, HISTORICAL (2020-01 to 2025-06 is already seen by the project). Holdout not touched. `PREREG.md` was pushed
(commit 83bf42d) before any post-move return was computed. Numbers: `results.json`, `out/results.json`, `out/attack.json`.

**After review (../review/REVIEW.md).** The answer was reworded. 58 of 78 Bitcoin information moves rest only on Binance EURUSDT, which also carries the USDT premium.
The forced and thin labels were retested on other coins in ../why_moved_panel (0 of 2 pass).

## Answer
**Not shown.** With the labels free data allows, 0 of 7 tests pass. The Bitcoin information label is partly a stablecoin signal, and effects below about half
a normal swing could not be seen. This does not show that causes are irrelevant.
- **Information did not continue.** Moves with an identified information cause continued no more than others: Bitcoin -0.30 [-0.67, +0.05], gold -0.04 [-0.29, +0.18].
- **Forced moves did not reverse.** Bitcoin moves with collapsing open interest behaved like the rest: -0.05 [-0.26, +0.17], n = 160.
- **Low-volume Bitcoin moves did lean towards reversal** (-0.33 [-0.59, -0.07], raw p 0.021, placebo p 0.034, both halves). It fails correction (0.15 across this
  track's 7 tests alone), disappears when the volume cut-off moves, and does not pay after costs.
- **The trading rule lost money on both assets:** Bitcoin -0.43% per trade, gold -0.44% per trade. Both lose before costs too.
- **Regulatory and repeated-news causes were not tested.** They could not be labelled honestly.
- **The sample can only rule out large effects.** Differences smaller than about a third to a half of the original move would not have been seen.

## Registered tests
Units for B1-B3, G1, G2: later signed return in forward standard deviations (positive = continues). 1 unit is about 2.9% for Bitcoin over 24 h and 2.2% for gold
over 5 sessions. The controls are in PREREG.md. Ranges are 90% block bootstrap; p is one-sided and raw.

| Test | Predicted | n (class) | Estimate [90%] | p | Placebo p | Half 1 / half 2 | 3-nearest matched |
|---|---|---|---|---|---|---|---|
| B1 Bitcoin information | + | 422 (69) | -0.30 [-0.67, +0.05] | 0.92 | 0.93 | -0.34 / -0.24 | -0.21 |
| B2 Bitcoin forced | - | 422 (160) | -0.05 [-0.26, +0.17] | 0.37 | 0.36 | -0.08 / +0.02 | -0.05 |
| B3 Bitcoin thin volume | - | 422 (73) | -0.33 [-0.59, -0.07] | **0.021** | 0.034 | -0.46 / -0.21 | -0.35 |
| B4 Bitcoin rule, net per trade | + | 262 | -0.43% [-0.80, -0.01] | 0.96 | 0.66 | -0.54% / -0.34% | |
| G1 Gold information | + | 369 (127) | -0.04 [-0.29, +0.18] | 0.66 | 0.66 | -0.14 / +0.02 | -0.21 |
| G2 Gold heavy volume, no information | - | 369 (123) | +0.14 [-0.13, +0.39] | 0.78 | 0.77 | +0.16 / +0.11 | +0.17 |
| G3 Gold rule, net per trade | + | 250 | -0.44% [-0.73, -0.12] | 0.99 | 0.83 | -0.54% / -0.36% | |

With costs doubled: B4 -0.72%, G3 -0.72%. Before costs: B4 -0.15%, G3 -0.16%.

## Average continuation by cause (no controls)
| Bitcoin, 24 h | n | Units [90%] | Share of the move |
|---|---|---|---|
| Information | 78 | -0.07 [-0.35, +0.18] | -12% |
| Forced | 160 | +0.07 [-0.09, +0.22] | +5% |
| Thin | 75 | -0.07 [-0.26, +0.09] | -18% |
| No identified cause | 208 | +0.17 [-0.04, +0.38] | +13% |
| All | 470 | +0.09 [-0.04, +0.19] | +5% |

| Gold, 5 sessions | n | Units [90%] | Share of the move |
|---|---|---|---|
| Information | 127 | -0.01 [-0.16, +0.17] | -1% |
| Heavy volume, no information | 123 | +0.17 [-0.06, +0.38] | +13% |
| No identified cause | 119 | +0.04 [-0.09, +0.19] | -4% |
| All | 369 | +0.07 [-0.03, +0.16] | +3% |

Every single-class range includes zero. If anything the ordering is the reverse of the theory.

## Attack on B3 (thin volume)
| Check | Result |
|---|---|
| Volume cut-off (log ratio; registered 1.0) | 0.7: -0.09, 0.85: -0.03, 1.15: -0.32, 1.3: -0.39, 1.5: -0.08. **Not stable** |
| Move threshold (registered z 3) | z 2.5: -0.13 (range includes 0), z 3.5: -0.15 (includes 0), z 4: -0.61 (15 moves) |
| Volume as a continuous variable | +0.05 per SD [-0.11, +0.23]: no relation |
| Drop the 5 strongest reversals | -0.20 [-0.47, +0.08] |
| Drop one year at a time | -0.22 to -0.41; without 2021 the range includes 0 |
| Fade thin moves only, after fees and slippage, before funding | +0.17% per trade [-0.40, +0.69]; 2020-22 +0.43%, 2023-25 **-0.05%** |
Verdict: a LEAD at most, and a weak one. A true thinness effect should get stronger with thinner volume; this one does not.

## Delay, horizon, base rule, regimes
- **Entry 1 / 5 / 15 / 60 minutes late:** B2 stays between -0.03 and -0.07, B3 between -0.29 and -0.33, rule B4 between -0.28% and -0.44%. Delay is not what kills it.
- **Horizon:** nothing appears at 1, 4 or 72 hours for B1/B2, or at 1, 3 or 10 sessions for gold. B3 is -0.23, -0.18, -0.33 and -0.39 at 1, 4, 24 and 72 h.
- **Added to the plain trend rule at half size, 2020 to mid-2025:** Bitcoin Sharpe falls from 1.33 to 0.90 (alpha -10.7%/yr [-19.4, -2.2]); gold from 0.74 to 0.31
  (alpha -4.3%/yr [-7.8, -0.8]). Buy-and-hold: 0.97 and 0.61.
- **Years:** the Bitcoin rule was negative in 5 of 6 years. The gold rule was negative in 16 of 21.
- **Regimes:** no class is consistent across volatility terciles. Forced *up* moves continued (+0.40, n = 65) and forced *down* moves reversed (-0.16, n = 95). That is the
  pattern a rising market gives, so it is not evidence about the cause.
- **Gold threshold:** at z 2 the heavy-volume class continues (+0.48 [+0.08, +0.96], n = 102), against the theory. At z 1 and 1.5 it does not. One of many
  secondary numbers; not a finding.

## Why it probably fails
Inferred, not proven:
1. The published effect is for single stocks, mostly small and illiquid, over days to months. Bitcoin and gold are among the most liquid single markets.
2. The information that can be labelled for free (scheduled releases, currency co-movement) is the kind priced within minutes, as Stages 3-6 found.
3. The labels are weak. "Forced" moves had only 1.4x the median liquidations of other large moves. "No identified cause" (208 of 470) surely
   contains real news that the archive did not show in time.

## What was not tested
- **Regulatory and repeated news (Bitcoin).** In a 77-source headline archive, only 24 of 263 moves had the same story in two outlets by the end of the hour, most of them
  unrelated to the move. 10 were regulatory and 14 repeated, and the archive grows about tenfold from 2020 to 2024. The 10 regulatory moves
  averaged +0.48, but all ten dates sit between December 2023 and January 2025, the ETF bull market, and three (July and November 2024, January 2025) drive it. Not usable as evidence.
  170 moves had incomplete page coverage; even full coverage would give roughly 40-60 stories.
- **Gold forced flow and gold news:** no free daily open interest, liquidations or headlines.
- **Equity and yield co-movement for Bitcoin within the hour:** no free intraday history back to 2020.
- **March 2020** is outside B1-B3 (no open-interest history) but inside B4.

## Power
Outcomes were noisier than planned (SD 1.50 for Bitcoin and 1.17 for gold, against 1.0 assumed). Actual smallest detectable effects at p < 0.05: B1 0.55, B2 0.33, B3 0.40,
G1 0.35, G2 0.39; at campaign level 0.81, 0.48, 0.59, 0.52, 0.58.
To detect 0.15 units (about 0.45% on Bitcoin, 0.33% on gold, near break-even after costs) at p < 0.05 needs about **2,000 to 5,600 moves**. Bitcoin gives about 85 a year and gold
about 18, so one asset cannot answer this. It would take a panel of many coins or futures, or a much sharper cause label
(a timestamped newswire, exchange liquidation feeds).

## Checks and deviations
- Bitcoin outcomes recomputed from spot prices in separate code: correlation 0.9998, same class means. No price row after 2025-06-30.
- The placebo mean of B4 and G3 is also negative (costs), so the rules are about as bad as random labels.
- The delayed runs, horizons, regimes, thresholds and attacks are secondary: about 80 extra coefficients, uncorrected.
- The volume-cut-off, outlier, year-drop and fade-only checks on B3 were written after seeing B3. They were used only to attack it.

## Sources
[Savor 2012](https://econpapers.repec.org/RePEc:eee:jfinec:v:106:y:2012:i:3:p:635-659) ·
[Chan 2003](https://econpapers.repec.org/RePEc:eee:jfinec:v:70:y:2003:i:2:p:223-260) ·
[Tetlock 2010](https://econpapers.repec.org/RePEc:oup:rfinst:v:23:y:2010:i:9:p:3520-3557) ([working paper with the 38% figure](https://projects.nber.org/confer/2009/MMf09/Tetlock.pdf)) ·
[Llorente et al. 2002](https://ideas.repec.org/a/oup/rfinst/v15y2002i4p1005-1047.html) ·
[Campbell-Grossman-Wang 1993](https://econpapers.repec.org/RePEc:hrv:faseco:3128710) ·
[Caporale-Plastun, crypto overreactions not exploitable](https://ideas.repec.org/p/ces/ceswps/_6861.html) ·
[Bitcoin market impact decays](https://arxiv.org/abs/1412.4503). Abstracts only were read, not full papers.
Data: [Binance Vision](https://data.binance.vision), Yahoo Finance daily, repo release calendars,
[CoinDesk Data archive on Hugging Face](https://huggingface.co/datasets/maryamfakhari/crypto-news-coindesk-2020-2025) (CC BY-NC).

Reproduce: `fetch.py`, `fetch_daily.py`, `events.py`, `fetch_news.py index|pages|pack`, `design.py`, `validate_forced.py`, `run.py`, `attack.py`, `check.py`.
