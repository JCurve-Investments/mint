# FWD-REFINED: Best MINT held in the cheaper, safer form, on new days
Written 25 December 2026, before the first day (1 January 2027, 00:00 UTC). AP approved a separate paper test the same day. Paper only: no account, key or order exists in this code. **Best MINT (FWD-V1) stays the official benchmark. Its log is read and never changed.** This file and `refined.py` are frozen by SHA-256 in `log/frozen.json`; a change stops the program.

## What is tested
The same decisions as Best MINT, held differently (version 2, `../safe2/SPEC_V2.md`). So this is **not** a test of a new trading skill. It asks whether the saving is real on new days, and whether the safer form works without a forced closing.

## The account, $10,000 (percent of the account)
| Part | Rule |
|---|---|
| Decisions | Bitcoin sizes of the four books and the gold size, exactly as FWD-V1 logs them for "version 1" |
| Coins | 37.5 always: 24 at two exchanges, 13.5 in two US coin funds |
| Contract | Bitcoin wanted (half the average size) less the coins; half at each exchange |
| Gold | half the logged size, filled at the close where Best MINT fills it |
| Rest | T-bills |

- **Order of work.** All sizes are measured at the coin price, the contract's gains at the contract's own price. 00:00 UTC: gold of the finished session, correction of the coins when off by more than 3.75, Bitcoin orders. 06, 12, 18: Bitcoin orders only. The net bet is reset at 00:00 when off by more than 2; gold on session days when off by more than 2.
- **Daily check, 16:00 UTC.** A move is ordered when coins at the exchanges are under 16.8 or over 31.2, or dollars there are beyond 5 either way. It arrives at 16:00 on the next New York session, so up to four days later over long weekends.
- **Never on credit.** Coins that the dollars there don't cover are bought in the coin funds.
- **Forced closing.** Every hour, with the exchange's own price (Kraken's mark, its worst value of the hour) and coins counted at 95%. Under 1% the contract is closed at that worst price, for the usual fee, and said at the next daily run. It is opened again at the next 6-hour order with the coins then there, so it may be closed again while money is on its way.
- **Start.** Coins stand in their places before the first contract is opened; the cost is charged on day one. Best MINT's log has no such cost.
- **Low funding rule:** off. The price guard is not part of this test.

## Costs, always inside the result
Contract .05%. Coins .10% at an exchange, .05% in a fund, .02% more for the two legs; a correction pays the exchange rate for all its coins. Trend trades pay the price Best MINT really got (its logged quote); others .03% + .02 x daily volatility. Coin funds .25% a year. Gold .05% a trade and .10% a year. Dollars owed: T-bills + 5%. Funding: Kraken's real rate, the same source as Best MINT. T-bills: 13-week rate less .25%, as Best MINT. Not charged: money per transfer, a program, taxes.

**$10,000 is the unit of the record, not the account this form needs.** With a program it makes sense from about $50,000 to $60,000.

## Two accounts
1. **refined**: gold at the same futures close as Best MINT, so that only the form differs. This one is judged.
2. **refined, gold funds**: gold at the closes of GLDM and IAUM, half each. Shown, never judged, because the two gold prices drift apart by chance. The fund fee is charged on top of a price that already holds it, about .05 points a year too much.

## Sources and time
Best MINT's log and its gold closes; Coinbase hourly; Kraken Futures hourly mark and funding; Yahoo for the funds and T-bills. One line a UTC day is saved in `log/inputs.jsonl` once and never changed; all rows of `log/daily.csv` are worked out again from it at every run and must come out the same. **A missing price makes that day and all later ones wait for 3 days. After that a silent source must not end the test,** so, with a remark in the row: an hour without a Coinbase price keeps the trade before it, an hour without a Kraken price follows the coin price, no funding rate counts as zero, and no fund close leaves account 2 untouched. Remarks about the funds count for account 2 only.
From 23 December 2027, or after 7 days of silence, the same rule is read from FWD-LONG200 ("Best MINT" there) and stays there. Its scheduled task must go on until 2 January 2030, or the third look cannot happen.

## What is judged
Monthly growth of account 1 less Best MINT's, looks after **12, 24 and 36 complete months only**, one-sided Student test, pass below .0083 (5% over two questions and three looks).
1. **Cheaper than the record:** gap above zero. Expected about .9 points a year. This mostly tests charges that the bookkeeping already knows, so a pass says little.
2. **Real new money:** gap above **.38** a year. That is what Best MINT's log charges too much even against its own rules at true costs (.76 found by reviewer A, less .38 for resets and the fund fee that the log leaves out). **This is the question that matters.** Expected +.4 to +.5. The .38 is itself uncertain by about .10, which the test does not count, and it assumes that today's form would reset its coins only when off by 2 points.

"Worse" when the same certainty points the other way. After 36 months: end. More than 5% of days with a remark: no verdict; reading FWD-LONG200 and a move on its way don't count as remarks.

**Safety, said at the next daily run, no waiting for a look:** a forced closing; one exchange's failure costing more than 25; an odd price. Any forced closing means that the safer form failed in its main promise, whatever the profit.

**Power, on months from January 2020 to May 2025 (already seen, so no proof):** question 1 passes after 12 months in about 4 of 10 cases and after 24 in nearly all. Question 2 passes after 24 months in about 3 of 10 and after 36 in about 8 of 10. With no gap at all, question 1 passes by luck in 1.8 of 100.

## What this test cannot show
Real fills, real transfers, a real exchange's collateral rules, a failing exchange, and whether AP may use such exchanges. One exchange's prices stand for both, and both are assumed to stay exactly alike, so a transfer stuck at one of them is not seen. The closing check can rarely fire: from the usual state Bitcoin would have to more than double at once, from the worst allowed state rise by about half. It does not show whether MINT's trend will pay: both accounts share it.

## Checks before the launch (`check_refined.py`, days before July 2025)
The program's account equals the reviewer's own ledger within a ten-millionth of the account at every midnight from July 2015 to June 2025, at 3% and at real funding. The 16:00 check with New York days changes the result by less than .01 points a year and closes nothing. A doubled price moves no earlier row. A flat free world keeps $10,000.

**Independent review, 25 December 2026.** A reviewer rebuilt the account from this text without reading the program, on three past periods. With sizes measured at the coin price the largest daily difference was .034 points; without that sentence, which was missing then, .24. The reviewer named four faults that had to go and six smaller ones: sources that could stop the test for good, two runs at once, reopening after a forced closing, several gold sessions booked at once, and wording. All were repaired before the freeze and tried with planted failures. The reviewer has not seen the repaired version.

**Known and left.** Yahoo dates its gold closes a day early in winter from November 2027 on; both accounts share it. A split of GLDM or IAUM would break account 2.
