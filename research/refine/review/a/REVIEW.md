# REVIEW-A of REFINE-1: the cheaper account (25 December 2026)
Simulated, never traded; no price after 30 June 2025. Points a year on the whole account, 91-day errors in brackets. My ledger was written from words and its numbers committed (78d9d9d8fc) before I opened cost/ or alloc/. I knew the claimed figures from my task.

**Verdict.** The arithmetic is right. About +1.2 is the gap between the refined account and MINT's strict *record*, not new money. Against the original instructions run at true costs, AP gains about **.5** with coins as collateral and **.2** with own custody.

| Claim | My number | Verdict |
|---|---|---|
| +1.28 / +1.16 at 3% funding (since 2020 / 2022) | +1.22 (.15) / +1.27 (.15) | holds |
| +1.32 / +1.17 at real funding | +1.22 (.15) / +1.27 (.15) | holds |
| 25.2 to 26.8% growth, fall 11.2 to 11.0 | 25.1 to 26.6; 11.1 to 10.9 | holds |
| Own custody +1.03 | +.97 (.14) / +.89 (.14) | sum holds; 12.5% margin and small account fail |
| Double costs +1.7 | +1.54 (.19) | holds; .15 of the gap is their own "recorded" ledger as base |
| "About .7" at a .80% coin fee, 1.0 at .40% | +.12 (.24) and +.76 (.18) with the 2% zone; +.72 and +1.08 with a 3.75% coin zone | holds only with the wider zone |
| Refined GROWTH 24.1 / 8.4 | 24.1 / 8.4 (their crash-order income taken as given) | holds |
| Refined CORE 16.7 / 5.6 | only its saving rebuilt: +.41 against +.46 | saving holds; level not rebuilt |
| Coins as collateral cannot be forced closed | never below 78% cover since 2015, 28% at a 50% haircut | holds in this simulation |

**Gaps over .15, traced.** (1) Their pair is reset at 3.75% of the account, not 2%; the report mentions only 2%. With the same zone we agree within .05 at every fee. The rule must state both zones. (2) GROWTH's fall is 7.6 on gold futures and 8.4 on the gold fund's own prices; theirs is the right one.

**What is real (3% funding, since 2020 / 2022).** Of my +1.22, 1.14 is sure cost and .08 price luck. The original instructions at true cost already beat the record by .76 / .75: the record charges 1% a year for a pair that costs far less, and .34% for gold trades. What AP would do differently:
- 2% zone: +.05 sure, plus luck (+.14 (.12) in all).
- GLDM instead of GLD: +.08.
- Coins as collateral: +.25 / +.39, more at today's T-bill rate. It keeps about 41% of the account on one exchange; by their own figures a failure chance near 1% a year cancels it.

**Facts today.** Exchange and fund pages are refused by this network, so all but the T-bill rate are search extracts.
- Funds: GLDM .10%, IAU .25%, GLD .40%, confirmed by several 2026 articles.
- Entry fees, taker, coin / perpetual: Binance .10 / .05% (secondary sources). Kraken .40% on one undated page, but **.80%** in its July 2026 change and October article; perpetual .05%. Deribit .05 / .035% from August 2026, coin fee waived for now. Coinbase **1.20%** for an "Intro" tier (one user's screenshot); perpetual .03% introductory, outside the US.
- Bitcoin as collateral: Kraken 1% haircut and .2% conversion fee; Deribit none; Binance 5% on one page, 2.5% on another, and it sells coins once dollars fall below -5,000. AP's own access is unknown.
- 3-month T-bill: 4.34% on 22 December 2026 (FRED, opened).
- Funding: 4.4% a year in the first half of 2025 (our data). In 2026 mostly negative from mid-February to early May, about -12% a year in late April; about +5% in October. No full-year figure found. **At such levels the pair earns no more than T-bills.** This hits recorded and refined alike.

**Breaking it (gain against the record, since 2020 / 2022).**
| Condition | Gain |
|---|---|
| Coin fee .40 / .80 / 1.20% (2% zone) | +.76/+.91; +.12/+.42; **-.56/-.07** |
| Own custody, slippage on every trade: .40 / .80% | +.16/+.29; **-.46/-.19** (3.75% zone: +.56/+.51; +.21/+.25) |
| No interest on the freed cash / on any cash | +.97/+.89; +.48/+.12 |
| Coin .80%, own custody, no interest, full slippage | **-.98/-.99** |
| Funding 0, -5, -12% for a year | gain unchanged (about +2 in 2023 and 2024), but the pair trails coins + T-bills by .4 to .6, 1.4 to 1.6 and 2.7 to 2.9 |
| Haircut 10 to 50% | costs nothing, no forced closing |
| Losses settled by borrowing at 10% | under .01: coin sales refill the dollars |
| Dollar coin 5% off | loses up to 2.0 of the account (own custody 2.5, as recorded) until it recovers |

With the 2% zone, refined is worse than recorded above a coin fee of .87% (own custody .72%; .66 and .51% if every trade slips). An account that resets fully at every 6-hour mark loses at .80% (-2.7).

**Exchange money, hourly highs, top-ups from the broker.**
- *Coins as collateral:* worst cover .91 of the contract since 2020 (16 March 2020), .79 since 2015 (15 September 2017); .84 and .78 when top-ups come days late.
- *Own custody, 12.5%:* a full short closes after a 32% rise. Bitcoin rose 34% within 6 hours on 13 March 2020. Cover fell to 12% on 19 March 2020 with instant top-ups and to 4% with a day's delay. On 15 September 2017 (Coinbase prices) it **is closed even with instant top-ups**. A margin of 20% was never closed, even seven days late (lowest cover 15%), and costs .13 to .20 points. The 2% zone also means 60 coin moves a year from the wallet (21 at 3.75%). At an assumed $10 each that is 6 points (2 points) a year on $10,000: **own custody does not suit an account under about $100,000.**
- Limits: spot highs, not the exchange's mark price; 1% maintenance; no outage or forced-selling fee.

**What I would plan on.** For a careful small account: **+.5 a year over the record, range 0 to +1.2**, so 14% becomes about 14.5%, not 15.4%. That is my judgment: coin fees of .40 to .80%, slippage on every trade and a small chance of exchange failure pull +1.2 down. New money for AP is .1 (fund and zone only) to .5 (with collateral). Conditions: coin fee at most .40%, coin zone 3.75%, coins as collateral or (above $100,000) own custody with a 20% margin, GLDM, and a written rule for months when funding is under T-bills. The fall does not change.

| Cycle | Hypothesis | Experiment | Result | Flaw found | Corrective action | Updated result |
|---|---|---|---|---|---|---|
| 1 | +1.2 is a saving | true-cost original | record .76 too strict | wrong yardstick | compare with true costs | +.5 / +.2 |
| 2 | .7 at .80% fee | my ledger | +.12 | unreported 3.75% zone | same zone | +.72 |
| 3 | 12.5% margin is enough | hourly highs since 2015 | closed in 2017 | their test measures rises from a day's opening price, not from the low where the refill fell due | 20% margin | never closed |

**My faults.** The first coins + T-bills comparison forgot that coins use up cash; mended before writing. A settings change to the ledger after step 1 left step 1's file identical. Code: `code/`, numbers: `out/`, web pages: `SOURCES.md`.

