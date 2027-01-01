# What moves Bitcoin and gold (statistics specialist)

**Short answer.** We can explain part of a move while it happens: about 30% of gold's weekly moves and 39% of Bitcoin's (25% for Bitcoin without crypto-internal measures). We could explain none of next week's move. In 62 forward-looking tests, 5 fell below 0.05 where luck gives about 3, and none survived correction. Forecasts built from all drivers did worse than simply using the average.

Tags: [E] measured here or sourced, [A] assumption, [U] unresolved. "(extract)" means I saw only a search extract, not the paper.

**Method.** Data end 30 June 2025. Both prices are taken at 16:00 New York (GLD for gold, hourly Coinbase for Bitcoin), so they line up with shares and currency funds. Gold: June 2008 on, 891 weeks. Bitcoin: January 2020 on, 286 weeks. Weeks end on Wednesday. Shares of variance use the Shapley/LMG split. Ranges are 90%, from an 8-week block bootstrap; brackets after links are HAC standard errors. Late-published series get an extra day's delay in forward tests. No trading rule was run.

## 1 and 2. Ranked drivers: same time against next time

Columns: % move for a typical (one standard deviation) driver move; % of weekly variance alone, fair share, and added after all others; yearly daily-data effect (% per typical day) and years with the opposite sign; grade; links. "Price first" is the link between the past 5 days' price and the driver's next 5 days.

Grade: A = range excludes zero, same sign in 90%+ of years, fair share 3%+. B = range excludes zero, 75%+ of years. C = only one of the two. D = neither.

### Gold (typical week 2.4%, month 4.8%)
| Driver | Day / week (range) / month | Alone | Fair share (range) | Added | Yearly range; flips | Grade | Same day | Next day | Next 5 days | Price first |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 Dollar | -0.5 / -1.2 (-1.3 to -1.0) / -2.2 | 24 | 16.1 (11-21) | 11.9 | -0.85 to -0.18; 0/19 | A | -.42 | .00 (.02) | +.02 (.03) | -.01 |
| 2 Ten-year real yield | -0.3 / -0.8 (-1.0 to -0.5) / -2.4 | 11 | 5.0 (2-10) | 2.0 | -0.75 to +0.11; 2/19 | B | -.29 | -.01 (.02) | -.06 (.03) | -.03 |
| 3 Two-year yield (Fed path) | -0.3 / -0.7 (-0.8 to -0.5) / -1.3 | 7 | 3.3 (2-5) | 0.1 | -0.83 to +0.18; 1/19 | A | -.24 | +.03 (.02) | -.07 (.03) | .00 |
| 4 Oil | +0.2 / +0.4 (0.3 to 0.6) / +0.2 | 3 | 2.0 (1-4) | 1.2 | -0.13 to +0.85; 2/19 | B | +.17 | .00 (.02) | -.05 (.04) | -.05 |
| 5 Dollar against yuan | -0.2 / -0.5 (-0.7 to -0.4) / -1.1 | 5 | 1.6 (1-3) | 0.1 | -0.63 to +0.04; 4/19 | B | -.17 | -.02 (.01) | +.03 (.02) | -.04 |
| 6 US shares | 0.0 / +0.4 (0.2 to 0.6) / +0.5 | 2 | 0.8 (0-2) | 0.2 | -0.55 to +0.49; 9/19 | C | +.05 | +.04 (.03) | -.03 (.04) | -.02 |
| 7 Share fear (VIX) | 0.0 / -0.2 (-0.4 to -0.1) / -0.2 | 1 | 0.3 (0-1) | 0.3 | -0.38 to +0.28; 9/19 | C | -.02 | -.04 (.02) | +.03 (.03) | +.05 |
| 8 Credit spread | +0.1 / +0.2 (-0.1 to 0.5) / -0.3 | 0 | 0.3 (0-2) | 0.0 | -0.33 to +0.51; 3/19 | C | +.09 | +.03 (.03) | -.03 (.04) | -.06 |
| 9 Policy uncertainty news | 0.0 / +0.1 (0.0 to 0.2) / +0.5 | 0 | 0.3 (0-1) | 0.3 | -0.10 to +0.14; 7/19 | D | +.02 | +.01 (.01) | +.01 (.02) | -.01 |
| 10 Expected inflation | +0.1 / +0.2 (-0.1 to 0.5) / +0.7 | 1 | 0.3 (0-2) | 0.1 | -0.28 to +0.36; 9/19 | D | +.06 | +.02 (.03) | +.01 (.04) | +.01 |
| 11 Fed net liquidity (weekly) | n/a / +0.1 (-0.1 to 0.3) / -0.2 | 0 | 0.2 (0-1) | 0.3 | -1.30 to +0.66; 5/19 | D | n/a | +.09 (.05) | -.02 (.04) | +.03 |
| 12 Gold's own option fear (GVZ) | 0.0 / 0.0 (-0.3 to 0.3) / +0.5 | 0 | 0.1 (0-2) | 0.1 | -0.81 to +0.61; 11/18 | D | +.03 | -.03 (.02) | +.03 (.03) | +.02 |

**Explained together:** day 24%, week 30% (27-38), month 36% after adjustment. On years left out of the fit: 21% weekly. **Unexplained: about 70% of weekly moves, or 79% on unseen years.** The fit changes over time: 29% in 2008-14, 49% in 2015-21, 54% from 2022.

**The big gap is the slow trend.** From 2022 to June 2025 gold rose about 59 log points. The pre-2022 dollar and real-yield relationship implied a *fall* of about 13 [E]. Week-to-week links kept working while the long climb came from elsewhere. Central bank buying is the leading candidate [A].

**Gold flows we could not measure**
- Central banks: over 1,000 tonnes a year in 2022-24 (extract). Goldman rule of thumb: 100 tonnes of net committed buying goes with about +1.7%, and such flows explain about 70% of *monthly* moves (extract, a bank model, same-time only).
- Fund flows: US SEC staff found no link from metal-fund flows to later prices, monthly to 2012 ([extract](https://www.sec.gov/files/nysearca201228-19.pdf)). Other studies disagree by region and lag.
- Futures positioning: not measured here. MINT's GOLD-COT test was inconclusive (project ledger) [U].

### Bitcoin (typical week 8.7%, month 19%)
| Driver | Day / week (range) / month | Alone | Fair share (range) | Added | Yearly range; flips | Grade | Same day | Next day | Next 5 days | Price first |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 Leverage demand (funding rate change)* | +0.5 / +3.6 (2.9 to 4.4) / +7.3 | 18 | 13.1 (8-19) | 10.6 | -0.21 to +1.24; 1/6 | B | +.14 | .00 (.03) | +.01 (.04) | -.14 |
| 2 US technology shares | +1.5 / +3.6 (2.5 to 4.7) / +10.5 | 18 | 7.8 (3-13) | 2.5 | +0.98 to +1.96; 0/6 | A† | +.39 | -.03 (.03) | +.06 (.04) | +.01 |
| 3 Expected inflation | +0.5 / +2.9 (1.5 to 3.9) / +8.6 | 11 | 6.8 (3-10) | 4.5 | -0.05 to +0.89; 1/6 | B† | +.13 | +.05 (.03) | +.02 (.07) | +.11 |
| 4 Share fear (VIX) | -1.2 / -2.9 (-3.8 to -1.8) / -6.9 | 11 | 3.9 (2-7) | 0.2 | -2.45 to -0.84; 0/6 | A† | -.32 | .00 (.03) | -.07 (.04) | +.04 |
| 5 Dollar | -0.6 / -2.2 (-3.1 to -1.2) / -4.0 | 7 | 2.9 (1-5) | 1.4 | -0.99 to -0.05; 0/6 | B | -.16 | .00 (.03) | +.02 (.06) | -.04 |
| 6 Active addresses* | +0.2 / +1.6 (0.3 to 2.9) / +5.6 | 3 | 2.8 (0-9) | 2.1 | -0.43 to +0.94; 3/6 | C | +.05 | .00 (.03) | +.01 (.04) | +.13 |
| 7 Ten-year real yield | -0.2 / -2.4 (-3.6 to -1.0) / -6.1 | 8 | 2.2 (1-5) | 0.1 | -0.41 to +0.57; 1/6 | B | -.06 | -.06 (.03) | -.01 (.05) | .00 |
| 8 Two-year yield | -0.1 / -0.7 (-1.5 to 0.0) / -1.8 | 1 | 0.7 (0-2) | 0.6 | -0.33 to +1.13; 4/6 | D | -.02 | -.04 (.04) | -.03 (.07) | +.08 |
| 9 Gold | +0.5 / +1.4 (0.2 to 2.5) / +2.1 | 3 | 0.6 (0-2) | 0.1 | +0.06 to +1.13; 0/6 | B | +.13 | +.04 (.03) | -.06 (.06) | +.01 |
| 10 Exchange net inflow* | -0.2 / -1.1 (-2.1 to 0.3) / -0.7 | 1 | 0.4 (0-2) | 0.1 | -1.54 to +0.24; 2/6 | D | -.06 | -.05 (.04) | .00 (.05) | +.04 |
| 11 Stablecoin supply* | +0.1 / +0.6 (-0.7 to 2.1) / +1.5 | 1 | 0.4 (0-4) | 0.2 | -1.00 to +1.22; 2/6 | D | +.04 | +.03 (.03) | +.02 (.06) | +.14 |
| 12 Fed net liquidity (weekly) | n/a / +0.3 (-0.5 to 1.4) / +5.3 | 0 | 0.1 (0-1) | 0.0 | -1.01 to +1.88; 3/6 | D | n/a | -.04 (.06) | -.01 (.06) | -.02 |

\* Inside crypto: partly a result of price, not an outside cause. Exchange flows were rewritten in 2026, so treat them as unreliable.
† Sign is steady on daily data, size is not. Technology shares' weekly link by year, 2020 to 2025: .56, .07, .71, -.12, .31, .50. Expected inflation falls from .34 to about .22 without spring 2020.

**Explained together:** day 19%, week 39% (raw 42, range 34-54), month 39% after adjustment. On left-out years: 33% weekly. **Outside drivers alone: 25% weekly; 19% without spring 2020; 3% in 2023-25.** Unexplained: about 61% with crypto measures, 75% without. Bitcoin's tie to the wider economy is a phase (mainly 2020 and 2022), not a constant.

**Bitcoin events and flows from the literature**
- Regulation: bans and securities-law news hurt most, clear legal frameworks help; one ETF refusal in March 2017 took 16% in five minutes ([Auer and Claessens](https://econpapers.repec.org/RePEc:bis:bisqtr:1809f), extract).
- Halving: a synthetic-control study found no robust effect for 2020 ([arXiv 2511.05512](https://arxiv.org/pdf/2511.05512), extract). There are only four events ever.
- Fund flows: short-run effect, no clear long-run one, and price also drives flows (Shalvardjiev 2026; Mazur and Polyzos 2025, extracts). The often-quoted 95% fit uses price *levels*, which can produce false fits.
- Forced liquidation: amplifies falls [A]; not measured, clean data missing [U].

### Forward tests
- 62 tests; smallest raw p .014 (two-year yield to gold, 5 days, -.07), Holm .85. The link faded to -.01 in 2019-25.
- Adding 24 "price first" tests and two after-CPI tests (88): smallest Holm .36.
- All drivers together, next week, on unseen data: gold R-squared -5%, Bitcoin -17%. Below zero is worse than guessing the average.
- **Power matters.** One weekly test can see links of about .09 for gold and .17 for Bitcoin; after correction, .14 and .25. Smaller links could exist. This is "not found", not "impossible".

## 3. Cause, co-movement or reverse
| Driver | Verdict | Evidence |
|---|---|---|
| Fed surprises to gold | Causal, best evidence | Per 0.10-point rise in the two-year yield, gold moves -0.98% (.17) on Fed days and -0.46% (.06) on ordinary days; yields explain 28% of Fed-day moves [E] |
| US data to gold | Causal | Core CPI 0.1 point above the Cleveland Fed estimate: gold -0.13% (.05), dollar +0.11% (.03) [E]. Jobs days: -0.78% (.11) per 0.10 point |
| Older Fed evidence on gold | Conflicts | Gospodinov and Jamali, 1990-2008: tightening surprises *raised* gold ([Atlanta Fed](https://www.frbatlanta.org/research/publications/wp/2013/12), extract) |
| Fed surprises to Bitcoin | Causal but unstable | A one-point surprise cut Bitcoin 26%, 2018-22 ([arXiv 2302.10252](https://arxiv.org/pdf/2302.10252), opened). Karau found Fed tightening *raised* it earlier ([Bundesbank](https://ideas.repec.org/p/zbw/bubdps/412021.html), extract). Our 45 Fed days: no link |
| CPI to Bitcoin | Suggestive | -0.33% (.17) per 0.1 point, 65 releases [E] |
| Regulation to Bitcoin | Causal for individual events | Minute-scale reaction, above |
| Dollar, shares, VIX, oil | Mostly co-movement | Shared response to the same news; no clean experiment here |
| Central banks to gold | Plausible, not identified | Sanctions go with higher gold shares ([IMF WP 23/14](https://www.imf.org/en/publications/wp/issues/2023/01/27/gold-as-international-reserves-a-barbarous-relic-no-more-528089), extract). No price effect shown |
| Leverage, addresses | Mostly price to driver | Bitcoin's move today links .23 with tomorrow's funding change; funding to tomorrow's price .00 [E] |
| Stablecoins | Disputed | Wei 2018: no effect on later returns; Griffin and Shams: the opposite (extracts) |
| Silver, miners, Ether, Coinbase shares | Same thing, not causes | Weekly R-squared 64%, 68%, 64%, 42% [E] |

## 4. What moves the drivers
- **Real yields and Fed path** <- inflation, jobs, Fed talk <- the economy, energy, government borrowing. Fed, CPI and jobs days are 12% of days but 22-24% of yield variance [E]. The two-year yield explains 29% of weekly real-yield moves [E].
- **Dollar** <- rate gaps between countries, fear, trade policy. Yields and shares explain only 19% [E].
- **Fear (VIX)** <- share falls (54%, [E]) <- earnings, credit, shocks, and leverage being cut.
- **Expected inflation** <- oil and risk appetite (26%, [E]).
- **Bitcoin leverage** <- past Bitcoin rises: funding links .46 with the past 20 days and .56 with the past 60 [E] <- small investors chasing trends with too little capital opposing them ([BIS 1087](https://www.bis.org/publ/work1087.pdf), extract).
- **Stablecoin supply** <- past Bitcoin rises: .45 with the previous 20 days [E].
- **Central bank buying** <- fear of sanctions, reserve spreading, low returns elsewhere (IMF, extract).

The chains end in two places: **events not yet decided** (universal), and **other people's plans and constraints** (they exist, but MINT cannot see them).

## 5. When does it become known?
| Driver | Known relative to price | Anything knowable before? |
|---|---|---|
| Yields, dollar, shares, VIX | Same second | Only what is already in the price |
| Fed, CPI, jobs | Seconds after release | Date yes, outcome partly. Prediction markets already contain the Cleveland estimate (MINT study ANT-1) |
| Fed balance sheet | Thursday 16:30 for Wednesday | Path is announced; no price link found |
| Funding rate | Continuous; settles every 8 hours | Yes, but it follows price |
| Fund creations | Evening or next day | Possibly the next leg of a slow buyer [U] |
| Futures positions | Friday for Tuesday | 3-day-old positions; crowding, not timing [A] |
| Central bank purchases | Weeks to months late, some never named | Buying is persistent, so the *rate* may be partly knowable [A] |
| Halving | Years ahead | Fully known, so should be priced [A] |
| Regulation | Some deadlines known | Date yes, outcome no |
| Forced trades (option expiry, index and month-end rebalancing) | Dates known | Timing yes, size partly |
| Liquidations | During the event | Danger zones partly visible; trigger unknown |

## 6. Knowable or unknowable? Weekly variance
| Part | Gold | Bitcoin | Status |
|---|---|---|---|
| Explained at the same time by public outside drivers | ~28% (21-50) | ~25% (3-33) | [E]; not usable ahead |
| Crypto-internal, partly circular | - | ~14% | [E]; mostly follows price |
| Extra variance from scheduled releases | ~2% | ~0% (not distinguishable) | [E]; date known, outcome not |
| Hidden flows: *in principle* seen by someone at the time | 20-40% | 25-45% | **[A]** |
| Never explained: private news, mood, noise | 30-50% | 15-35% | **[A]** remainder |
| **Shown knowable a week ahead with our data** | **0%** | **0%** | [E] |
| Could still hide below one test's sight | up to ~0.8% | up to ~2.8% | [E] arithmetic |

The hidden-flow rows lean on order-flow studies: over 60% of daily currency moves ([Evans and Lyons](https://econpapers.repec.org/RePEc:ucp:jpolec:v:110:y:2002:i:1:p:170-180), extract) and 80% of Bitcoin returns ([Makarov and Schoar](https://econpapers.repec.org/RePEc:eee:jfinec:v:135:y:2020:i:2:p:293-319), extract). Both are **same-time** links. Seeing flow is not forecasting it.

**A useful ratio.** A small knowable part is worth a lot: a weekly link of .10 is only 1% of variance. Ideal MINT needs a few points of knowable variance, not most of it. MINT's own INTEL-1 study put Bitcoin's bar at .070 for +1 point a year and .103 for +3.

**Classification.** Undecided events: UNIVERSAL. Instant pricing of public news: near-universal for a small, slow trader. Hidden flows: MINT's OWN limit. "Slow flows can be forecast": UNTESTED.

## 7. Years needed for proof (80% power, weekly bets)
| True link | 1 market | 5 independent | 20 independent |
|---|---|---|---|
| .02 | 377 | 75 | 19 |
| .05 | 60 | 12 | 3.0 |
| .10 | 15 | 3.0 | 0.8 |
| .15 | 6.7 | 1.3 | 0.3 |

With 20 ideas tested at once, roughly double these. "Independent" is strict: Bitcoin and Ether share 64% of weekly variance, so twenty coins are nowhere near twenty markets.

## 8. Candidate solutions for uncertainty
Gains are my estimates [A] unless marked. Scores: profit, drawdown, consistency, prediction, adaptive learning (0-3).

| Solution | Benefit | Evidence, past attempts | Needs | Test and time | Why it may fail, and why that happens | Priority, scores |
|---|---|---|---|---|---|---|
| **A. Slow-flow ledger**: central bank, fund and positioning data, stored as first published | 0 to +1.5 a year, centre +0.3 | Gold's 59-point climb against -13 implied. Past MINT tests: exchange inflow (link .07, corrected p .12), Asian gold premiums (gone at a 14-day delay), futures positions (inconclusive), stablecoins (nothing). I found no central bank purchase test in the ledger | Dated first prints; vintages | Fix one rule first; pool 10+ markets; 5-day link .05, one-sided pass after correction. About 6 years at 10 truly independent markets. Bitcoin and gold alone cannot settle it | Flow follows price, because buyers chase; reports arrive late | High, feasible: 1,0,1,2,2 |
| **B. Breadth for learning**: one pre-set clue judged across 20+ unrelated markets | Indirect: cuts proof from 60 to about 3 years at .05 | Power table. EDGE-1: training on 19 futures transferred at -.015 | Futures, bonds, farm goods, currencies | 20 effective markets, link .05, 3 years | Markets move together in stress, because the same funds own them | Highest, feasible: 1,0,1,2,3 |
| **C. Forecast size of moves, not direction** | About 0 profit; steadier risk | MI-1: option price improved next-day forecasts (Holm .005), but sizing by it lost 4.6 a year | Option prices, already collected | FWD-VOL running, 120 scored days | Calm periods can still gap; volatility says nothing on direction | Medium: 0,1,1,1,2 |
| **D. Better guesses of data releases** | Near 0 | *Perfect* CPI knowledge is worth roughly 2 a year in gold and 5 in Bitcoin; perfect Fed-day yield knowledge about 3.7 in gold, before costs [E arithmetic] | Release estimates | Not worth a money test | Even certainty pays little; dozens of firms do it faster | Drop: 0,0,0,1,1 |
| **E. Live "why did it move" ledger** | 0 direct; stops false lessons | Links change: Bitcoin's outside share went 33% to 3% | This code, dated inputs | Beat fixed links on unseen weeks: 21% gold, 33% Bitcoin | Explains after the fact, because prices react at once | Medium: 0,1,0,1,3 |

**Recommendation:** B first, because every other clue needs it to be provable. Start A's collection now, because lost first prints cannot be recovered. Do not spend on D.

## Limits
- Bitcoin rests on 5.5 years and basically two macro episodes. Bootstrap ranges are too narrow for that.
- Variance shares lean upward when true effects are near zero.
- Yields are stamped slightly before 16:00; the yuan is a midday rate; crypto series use UTC days.
- The Cleveland estimate is not the market consensus, so CPI effects are probably understated.
- Fund flows, futures positions, central bank tonnes, open interest and liquidations were not measured here.
- Most papers were seen only as extracts; two sites were blocked.

Files: `drivers_gold.csv`, `drivers_btc.csv`, `lagged_link_tests.csv`, `event_days.csv`, `event_betas.csv`, `driver_summary.csv`, `power.csv`; code in `stat_code/`.
