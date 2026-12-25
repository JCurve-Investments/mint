# FINAL: the refined candidates, joined with Round III (25 December 2026)
Simulated, never traded; nothing after 30 June 2025 in any figure. Points = percent of the account a year; errors in brackets (91-day blocks). "Past" = 1 January 2020 to 26 June 2025 with all identified costs. "Planned" = 14% for full-size MINT (7 to 22), +.5 a year for the cheaper form (0 to 1.2), crash orders .5, event bids and thin pairs 0, falls by review B's method (my simulator returns its table within .3).

## Answer
1. **The refinement removes a danger; it doesn't create a new income.** Refined GROWTH: planned 13.5% a year (was 13.0) with a typical worst fall of 14, but the largest loss from one failing company drops from 62 to 19.
2. **No design is truly better.** Full trend plus crash orders earns more only because it is larger (-.06 (.02) at equal swing). For a small account 60% of refined MINT with the 200-day rule does what CORE does, without its $250,000 insurance fund.
3. **30% with a fall under 1% had a chance of 0 in 20,000 simulated five-year histories** of every candidate. A planned fall of 1% buys 3.9% a year.
4. **The low funding rule is insurance, and Bitcoin's past did not pay for it:** -.16 (.09) a year.

## 1. Candidates (all rows, each year and ranges: `out/candidates.csv`)
| | MINT original → refined | CORE original → refined | GROWTH original → refined | Full trend + crash orders | Refined CORE, no insurance fund | 60% refined MINT + 200-day |
|---|---|---|---|---|---|---|
| Gross / costs | 28.0 / 2.9 → 28.3 / 1.7 | 17.2 / 1.0 → 17.3 / .5 | 25.2 / 2.4 → 25.5 / 1.4 | 28.2 / 1.5 | 17.0 / .5 | 17.3 / .8 |
| **Net, past** | 25.0 → 26.6 | 16.2 → 16.8 | 22.8 → 24.1 | 26.6 | 16.4 | 16.4 |
| Fall at closes / inside the day | 12.5 / 13.9 → 11.9 / 13.7 | 5.7 / 6.7 → 5.6 / 6.7 | 8.6 / 9.9 → 8.4 / 9.7 | 9.4 / 10.9 | 5.7 / 6.7 | 5.4 / 6.3 |
| Sharpe / Sortino | 1.5 / 2.3 → 1.5 / 2.4 | 1.6 / 2.4 → 1.6 / 2.5 | 1.5 / 2.4 → 1.6 / 2.6 | 1.6 / 2.6 | 1.6 / 2.4 | 1.6 / 2.5 |
| 2022, worst year | -9.8 → -8.9 | -2.3 → -2.0 | -3.6 → -2.8 | -3.4 | -1.3 | -1.3 |
| Best five periods' share of profit | 88 → 86% | 79 → 79% | 85 → 83% | 84% | 79% | 81% |
| Unseen Bitcoin -50% day, largest / average | 21 / 14, no change | 18 / 10, no change | 25 / 18, no change | 27 / 19 | 18 / 10 | 13 / 8 |
| **Largest loss, one company fails** | 58 → 21 | 38 → 25 | 62 → 19 | 21 | 25 | 13 |
| After hypothetical tax, past: 30% on net gain / on every win | 17.8 / 9.6 → 18.9 / 11.1 | 11.5 / 2.6 → 11.8 / 3.1 | 16.1 / 9.2 → 17.1 / 10.6 | 18.9 / 11.5 | 11.6 / 2.9 | 11.6 / 7.4 |
| **Planned return** (90%) | 13.7 → 14.2 (3 to 28) | 10.2 → 10.5 (4 to 19) | 13.0 → 13.5 (4 to 26) | 14.7 (4 to 29) | 10.1 (4 to 18) | 9.5 (3 to 17) |
| Planned, same two taxes | 9.7 / 1.6 → 10.1 / 2.3 | 7.2 / -1.9 → 7.4 / -1.5 | 9.2 / 2.3 → 9.6 / 3.0 | 10.4 / 3.0 | 7.2 / -1.6 | 6.7 / 2.6 |
| **Planned typical fall, 5.5 / 10 years** | 19 / 22 → 19 / 22 | 9 / 11 → 9 / 10 | 14 / 17 → 14 / 17 | 16 / 19 | 9 / 11 | 9 / 11 |
| Missing to 30% / to a 1% fall | 16 / 18 | 20 / 8 | 17 / 13 | 15 / 15 | 20 / 8 | 21 / 8 |
| Smallest account | $10,000; refined $50,000 | $2.5 million | $20,000; refined $50,000 | $50,000 | $50,000 | $25,000 |

- **Words.** Trend: supported by independent historical evidence on other coins, its level unconfirmed. Cheaper form: confirmed as arithmetic against the strict record. Crash orders, reserve and insurance fund: promising but unconfirmed. **Forward evidence: too new to count**; I did not open the paper records.
- **Worst markets:** in the two bear quarters MINT lost at a yearly pace of 23 to 25, GROWTH 18 to 19, CORE 10. **Capacity (my estimate):** crash orders lose about two fifths of their income at $1 million of waiting dollars, so GROWTH and CORE reach about $10 million; MINT tens of millions.
- **Tax cases are hypothetical and assume no country.** Taxing every win without relief ruins the hedged pair and the reserve, because one leg always wins; CORE would then lose money at the planning level. Crash, reserve and insurance income are taxed roughly.
- **A correction to both rounds.** Round III shows a fall of 12.6 for MINT, this round 11.1 to 11.2. Both are right: 11.2 uses the gold future, 12.5 the gold fund that one would hold. The refined fall is 11.9 in funds, not 11.0. My table uses the fund for everybody. The same holds for a company's loss: after the repair the largest single holding is one gold fund (21), not an exchange (17). One broker still holds most of the money.

## 2. Frontier (`out/frontier_final.csv`)
| Fall wanted | Planned mix: trend / crash dollars / reserve, rest T-bills | Planned return (90%) | Typical fall 5.5 / 10 years | Chance to stay under | 80% sure: return | Best past return / its chance to stay under | Bitcoin -50% day | One company |
|---|---|---|---|---|---|---|---|---|
| 1% | 10 / 4 / 40 | **3.9** (2.3 to 5.7) | 1.0 / 1.1 | 52% | 3.6 | 6.1 / 13% | 4 | 20 |
| 2% | 18 / 8 / 40 | **5.1** (2.5 to 8.0) | 1.9 / 2.1 | 56% | 4.6 | 9.6 / 3% | 8 | 20 |
| 3% | 24 / 10 / 40 | **5.9** (2.6 to 9.8) | 2.7 / 3.1 | 60% | 5.5 | 12.1 / 4% | 11 | 20 |
| 5% | 36 / 10 / 40 | **7.4** (2.6 to 13.2) | 4.7 / 5.3 | 58% | 6.7 | 16.2 / 5% | 13 | 20 |
| 7.5% | 52 / 10 / 40 | **9.4** (2.5 to 17.8) | 7.4 / 8.6 | 52% | 8.2 | 21.8 / 4% | 17 | 20 |
| 10% | 66 / 10 / 20 | **11.0** (2.2 to 21.9) | 9.9 / 11.5 | 51% | 9.4 | 26.8 / 6% | 20 | 14 |

The reserve adds only .1 to .5 and puts 20 points with one short fund, so **leave it out at small targets** (3.7, 4.9 and 5.7 at 1, 2 and 3%). Event income and the insurance fund are not in it. The two extreme losses break every target up to 10% (the company column without the reserve would be 2 to 14).

## 3. Low funding rule
**Rule.** Each day add (funding - T-bill rate - .7) / 365. Swap the pair for contracts and T-bills when the sum has fallen .5% below its best since the last switch; return when it has risen .5% from its lowest.
| | Always on, against T-bills | The rule saves |
|---|---|---|
| Funding -5% for 3 / 6 / 12 months | -.9 / -1.9 / -3.8 | +.5 / 1.4 / 3.3 |
| -12% for 3 / 6 / 12 months | -1.6 / -3.2 / -6.4 | +1.1 / 2.7 / 5.9 |
| 0% for 3 / 6 / 12 months | -.5 / -.9 / -1.9 | 0 / .5 / 1.4 |
| 2 / 3 / 4% for three years, T-bills 4.3% | -3.4 / -2.3 / -1.1 | +2.9 / 1.8 / .7 |

(Points of the account in total.) **Evidence:** 30 coins used to choose, +2.6 (.5) per dollar of the pair; 30 unused coins, +6.5 (1.9), 27 of 30 better. **Bitcoin:** -.09 (.07) by the simple formula, -.16 (.09) in the complete ledger, worst year -.53. My mark was under .10, so **it does not pass.** At a .40% coin fee it costs .33. It pays only if a spell like three months at -12% comes about every seven years. Word for Bitcoin: promising but unconfirmed. With coin fees up to .10% it is a fair optional insurance; above that, keep the pair on and accept the bad months. I haven't checked what the rule would say today.

## 4. Round III and this round (`out/integration.csv`)
| Finding | Points | With the refinement | Word |
|---|---|---|---|
| Crash orders | .5 (0 to 1) | Complement. Conflict only if the same dollars back the short | promising |
| Event bids; thin pairs | 0; 0 | Complement; overlap with crash orders (same dollars, same hours) | blocked (law); cannot tell |
| 3-year sharing; MIX3; agreement rule | 0 | No use for MINT, which has one income of each kind; the clues would change decisions | no; promising; cannot tell |
| SPREAD; company limits | 0, safety | The refined form gives a lower limit (17 to 21 against 25) without changing a signal | SPREAD no; limits confirmed as arithmetic |
| One dollar pot | 0 | alloc's stacking gain of .5 *is* the crash income; count it once | no |

**Where the rounds disagree.** (a) *Fall of MINT:* see part 1. (b) *Reserve switched on above 10% funding (III) or pair always on (this round):* always on is right for MINT's own pair; the switch skips funding between T-bills and 10%. (c) *Company safety by SPREAD or by the refined form:* the refined form. (d) *4.7% planned under a 1% fall (III), 4.3 (alloc):* 3.9; both used milder falls and III counted the insurance fund.

## 5. Is the whole more than the parts? (`out/ablation.csv`, `out/monte_carlo_5y.csv`)
**In return no, in risk yes.** GROWTH's parts add up exactly (19.9 = 19.9 over T-bills), but the falls of the parts alone sum to 15.4 and the whole fell 8.5: gold came at no extra fall.
| Taken out of Refined GROWTH | Return it adds | Fall it adds | At equal swing | | Taken out of Refined CORE | Return | Fall | At equal swing |
|---|---|---|---|---|---|---|---|---|
| Bitcoin trend | +17.1 | +3.7 | +8.5 (7.7) | | Bitcoin trend | +10.2 | +2.5 | +3.6 (4.8) |
| Gold trend | +4.8 | -.4 | +2.2 (2.0) | | Gold trend | +3.0 | +.2 | +1.4 (1.3) |
| 200-day rule | -.4 | -2.1 | +.4 (1.4) | | 200-day rule | -1.1 | -1.3 | -.2 (.6) |
| Brake | -3.4 | -.2 | -1.2 (1.2) | | Fund reserve | .0 | .0 | +.2 (.2) |
| Pair, 3% / real funding | +.2 / +4.5 | +.1 / -.3 | +.1 (.1) / +3.7 (1.0) | | Insurance fund | +.4 | -.1 | +.3 (.2) |
| Crash orders | +.6 | .0 | +.6 (.2) | | Crash orders | +.6 | .0 | +.5 (.2) |
| Cheap gold / zone / collateral / pair trades | +.4 / .2 / .3 / .4 | about -.1 | +.3 / .0 / .2 / .3 | | Cheaper form | +.5 | -.1 | +.4 (.1) |
| Several companies | 0 | 0 | company loss 39 → 19 | | Two keepers | 0 | 0 | company loss 38 → 25 |

CORE's reserve earns nothing here and holds 25 points in one short fund: it is the part I would drop first. The brake looks costly, but the error is as large as the effect.

**Five years, planned, companies may fail** (exchange 1%, coin keeper .5%, fund or broker .1% a year: assumed)
| Chance of | 30% / 1% | 20% / 10% | 15% / 10% | 10% / 5% | Losing money | A fall over 30 |
|---|---|---|---|---|---|---|
| MINT, original → refined | 0 | 1.3 → 1.5% | 1.6 → 1.8% | 0 | 8 → 6% | 13 → 9% |
| CORE | 0 | 5 → 5% | 16 → 17% | 1 → 2% | 2.5 → 1.8% | .3 → .1% |
| GROWTH | 0 | 6 → 6% | 9 → 9% | 0 | 7 → 4% | 7 → 2% |
| Full trend / 60% version | 0 | 4 / 4% | 5 / 13% | 0 / 1% | 4 / 3% | 5 / 1% |

## Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | A band on 14-day funding protects the pair | 30 coins, Bitcoin, assumed paths | +2.6; -.03 (.06); saves 33% of six months at -5% | A level can't see small losses that last, and waits for 10% to return | Count the sum of what is lost | 75% of that loss saved, 79 to 86% at 2 to 3% |
| 2 | The sum rule is nearly free | 30 unused coins, Bitcoin | +6.5 (1.9); -.09 (.07) | The simple formula left out idle margin cash | Complete ledger | -.16 (.09): mark missed, optional only |
| 3 | The two rounds' MINT differ by an error | Both gold prices in one ledger | 11.2 and 12.5 | Candidates were on two gold prices | Fund closes for all | MINT refined 26.6 / 11.9 |

**Limits.** The levels of all beliefs and failure chances are assumed. The rule's second look at Bitcoin came after the first. Parts of the refined CORE and GROWTH series come from alloc/ and safe/; I rebuilt GROWTH within .12 a year. Reserve and insurance money at the time of a fund failure are averages. No independent rebuild of this folder yet. Code: `code/`, runs in the order p1a to p1e, p3 to p6.
