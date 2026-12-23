# MI-1 Track D: which economic mechanism is MINT missing? (23 Dec 2026)

Pre-registration `PREREG.md` (commit e8433cc, pushed before any outcome). Code `fetch.py`, `fetch_yahoo.py`, `calib_spread.py`, `shortvol.py`, `study.py`, `robust.py`.
Numbers `results.json`, unregistered checks `robust.json`. All results are HISTORICAL. Nothing after 2025-06-30 was requested or opened. Paper only.

**After review (../review/REVIEW.md).** Answer 1 was reworded. `study.py` was not in the pre-registration commit and was saved again about 2.5 minutes after its first
results appeared; what changed was not recorded. The reviewer's separate code reproduces D3 and D4; D1 and D2 were only recomputed from the published cycles.
With same-evening price variance in the baseline, D3 is +0.0204 [0.0138, 0.0279].

## Answer
1. **The one-day Bitcoin option price improves next-day volatility forecasts (campaign Holm p 0.005).** About a third of the gain is fresh evening price data MINT
   could compute itself; about 0.02 QLIKE is new information. No profit has been shown, and why it works is unknown. Added to MINT's own volatility inputs and a weekend
   calendar, it improves next-day volatility forecasts on 1,384 days that the earlier lead never touched (D3, p < 0.001). It improves risk forecasts, **not returns**: sizing the
   trend rule with it did 4.6% a year worse than today's sizing [-9.9, +0.1].
2. **No new premium was found that makes money robustly.** Selling Bitcoin volatility paid in 2018-20 and has paid nothing since March 2021. Trend across 24 markets earned nothing after costs.
3. **Gold's variance premium is the best remaining money lead, unproven.** It exists before costs (2.2 points a month) but nobody has shown what it costs to collect: it survives a 1-point cost and vanishes at about 2.2.
4. **Bundling weak premia did not help.** The portfolio got slightly worse, not better.

## Registered tests (raw one-sided p; the campaign applies Holm)
| Test | Result, costs x1 | 90% range | n | Smallest detectable | p | Costs x2 | Track verdict |
|---|---|---|---|---|---|---|---|
| D1 covered, hedged BTC one-month vol selling | +0.64% of notional per cycle (7.6%/yr) | +0.02 to +1.25 | 87 | 0.93 | 0.043 | **-0.11%** | **fail** |
| D2 MINT veto on D1 | +0.26% per cycle (+3.1%/yr) | +0.05 to +0.52 | 72 | 0.36 | 0.020 | +0.57% | lead; Holm needed |
| D3 one-day option price in next-day BTC volatility | QLIKE +0.0285 | +0.021 to +0.038 | 1,384 | 0.013 | 0.0002 (0 of 5,000) | n/a | **forecast pass if Holm holds; no money shown** |
| D4 gold variance premium (index level) | +1.15 vol points per window (3.2%/yr of notional) | +0.39 to +1.88 | 204 | 1.11 | 0.0066 | +0.15 points (p 0.34) | lead; Holm needed; not tradeable evidence |
| D5 trend across 24 ETFs | +1.3%/yr | -2.3 to +4.9 | 4,297 days | 5.5 | 0.28 | -0.8%/yr | **fail** |
| D6 portfolio with D1, D4, D5 added | Sharpe -0.12 | -0.36 to +0.12 | 59 | 0.37 | 0.80 | -0.32 | **fail** |

## Money table (after costs)
Returns are on one unit of notional, except D5 (10% volatility sleeve) and D6 (whole account). D1, D2, D4 and D6 drawdowns are measured at trade ends only.
| | Per year x1 | Sharpe x1 | Max drawdown | Worst period | Corr. with BTC base rule | Base rule Sharpe alone, then with it | Per year x2 |
|---|---|---|---|---|---|---|---|
| D1 always sold | +7.6% | 0.65 | -12.6% | cycle -6.5%; worst mark inside a cycle -8.4% (May 2021) | -0.11 | 0.83, 0.94 at half size; since 2021-03 0.58, 0.58 | -1.3% |
| D2 vetoed book | +5.7% | 0.65 | -6.8% | cycle -5.7% | -0.07 | 0.88, 0.96 at half size | +0.6% |
| D4 gold, 1-point cost | +3.2% | 0.71 | -12.3% | **21 sessions -9.0% (April 2013)** | 0.00 | 1.02, 1.08 at full size | +0.4% |
| D5 ETF trend | +1.3% | 0.12 | -30.6% | month -7.8% (April 2025) | +0.03 | 1.47, 1.34 at full size | -0.8% |
| D6 FULL (CORE in brackets) | 13.7% (14.3%) | 0.89 (1.01) over bills | -10.3% (-9.1%) | cycle -7.8% (-6.0%) | | base rules alone 0.93 | 11.3% |

Year by year, % (D1, D2 book, D5) and vol points (D4). D1/D2 are assigned to entry year.
| | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 H1 |
|---|---|---|---|---|---|---|---|---|
| D1 | +21.1 | +35.1 | -0.2 | +2.6 | +5.6 | -10.7 | +2.9 | -1.1 |
| D2 book | | +14.5 | +4.4 | +5.0 | +11.9 | -3.7 | +2.1 | 0.0 |
| D4 points | +10.3 | -3.9 | +16.9 | +26.5 | +23.1 | +6.7 | -0.8 | -7.7 |
| D5 | -3.0 | -6.6 | +16.0 | +0.6 | +11.5 | -5.0 | -9.8 | -12.5 |
| D6 FULL / CORE | | | +23.9 / +23.2 (H2) | +10.6 / +8.9 | +4.7 / -0.3 | +15.1 / +18.5 | +15.1 / +17.4 | -1.9 / +2.6 |

D4 before 2018, points: 2008 -4.4, 2009 +68.2, 2010 +33.3, 2011 +13.5, 2012 +21.1, 2013 -33.5, 2014 +13.4, 2015 +27.0, 2016 +8.0, 2017 +17.6. D5 before 2018 is in `results.json`.

## What each result means
**D1. The Bitcoin premium is smaller than the index suggested.** New data: Deribit's public chart endpoint gives hourly *traded* prices of expired options back to 2017, free.
Our entry vols agree with the raw tape within 0.2 to 3.4 points on the 7 overlapping entries. On the 51 cycles since March 2021:
DVOL 63.2, **at-the-money option 57.9**, realised 54.8. So 5.3 of the 8.4-point "premium" sits in the tails, which a covered seller has to buy back. After 2021-03 the mean is 0.00% per cycle [-0.58, +0.59];
2023 on it is -0.31%. Even at a quarter of our cost assumption it is only +0.5% per cycle since 2021. Unhedged it loses 17% a year. The ETH copy loses 8.8% a year with one -27% cycle.
March 2020 itself cost only -2.2% because the wings paid. The tail is therefore bounded, but the premium left after paying for the wings is too.

**D2. MINT's veto sorts good from bad months, modestly.** Kept 40 cycles averaged +0.85%, vetoed 32 averaged -0.59%. Shuffling the labels gives p 0.021. An EWMA veto fails (wrong sign); a GARCH veto works as
well as MINT's (p 0.021), so this is "a good volatility model", not MINT-specific knowledge. In the genuinely new part (before 2021-03) only 4 of 21 cycles were vetoed: right sign, p 0.19. The x2 number
rises only because at double cost every skipped trade saves money; the x2 book earns 0.6% a year.

**D3. Strong and robust.** The gain is positive in every year (2021 +0.015, 2022 +0.024, 2023 +0.037, 2024 +0.039), without the five best days (+0.020), against next-day squared returns (+0.037, p 0.001) and in the window
already seen by the lead (+0.032, p 0.012). Against today's range model the full gain is +0.106 [0.070, 0.140]; against EWMA +0.170. **Horizon is why DVOL failed:** the one-day price beats 30-day DVOL by +0.024 [0.015, 0.036].
Yesterday's option price adds nothing (0.000), so it must be read fresh at 00:00 UTC. Part of the gain over the range model is free: 5-minute variance plus weekend dummies alone give +0.077. Rank correlation: range model 0.72, base 0.80, with option price 0.82.

**D4. Real before costs, unknown after.** Implied 18.7, realised 15.7. Gross +2.15 points [1.39, 2.88], stable across all 21 possible start days (1.85 to 2.19). Break-even cost is therefore about 2.15 points. It is losing force: 2019 on
+0.79 net, 2023 on -0.06. Skew is -3.2: April 2013 lost 39 points, September 2008 lost 34. A covered GLD version would give up part of the premium, as D1 shows for Bitcoin.

**D5.** Sharpe 0.46 in 2008-13, -0.10 in 2014-19, 0.01 since. The power was poor (only a Sharpe near 0.6 was detectable), so this says "not useful to us", not "no premium anywhere".

**D6.** Contributions a year: BTC trend 10.3%, carry 2.1%, bills 1.2%, gold trend 0.8%, gold variance 0.25%, BTC variance -0.1%, ETF trend -0.7%. The known sleeves carry the book.

## Mechanisms considered (six questions)
| Candidate | Why it exists | Why it is not arbitraged away | Free data | Survives delay and cost | Adds to trend and carry | Test |
|---|---|---|---|---|---|---|
| One-day option-implied risk | Writers price tomorrow's calendar | It is information, not a return | Yes, collected | Yes, if fresh | Better ranges and risk limits, not returns | D3 done; forward |
| BTC variance premium | Crash and upside insurance [1][2] | Jump and margin risk; call overwriting now adds supply [3] | Yes, chart endpoint | Not since 2021 | Uncorrelated but about zero | D1, D2 done |
| Gold variance premium | Insurance demand; documented for GLD options [4] | Rare large losses (2008, 2013) | Index yes, option quotes forward only | Unknown: break-even 2.15 points | Uncorrelated | D4 done; forward quotes |
| Trend breadth | Under-reaction, hedging | Long losing spells; evidence disputed [5][6] | Yes | No | No | D5 done |
| Carry, one book | Leveraged longs pay [7] | Exchange and margin risk; being competed away | Yes | Yes | Yes, shrinking | Forward test already running |
| Volatility-managed exposure | Risk moves faster than return | Mostly fails in real time and after costs [8] | Yes | Doubtful | D3 sizing: worse | Closed |
| Treasury auction pressure | Dealers must absorb supply | Dealer balance sheet [9] | Yes | Untested | Different asset, likely uncorrelated | Auction calendar against note futures |
| Exchange flows | Coins move before sale | Weak for BTC returns, mainly volatility [10] | Yes | Untested as risk input | Risk only | Add to the D3 model |
| ETF and central-bank gold flows | Slow, price-insensitive buyers | Public late and revised | Partly | Doubtful: one paper finds ETF flows follow price [11] | Unknown | Too few independent periods |

## Ranked shortlist of what is left
Money figures for untested items are judgement, not measurement.
| Rank | Opportunity | Likely money | Evidence | Difficulty | Time to a verdict | Needs forward data? |
|---|---|---|---|---|---|---|
| 1 | Feed the fresh one-day BTC option price into ranges, stops and risk limits | Indirect; none shown | Strong (D3) | Low | About 10 months of daily scores (300 days at the measured effect) | Yes, already collected (Deribit surface) |
| 2 | One-book spot plus perp (known lead, not new) | Largest: +9%/yr over hybrid claimed by CARRY-2 | Medium, chosen after the fact | Medium | 1.2 to 4.6 years (BRK-1) | Yes, running |
| 3 | Gold variance premium with real GLD quotes | 0 to 3%/yr of notional, tail -9% in a month | Medium | Medium | **Weeks to kill it:** if a covered structure costs over ~2 points, stop. Years to prove | Yes, GLD chain already collected |
| 4 | MINT- or GARCH-vetoed BTC covered selling | 0 to 5%/yr of notional | Weak to medium (D2) | Medium | Years at 12 trades a year. Tardis first-of-month quotes (bid and ask from 2019) could settle costs sooner | Deribit surface, or Tardis |
| 5 | Same idea as rank 1 for gold: shortest-dated GLD implied vol | Indirect | Inferred from D3 and the GVZ lead | Low | About 1 year | Yes, GLD chain |
| 6 | Treasury auction cycle | Unknown; reported Sharpe 0.9 after costs in an old discussion slide [9] | Literature only | Medium | Now, on history | No |
| 7 | Exchange net inflow as a volatility input | Indirect, small | Lead only | Low | Now, on history | No |
Kalshi and open-interest snapshots: nothing found here supports a return claim yet; keep collecting only as inputs to event-risk forecasts.

## Limits and disclosures
- D1/D2 prices are last trades per hour converted to volatility, not quotes; depth is unknown. Costs were set harsher than the 2024-25 tape (0.5 and 1.0 point against a measured 0.09 and 0.13 half-spread). The result depends on this: at
  zero cost D1 is +0.68% per cycle since 2021. That is why rank 4 is not closed.
- D1, D2 and D4 periods overlap index-level results already seen in VOLOPT-1. D3 was scored before the lead's window.
- D4 uses an index and a capped variance formula, not options. D5's 24 ETFs were chosen as survivors.
- Everything in "What each result means" beyond the registered statistic is unregistered.
- Tardis.dev: about 80 requests returned "too many requests" (retry after 23 days). No data was obtained and the limit was not worked around.
- D3's p is reported as 1/5001 because no resample was below zero.

## Sources
[A] = known only from an abstract or search summary, not read in full.
1. Risk Premia in the Bitcoin Market, https://arxiv.org/html/2410.15195v2 (most of the text read by a summariser: variance premium about 0.14 a year, 2017-2022, mostly from negative returns).
2. Alexander and Imeraj, The Bitcoin VIX and its Variance Risk Premium, https://sro.sussex.ac.uk/id/eprint/91094/ [A]. An unreviewed web study reports the premium near zero since 2024 and not harvestable: https://bryanvine.github.io/alpha-research/paper1.html [A, page blocked here].
3. Trade press on call overwriting pressing on implied vol in 2025, https://cryptoslate.com/?p=503752 [A]. Related for equities: Dew-Becker and Giglio, The Decline of the Variance Risk Premium, https://papers.ssrn.com/abstract=5525882 [A].
4. Variance Risk Premiums of Commodity ETFs, https://papers.ssrn.com/abstract=3403473 [A]; a GVZ variance-swap thesis finding the premium, https://scholarship.claremont.edu/cmc_theses/619 [A].
5. Huang et al., Time-Series Momentum: Is It There?, https://core.ac.uk/download/287750773.pdf [A].
6. AQR, Trends Everywhere, https://www.aqr.com/insights/research/journal-article/trends-everywhere [A].
7. BIS, Crypto carry, https://www.bis.org/publ/work1087.pdf [A].
8. Cederburg et al., On the performance of volatility-managed portfolios, https://www.lehigh.edu/~xuy219/research/COWY.pdf [A].
9. New York Fed staff report 1188, https://www.newyorkfed.org/research/staff_reports/sr1188.html [A]; discussion slides with the Sharpe claim, https://home.treasury.gov/system/files/276/2011-session-2-yan-shocks-in-liquid-market-DISCUSSION-collin-dufresne.pdf [A].
10. Return and Volatility Forecasting Using On-Chain Flows, https://arxiv.org/abs/2411.06327 [A].
11. Mazur and Polyzos, Spot Bitcoin ETFs, https://zuscholars.zu.ac.ae/works/7267 [A].
Also: Hoang and Baur, Forecasting bitcoin volatility: Evidence from the options market (DOI 10.1002/fut.22144) [A], found option vol *worse* than HAR one day ahead but useful in combination, which fits D3's combination result.
