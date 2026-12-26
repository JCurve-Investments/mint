# FWD-MIX: CORE, GROWTH and SPREAD beside Best MINT, on new days
Written 25 December 2026, before the first day (1 January 2027, 00:00 UTC). Paper only: no account, key, purchase or order exists in this code. AP approved separate paper challengers on 25 December 2026. **Best MINT stays the official benchmark. It is copied from its own log and never changed here.** **AP decided on 25 December 2026 that the judged form of CORE is the one an ordinary account can hold, without the insurance fund; the original CORE runs beside it for comparison.** This file and `mix.py` are frozen by SHA-256 in `log/frozen.json`; a change stops the program.

## Accounts, $10,000 each, all starting in cash
| Account | Weights | Taken from |
|---|---|---|
| Best MINT | 100% | FWD-V1's log, "version 1" |
| MINT + 200-day | 100% | FWD-LONG200's log |
| 60% Best MINT + T-bills | 60 / 40 | FWD-V1's log |
| **GROWTH** | 90% MINT + 200-day, 10% dollars for crash orders | FWD-LONG200's log, crash record |
| CORE, the original (comparison, no verdict) | 60% regulated trend with the 200-day rule, 20% fund reserve, 10% catastrophe fund (SHRIX), 10% dollars for crash orders | own positions at real closes |
| **CORE without SHRIX** (judged) | the same, the fund's 10% in T-bills | own positions |
| SPREAD (candidate, no verdict) | 25% coin on an exchange, 25% coin in IBIT and FBTC, 50% gold in GLDM and PHYS | own positions; ../portfolio/SPREAD_SPEC.md |

**SHRIX cannot be held with $10,000.** Its stated minimum is $25 million ([Morningstar](https://www.morningstar.com/funds/xnas/shrix/quote), [Weiss](https://weissratings.com/en/mutual-fund/shrix-nasdaq/comparison)); it is sold mainly through approved advisers, who may set other minimums ([SEC filing, 2016](https://www.sec.gov/Archives/edgar/data/0001559992/000089418916008120/srt-reinsurance_497c.htm)). No broker minimum or fee for private persons was found. The original CORE is kept unchanged and buys at the published asset value as if that were allowed. "CORE without SHRIX" is the form that can be held without that fund, and it is the one that is judged. Whether AP's country and broker allow the other US funds is still open.

## Rules
- **Trend in funds (CORE, half Bitcoin, half gold).** Bitcoin: decided on Coinbase's 15:00 New York price, traded at IBIT's close, share-market days only. In when the price is above its price 30 days earlier. Size = 40% / yearly swing (squared daily moves, 20-day half-life), half below the 200-day average, half while this book is over 15% under its best, at most 85%. On the three half days of the New York market no size is changed, because the funds close before 15:00. Changed only for more than 20 points, a switch off or a crossing of the average. Gold: the decisions FWD-LONG200 logs, traded in GLDM at the next close.
- **Fund reserve.** Half IBIT, half BITI (short futures), on when the middle of five sessions' yearly CME premium (BTC=F against Coinbase at 16:00) is over 10%, off below the T-bill rate, one session later; reset when the halves are more than 5% (plus $60) apart. The idle money of CORE's Bitcoin half follows the same rule. Otherwise T-bills. At $10,000 this part has earned nothing since 2022 in the past test.
- **SPREAD.** Four look-backs (15, 30, 60, 120 days), on the exchange at 00, 06, 12, 18 UTC (sixteen books), in funds at 15:00. Dollars on the exchange earn nothing except crash orders, which use at most 10% of the account and only what is idle.
- **Crash orders.** Form C's fills in the crash record (../record_job). An order counts as weight x share really tradable for $100 five seconds late x result at .40 / .60% fees, on the day of sale; the result at .60 / 1.20% is saved beside it. Until that record has fills the dollars earn **nothing**; no income is assumed. The ready dollars never earn interest. Open orders show only when sold, so falls inside a crash day are understated.
- **Monthly reset to the weights:** accounts made of logs at 00:00 UTC on the 1st, accounts with funds at the first session's close. In between, holdings drift.
- **Whole shares**, rounded down; SHRIX in thousandths. Payouts are booked on their day and wait in T-bills.
- **Costs, always inside the results and shown:** Bitcoin funds .05% + 2% of the day's swing; coins .08% + the same; gold .32% + the same (as Best MINT, more than real gold funds should cost); reserve .05%; T-bills less .10% a year. Fund fees are in the prices. The two running tests leave out daily resets and the gold fund's fee, about .5 points a year in favour of Best MINT and GROWTH; this is said in every report and not corrected.

## Sources and time
A day is a UTC day. Coins are valued at its end, funds at that day's New York close (weekends: the last one), SHRIX at its asset value. Yahoo daily closes, one request a symbol a run; after a refusal no more requests in that run. No second free source for closes answers from here (Nasdaq and Stooq are blocked), so Yahoo's silence means waiting. T-bills: FRED DTB3, the rate of the day before. Bitcoin: Coinbase hourly.
- The first value seen is saved in `log/inputs.csv` and stays. All rows are worked out again from it at each run and must agree with `log/daily.csv`.
- **An unknown price is never filled: that day and all later ones wait.** Only if the source has later days but, five days on, still none for that one, there was no close: nothing is traded in that fund, the row says so. **SHRIX is asked last, and it alone is given up after a week without any answer** while the other funds have their closes: the original CORE then keeps its last value, the row says so, and the judged accounts go on. An account's monthly reset waits only for the funds that account can hold (for simplicity all but SHRIX; the original CORE also waits for SHRIX).
- If FWD-V1 is silent for a week, or after its 365 days (22 December 2027), the same rule's account inside FWD-LONG200 takes over, said in the row; from then on without a new wait, until FWD-V1 has days again. If the crash record is silent for a week or has ended, those days earn zero, again without a new wait, and late sales count on the next day.
- **FWD-LONG200 has no substitute.** Its own test ends on 22 December 2029, nine days before the 36th month here is full. Its program must be run until 1 January 2030, whatever its own verdict; its rows after that verdict are only read here. If it stops, this record stops.
- A payout that Yahoo names only after its day was saved is booked with the next close and said in the row. A close more than 40% away from the last one without a split waits up to five days for the split.
- More than 5% of days with a remark: no verdict. Remarks that do not count, because they cannot favour the judged accounts: the same rule read from FWD-LONG200, a silent crash record booked as zero, and a missing close or late payout of SHRIX, which no judged account holds.

**Added before the first day (repairs of 26 December 2026); where these differ from the lines above, these hold.**
- FWD-V1 is also silent when its branch or files can't be read.
- A day on which the account that is read logged no Bitcoin decision at 00, 06, 12 or 18 UTC is marked as missing and counts toward the 5%, whatever the test's own daily row says.
- A Coinbase hourly price that is over 25% away from both the hour before and the hour after is replaced by the price of the hour before, with a remark that counts. A price that is zero, negative or not a number is a missing price.
- An hour without a Coinbase trade keeps the last trade before it, at most 6 hours old. If that is not enough, the mark waits until it is 3 days old and then takes the last trade of the 48 hours before it, with a remark that counts.
- A fund close is held back when it is more than 40% below or more than 60% above the last one. If it still is, without a split, after five days, it is taken, with a remark. It counts, except for SHRIX.
- "All starting in cash" holds for the accounts with own positions. Best MINT, MINT + 200-day, GROWTH and the 60% account start with $10,000 in whatever the two running tests hold at 00:00 UTC on 1 January 2027, without a cost for entering it.

## What is judged
Two primary questions: **CORE without SHRIX, and GROWTH, each against Best MINT held together with T-bills at the same planned swing.** Planned swings a year (past test, crash orders at zero): Best MINT 14.2, CORE 8.7 in both forms, GROWTH 12.3, SPREAD 12.8. So CORE without SHRIX is compared with .613 Best MINT + .387 T-bills, GROWTH with .866 + .134. The shares never change.
Looks after 12, 24 and 36 complete months only (`mix.py look`). Monthly differences, one-sided Student p. Pass: below .0083 (5% over two questions and three looks). Worse with the same certainty: stop. After 36 months: "not proven" and end. SPREAD and the original CORE are shown, never judged. Totals may be reported at any time, a gain over the benchmark only at a look.

**Power, honestly.** The link with MINT over a day is .74 for CORE in both forms (its funds stand still at weekends) and .98 for GROWTH. The error of a year's comparison is about 3 points.
| If the true gain is | CORE without SHRIX passes by 36 months | GROWTH passes by 36 months | Years for four chances in five, CORE without SHRIX / GROWTH |
|---|---|---|---|
| 1 point a year | 3% | 3% | 110 / 89 |
| 2 points | 9% | 10% | 27 / 22 |
| 3 points | 20% | 25% | 12 / 10 |
| 5 points | 57% | 67% | - |

The reviewed past gain is 2.4 (2.5) for the original CORE (the form without SHRIX earned about .5 to .7 points a year less in the replay) and 1.5 (1.4) for GROWTH with crash orders at half, both at Best MINT's own swing; at CORE's swing that is about 1.5. **"Not proven" is the expected end.** What the accounts can show earlier: real costs, whole shares, how often sources fail, real falls and shares at one company.

**Early marks, checked at each run.** Under the best value: CORE in both forms 10% review, 15% stop; GROWTH 15% and 20%; SPREAD 15% and 18% (review only by its own specification). A stop mark ends the claim that the account can be used; the record goes on.

**Risk report** (`mix.py report`): worst fall, swing, costs, largest share at one company, and how many companies hold over 25%, 10% and 5%. IBIT and the crash dollars are counted together at Coinbase, which keeps IBIT's coins and is the crash record's exchange. Best MINT and GROWTH hold about half at one exchange. SPREAD may not use Coinbase as its exchange, but its crash orders are recorded there.

## Not shown
The failure of an exchange or fund, taxes, whether AP's country allows these US funds, refusals and queues for crash orders, broker fees for a fund like SHRIX.

## Frozen three times, before the first day
First freeze 25 December 2026, 12:00 UTC. An independent reviewer then found eight faults in the calendar and in the handling of late or broken data (../review/books/REVIEW.md); none changes a weight, a cost, a question or a pass mark. They were mended and the files frozen again the same day, a week before the first scored day. No row had been written.

**Third freeze, 25 December 2026, on AP's decision** ("make the primary paper test use accessible investments, without the $25 million insurance fund. Preserve the original for comparison"). Changed: which form of CORE is judged, and, so that an account nobody judges can neither stop nor void the test, the handling of missing SHRIX prices described above. Not changed: every weight, cost, trading rule, pass mark, look, early mark and the .613 benchmark share. Over the replay, all 14,049 rows of all seven accounts are identical before and after. No row had been written. The files as frozen before are kept in `original/`.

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
