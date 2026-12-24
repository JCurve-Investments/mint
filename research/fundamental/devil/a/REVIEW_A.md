# Devil's Advocate A: verify, taxcost, arch (24 Dec 2026)
Own code from raw prices, funding and yields; no team code imported. I had read their reports and code first. Every number is in `checks_a.json`. Data end 30 June 2025.

**Verdict: the arithmetic of all three teams holds. Three statements built on it are too strong: the forecast, the brake's "knife edge", and the size of the tax damage from the funding pair.**

## Findings
| Finding | Theirs | Mine | Status |
|---|---|---|---|
| Best MINT 2020-25, engine reading | 25.5% / 1.72 / 10.9% | 25.5% / 1.67 / 10.9% (gold dated on its own day) | REPRODUCED |
| With all costs, 3% funding | 25.6% / 1.63 / 11.3% | 25.9% / 1.64 / 11.0% | REPRODUCED (1) |
| Two unwritten brake rules | +1.8 and +.8 | +1.6 to +2.8 and -.1 to +1.9, by order of switching | WITH CORRECTION |
| Brake trigger 10 to 25% | 22.7 to 28.7% | 23.8 to 28.9% | WITH CORRECTION: a slope, not a knife edge |
| Best five trades 96%, ordinary | 96%; chance 70-160% | 96%; chance 73-167% | REPRODUCED |
| Forecast centre from its formula | mean 19.7 | mean 19.7 (their Sharpe inputs) | REPRODUCED as arithmetic |
| Forecast as a plan, 5 years | 18% / 1.2 / fall 19% | **about 14% / .9 / fall 23%** | NOT SUPPORTED as a central case |
| India-type tax, no relief: base / pair dropped / fund | 8.4 / 15.1 / 19.7 | 8.5 / 15.2 / 19.8 | REPRODUCED |
| Net gains at 30%: base / dropped / fund | 19.2 / 19.0 / 19.5 | 19.2 / 19.1 / 19.6 | REPRODUCED |
| Pair costs 5 to 7 points after that tax | +5.6 | +6.8 as modelled; +2.5 to +12.8 by set-up | WITH CORRECTION |
| C1 (arch): proportional sizing | -.013 (.021) Sharpe | -.011 (.021), 372 markets; on MINT -3.9 (2.3) for their -5.0 | REPRODUCED |
| Always gold against the gold signal | +.3 (1.0) | +.25 (1.0); since 2020 -.3 (1.1) | WITH CORRECTION of wording |
| 67 markets are about 8 bets | 8.4 | 8.6 | WITH CORRECTION: 8 at equal weights, 14 to 17 otherwise |
| Cap .85 raised to 1 | +.6 (.4) | +.3 (.5), Bitcoin only | Sign only; rightly not a lead |

(1) My first run used cheaper trading fees and gave 27.1%. With the fees of the written rules (about .15% a side with slippage) it gives 25.9%. I matched the fees after seeing the gap.
**Not checked:** verify's gold test 1971-2000, hourly margin and top-ups, overfitting figures; taxcost's C1 and C2, the speculative-business case, slower rules; arch's C2, C3, controls, abstention table, made-up worlds.

## 1. The forecast
- **What it silently assumes.** Its centre needs Bitcoin to beat T-bills by about **58 points a year**, with half the past timing gain. The last four years gave 40. The report says it "leans on Bitcoin still rising strongly" but never gives this number.
- **Choices that lift it** (yearly mean, from 19.7): using Bitcoin 2011-15 (Sharpe 2.12, tiny market): 17.2 without. Selection cut based on the spread among near-identical variants (.158), not on sampling error (.27): 17.4. A hand-set .2 that weakens the pull toward other coins: 18.1. Binance funding, where taxcost uses 35% of it for the same strategy: 18.7. All together, with a somewhat harsher selection cut: 12.6.
- **Choices that lower it.** The pull to other coins (.29, which I reproduce on 348 coins) is severe. There is also a **fault in the simulation**: blocks never wrap round, so the strong first weeks are under-drawn. This takes 1.2 points off the mean; repaired, their median is 19.5%, not 18.0%.
- **The back-check is not one.** "Expected 1.0 to 1.1, followed .8 to 1.4" uses the coins' average and variant spread measured through 2025, and the five follow-up periods overlap.
- **My route:** Bitcoin's own Sharpe pulled to .4 (+-.3) at today's 48% volatility gives +38 a year above T-bills; times average exposure; plus half the past timing gain scaled to volatility; gold Sharpe .35; funding 4.4%. Result: **14% a year (middle half 7 to 21), Sharpe .9 (.6 above T-bills), fall 23%, 14% chance of matching 25.7.** A cautious set gives 9%, a generous one 22%. My pulls are judgement too, set once; the only rerun repaired the same block fault in my code (12.4 became 13.7). The timing gain was +24 and +19 points on the Bitcoin half in 2015-19 and 2020-22, and +1 (13) since 2023.

## 2. The brake
Between triggers of 13% and 18% the return stays within 25.5 to 26.4%. Over the wider range a tighter brake simply earns less at less risk: Sharpe stays within 1.65 to 1.76. Differences of 1 to 2 points are real in raw return, not at equal risk. The size of the "halve before the cap" rule is about 0 once volatility uses simple returns, as the engine does.

## 3. Tax
- **The pair does realise its gains.** Holding a constant dollar amount of a rising coin means selling all the way up: $20,100 of coin gains taxed, $5,800 of net futures losses ignored. Not buy-and-hold.
- **But the size depends on choices the report does not list.** Pair costs, in points a year:

| Set-up | Pair kept | Dropped | Cost of pair |
|---|---|---|---|
| As modelled: one net contract, first in first out, resized at 10% | 8.5 | 15.2 | 6.8 |
| Trend and pair in separate contracts or accounts | **2.5** | 15.2 | 12.8 |
| Dearest coins sold first | 11.0 | 15.7 | 4.7 |
| Dearest first and resized at 50% | 13.2 | 15.7 | 2.5 |
| Dearest first, resized at 30%, no forced sale | 16.1 | 16.0 | -.1 |

- Which lots may be chosen is an unresolved legal point, and the last row mostly postpones tax. Dropping the pair was better at each of five other end dates (6.9 to 9.9) and three other start dates (3.7 to 6.4). **Direction solid; size not.**
- Without the forced sale in June 2025: 9.9 with the pair, 15.5 without, 20.1 with the fund. The ranking stays.
- **Legal cases are described fairly:** hypothetical, no official page opened, fund route marked unresolved. One gap: answer 3 should say beside the 8.4 that taxing perpetuals this way is itself unresolved, not only under "Unresolved".

## 4. Architecture
- Nothing wrongly buried that I could find. C1 is flat in every group. For coins alone the range still allows about +.14 Sharpe, so it is not excluded for Bitcoin; the report says so.
- "Holding gold does as well as gold's signal" rests on an error of 1.0, and since 2020 it had a deeper fall (14.6% against 10.9%). Say "no difference shown".
- "Endless more markets would only reach .76" holds for equal weights only. 

## 5. Rules and wording
- Taxcost's **C2** ("the tax moves the comparison toward slow", p .0002) is close to true by construction. It must not count as a confirmed finding in the Holm table.
- Forecast settings were chosen after results were seen. This is disclosed, but "formula fixed before any result" should not be quoted alone.
- Repeats are labelled. I saw no renamed old idea and no use of data after June 2025. Plans were committed before results.

## Required corrections, in order
1. Forecast: state the 58-point Bitcoin assumption; plan on about 14% (range 9 to 22), Sharpe about .9, fall 20 to 25%; repair the block draw; drop the back-check.
2. Tax: give the pair's cost as "about 5 to 7 as modelled, 2.5 to 13 by contract set-up and lot choice"; warn that separate contracts are the worst case.
3. Use one funding level across teams.
4. Brake: replace "knife edge" with the slope and the Sharpe range; give +1.8 / +.8 as order-dependent.
5. Keep C2 out of the confirmed list.
6. Gold signal: "no difference shown". Bets: "8 at equal weights, up to 17".
