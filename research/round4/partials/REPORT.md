# The eight "partly covered" topics, finished (ROUND4, 25 December 2026)
Simulated on past prices, never traded; nothing after 30 June 2025. Points = percent of the account a year; errors in brackets (91-day blocks). "Same swing" = equal daily risk. "Bad fall" = the worst fall that 1 ten-year history in 20 exceeds. Earlier rounds registered 218 tests, about 616 on real markets. MINT is planned at 14% a year (7 to 22); round4/plan now says 12.

## Answer
1. **Taking profits out does not help. A floor that follows the high does.** With a size that shrinks as the account nears a line 10% under its high, the planned return is 7.5% a year for a bad fall of 8.4%. A constant size with the same bad fall earns 5.7%. This is a better shape, not skill, and it is simulated.
2. **An old finding is wrong.** The brake's "cost" of .035 to .060 Sharpe (refine/decide) is a measuring fault. On shuffled days, where nothing can be learned, the same comparison shows the same cost.
3. **Missed rises cannot be caught more cheaply.** Five rules, one for each cause, all fail on 547 little-used markets.
4. **MINT is not limited by thin markets below about $70 million.**
5. **Moving weights lose or add nothing** in 400 pairs of markets. Keep fixed weights.

## 1. Compounding and taking profits out
*Aim:* does compounding need a rule? *Missing:* any rule. *Why it stopped:* only the past cost of sweeping was computed. *Could it change the conclusion?* Yes, and it does for the worst case.

**What a pot is.** The total earns T-bills plus (share still in trading) x (MINT above T-bills). A pot is therefore only a smaller size that depends on the past. If MINT's reward has no memory, no such rule can add return; only the shape can change.

| 6,000 planned ten-year histories | Return (90%) | Middle / bad fall | Ends below start | Ever 10% under start | Fall over 10% | Against a constant size: same middle fall | same bad fall |
|---|---|---|---|---|---|---|---|
| Full MINT | 13.8 (1.8 to 28) | 24 / 40 | 2.4% | 29% | 100% | | |
| Constant 40% | 7.2 (2.5 to 12) | 8 / 14 | .4% | 2% | 28% | | |
| Constant 30% | 6.1 (2.6 to 10) | 6 / 10 | .1% | .1% | 4% | | |
| Half of every new high put away | 11.5 (2.4 to 20) | 17 / 34 | 1.8% | 26% | 96% | +.3 | -.5 |
| The same, put back after a 10% fall | 13.2 (1.9 to 23) | 22 / 40 | 2.3% | 28% | 96% | +.1 | -.4 |
| Half the year's gain taken out yearly | 11.8 (2.3 to 21) | 19 / 35 | 1.9% | 28% | 98% | +.1 | -.5 |
| Floor at the starting capital, 3 x cushion | 12.8 (1.2 to 27) | 21 / 34 | **0%** | 6% | 100% | +.2 | +.9 |
| **Floor 10% under the high, 5.5 x cushion** | 7.5 (2.5 to 14) | 7 / 8 | .1% | 0% | 0% | +.8 (.03) | **+1.8 (.03)** |
| Floor 15% / 20% under the high | 9.4 / 11.2 | 11 / 13; 16 / 18 | .5 / 1.3% | 4 / 15% | 85 / 100% | +.9 / +.8 | +2.5 / +3.1 |
| Half Kelly by belief; a third after doubling | 9.0; 10.5 | 14 / 22; 19 / 39 | .2; 2.4% | 4; 29% | 91; 92% | -.7; -1.2 | -.1; -2.8 |

- **Why sweeping fails:** it makes the size small after good years and leaves it large in histories that start badly. A floor does the opposite.
- **What spoils the floor.** The +1.8 becomes 1.2 with a Bitcoin halving day at 1% a year (the bad fall is then 11, not 8), 1.2 with no memory at all, 1.0 with 60% of the income, and 1.5 with monthly checks. In 8% of histories it ends poorer than the constant size. It gives a better balance, not a promise. The small errors cover simulation luck only.
- **On MINT's real days** the 10% floor gained 1.6 (1.3) at equal fall since 2015 and lost .2 since 2020: cannot tell. All 24 neighbours gained at the same bad fall.
- **Starting capital:** a floor at the start removes the chance of ending ten years below it, unless a jump goes through it. The price is a poorer bad case (1.2 against 2.3 a year).
- **Do trend books have memory?** On 547 little-used markets a 15% floor earned .64 (.28) points more than on shuffled days, a sweep .21 (.10) more; after correction for five tests p is .10. Promising, unconfirmed, not counted.

*Final word:* sweeping, refilling, goals and belief: **no**. Fall floors: **supported by arithmetic, untested on new days**. They matter only if AP sets a limit that must rarely be broken.

## 2. Missed chances
*Missing:* the list and a rule for each cause. *Why it stopped:* only re-entry and waiting had been tested. *Could it change the conclusion?* No, as it turned out. All 106 rises are in `out/missed_rises.csv`.
Since October 2015 Bitcoin rose 10% or more 88 times. MINT caught over half of 15 and almost nothing of 32, but 45% of the points in rises over 50%. Gold: 18 rises, 11 caught over half, 1 missed.

| Bitcoin, points a year | Missed in rises | Saved outside them | Net lost | Rule tried | Sharpe gain | Shuffled days |
|---|---|---|---|---|---|---|
| Signal off (late 44.6, out early 10.1) | 54.7 | 51.3 | 3.4 | buy after a 10% rise; buy again above the old high | -.036 (.046); -.001 (.004) | +.043; +.001 |
| Size held back by volatility | 33.6 | 22.2 | 11.4 | size from down days only | -.046 (.021) | -.003 |
| Brake | 6.9 | 3.5 | 3.4 | halve less | +.031 (.013), Holm .055 | **+.029** |
| Cap | 1.7 | .2 | 1.5 | none | .000 (.001) | .000 |
| Band | -.6 | -.2 | -.3 | none | -.002 (.009) | -.003 |
| 200-day rule (its own version) | 3.8 | 3.0 | .8 | round4/fulltrend | | |

A full half held always would have made 145 in the rises and lost 101 outside; MINT made 48 and lost 24. Net losses are not mistakes: a smaller size always "loses" in a market that rose. *Root cause:* a rise looks like any other rebound until it is about 10% old, and then catching it costs what it saves. **No.**

**The measuring fault.** Judged on one finished history against a constant size of the same average, a rule that cuts after losses looks bad even in pure chance, because unlucky histories spend more time cut. On shuffled days a brake "costs" .02 to .06 Sharpe; on real days the same. Real less shuffled: +.003 (.016). The brake is free insurance. Any earlier "same average exposure" or "same swing" verdict on a rule that depends on its own losses should be read again; rules that do not look at their own losses are unaffected.

## 3. Twelve kinds of loss, and capacity
*Missing:* delay, gaps, thin markets and hidden leverage apart. *Could it change the conclusion?* Only for large accounts. MINT's 21 falls lost 164 points. Table: `out/twelve_losses.csv`.
- **Adding up:** one large position turning 57, shocks 57, false starts 32, gold 13, costs 8, less funding and interest.
- **Overlapping:** from each trade's top to its sale 185 (partly offset by gains); weekends 18, which is 13% of the Bitcoin loss in 29% of the hours; gold's closed hours 7. Weekends and closed hours also *earned* 6.4 and 3.4 a year.
- **The machine's own delay is nearly free:** 6 hours late .1 a year, 24 hours late .7. The delay that costs is waiting for proof that the trend is over.
- **Not in the record:** thin markets (below), hidden leverage and company failure (scenarios in refine/falls and safe2).

| Account | Typical order | Kraken or Binance cost, normal / weekend / worst 1% / 5 Aug 2024 | Impact a year (half to 1.5 x) |
|---|---|---|---|
| $10,000 | $485 | .5 / .5 / .5 / .5 | .01 |
| $100,000 | $4,900 | .5 / .5 / .5 / .5 | .03 (.01 to .04) |
| $1 million | $49,000 | .5 / .5 / .6 / 1.7 | .08 (.04 to .13) |
| $10 million | $490,000 | 1.5 / 1.4 / 1.3 / 5.4 | .26 (.13 to .40) |
| $100 million | $4.9 million | 4.8 / 4.4 / 5.2 / 17 | .83 (.42 to 1.25) |

Costs are hundredths of a percent of the order, the dearer of eating the resting book and the square-root law. Kraken's own book is thinner: $1 million costs 3.4 normally, 10.8 in the worst 1% of hours and 137 once. The record already charges .71 a year beyond the fee, which covers impact up to about $70 million. One point a year is reached at $144 million (61 to 576), and near $35 million if everything had to go through Binance's coin market. Weekends are not thinner. Crash orders are not included (about $1 million).

## 4. Moving weights
*Missing:* years before 2020 and other markets. *Could it change the conclusion?* Only with a clear gain. Sharpe gain over equal money (400 random pairs; a second draw agrees):

| | Coin + other (like MINT) | Other + other | Coin + coin | MINT since Oct 2016, points at the same swing |
|---|---|---|---|---|
| Inverse risk | -.160 (.105) | -.040 (.021) | +.006 (.025) | -2.8 (2.9) |
| Better past year gets more | -.064 (.033) | -.025 (.016) | -.096 (.038) | -1.0 (1.4) |
| Less after its own fall | -.069 (.022) | -.025 (.011) | -.066 (.015) | -1.1 (1.0) |
| Smallest swing given the link | -.251 (.141) | -.028 (.022) | +.001 (.031) | -7.2 (4.8) |
| Belief, pulled to the average | -.086 (.060) | -.007 (.006) | +.002 (.006) | -2.3 (1.9) |
| Fixed inverse risk | -.136 (.093) | +.002 (.006) | +.007 (.009) | -3.6 (2.9) |

"Less after its own fall" may be hurt by the measuring fault above. In made-up pairs whose rewards really wander, the belief scheme gains .044 (.007) over fixed weights, so the test can see it. *Root cause:* rewards of trend books do not wander enough to be learned. **No; keep 50/50.**

## 5 to 8
(Aim, gap, reason it stopped, root cause and final word for all eight topics: `out/topics.csv`.)
- **Six value measures.** Of 79 empty cells 63 cannot change a verdict and 16 are blocked (`out/value_measures.csv`). The one open ceiling: if an income dies at 5% a year, knowing at once is worth .2 a year if it then earns nothing and .7 if it goes on losing 2.5. One false year out of the market costs .8.
- **Survivors.** 127 of 458 coin series ended (8% a year). The trend rule's Sharpe is .36 with dead coins, .34 without: no change. **Choosing by size today is what flatters:** .88 for the 50 largest survivors and .91 for the ten coins MINT studies quote (.68 (.15) for ten random coins listed before 2021). Trend less holding is .14 with the dead and .17 without. Exits, brake and allocation verdicts stand; levels quoted from the ten coins should be cut by about a quarter. For shares and funds no dead markets are available: not corrected.
- **Registry.** 15 of 27 rows corrected or added: `out/registry.csv`.
- **Second author.** CORE, rebuilt from raw prices: 16.6% with a fall of 5.5 (recorded 16.2 / 5.7; gap .3 (.3), daily link .992); crash orders and insurance fund taken as recorded. Tax of 30% on every win, MINT: 8.9% (recorded 9.6; 8.7 to 9.4 depending on how small resets are treated). Both stand. Still one author: the ablation table and tax for the other candidates.

## Cycles
| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | Some path rule beats a constant size | 14 rules, planned histories | floors +1.4 to +1.8 at the same middle fall | income was taken off evenly, a false steady loss on idle days | take it off by risk | +.8 to +.9; full-size fall 24 instead of 26 |
| 2 | The rest comes from memory in trend books | 185 markets, shuffled copies | shuffled days also gave a "result" | comparing on one finished history is biased | subtract the shuffled copies | +.64 (.28) on 547 markets; the brake's cost vanishes |
| 3 | Real frictions kill the floor | jumps, late and rare checks, lower income | +1.0 to +1.8 at the same bad fall | a halving day jumps the floor | state the bad fall as 11, not 8 | useful, not safe |
| 4 | Dead coins change the panels | 458 coins | basket Sharpe .59 instead of 1.20 | relaunched coins (LUNA and five others) read as gains | cut the series there, run topics 1, 2, 4, 6 again | 1.10; no verdict changed |

## Limits
Floors were tested only on MINT alone, not on CORE or GROWTH. Impact uses a general law and resting orders, not real MINT orders. Panels are little used, not fresh; only the 161 shares are new. My first tax program traded too often and had to be mended after I saw the recorded figure. Thirteen share names were refused or missing at Yahoo.
