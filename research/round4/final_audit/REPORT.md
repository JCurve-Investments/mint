# Final audit of ROUND4 (25 December 2026)
Paper only. I did none of the work. "Points" = percent of the account a year. I read final/REPORT.md first, so I knew the target figures; final's code stayed closed until my numbers were saved (`out/blind_sha256.txt`).

## Verdict
**The combined numbers are right. Several words about them are too strong, one danger is missing from the catastrophe table, and one of AP's questions (the insurance fund's minimum) was not answered.**

## 1. Rebuild (`code/a1_past.py`, `a2_plan.py`; all cells in `out/rebuild_table.csv`)
Taken as recorded: crash-order income and CORE's reserve. My ledger is simpler than theirs: one pooled account, every 6 hours. Mine / final's:
| | MINT refined | Full trend + crash | CORE, no insurance | Rival 58% |
|---|---|---|---|---|
| Past return | 27.1 / 26.6 | 27.1 / 26.7 | 16.4 / 16.5 | 16.0 / 15.9 |
| Past worst fall, daily closes | 11.8 / 11.9 | 9.5 / 9.5 | 5.7 / 5.7 | 5.2 / 5.2 |
| Past worst single day | 3.8 / 3.8 | 3.8 / 3.8 | **2.7 / 2.3** | 2.3 / 2.3 |
| Planned middle return, belief 12%, 5.5 years | 12.0 / 12.2 | 12.0 / 12.0 | 8.4 / 8.7 | 7.7 / 7.7 |
| Planned average return (final gives none) | 12.8 | 12.7 | 8.8 | 8.0 |
| Typical worst fall | 20.2 / 20.1 | 17.9 / 17.8 | 10.3 / 10.1 | 10.2 / 10.2 |
| Fall that 1 in 20 exceeds | 35.5 / 35.3 | 32.1 / 31.2 | 18.8 / 18.3 | 18.8 / 18.2 |

- **Tolerance:** returns .5; falls and worst day .3; planned typical fall .5; ends of ranges 1 to 1.5. I set these after seeing the numbers. 31 of 32 cells match, one misses.
- **The miss:** final marks CORE on weekends, I only on sessions. Grouped by session, both give 2.73. A holder of the funds sees 2.7.
- **Past gaps of .4 to .5** come mostly from the price source (I used Coinbase, they used Binance from August 2017) and the gold signal. With their choices the gap is .1 or less.
- **My own fault:** my first simulator sent blocks that ran past June 2025 back to 2015, which added about 1 point (`plan_blind.json`). I mended it before opening any code (`plan_blind2.json`).
- **What decides full trend's plan:** the 12.0 gives the 200-day rule no skill. If its past advantage is kept, I get 15.5.
- **Not rebuilt:** the original MINT as a candidate, GROWTH, the corrected brake, floors, new contracts, scenarios, and falls inside the day.

## 2. Twenty figures drawn at random (`code/a3_draw.py`)
Eight came from final, twelve from the teams' summaries. **All 20 agree** with an out/ file or the cited source. Two draws were labels, not results ("5" in a heading, "+5" as a target); I checked the results beside them.

## 3. Data cut and frozen folders
- **Outputs:** 59 CSV files; no series holds a date of 1 July 2025 or later. The only later stamp is 24 December 2026 in `info/out/ai_power.json`, a count of AI-reader answers without prices.
- **Scripts:** 19 have no cut line of their own. Those I traced use a shared loader that cuts, or files that end in June 2025.
- **Later data on disk:** `r4_income_trad/pp/index_return.csv` runs to November 2026; both scripts that read it cut it after loading. My date check read its last date label, no value.
- **Admitted breach:** review_b once split contracts by whether they were alive in late 2026, then removed it.
- **Frozen folders:** this branch changed **0 files** outside research/round4. A plain diff against the other branch shows 9 files, because that branch moved on afterwards (its paper test was frozen again at 18:31). A merge must keep that branch's versions.

## 4. Multiple testing (`LEDGER_ALL.csv`, `out/holm_all.csv`)
404 ledger rows: **50 registered, 354 exploratory or arithmetic.** The 50 rows hold 61 tests, because some rows hold several. Sixteen of these are the lock-out tests, which their own plan calls exploratory. One p value for the shuffled-days family is not labelled in the ledger.
| Test | p | Holm over 29 / 45 / 61 tests | Meaning |
|---|---|---|---|
| Learner Q3 against an equal mix | <.001 | <.001 in all | Survives, but **shows no skill**: the rival pays useless costs. Against cash on real contracts: 1.9 (5.4) |
| Professional managers T4, as filed | <.001 | <.001 in all | Survives as filed, cannot be bought |
| T4 as corrected by review_b | .009 | .26 / .40 / .54 | **Does not survive** |
| New contracts T5 | .024 | .65 / .98 / 1 | Does not survive |
| Everything else | .006 or more | .35 or more | Does not survive |

**No usable new skill survives.** Earlier rounds add 218 more registered tests.

## 5. Coverage
BRIEF.md and PREREG.md do **not** list AP's sections or deliverables. I used AP's opening message in the project thread. I did not see The Road to Ideal MINT, so "missing" means missing from research/round4.
| Requirement | State | Proof or gap |
|---|---|---|
| A. Taking profits out, missed rises, twelve losses and capacity, moving weights, survivors, registry | deep | partials/REPORT.md, `out/topics.csv`. Only the floor and the brake had an independent review |
| A. Six value measures | shallow | 16 cells blocked by missing data |
| A. Second author | done | CORE and tax rebuilt; the parts table redone by final |
| B1. One broker against "25%" | deep | v2 section 3. Legal treatment is assumed, without sources |
| **B2. Insurance fund minimum** | **missing** | Older reports say $25 million (SHRIX) and $250,000 (class SHRMX). No Round IV file explains this or looks for alternatives. CORE without the fund is done |
| B3. Version 2 and planning program | deep | v2, plan, review_a, this audit |
| B4. Brake lock-out | deep | plan section 3, review_a |
| C. Full trend taken apart | deep | fulltrend, final section 6 |
| D1. Forecaster surveys, exchange flows, order books, option prices, liquidations | deep | info Q1 to Q6. Flows only with revised values |
| D1. Atlanta Fed, US regulatory documents | **shallow** | Only publication times checked; no decision tested, no reason given |
| D1. Fund sizes, AI reader | blocked | Two days of records; 9 events with an exact clock |
| D2. Better decisions | mostly deep | Execution quality only reasoned from order size |
| D3. How good must information be | deep | learn section 1, with one wrong sentence (section 6) |
| E. Who pays, and the other questions | deep | income_crypto/MAP.csv, income_trad/MECHANISMS.csv |
| F. Frozen, cash, non-learning, random controls | deep for Q1, Q2, Q3, Q5 | Q4 has only a chance control. Random controls in Q2 and Q3 carry no error of their own |
| Deliverables 2, 4, 6 to 14 | present | team reports, final, reviews, `out/years.csv` |
| 1 Summary, 3 contradictions | partly | Spread over team reports; B2 open |
| 5 Root-cause trees | shallow | Cycle tables, no trees |
| 15 Ledger | now merged | `LEDGER_ALL.csv` |
| **16 Dashboard, 17 is more broad research justified, 18 next stage and approvals** | **missing here** | Must be in the master document |

## 6. Wording to correct in final/REPORT.md
1. **A danger is missing.** Every price shock in section 5 is a fall. "The short was never closed in these runs" says nothing about a sudden rise. Add: "A jump of 75% within an hour (45% the day after one exchange failed) could close the short on the worst past day. Version 2 as first written lost about 24 to 31 points when a jump of 60 to 80% reversed."
2. **New contracts are planned too high.** Final uses .9; review_b says .7, and 0 until AP can use Binance listings. Say: "12.6 instead of 12.8 (my estimate), and 11.8 until access is confirmed. Two other venues gave no support. Corrected p is .14 within its team and .65 or more over the round."
3. **"Trend: supported by independent historical evidence"** needs its size: "The direction is supported by gold before 2015 (Sharpe .58 (.26)). Other coins are weak (.39 (.28)), and 58 futures since 2012 show almost nothing (.11 (.28))."
4. **"0 in 20,000 for every candidate"**: add "in this simulator, whose income levels are assumed."
5. **"Proof of real crash-order fills is worth most"**: say "If real fills showed 1.0 instead of the assumed .5, the plan would rise by .7 to .8. Proof alone adds nothing."
6. **"$2.5 million (fund class)"** in `candidates.csv`: add that the class used in the record lists $25 million.
7. **"One author, no rebuild yet"**: four candidates are now rebuilt; section 1 lists what is not.

**Team reports that reviews overturned and nobody corrected:** learn ("even a perfect 5-day forecast is not enough"), income_trad (managers 1.11, now .59 (.25)), income_crypto (worst contract 154%, really 348% without the stop; vault +56%, really 16% per dollar), info (option prices "no", should be "cannot tell").
