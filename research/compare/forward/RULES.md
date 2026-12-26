# FWD-COMPARE: three $10,000 paper accounts beside Best MINT and refined MINT

Asked for by AP on 26 December 2026 (Part C). Paper only. No real money, no exchange account, no key, no order. `compare.py` reads public prices and the logs of running paper tests, and writes its own log. It never changes another test.
First day: **1 January 2027, 00:00 UTC**, the first scored day of FWD-REFINED and FWD-MIX too. Frozen before that moment by `compare.py freeze` (fingerprints in `log/frozen.json`). After that nothing here changes. A fault that can't be avoided ends the test, and a corrected one starts under a new name.
**Frozen a second time on 26 December 2026, before the first day.** A reviewer found that the program would have stopped itself in the first week of January, because it took a T-bill rate that is published a day late for a changed price. Only that check was corrected. No trading rule, size, cost or pass mark changed.

## 1. Five accounts, one comparison
| Account | Where it runs | Rule |
|---|---|---|
| Best MINT (benchmark) | FWD-V1, since 23 December 2026, unchanged | its own frozen rules. For this comparison its $10,000 starts again on 1 January 2027 |
| Refined MINT | FWD-REFINED, unchanged | its own frozen rules, book "refined" |
| **Refined GROWTH** | here | section 3, size .90, crash dollars .10 |
| **Refined CORE, no insurance fund** | here | section 5 |
| **Full trend, corrected brake, crash orders** (candidate 6 of Round IV, with the differences of section 5a) | here | section 3, size 1, own decisions with the corrected brake, crash dollars up to .10 |

FWD-MIX already runs GROWTH and "CORE without SHRIX", but in their original forms: gold at .32% a trade, no 2-point rest zone, no spread of coins over several keepers. They go on unchanged beside these.
When FWD-V1 ends (22 December 2027), Best MINT is read from FWD-LONG200's own copy of the same rules, as FWD-REFINED does.

## 2. Prices and sources, all free
- Decisions of the 200-day rule, their prices and quotes: FWD-LONG200's log. Hourly Bitcoin (Coinbase), the contract's own hourly prices and funding (Kraken Futures), T-bill rate, gold's close: FWD-REFINED's saved inputs, checked against their fingerprint each run. New York prices, fund closes, crash record: FWD-MIX's saved inputs.
- What was read once is saved here and used for good. If FWD-REFINED's day, a FWD-LONG200 decision used by the full-trend account, or FWD-MIX's prices of a used day change later, the program stops and says so.
- **Gold** in the trend accounts is valued at the gold futures close that Best MINT logs, less the cheap fund's fee. CORE uses GLDM's own close.
- **Dependence.** FWD-LONG200, FWD-REFINED and FWD-MIX must run until January 2030 for the third look. If one of them moves to a rescue branch under its own rules, only the address and fingerprint here may follow, with AP's yes, the old file kept and the change recorded. A day without its source waits; it is not made up.
- A missing input makes the day wait. It is never guessed. After five days it is reported as late.

## 3. The two trend accounts (GROWTH and full trend)
The ledger is FWD-REFINED's (`refined.py`, unchanged copy): coins 37.5% of the account, 24 points of them at two exchanges and the rest with two other keepers; a Kraken contract that makes up the difference to the wanted Bitcoin size; gold in a cheap fund; T-bills on idle cash. All shares are multiplied by the account's size (.90 or 1).
- **Signal.** Bitcoin in when above its price 30 days ago, four books at 00, 06, 12, 18 UTC. Gold in when its 50-day average is above its 200-day average, once a day. Size: 40% (gold 12%) over the yearly swing, half for Bitcoin below its 200-day average, half while the book is over 15% under its own best, at most 85%. Changed only for more than 20 points, an exit, or a crossing of the 200-day average.
- **GROWTH** takes these decisions from FWD-LONG200's "200-day rule" as they stand.
- **Full trend** uses the **corrected brake**: a switch of the brake, on or off, and every entry trade at once, so a book can't stay stuck at half or double its size. Its decisions are worked out here from the signal, price and volatility FWD-LONG200 wrote down. Its books start as FWD-LONG200 holds them.
- **Crash dollars.** Set once a day at 06:00 UTC to a tenth of the account. They are last in line for cash: what the trend needs, and 1% of the account, stays free first. They earn the result of the crash record (`research/grand3/record_job`), each sale once, smaller if less than a tenth was ready.
- **One repaired rule, told to AP.** After an exchange has closed the contract by force, it is opened again only when fresh security has arrived (next New York session, 16:00 UTC). The tested program opened it again the next hour, although no money had come. The written specification already said so. No forced closing happened in the past test, so every published figure is the same.

## 4. Fills and costs of the trend accounts
| What | Charge |
|---|---|
| Contract | .05% fee plus .03% and 2% of a day's swing. A changed book pays the live Coinbase bid or ask saved with the decision instead. GROWTH's was saved about 10 minutes after the decision hour, full trend's up to 60 minutes after, so it also holds the market's move since the hour, up or down |
| Coins | .10% at an exchange, .05% through a fund, .02% when coins and contract move together; fund fee .25% a year |
| Gold | .05% a trade, .10% a year, at the close after the decision |
| Funding | Kraken's real rate, paid or received each hour |
| Idle cash | 13-week T-bill less .25% |
| Forced closing | at the worst price of the hour |
The exact numbers are the table `P` in `refined.py`.

## 5. Refined CORE
Four pools, put back to their shares on the first session of each month: trend 60% (half Bitcoin through IBIT, half gold through GLDM), reserve 20%, T-bills 10%, crash orders 10%. Whole shares only.
- Bitcoin decides on Coinbase's price at 15:00 New York and trades at that day's close, on full sessions only. Same signal and size as above, with FWD-MIX's brake. The brake looks at the 15:00 price; FWD-MIX looks at the 16:00 price, which is not known yet at 15:00. On all past days since 2020 this moves the result by .03 points a year.
- The program is started between 15:00 and 16:00 New York to write the decision down before the close. If it was late, it is worked out from FWD-MIX's saved 15:00 price by the same rule and marked late.
- Gold uses FWD-LONG200's gold decision of an earlier session.
- A holding is put back to its share only when it is more than 2 points of the pool away, or the size changed.
- Trades cost .08% (IBIT, plus 2% of a day's swing) and .05% (GLDM).
- Reserve: half IBIT, half BITI, on when the middle of five sessions' yearly CME premium is over 10%, off when below the T-bill rate, one session later. Otherwise T-bills.
- T-bills earn the 13-week rate less .25%.

## 5a. Differences from the published engine (`research/round4/final/code/eng.py`)
On past days, 2020 to June 2025, return a year and worst fall: GROWTH 26.00/8.39 (published 26.02/8.38) and full trend 29.11/9.45 (29.12/9.45) with real funding, CORE 16.43/5.62 (16.36/5.68). What differs:
- crash dollars are set at 06:00, not midnight; a refill arrives in the next New York session, not after 24 hours; a contract closed by force waits for the refill;
- a live quote replaces modelled slippage where there is one;
- CORE uses whole shares, resets its pools monthly, changes no size on half days, and its brake looks at 15:00;
- brakes start fresh: CORE's on 1 January, full trend's from FWD-LONG200's books. CORE starts in cash. The trend accounts take over what the rules already hold and pay for it; Best MINT takes it over without paying. On 26 December 2026 nothing is held.

## 6. Instruments other than Bitcoin and gold (told to AP, not removed)
Kraken Futures' Bitcoin contract (all trend accounts); IBIT, GLDM and BITI funds; US T-bills; **crash orders on other large coins**; dollars at exchanges. The original CORE's catastrophe insurance fund (entry $25 million) is left out; its tenth stays in T-bills. Nothing was changed to make a strategy fit Bitcoin and gold only.

## 7. What is written down
`decisions.csv`: every Bitcoin decision of full trend and CORE and every gold decision of full trend, with the time it was saved, signal, price, swing, 200-day state, brake, wished size, size before and after, live quote, the fingerprint of the source row. GROWTH's decisions, and CORE's gold size, stand in FWD-LONG200's log. CORE's reserve follows from the saved premium and acts one session later. `trend_inputs.jsonl`, `core_inputs.jsonl`: everything a day used. `*_daily.csv`: value, day's return, Best MINT and T-bills on the same day, profit of Bitcoin, gold and the rest, costs, fees, funding, interest, crash income, realised and unrealised profit (average cost), holdings by place, free cash, distance to a forced closing, what the failure of one exchange would cost, remarks. `*_trades.csv`: every simulated fill with its cause. Every line carries the fingerprint of the line before it. Each run works out every row again from the saved inputs and stops if one differs.
**Missed and unavailable:** a decision FWD-LONG200 missed, a trade written down late (over 60 minutes, or for CORE after the close), a missing live quote, a replaced price and a missing crash record are said in the row. A decision FWD-LONG200 missed is not made up. One that this program wrote down late is worked out by the same fixed rule from prices saved in time, and marked.

## 8. When we look, and what counts
- **Looks:** after 12, 24 and 36 complete months, `compare.py look`. Before that only values are shown, never a verdict, and never a yearly figure worked out from days.
- **Measure:** monthly return less a yardstick of the same planned swing: Best MINT at a fixed share (GROWTH .867, full trend .983, CORE .576) and T-bills for the rest. The shares are past yearly swings, 2020 to June 2025, over Best MINT's 14.26, fixed here (FWD-MIX uses .613 for its older form of CORE). A calmer account must not win or lose just because it holds less.
- **Hurdle.** Best MINT's log charges about .38 points a year too much (FWD-REFINED's rules). That times the share is taken off every lead, so cheaper bookkeeping can't pass as skill. Refined MINT is shown beside every result for the same reason: about half of each past lead over Best MINT is only its cheaper form.
- **Pass:** one-sided p below .05/9 (three accounts, three looks), from monthly gaps; the error is widened when neighbouring months move together. "Worse" on the other side at the same level. Anything else is "not proven", and the test goes on. After 36 months without a pass the answer is "no proven difference".
- **No verdict** if more than 5% of an account's days carry a remark; the numbers are still shown. Six remarks don't count, because they change no size: a trade written down late, a missing live quote, no crash record, a move on its way, the same rule read from FWD-LONG200, money owed at the broker. Late trades are counted and shown beside every result.
- Each account is looked at by its own days.
- **Risk alarm, shown on the page and told to AP by the task that runs the program, no change of the test:** a fall from the best close of 15% (CORE) or 25% (the other two); a forced closing; free cash below zero.
- **A pass is not an upgrade.** It permits a proposal to AP only if the conditions of Part E of MINT's evaluation standard hold too (`research/intelligence/STANDARD.md`, branch claude/project-thread-9qlxga): worth at least half a point a year at equal swing, 90% of the best trades' profit kept, worst fall at most 1 point deeper, gain not from one trade or one month, a second person's rebuild agrees. AP decides.
- **What to expect.** The planned differences to the yardstick are small, and month-to-month noise is many times larger. "Not proven" is by far the likeliest answer at every look, even if a candidate is truly a little better. In a reviewer's simulation (monthly gaps scattering by .75 to 1 point, before the hurdle), a true gain of 1 point a year passes within 36 months in 4 to 5 of 100 cases, 2 points in 8 to 14, 3 points in 17 to 31, 5 points in 48 to 77.

## 9. $10,000 is a scale, not an account size
The common $10,000 makes the five accounts easy to compare. The logs charge percentages. They leave out fixed charges, minimum orders and tax. At $10,000 fixed charges alone (moving money, several keepers, a broker) cost more than a point a year. Smallest sensible sizes from the engineering study (`research/engineer/exec`): Best MINT about $10,000, refined CORE about $50,000, refined MINT, refined GROWTH and full trend about $56,000.

## 10. What this can't show
Fills are modelled: no order is ever in a real book. The crash record is itself a paper record. A failed exchange is only estimated. Gold has no free live quote and fills at the next close. The CORE accounts' day ends at New York's close, the others' at midnight UTC.
