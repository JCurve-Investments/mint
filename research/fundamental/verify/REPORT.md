# Verification of best MINT: can the record be trusted, and what should we expect next?
Paper research, data to 30 June 2025. Built from freshly downloaded raw prices with new code. Numbers are in results.json. I knew the target figures and the audit's list of faults beforehand, so my code and data are independent but my knowledge of the answer was not.

## Official baseline (compare every later improvement with this)
| | As recorded | With all identified costs | Expected, next 12 months | Expected, next 5 years |
|---|---|---|---|---|
| Return a year | 25.7% | **25.6%** (funding fixed at 3%); 27.4% at Binance's actual funding; 24.6% with rough fills | **17%** (half of outcomes 3 to 35; 5 to 95%: -12 to 72) | **18%** (11 to 26; 5 to 95%: 3 to 42) |
| Sharpe, as published / above T-bills | 1.73 / 1.54 | 1.63 / 1.45 | 1.1 / .8 | 1.2 / .9 (above T-bills: -.1 to 1.8) |
| Worst fall, daily / hourly prices | 10.6% / not measured | 11.3% / 11.5% | 11% (6 to 21) | 19% (11 to 35) |

The first two columns cover 1 Jan 2020 to 26 Jun 2025. The forecasts give the median, before tax. Chance of a losing year: 20%. Chance of matching 25.7% a year over five years: 27%. Chance of a fall over 20% within five years: 43%.
**This forecast leans on Bitcoin still rising strongly.** A check I added after seeing the forecast: if Bitcoin beats T-bills by only 20 points a year, the five-year figure is 11%; if by nothing, 7%. If the rules earn on Bitcoin and gold only what they earned elsewhere, it is 6%.

## 1. The record is reproduced, but the documents alone do not pin it down
- My reading of the written rules, committed before opening any engine file, gave **23.1% / 1.61 / 12.5%**, not 25.7 / 1.73 / 10.6.
- Two rules in the engine are written nowhere I read. The brake (half size after a 15% fall) looks at price profit only, without costs or funding: +1.8 points. The halving comes before the .85 cap: +.8. With both, plus smaller conventions, I get **25.5% / 1.72 / 10.9%**, daily correlation .9995 with the project's file.
- The small rest: one gold resize on 10 March 2022 (a gap of .203 in the engine against a .2 trigger; mine stayed just under it), and some gold trades dated a day apart. The audit's daily file matches mine at .998 (its account is a real-dollar one).
- **The brake is on a knife edge.** Moving its trigger between 10% and 25% gives 22.7% to 28.7% a year; no brake gives 29.7% with a 14.0% fall. Starting the record in 2015 or late 2019 changes 2020-25 by up to 2.4 points. Differences of 1 to 2 points between MINT versions can come from this alone.
- Letting holdings drift between trades instead of resetting them daily gave +2.8, again through the brake. Other readings moved the result by -1.1 to +1.5 points; the largest were averages over sessions (-1.1) and GLD without its fee as the gold price (+1.5). Coinbase instead of Binance: +.3.
- My own fault: my first gold brake saw the fill day's own close. Corrected, the documents-only result is 22.2% / 1.57 / 11.3%.

## 2. Money, costs, hedge
- Real-dollar account from $10,000: $34,984 at 3% funding, $37,823 at actual funding. Doubled costs take 2.0 points, tripled 4.0. Fills one hour late cost .4; six hours late or in two halves, nothing measurable; 24 hours late, a worst fall of 13.2%.
- **The Bitcoin half has no spare cash**: three quarters in coins, one quarter as margin. The margin needed 8 top-ups, each paid by selling coins, the largest 16% of that half. Lowest margin 8.7% (liquidation at 1%). Without transfers between monthly resets the hedge is liquidated 3 times, costing .7 points a year. An exchange failure is not modelled.
- Start dates, 2016 on: one-year results from -11% to +78% (median 32%); five-year results 16% to 39% a year (median 26%).

## 3. Big winners: heavy dependence, but normal for a trend rule
- 73 Bitcoin trades, 42% won. The best five made 96% of the net trend profit. Account return without the best 1 / 3 / 5 / 10 trades: 15.4 / 8.8 / 4.8 / .4%; without the best 1 / 3 / 6 months: 22.4 / 17.3 / 11.1%.
- The same positions on random dates have a best-five share of 70 to 160%, so 96% is ordinary. MINT's best trades were larger than chance gives (97th percentile), and against a typical trend rule they are ordinary (72nd). What is left without the best five is ordinary against both (67th and 58th). The one unusual thing is the single best trade, late 2020 to spring 2021: 91st to 99th percentile. It should not be expected again.
- By market: +70 points a year in Bitcoin quarters above +20%, -2 in middling ones, -6 in falling ones. Losing years: 2018 (-10%) and 2022 (-9%).
- Buy and hold: 44.9% a year, fall 50%. Constant holding of the same average size (34% Bitcoin, 53% gold): 17.5%, fall 20%. Timing added **6.8 points a year (error 4.8)**: likely, not proven. Nearly all of it is Bitcoin.

## 4. How much should continue
- **C1, the only confirmatory test: no gain shown.** Gold 1971 to 2000, never used before: timing gain +1.75 points a year (error 1.29, 90% range -.3 to 3.9, p .084; doubled costs 1.69). All three neighbours are positive. False alarms on made-up data 5.4%; a true gain of 2.2 points would be found 60% of the time, 3.4 points 89%. It uses monthly averages as a stand-in for the daily rule (monthly correlation only .56 since 2001).
- Exploratory, Sharpe above T-bills: gold itself .76, other metals .32, 18 other futures .21 (no better than holding them). The Bitcoin rule: 348 coins .29 (88 that later died .20), futures .08, Bitcoin 2011 to mid-2015 2.12. The rule works far better on Bitcoin than elsewhere, mainly because Bitcoin rose.
- Selection: of 216 rule variants MINT ranks 18th, the median Sharpe is 1.49, and the chance of overfitting is 26%. The full record survives a correction for 700 tries (99%). The 2020-25 window alone does not survive 340 tries (70%, 95 needed). The tries overlap heavily, so the true count is unknown.
- What is shrinking: Bitcoin's volatility (75% in 2020, 47% in 2025), the 30-day trend measure (.26 to .18), funding (13.5% average since 2020; 4.4% in the last six months). The Bitcoin half's Sharpe was 2.8 in 2020 and 0 in the first half of 2025.
- **Formula** (its shape was fixed before any result; the 50 tries assumed for selection, the width of the pull and the .2 for slower fills were set while coding, after sections 1 to 3). Bitcoin half: expected Sharpe 1.02 (own record 1.81, less selection 1.45, pulled toward .29 elsewhere) x 28% volatility. Gold half: .35 x 12%. In account points: Bitcoin trend 14.2, gold trend 2.1, T-bills and funding 3.6, slower fills -.2. Used at five earlier year-ends it expected 1.0 to 1.1; what followed was .8 to 1.4.

## What should change
1. Quote 25.6% / 1.63 / 11.3% as the past and about 18% a year with a 20% fall as the plan. Expect less if Bitcoin's rise slows.
2. Write the two missing brake rules into the documents. Judge small improvements with the brake off as well as on.
3. Stop reading "best five trades make all the profit" as a defect. The real dependence is on Bitcoin continuing to trend upward.

## Limits
The ledger's hedge reopens at once after a liquidation. The "typical trend" benchmark is built from pieces of the same Bitcoin history. Coins overlap Bitcoin's own years. The forecast ranges do not include exchange failure or a permanent change in Bitcoin. I did not test gold daily before 2000 (no free source found). Yahoo's reply printed one later gold price in its header, and the monthly gold file arrived with later months, which were cut; neither was used.
