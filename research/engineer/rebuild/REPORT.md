# Second-person rebuild of the six candidates (26 December 2026)
Simulated, never traded; prices cut at 30 June 2025. "Past" = 1 January 2020 to 26 June 2025. Points = percent of the account a year. Errors in brackets are 91-day blocks. This checks arithmetic. It is no new evidence that the rules will earn.

## Answer
1. **The published past figures are right.** On my first run all six returns and closing falls lay within .1 of the published ones. One of 18 cells was off by more than .2: CORE's fall inside the day.
2. **Every dollar adds up** at every step (error under 1 in 10 trillion). No income is counted twice and no cost is charged twice or left out by mistake.
3. **The corrected brake runs as intended, but its +.7 is three episodes in 2020** (January, April, October). Without them it is -.1. From October 2015 to 2019 it lost. Almost nothing came from the brake cutting.
4. **The catastrophe table is right in its price rows and too harsh in two failure cells:** the original MINT (55 / 64 published, about 53 / 59 correct) and CORE (14.4 / 27.0, correct 12.7 / 25.3).
5. **One flattering assumption is not visible in the published tables:** Bitcoin orders fill at the price that decides them, plus slippage. One hour later costs candidate 5 .6 a year.

**How blind.** I knew the targets and had read the reports, and one report told me which price source was used. I opened none of the closed code before my numbers were hashed (`out/blind_sha256.txt`). `ledger.py` is unchanged since; every later variant is a substitution in `s4_trace.py`.

## 1. Blind table (return / fall at closes / fall inside the day)
| | Mine | Published | Largest gap |
|---|---|---|---|
| 1 MINT original | 25.1 / 12.5 / 13.8 | 25.0 / 12.6 / 13.8 | .05 |
| 2 MINT refined | 26.6 / 11.9 / 13.5 | 26.6 / 11.9 / 13.7 | .13 |
| 3 CORE | 16.6 / 5.7 / **6.8** | 16.5 / 5.7 / **7.4** | **.60** |
| 4 GROWTH | 24.3 / 8.5 / 9.9 | 24.3 / 8.5 / 10.0 | .12 |
| 5 Full trend + crash orders | 26.7 / 9.5 / 11.0 | 26.7 / 9.5 / 11.2 | .14 |
| 6 the same, corrected brake | 27.4 / 9.6 / 11.0 | 27.4 / 9.6 / 11.2 | .11 |

**CORE's gap.** .32: they charge the crash book's worst past mark (-2.55) on all 150 crash days without a recorded mark; their plan says only the 37 marked days. The rest (.28): inside the 2-point zone their CORE held 18.4% Bitcoin on 11 January 2021, mine 17.3%. Theirs is the careful figure. **The .1 gaps** come from using the gold future's low instead of the fund's.

**Readings the rules leave open** (candidate 5): gold signal with the fund fee put back +.1; Coinbase instead of Binance +.15 (original MINT +.3); negative T-bill interest in 2021 -.03.

## 2. Where the money comes from (points a year; the lines add to the whole)
| | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Bitcoin price | 20.56 | 20.76 | 11.17 | 18.00 | 20.00 | 20.78 |
| Gold price, fee put back | 5.83 | 5.88 | 3.45 | 5.32 | 5.89 | 5.93 |
| Funding at 3% | .68 | .69 | 0 | .67 | .75 | .72 |
| T-bill interest | .56 | .92 | 1.07 | .83 | .65 | .65 |
| Crash orders / reserve (recorded) | 0 / 0 | 0 / 0 | .83 / .68 | .86 / 0 | .87 / 0 | .86 / 0 |
| Bitcoin fee / slippage | -.48 / -.85 | -.61 / -.81 | -.19 / -.33 | -.50 / -.62 | -.55 / -.69 | -.57 / -.73 |
| Gold trades / fund fees | -.57 / -.12 | -.06 / -.06 | -.04 / -.05 | -.06 / -.06 | -.06 / -.06 | -.06 / -.06 |
| Interest owed / pair upkeep | 0 / -.56 | -.13 / 0 | 0 / 0 | -.12 / 0 | -.13 / 0 | -.13 / 0 |
| **Whole** | **25.06** | **26.58** | **16.60** | **24.31** | **26.66** | **27.39** |

Each year is in `out/lines_by_year.csv`, the shares by place in `out/places.csv`.

| Looked for | Found |
|---|---|
| Income counted twice | None. Crash dollars, exchange dollars and coins used as security earn no T-bill interest. The crash series (.77 a year) already holds the .27 of interest given up; the reserve series already holds T-bills |
| Recorded series | Dated once: crash income is linked .42 with the same day's Bitcoin dip and .15 or less one or two days away. Scale: income is a fifth of the record, marks are full size, which is the careful side |
| Gold fee | Once. The .40% in the price is put back, then .10% (or .40%) is charged |
| T-bill rate dates | They use the rate dated the same day, known a day later: no effect |
| Gold timing | Decided at one close, filled at the next, booked at 00:00. Trades back into the 2-point zone use the close that triggers them: .02 or less |
| **Bitcoin timing** | Signal and fill share one price. **An hour later: -.6 for candidate 5 (.2), lower in every year; -.5 for 6, -.4 for 1, -.25 for 2.** Six hours later -.4 for 5, but +.1 for 1 and 2, so the size is uncertain. Orders must go out within minutes |
| Costs not charged (named in the rules) | Money per transfer, tax, weekend waits for fund trades. Money on the way earns interest for its day: under .01 |

**Wording fault in rule R1.** The plan and the version 2 report say "too many coins: fund shares first". The program first sells exchange coins above .24, then fund shares, as the frozen forward rules describe. Taken by its words, R1 returns .05 less and lets the debt to the exchanges reach 13 points instead of 9. Correct the words, not the program.

## 3. The corrected brake
Candidate 5 (original) against 6 (EVENT). Days shut out: signal up, nothing held.
| | Brake on since 2020, original / EVENT | Not cut, original / EVENT | Days shut out since 2020 | ... since October 2015 |
|---|---|---|---|---|
| Book 00 | 15 / 8 | 0 / 0 | 77 / 0 | 195 / 0 |
| Book 06 | 10 / 11 | 1 / 0 | 108 / 0 | 234 / 0 |
| Book 12 | 11 / 8 | 0 / 0 | 73 / 0 | 173 / 0 |
| Book 18 | 7 / 13 | 0 / 0 | 58 / 0 | 183 / 0 |
| Gold | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

- **It does what it should.** EVENT cut at every one of its 88 switches since October 2015 (87 in Bitcoin, one in gold) and never shut a book out. The original failed to cut in 9 of 85. For plain MINT I count 15 of 93; the plan team counted 17 of 79. One EVENT cut went from .77 to .50: the wish is halved first and capped afterwards, as RISK_RULES says.
- **Gold is identical** in both versions: on again on 19 July 2019, off on 17 July and 1 August 2019, nothing since.
- **What it earned, by cause** (points in total since 2020; 3.2 is .58 a year before compounding, .7 after): entries that used to be blocked +2.5, return to full size when the brake ends +.6, the cut itself +.04, other +.07.
- **By event:** January 2020 +1.6, October 2020 +1.2, April 2020 +1.2, May to June 2025 +.6, February 2020 -.6, June 2020 -.4; the other 15 events lie between -.3 and +.4. Nine of 21 won. Without the best one, two, three: .28, .07, -.14 a year.
- **By start year:** 2015 -.2, 2016 -.7, 2017 +.3, **2018 -2.3, 2019 -1.3**, 2020 +2.9, 2021 -.1, 2022 -.4, 2024 -.2, 2025 +.9. Since October 2015 candidate 6 returned 31.1 against 31.3, with a fall of 11.6 against 10.6.
- **Word:** operational improvement. No gain in profit is supported (.6 (.4) before compounding).

All switches are in `out/brake_switches.csv`, all differences in `out/brake_episodes.csv`.

## 4. Catastrophe rows (loss in two days, mean / worst)
| | | Bitcoin -50% | + gold -15% | + crash orders full | + one exchange fails |
|---|---|---|---|---|---|
| 1 | published | 8.0 / 23.7 | 10.9 / 28.6 | 10.9 / 28.6 | **55.4 / 64.3** |
| | mine | 8.0 / 23.9 | 11.1 / 29.9 | 11.1 / 29.9 | **53.3 / 58.6** |
| 2 | published | 8.1 / 24.5 | 11.3 / 30.5 | 11.3 / 30.5 | 23.0 / 37.5 |
| | mine | 8.1 / 24.5 | 11.2 / 30.5 | 11.2 / 30.5 | 22.7 / 36.9 |
| 3 | published | 4.2 / 15.2 | 6.1 / 18.8 | 11.0 / 23.8 | **14.4 / 27.0** |
| | mine | 4.2 / 15.0 | 6.1 / 18.8 | 11.1 / 23.7 | **12.7 / 25.3** |
| 4 | published | 6.5 / 22.2 | 9.3 / 27.7 | 14.3 / 32.5 | 27.1 / 39.5 |
| | mine | 6.5 / 22.2 | 9.3 / 27.7 | 14.3 / 32.2 | 26.7 / 38.5 |
| 5 | published | 7.2 / 24.5 | 10.4 / 30.5 | 15.4 / 35.1 | 29.5 / 42.5 |
| | mine | 7.2 / 24.5 | 10.3 / 30.5 | 15.3 / 35.0 | 28.8 / 41.2 |
| 6 | published | 7.6 / 24.5 | 10.8 / 30.5 | 15.8 / 35.2 | 29.2 / 44.7 |
| | mine | 7.6 / 24.5 | 10.7 / 30.5 | 15.7 / 35.2 | 29.2 / 41.3 |

"Mine" uses their 50 start days and their ruler, the loss against the undisturbed account. The blind version used other days and the plain loss; its means were up to 1.3 higher in the price rows (`out/shocks_blind.csv`).
- **Fault, original MINT:** the program halves the whole account after the crash. Really the exchange half is lost whole, and it had already shrunk. Published too harsh by 2 in the mean and 6 in the worst case.
- **Fault, CORE:** the failed exchange's third of the crash dollars is taken at full size although they had just halved. Too harsh by 1.7.
- **Rest of the last column:** the program renews the hedge after 24 hours; D1 says within the hour, at most 24. With 24 hours and R1 as coded I get 29.4 / 42.3 for candidate 5 and 29.3 / 44.7 for 6. For candidate 6 acting within the hour saves 3.5 in the worst case.
- **Too mild:** 8 of the 50 start days have no gold session within the two days, so gold does not fall there at all. With the other 42 the gold row for candidate 5 is 11.3, not 10.3.
- The short was never closed.

## 5. Tests of the ledger
`test_ledger.py`: 7 tests on made-up worlds, all pass in 10 seconds. They cover the six properties asked for, the loss at a failed exchange, no shut-out under EVENT, and a planted fault (crash income booked twice) that must be caught.

## Cycles
| Weakness | Why | Deeper why | Correction | Result | Status |
|---|---|---|---|---|---|
| CORE's inner fall .6 apart | Unmarked days | Plan and program differ | Their marks | 7.1 of 7.4 | traced |
| Failure row .8 apart | More dollars at their exchange | R1's words and code differ; hedge after 24 hours | Both as coded | 29.4 against 29.5 | traced |
| Is +.7 real? | Three episodes | The 200-day rule makes wishes under .20, which the band blocks | None | -.1 without them | inconclusive |

**Limits.** Crash income, its marks and the reserve are taken as recorded. One price history. Not rebuilt: planning, floors, new contracts, both exchanges failing, three-year worlds. A jump upwards is not in section 4.
