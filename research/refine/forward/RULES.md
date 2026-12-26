# FWD-REFINED: Best MINT held in the cheaper, safer form, on new days
Written 25 December 2026, before the first day (1 January 2027, 00:00 UTC). AP approved a separate paper test the same day. Paper only: no account, key or order exists in this code. **Best MINT (FWD-V1) stays the official benchmark. Its log is read and never changed.** This file and `refined.py` are frozen by SHA-256 in `log/frozen.json`; a change stops the program.

## What is tested
The same decisions as Best MINT, held differently (version 2 with the repairs of 25 December, `../safe2/SPEC_V2.md`, section K). So this is **not** a test of a new trading skill. It asks whether the saving is real on new days, and whether the safer form works without a forced closing.

## The account, $10,000 (percent of the account)
| Part | Rule |
|---|---|
| Decisions | Bitcoin sizes of the four books and the gold size, exactly as FWD-V1 logs them for "version 1" |
| Coins | 37.5 always: 24 at two exchanges, 13.5 in two US coin funds |
| Contract | Bitcoin wanted (half the average size) less the coins; half at each exchange |
| Gold | half the logged size, filled at the close where Best MINT fills it |
| Rest | T-bills |

- **Order of work.** All sizes are measured at the coin price, the contract's gains at the contract's own price. 00:00 UTC: gold of the finished session, correction of the coins when off by more than 3.75, Bitcoin orders. 06, 12, 18: Bitcoin orders only. The net bet is reset at 00:00 when off by more than 2; gold on session days when off by more than 2.
- **Too many coins** (a correction downwards): the exchanges sell only what stands there above 24, the coin funds sell the rest, and only if the funds are empty do the exchanges sell more. Dollars from fund shares go to T-bills. The coins at the exchanges secure the short, so a rise must not drain them.
- **Daily check, 16:00 UTC.** A move is ordered when coins at the exchanges are under 20 or over 31.2, or dollars there are beyond 5 either way. It arrives at 16:00 on the next New York session, so up to four days later over long weekends.
- **No coins on credit.** Coins that the dollars there don't cover are bought in the coin funds. Fund shares are bought and sold at 00:00 at the coin price, although New York is closed then, and a rise far beyond any past one could leave the T-bills below zero, owed at T-bills + 5%; Round IV found that waiting for the session changes the result by about .02 points a year.
- **Forced closing.** Every hour, with the exchange's own price (Kraken's mark, its worst value of the hour) and coins counted at 95%. Under 1% the contract is closed at that worst price, for the usual fee, and said at the next daily run. It is opened again at the next 6-hour order with the coins then there, so it may be closed again while money is on its way.
- **Start.** Gold is bought as Best MINT holds it. Coins stand in their places and a short of the full 37.5 is opened against them; the first Bitcoin order then adds the bet; the cost is charged on day one. Best MINT's log has no such cost.
- **Low funding rule:** off. The price guard is not part of this test.

## Costs, always inside the result
Contract .05%. Coins .10% at an exchange, .05% in a fund, .02% more for the two legs of a correction, which pays the exchange rate for all its coins; a refill costs .15%. The contract fee is charged once an order, on the net change. Trend trades pay the price Best MINT really got (its logged quote); others .03% + .02 x daily volatility. Coin funds .25% a year. Gold .05% a trade and .10% a year. Dollars owed: T-bills + 5%. Funding: Kraken's real rate, the same source as Best MINT. T-bills: 13-week rate less .25%, as Best MINT. Not charged: money per transfer, a program, taxes.

**$10,000 is the unit of the record, not the account this form needs.** With a program it makes sense from about $50,000 to $60,000.

## Two accounts
1. **refined**: gold at the same futures close as Best MINT, so that only the form differs. This one is judged.
2. **refined, gold funds**: gold at the closes of GLDM and IAUM, half each. Shown, never judged, because the two gold prices drift apart by chance. The fund fee is charged on top of a price that already holds it, about .05 points a year too much.

## Sources and time
Best MINT's log and its gold closes; Coinbase hourly; Kraken Futures hourly mark and funding; Yahoo for the funds and T-bills. One line a UTC day is saved in `log/inputs.jsonl` once and never changed; all rows of `log/daily.csv` are worked out again from it at every run and must come out the same. **A missing price makes that day and all later ones wait for 3 days. After that a silent source must not end the test,** so, with a remark in the row: an hour without a Coinbase price keeps the trade before it, an hour without a Kraken price follows the coin price, no funding rate counts as zero, and no fund close leaves account 2 untouched. Remarks about the funds count for account 2 only.
From 23 December 2027, or after 7 days of silence, the same rule is read from FWD-LONG200 ("Best MINT" there) and stays there. Its scheduled task must go on until 2 January 2030, or the third look cannot happen.

**Added before the first day (repairs of 26 December 2026).** A source that refuses, or whose answer can't be read, counts as silent. If the T-bill rate is silent on a day that is 3 days old, the last saved rate is kept, with a remark. If Coinbase and Kraken are over 3% apart at any hour of a day, that day and all later ones wait until it is 3 days old; the program says so with TELL. Then the prices the sources give at that run are saved, with a remark. A day on which Best MINT logged no decision at 00, 06, 12 or 18 UTC gets a remark. An hour whose highest price is over 25% above, or lowest over 25% below, both its ends gets a remark and is told; the price itself is used unchanged, so a forced closing it causes stands. A price that is empty, zero, negative or not a number is a missing price. All these remarks count toward the 5%.

## What is judged
Monthly growth of account 1 less Best MINT's, looks after **12, 24 and 36 complete months only**, one-sided Student test, pass below .0083 (5% over two questions and three looks).
1. **Cheaper than the record:** gap above zero. Expected about .9 points a year. This mostly tests charges that the bookkeeping already knows, so a pass says little.
2. **Real new money:** gap above **.38** a year. That is what Best MINT's log charges too much even against its own rules at true costs (.76 found by reviewer A, less .38 for resets and the fund fee that the log leaves out). **This is the question that matters.** Expected +.4 to +.5. The .38 is itself uncertain by about .10, which the test does not count, and it assumes that today's form would reset its coins only when off by 2 points.

"Worse" when the same certainty points the other way. After 36 months: end. More than 5% of days with a remark: no verdict; reading FWD-LONG200 and a move on its way don't count as remarks.

**Safety, said at the next daily run, no waiting for a look:** a forced closing; more than 25 points lost if one exchange failed whole and Bitcoin fell 25% while its half of the short was gone; an odd price. Any forced closing means that the safer form failed in its main promise, whatever the profit.

**Chance to pass, corrected before the first day.** With the past spread of monthly gaps and independent months, question 1 has passed by the looks after 12, 24 and 36 months in 31, 70 and 90 of 100 cases if the gap is .9. **Question 2 has passed in only 7 to 10, 20 to 28 and 33 to 46 of 100, if the real gain is .45 to .54. So "not proven" after three years is the likelier result even if the saving is real.** The first version of this file said 8 of 10; that came from overlapping windows of the same 65 months. With no gap at all, question 1 passes by luck in about 1.8 of 100.

## What this test cannot show
Real fills, real transfers, a real exchange's collateral rules, a failing exchange, and whether AP may use such exchanges. One exchange's prices stand for both, and both are assumed to stay exactly alike, so a transfer stuck at one of them is not seen. The closing check can rarely fire: at midnight on the worst past day Bitcoin would have had to rise about 85% within one hour, on one day in 100 about 100%, at the worst hour of all 78%. If it does fire and the price falls back at once, the loss is about 37 to 54 points. **The 25 points for one exchange leave out the broker, which holds about 75% of the account on average and up to 84%.** Its failure is not simulated. It does not show whether MINT's trend will pay: both accounts share it.

## Checks before the launch (`check_refined.py`, days before July 2025)
The program's account equals the reviewer's own ledger, with the rules as they were before the repairs below, within a ten-millionth of the account at every midnight from July 2015 to June 2025, at 3% and at real funding. The 16:00 check with New York days changes the result by less than .02 points a year and closes nothing. A doubled price moves no earlier row. A flat free world keeps $10,000.

**Independent review, 25 December 2026.** A reviewer rebuilt the account from this text without reading the program, on three past periods. With sizes measured at the coin price the largest daily difference was .034 points; without that sentence, which was missing then, .24. The reviewer named four faults that had to go and six smaller ones: sources that could stop the test for good, two runs at once, reopening after a forced closing, several gold sessions booked at once, and wording. All were repaired before the freeze and tried with planted failures. A second reviewer rebuilt the version with the repairs below from this text, again before reading the program: largest daily difference .005 points after the first day, both repairs exact in 12,548 random states, planted closings handled as written. That review corrected several figures in this file and led to one more change: money owed at the broker now costs 5% more than T-bills, which never happened on past prices.

**Repairs after Round IV, 25 December 2026, before the first day.** Round IV rebuilt version 2 without seeing its code, confirmed the past figures and named rules that made it weaker than needed. Two of them concern this account and were changed: fund shares are sold first (above), and coins are refilled under 20 instead of 16.8. In this program they change past growth by +.00 to +.02 (.01) points a year and raise the one-hour jump that would have closed the contract on the worst past day from 57 to 85% (midnights; over all hours from 55 to 78%). Debt per exchange can be a little higher (5.4 points at worst instead of 4.9). They were chosen after looking at past prices; the new days are the test. A third repair, no buying of coins after a failed exchange until the refill arrives, does not apply here, because no failure is simulated.

**Known and left.** Yahoo dates its gold closes a day early in winter from November 2027 on; both accounts share it. A split of GLDM or IAUM would break account 2.

## Rescue rule
**Rescue rule, fixed on 26 December 2026, before anybody knows whom it helps.** It applies to FWD-V1, FWD-LONG200, FWD-REFINED and FWD-MIX. It must be used whenever its condition is met and never otherwise; nobody may look at a result to decide.

**1. Coinbase hole.** Condition: Coinbase's hourly candles show no trade in a whole 6-hour block (00-06, 06-12, 12-18 or 18-24 UTC), later hours have trades, and this is still so 24 hours after the first later trade. Then for each missing 6-hour mark the close of the last hourly Coinbase candle that ended at or before the mark is entered, once, in `data/btc_6h.json` of FWD-V1 and of FWD-LONG200, the same number in both, in one commit each that names mark, price and candle. Only missing marks may be added; no saved price changes, and no missed decision is added later, so the day counts as missing. If that candle ended more than 48 hours before the mark, rule 2 applies.

**2. Dead source.** Condition: a program can't finish a day because one source has given it no usable answer in any scheduled run for 7 days in a row. Then the substitute in this list is used, and no other:

| Dead | Substitute |
|---|---|
| T-bills at Yahoo (^IRX) | FRED DTB3, the newest rate up to that day |
| T-bills at FRED (DTB3) | Yahoo ^IRX, the newest close up to that day |
| Kraken funding, in FWD-V1 and FWD-LONG200 | zero, the day marked void, as those programs already do for an empty answer |
| Coinbase prices or quotes | Kraken Futures mark price of PF_XBTUSD, hourly close, also as the quote |
| Gold or fund closes at Yahoo; the log of FWD-LONG200 | none: the record ends with its last complete day and gets no verdict from later looks |

A copy of the program with "-R" added to its name, on a new branch, starts from a copy of the whole log and goes on with the first missing day. Only the dead source is changed. The old log is closed and stays as it is. Programs that read a rescued test go on as "-R" copies in the same way, changed only in which branch and rules mark they read. The copy is frozen and pushed within 14 days after the condition is met; otherwise the record ends. Missed decisions are not made up; positions stay as last logged. The old source is not used again, even if it returns. Old and new days are one record with the same looks, pass marks and end.

**3. Counting.** Every day that uses a substitute gets a remark. It counts toward the 5%, except a T-bill rate from the other of the two sources above. So a source that stays dead usually means: the record is shown, but there is no verdict.

**Repair of 26 December 2026, before the first scored day, approved by AP the same day (decision 27).** Only the handling of missing, refused or wrong source data and of missed decisions changed. No trading rule, cost, account, look or pass mark changed. The files as they stood before are in `before_repair_26dec/`. Faults, tests and the independent review: `research/engineer/faults` and `research/engineer/review/patches` on branch claude/project-thread-qfgrbp.
