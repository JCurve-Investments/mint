# INTEL AUDIT: does MINT use the intelligence it already has correctly? (ENGINEER-1, 26 December 2026)
**Answer. Mostly yes in its arithmetic, no in its record keeping and its price checks.** The program looks at no later prices, uses the right yearly factors, handles broken AI answers and lets no learner act alone. But it forgets its own forecast results after 30 days, one false order book can wreck a paper account, and its stated likelihood has shown no link with being right. None of the seven capabilities has shown money value. Their honest use is monitoring, position size and warnings.

Code: origin/main of 26 December 05:23 UTC, on a copy, offline. 42 properties tested with made-up data: 18 hold, **24 do not**. Five small patches are proposed, none applied; on a copy they repair 11 of the 24. MINT's own paper tests (127) and supervisor tests (28) pass before and after. No profit was read or computed.

## 1. The open question: does the live code repair its volatility memory?
**Yes, by design, but only if the source corrects the price. MINT itself notices nothing.** No volatility is stored: every run computes it again from freshly downloaded history (30 days in `forecast.py`, 8 days in `paper/`, 200 days in the forward test). So refine/intel's loss of 1.1 on average applies only while the source keeps the bad price.

| Bad price | Main program (`prices.py`, `forecast.py`) | Paper engine | Forward test (frozen, not to be edited) |
|---|---|---|---|
| Zero | Dropped from the swing. **At the time of a forecast it stops the price step and the Decision agent** | Refused, positions kept, no new trade | Dropped |
| x10, one hour | Normal day 1.9% becomes 60% while the source keeps it. **Event moves saved from it are never repaired** and later vote as past events | Swing 1.9% becomes 116% for 8 days. **A false order book is accepted** | Size .86 becomes .01, for 200 days if never corrected |
| Stale | Saved file is used; a 2-hour limit protects most uses. **Forecasts can be closed as "no clear move" without prices** | Old candles refused; the time stamp of the order book is not checked | **A feed five days old is accepted**; the day is only logged |

`market.py` checks nothing either: if a whole refresh fails, readings of any age are used as new.

## 2. Faults that matter (all 24: `out/tests_live.txt`)
| Severity | Where | Effect | Evidence |
|---|---|---|---|
| **High** | `forecast.py:287` with `:213` | Every result is judged again at each run from a 30-day price file. After 30 days a finished HIT or MISS turns into "no price" | **Live: 161 of 452 forecasts have lost their result**, all first seen before 26 November 03:31. The accuracy page and the forecast tracker see only a moving month, so the tracker can hardly reach the 50 separate events it asks for (23 now) |
| **High if it happens, rare** | `paper/marketdata.py:62`, `paper/engine.py:429` | An order book x10 too high is believed, although the exchange's own mark price is in the same reply | Whole engine, made-up prices: account 10,000 to 4,013 after one false book; worst fall reads 90% for good. Not seen live |
| Medium | `forecast.py:213` | Zero price: division by zero before anything is saved | Test. Not seen live |
| Medium | `prices.py:213` | A saved event price is never corrected | +878% stays, true -2.2%. Not seen live |
| Medium | `forecast.py:221` | Final result given while prices are missing | Test |
| Medium | `supervisor.py:669` | One article starts two events when it returns with a newer date | Live: 10 clear copies in 455; 39 more began with a new headline under a known link. 37 of these 49 became alerts |
| Medium | `paper/btc_forward.py:63` | The frozen forward test's hash covers its table of numbers, not its code or its fees in `config.json` | A changed formula goes unnoticed. The stored hash matches today |
| Low | `forecast.py:52` | Gold: quiet weekends are mixed in | Live: 1.30% stated, 1.51% on open hours |
| Low | `market.py:359` | "Signal check": an event made from volume and buyers/sellers is counted again as news | "3 of 3 lenses point UP" without any news. Message only |
| Low | `decision.py:334`, `forecast.py:139` | Evidence against can raise "medium" to "high"; a market lens that agrees can lower the likelihood | 25 of 150 live cases of the second |
| Low | `paper/marketdata.py:34` | "24-hour" trend is 23 to 24 hours long; training uses exactly 24 | Test |

## 3. Forecast accuracy: counts only, **too few to judge**
Forecasts overlap heavily. Counting only those whose windows do not overlap leaves 23 decided ones in MINT's own record and 52 in the gate journal, which forgets nothing.

| Question | All (overlapping, error too small) | Not overlapping | Reading |
|---|---|---|---|
| Direction right at the end of the window (gate journal) | 260 of 493 = 53% (48 to 57); always "down": 53% | 23 of 52 = 44% (32 to 58); always "down": 54% | no better than one word |
| Said 50 to 60%, came | 56% (202) | 12 of 25 | |
| Said 60 to 70%, came | **41%** (107) | 6 of 14 | no rise with the stated likelihood |
| Said 70% or more, came | 52% (48) | 4 of 7 | |
| Confidence word high / medium / low (own record) | 52 / 60 / 47% | 6 of 8, 6 of 8, 3 of 7 | cannot tell |
| Move within one "normal swing", Bitcoin / gold (68% wanted) | 69% / 76% | 15 of 27 / 22 of 25 | plausible for Bitcoin, perhaps too wide for gold |
| Size inside the stated range, if right | 49 of 97 | 10 of 15 | the range states no cover, so it can't be right or wrong |

The records of November and December 2026 describe; they chose nothing here.

## 4. What each capability is good for
| Capability | Keep for | Ignore it when | Verdict |
|---|---|---|---|
| Volatility | size, stop distance, risk report | a price is unconfirmed; gold weekends | **keep** |
| Price ranges | message only, or give them a stated cover | fewer than 4 past events | monitor only |
| News classification | explaining a move, warnings | choosing direction or size; old or repeated story | monitor only |
| Risk warnings | asking a person to look | the check itself failed | **keep**, no trades |
| Trend | the fixed rule of the strategy | last close is not yesterday | **keep** (24-hour version: monitor) |
| Adaptive learning | an archive with a frozen first model | always, for trades | monitor only |
| Confidence | gathering a score | always, as size; as a threshold until 100 separate events exist | monitor only |
| Signal check, market-made events | nothing shown (7 events) | | retire candidate |

Details, accuracy and money value with sources: `CAPABILITIES.csv`. All seven can serve monitoring without touching a trade. The most useful additions need no forecast: a price-check line, "results stored: n", "separate events so far: n", and days since the last correct close.

## 5. Patches (`patches/`, for the owner)
1. **Keep results** (first; no trade changes). 2. Price file. 3. Wording (messages only). 4. Order book: touches the frozen paper trial, so at the next version. 5. News input: changes which alerts exist, so start a new count.
The 161 lost results are not brought back by patch 1. They should still be in the git history of `data/seen_events.json`, but I did not check (this copy goes back only hours). `priceguard2.py` (safe2) is the fuller answer to bad prices; patches 2 and 4 are only a net below it.

## Cycle
| Weakness | Why | Deeper why | Correction | Result | Status |
|---|---|---|---|---|---|
| Results vanish | the price file ends at 30 days | a result is treated as something to recompute, not as a record | keep it once final | holds on the copy | operational improvement |
| False prices believed | one source at a time | the check asks "is it well formed?", never "does it agree?" | compare with mark price and neighbours | engine unharmed in the same test | operational improvement |
| Likelihood says nothing | past events of the same weeks | a few linked events are counted as separate evidence (in 166 of 362 forecasts two of the past events lie at most a day apart) | none: more counting, no tuning | | requires forward evidence |

## Checks, limits, own faults
- After the patches: paper tests 127 of 127, supervisor tests 28 of 28, both as before; every property that held still holds. The paper tests ran before a last small change to patch 5, which touches no paper file. The patches have never met live data.
- I read the code of about 20 programs and tested the parts named above, not the web app, Telegram layout or every feed. The program behind the daily risk report is not on any branch I have: its figures are quoted, not checked.
- "Not seen live" means: not in the last 30 days of hourly prices or in the 462 stored events.
- My first count of repeated stories (3) compared headlines only and was wrong; by link it is 49, of which 10 are clear copies. 21 stored moves over 25% looked like bad prices, but they are the real Bitcoin fall of early December.
- MINT the *strategy* (the six candidates) is not in the live program; the nearest thing running is the forward test's 30-day momentum account.
- One author, no second reader.
