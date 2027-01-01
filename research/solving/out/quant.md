# Risk and market dependence (quantitative finance)
28 Dec 2026. No market data were loaded. Tables come from made-up random returns (`quant_mc.py`, `quant_extra.py`: 1,500 ten-year histories each, T-bills assumed at 3%). "Fall" = typical (median) worst fall in ten years. "Reward" = Sharpe = return above T-bills per unit of yearly swing.
Tags: [E] established, [A] reasoning or arithmetic, [U] open. "(extract)" = I saw only the search extract, not the paper.

## A. Risk
### Chain of whys
1. Why does a smaller fall cost profit? MINT shrinks falls by holding less, and holding less cuts gain and loss together. [E, DRAWDOWN-1: size was the only sure lever in 29 tests]
2. Why only by holding less? With one bet and no knowledge of which day is bad, no rule can remove bad days without good ones. MINT's simple rules lost 1.7 to 3 times what they saved. [E, DRAWDOWN-1]
3. What sets the exchange rate? The reward. Long-run growth is about T-bills + reward × swing − swing²/2. The worst fall is about (swing ÷ reward) × a slowly growing factor. So **return per point of fall rises with roughly the square of the reward.** [E: Magdon-Ismail and others, formula from memory, extract seen; simulation agrees within 1.5 points]
4. Why is MINT's reward low? Two related bets, one style. **MINT's own limit.** Why can it not simply rise? Someone must pay, and proof is slow. **UNIVERSAL, but it limits speed, not the destination.**

### Fixed and not fixed
| Fixed by mathematics | Not fixed |
|---|---|
| Changing size or borrowing never raises the reward | Number of unrelated incomes |
| At a given reward, a lower fall means a lower return | Costs: they lower return but not swing |
| 30% growth needs a reward of at least 0.68 even with unlimited borrowing | Order of gains and losses, and shape of the worst days |
| Related incomes hit a ceiling: reward ÷ √correlation | Whether losses strike together |

### Reward needed
| Yearly return | Fall 1% | 5% | 7% | 10% | 15% | 20% |
|---|---|---|---|---|---|---|
| 15% | 5.1 | 2.0 | **1.7** | 1.3 | 1.0 | 0.9 |
| 20% | 6.3 | 2.5 | 2.1 | 1.7 | 1.3 | 1.1 |
| 30% | **8.1** | **3.3** | 2.7 | **2.2** | 1.7 | 1.4 |

Round IV found the same: 8.0 / 3.2 / 2.1. [E]

### How many incomes is that?
Equal shares, from nothing:
| Each income | Correlation | 30% at 10% | 30% at 5% | 30% at 1% |
|---|---|---|---|---|
| 0.5 | 0 | 20 | 44 | about 260 |
| 0.5 | 0.1 | never (ceiling 1.58) | never | never |
| 0.7 | 0 | 10 | 23 | about 135 |
| 1.0 | 0 | 5 | 11 | about 66 |
| 1.0 | 0.1 | 9 | never (ceiling 3.16) | never |

**Correlation matters more than count.** Ordinary slow incomes cannot reach 1%. Only a very fast or privileged business earns a reward of 8. [A]

### Value of adding ONE income to MINT (0.8), ideal weights
Extra points a year at the same fall:
| New income | Correlation | New total | Fall 5% | Fall 10% | Fall 19% |
|---|---|---|---|---|---|
| 0.3 | 0 | 0.85 | +0.3 | +0.5 | +1.1 |
| 0.5 | 0 | 0.94 | +0.8 | +1.4 | +2.9 |
| 1.0 | 0 | 1.28 | +2.8 | +5.4 | +10.9 |
| 0.3 | 0.3 | 0.80 | 0 | 0 | 0 |
| 0.5 | 0.3 | 0.85 | +0.2 | +0.4 | +0.9 |
| 1.0 | 0.3 | 1.13 | +1.8 | +3.5 | +7.0 |

An income helps only if its reward exceeds 0.8 × its correlation.

### Realistic milestones
| Stage | Total reward | Return at fall 7% / 10% / 19% | Losing year (at 10% swing) |
|---|---|---|---|
| Today's plan | 0.80 | 7.3 / 8.8 / 13.1 | 1 in 7 |
| Four modest incomes (0.25 to 0.35), correlation 0.1 | 0.89 | 7.9 / 9.7 / 14.9 | 1 in 8 |
| The same, uncorrelated, plus half the costs | 1.06 | 9.3 / 11.5 / 18.6 | 1 in 11 |
| Five good incomes (0.5), correlation 0.1 | 1.14 | 9.9 / 12.4 / 20.3 | 1 in 12 |

**15% at a 7% fall needs 1.67: a stretch, not the next step.** The honest next milestone is a reward of 1.0, which means about 9% at a 7% fall or 14% at 15%. [A]

### Profit every year
| Reward | 0.8 | 1.0 | 1.5 | 2.0 | 2.5 |
|---|---|---|---|---|---|
| Chance of a losing year | 14.5% | 10% | 4% | 1.2% | 0.2% |
| Ten winning years in a row | 22% | 34% | 68% | 89% | 98% |

Assumes a constant reward.

### Shape and order at the same reward of 0.8
| Kind of returns | Fall at 15% swing | Return at a 10% fall | Reward for 30% at 10% |
|---|---|---|---|
| Ordinary | 23% | 8.8% | 2.2 |
| Rare big losses | 26% | 7.8% | 2.85 |
| Rare big wins (trend) | 19% | 9.9% | 1.8 |
| Bad days tend to be followed by good ones (link −0.1) | 20% | – | 2.05 |
| Bad days followed by bad ones (+0.1) | 26% | – | 2.4 |

- **Trend convexity is worth about +1 point at a 10% fall.** Trend rules make rare big wins by construction. [E, Sepp and Lucic 2026, arXiv 2607.19497, abstract read] The price is giving back open gains: 83 of MINT's 160 fall-points. [E, DRAWDOWN-1]
- **Tail hedges.** A hedge costing 1% a year must cut swing from 15% to 13.7% merely to break even. Put spreads and the collar hurt MINT. [E, DRAWDOWN-1] AQR finds the cost advantage favours trend over puts (extract).
- **Floor under the high.** +0.3 to +1.0 at the same rare bad fall, nothing at the typical fall. [E, GRAND-4]
- **Capital efficiency.** Futures-type incomes need only margin, so T-bill interest is kept and rewards add up. It adds margin-call and custodian risk. [A]
- **Rebalancing premium.** At swings of 30% and 15% it is about 1.3 points against the average of the two growth rates. It is already inside MINT's results. [A]

## B. Market dependence
### Chain of whys
1. Why do different incomes behave alike? Most pay for holding what others want to drop in a panic. [A]
2. Why the same moment? The same leveraged firms hold them. When funding tightens, they sell everything. Theory: Brunnermeier and Pedersen 2009 (extract). Evidence: the chance that a hedge-fund style has an extreme bad month rises from 2% to 21% as the other seven styles do (Boyson, Stahel, Stulz, extract). [E]
3. Why does nobody remove this? Someone must hold risk when all want out. **UNIVERSAL for incomes that depend on funding. UNTESTED for incomes triggered by weather, court or deal dates, or users' mistakes.**
4. Why does MINT feel it so strongly? 195 coins behave like 4.8 markets, 117 others like 5.8. [E, Round IV] More symbols are not more bets. **MINT's limit: it searched mostly for new price signals, not new payers.**

A calm-time correlation misleads. Six incomes of 0.5 that look unrelated have a joint reward of 1.22. If a quarter of each one's variance comes from one shared shock, it is 0.82: **the diversification gain is gone.** [A]

### Who really pays?
Links and rewards are my judgements [A] unless marked. "Net reward" is after costs and shrinkage.
| Income | Who pays, why | Loss trigger | Link with Bitcoin trend | Net reward | Capacity, access | Past MINT test: adequate? |
|---|---|---|---|---|---|---|
| Broad futures trend, incl. shorts | Hedgers, slow investors | Choppy markets | 0.1–0.2 | 0.2–0.35 | Large; funds, or about $100k+ | **No.** 0.11 (0.28) since 2012 had 28% power for 0.3 |
| Small commodity markets, trend | Producers; big funds do not fit | Chop, gaps | 0–0.1 | 0.2–0.5 | Small; data and access hard | Not separately tested [U] |
| Carry: bonds, FX, commodities | Borrowers, hedgers | Recession, funding squeeze | 0.1–0.2, higher in panic | 0.1–0.3 | Large; futures | **Weak.** Factors −0.07 (0.29), FX +0.84 points (1.04) |
| Selling volatility, capped loss | Worried holders | Crash | 0.1–0.3 | 0–0.2 | Options | Fair for shares: −0.04 (0.17), 55% power at 0.3 |
| Catastrophe insurance | Insurers with legal capital needs | Storm, quake | About 0 (0.07 measured) | 0–0.4 | US fund or ETF | **No.** 0.70 (0.50) |
| Merger arbitrage | Holders wanting certainty | Deal breaks, crash | 0.1–0.2 | 0.1–0.3 | Funds | Partly; +0.5 to 0.7 with worse falls |
| Closed-end fund gaps | Impatient small sellers | Gaps widen in panic | 0.1–0.2 | 0.2–0.4 | $ limited; costs decide | Adequate: +1.57 (0.94), then +3.2 (0.39) against peers, unhedged |
| Index changes, forced flows | Index funds | Crowding | 0 | About 0 | – | Month-end +1.15 (1.07): weak |
| Futures basis, funding | Leveraged buyers | Exchange failure, squeeze | 0.3+ in booms | 0.2–0.6 | US futures possible | Good: +0.8 (0.3) on its own money since 2022 |
| New coin contracts, short | Early buyers | Squeeze (+348% once) | 0–0.2 | 0–0.4 | $1–2m; exchange | **No.** 27% power at half the measured size |
| Resting prediction-market bids | Careless orders | Cancellation, informed trader | About 0 | High, dollar-capped | $2,000 a year; legal access open | Prices yes; fills no |
| Crash orders | Forced sellers | Fall continues | About 0 daily, high in crash | +0.5 point | Small | Good on price, no live fills |
| Lending, credit | Borrowers | Default, recession | Higher in panic | 0–0.3 | Funds | Slightly |
| Litigation, royalties | Parties needing cash | Verdict, volume | About 0 | Unknown | Locked, opaque | Untested; cannot be judged |
| Staking | Coin issuance | Coin falls, no fast exit | High | 0–0.2 hedged | Easy | Fair: +3.7 (2.3) hedged, all from the assumed reward |
| Share factors | Biased investors | Crowded exit | 0.1 | 0–0.2 | Large | Weak: 0.57 (0.74) |
| Odd-lot tenders, SPAC cash value | Companies, rushed sellers | Offer withdrawn | About 0 | High, dollar-capped | A few hundred to thousand dollars | **Never tested** (blocked: no data) |

Outside evidence (extracts):
- Carry's bad times coincide with global recessions (Koijen and others). Merger arbitrage behaves like selling index puts (Mitchell and Pulvino).
- The SG Trend fund index had a Sharpe near 0.3 from 2000 to early 2024 (AQR, Invesco). Smaller commodity markets trended better (Babbedge and Kerson, who work in that business).
- Option-selling profit has been near zero for 15 years (Dew-Becker and Giglio). Index-addition gains fell from 7.4% to under 1% (Greenwood and Sammon). Published share signals lose 58% (McLean and Pontiff).
- Catastrophe bonds were not immune in 2008 (Carayannopoulos and Perez).
- Crypto carry is paid by trend-chasing small investors (BIS paper 1087).

**Independent by mechanism:** catastrophe insurance, users' mistakes on prediction markets, corporate offers, perhaps small commodity trends. **Same panic in different clothes:** carry, credit, volatility selling, mergers, fund gaps, share factors, crash orders.

**Correction.** "Nothing left" in futures trend is too strong: the test cannot exclude 0.5. Joined with an outside expectation of 0.30 (0.20) it gives about 0.24. [A]

## Ranked solutions
Targets: P profit, D drawdown, C yearly consistency, I prediction, L learning (0–3). Benefits are points a year at the same typical fall of about 19% (roughly half that at 10%), after shrinkage. Do not add them.

| # | Solution and benefit | Evidence, past attempts | Information needed | Test, power, pass mark, time | Priority, feasibility | P D C I L |
|---|---|---|---|---|---|---|
| 1 | **Halve trading costs.** +0.5 to +1.1; works like adding an unrelated 0.36 income | [E] Half costs = +1.1, on one history (Round IV M13). Resting orders alone gave little | Country, exchanges, fee tier, real quotes | Paired paper fills against the current route. Pass: at least 0.02% saved per order with misses counted. 3–6 months | 1, high | 2 1 1 0 1 |
| 2 | **Shared-shock budget.** Classify each income by payer and loss trigger; cap total loss if one trigger hits all. Typical fall 0; rare fall 1–3 points smaller | [E] shared panics; [A] size. Round IV stress tests covered events, not a cap by trigger | Holdings, custodians, triggers | Arithmetic stress table, no return test. Pass: any single trigger costs under an agreed limit. Weeks | 1, high | 0 3 2 0 1 |
| 3 | **Broad trend with shorts, incl. small markets.** 0 to +1.0, middle 0.4 | [E] about 0.3 in fund indexes; MINT 0.11 (0.28), underpowered | Dated contracts of unused small markets, true costs | One look, one frozen rule, only markets never used. About 10–15 independent bets a year. Needs 69 years for 0.3 alone, so pass = combined estimate above 0.2 net AND correlation under 0.2. 1–2 months | 2, medium | 2 2 2 0 1 |
| 4 | **Small-dollar basket:** event bids, crash orders, odd-lot tenders, SPAC cash value. +0.5 of the account, plus $0–5,000 a year, middle $2,000 (4 points at $50k, 0.2 at $1m) | [E] bids passed on Kalshi and Polymarket; crash orders +0.5. Failure so far: no real fills, access uncleared | Legal access, live fills, filings list | Record 300+ would-be fills and cancellations. Pass: lower 95% bound above zero after cancellations. 6–12 months. Tenders: list every offer in 10 years, no selection | 2, high if account is small | 2 1 2 0 1 |
| 5 | **Catastrophe insurance, conditional.** 0 to +1.5, middle 0.4 | [E] 0.70 (0.50), link 0.07. Minimum $25m or $250k; ETF is new and costly | Expected loss, spread and fee now; country | No backtest. Rule: buy only if spread − expected loss − fees exceeds 2%. Proof takes 25+ years | 3, medium | 1 2 1 0 0 |
| 6 | **Futures-basis reserve on idle cash.** +0.1 to +0.4 of the account | [E] +0.8 (0.3) on its own money since 2022 | Running paper tests | FWD-REGULATED and FWD-RESERVE. Looks at 12, 24, 36 months | 3, running | 1 1 1 0 0 |
| 7 | **New-contract shorts.** 0 to +0.7 | 10.2 (4.9); second exchange 0.9 (4.3) | 424 later listings (locked; owner's decision 25) | One look. About 75% power if the full size is real, 30% at half. Pass: lower bound above zero without the best three months | 3, medium | 1 0 1 0 0 |
| 8 | **Shape control: floor under the high.** +0.3 to +1.0 at the same RARE fall, 0 at the typical | [E] GRAND-4 | Accepted worst fall, restart rule | Owner's choice of risk, not proof of skill | 4, high | 0 2 0 0 0 |

**Not recommended now:** put hedges, volatility selling, index changes, share factors, merger and credit funds, staking. They are priced away or share the panic trigger. That is not proof of impossibility.

### Why each could fail, one level deeper
1. **Costs:** patient orders miss the biggest moves, because prices run away exactly when MINT is right. Deeper: the seller of patience is chosen by better-informed traders.
2. **Shock budget:** unknown links appear only in a crisis. Deeper: owners' borrowing is not public.
3. **Trend:** small markets were small because they were costly. Deeper: a big spread is the maker's pay for the same risk.
4. **Small basket:** errors are cancelled, or a faster bot takes them. Deeper: only the absence of large rivals protects it.
5. **Insurance:** premiums fall after quiet years. Deeper: money chases good records, so the best-looking record comes just before poor pay.
6. **Basis:** pay vanishes when Bitcoin buyers lose interest, exactly in MINT's bad years. It shares its payer with the trend.
7. **New shorts:** one squeeze can erase years, because losses are unlimited.
8. **Floor:** it locks in losses before rebounds.

### Judge the basket, not each income
One income of 0.3 needs about 69 years to prove; 0.5 needs 25. Eight separate incomes of 0.3 need 9 years together, or 15 at correlation 0.1. So fix a small basket in advance by **mechanism**, give each a small equal risk share, and test it as one. [A]

## Verdict
| Mechanism | Class |
|---|---|
| The reward per unit of risk is stuck at 0.8 | MINT's own limit |
| All incomes crash together | Universal for funding-based incomes; UNTESTED for others |
| 30% at a 1% fall | Not reachable with slow incomes of any realistic number; needs a different business |
| 30% at a 10% fall | Not excluded by mathematics; no known route for MINT today |
| Separate incomes of 0.3 to 0.5 exist for a small account | UNTESTED, the most valuable open question |

**What decides most:** country, permitted venues and account size. Solutions 1, 4 and 5 depend on them.

Sources: [funding](https://econpapers.repec.org/RePEc:oup:rfinst:v:22:y:2009:i:6:p:2201-2238) [contagion](https://www.nber.org/papers/w14068.pdf) [carry](https://econpapers.repec.org/RePEc:nbr:nberwo:19325) [SG Trend](https://theideafarm.com/alternative-investment/you-cant-always-trend-when-you-want/) [small markets](https://www.cmegroup.com/education/files/trends-not-dead-babbedge-kerson-2019.pdf) [mergers](https://econpapers.repec.org/RePEc:bla:jfinan:v:56:y:2001:i:6:p:2135-2175) [options](https://www.chicagofed.org/publications/working-papers/2025/2025-17) [index](https://papers.ssrn.com/abstract=4294297) [catastrophe](https://link.springer.com/content/pdf/10.1057/gpp.2014.14.pdf) [decay](https://law-journals-books.vlex.com/vid/does-academic-research-destroy-855658380) [crypto carry](https://www.bis.org/publ/work1087.pdf) [falls](https://papers.ssrn.com/abstract=874069) [hedges](https://www.aqr.com/Insights/Research/White-Papers/Tail-Risk-Hedging-Contrasting-Put-and-Trend-Strategies) [trend shape](https://arxiv.org/abs/2607.19497)
