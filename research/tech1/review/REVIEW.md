# TECH-1 independent review (23 Dec 2026)
Paper only, nothing after 30 June 2025 read. Checks marked * were made after the exam was open: they can weaken a claim, not create one.

**Verdict:** the numbers reproduce, and I found no look-ahead that matters. "No formation passes" stands. "No version improves MINT" stands for the four versions run (finding 3). Two passes (B3, two A2 shapes) are artefacts of the test. One pass (B4, picture reader) survived my attempts to break it and must be reported, as a small link without proven money. "Chart patterns do not work" would overclaim.

| # | Finding | Severity | Evidence | Effect on verdict | Fix |
|---|---|---|---|---|---|
| 1 | **B4 passes the exam** | High | Refit with scores kept: link +.0206 (se .0044); .0197 shares, .0237 funds/futures/currencies, .0045 coins (no result). Positive in all 11 years; holds with fill a day later (+.0126, p .001) and without futures (+.0188). But in practice it was not visible (+.0035, p .29) | "Nothing found" would be false.  | Report pass, practice miss and money together |
| 2 | B4 is not shown to make money | High | Best against worst tenth, net per 10-session trade: shares 0.00%, coins -0.37%, others +0.12% (p .005). Others*: no futures +0.07% (p .05); also filled a day later +0.05% (p .13); double cost +0.04% (p .19). Roll jumps in futures are a possible, unproven cause | No use for MINT now | Call it a lead; freeze and test forward, no rolled futures |
| 3 | **"Combined" was not run as registered** | High | Amendment 2: combined = every part that passed its family. In family B, B4 (Holm 0) and B3 (.0125) pass; money.py has no combined line | "No version improves" covers four versions, not this one | Run it or disclose why not. Bitcoin and gold are too few to show a .02 link |
| 4 | B3 (false breakouts) is an artefact | Medium | Size of the breakout day alone gives AUC .716. Gain .0058 over the rival falls to .0022 (p .07) once the rival knows formation and group*. "Liked" third nets -0.01%. The label compares with the previous close, not the line | Statistical pass, no skill | Say so; do not call it a detector |
| 5 | A2 rectangles (Holm 0 and .0045) are a volatility artefact | Medium | Both tails are fat (11.1% and 11.4%), averages about 0. Against days of like volatility*: p .59 and .48 | Not a direction signal | Report with this reason |
| 6 | Trend correction adds an upward shift | Medium | All 16: +.0197 (p .015). Plain 20-day breakouts get +.0125 too. Regression refitted in the exam*: .0150 and -.0013. No correction: +.0095 (p .14) and -.0070 | Pooled p .014 is no proof; the correction is not hiding an edge, it flatters | Show plain breakouts beside the pooled figure |
| 7 | Power is uneven | Medium | See below | Single-formation negatives are "not shown" | Word by market |
| 8 | Quant clones fail and should stay failed | Low | p .0155 x 4 = .062. Raw move p .24, liked third nets +0.02% | None | "Not shown" |
| 9 | Wedge and triangle rules are loose | Low | They need only two highs and two lows. In 12 random drawings about 8 are convincing; TAN "bullish wedge" is not | Verdict unchanged by variants below | State "zigzag definition" |
| 10 | Forward-looking filters | Low | Bad-tick rule uses the next day: 87 rows in all years of the exam markets; without it +.0200, not +.0196. 40 of 252 exam coins dropped for under 300 days, known only later | None for the first; second unmeasured. VIX, dollar and taker lags, pivots and fills: read, no fault found | Disclose |
| 11 | Code changed after the exam | Low | context.py and study.py now remove Bitcoin's and gold's own average (commit 3660196) | Uncounted tables only | Add an amendment |
| 12 | Quant reference is weak | Low | Always long, same sizing, on the exam panel: Sharpe .76 against .41 for the trend rule | Methods failed against an easy rival, so rejections are safer | Show it |

## Recomputed from prices and events
Own outcome matches theirs (.999). Mean in volatility units, trend-corrected; net = % per trade after costs.
| | n | mean (se) | p | net % (se) |
|---|---|---|---|---|
| all 16 | 33,658 | +.0197 (.0090) | .015 | -0.09 (.20) |
| falling wedge | 1,152 | +.0570 (.0264) | .014 | +0.99 (.63) |
| descending triangle | 995 | +.0703 (.0353) | .026 | +0.62 (.59) |
| double bottom | 3,380 | +.0163 (.0173) | .17 | -0.28 (.38) |

Ascending triangle and head and shoulders also match. Quarter blocks give the same picture.

## Detector variants*
All 16, trend-corrected / net %: looser shapes +.019 / -0.04 (best Holm .07, double bottom); breakout volume over 1.5x +.023 / -0.02; 30+ bars +.019 / 0.00; clean and large shapes +.057 (p .02) / +0.28 (se .37), n 1,954. The 64-shape buffer never matters. No variant changes the verdict.

## Where a negative is firm
- **Firm:** trading all 16 together. Upper 95% limit after costs about +0.10% a trade (shares) and +0.12% (others). Coins: the adjusted result is negative, but raw net is -0.92 (se .95), so less firm.
- **Not shown:** single formations. The limit still allows up to about +0.7% (shares) and +0.5% (others) a trade.
- **Bitcoin and gold:** 86 and 249 events, too few. All 16 there: +.096 (se .056), p .04, uncounted.
- **Money:** se .86 points a year; under about 2 points is invisible.

## money.py and quant
Timing, costs, equal-risk scaling and Holm are right. Q4 and Q6 rebuilt: -0.27 and -0.92 against their -0.35 and -0.61; same verdict. No wrongly rejecting test found in those two; the other six were only read. Q1's lira fault is disclosed.

## Number of tries
48 counted tests in six families, each with its own Holm, plus hundreds of uncounted p-values. State this. Only B4 would survive a correction across all 48.

## Outside report
It agrees: no proven gain. Its Bitcoin and GLD hit rates (8/13, 10/14) are noise: our detector over the same period gives 15/26 and 18/34. Its scarcity comes partly from its rules (the shape must still be valid on the breakout day), and it never tested the detector on planted shapes.  No arithmetic error found.

Scripts: chk_results, chk_variants, chk_picture (1-3), chk_b3d, chk_quant, chk_misc, draw.
