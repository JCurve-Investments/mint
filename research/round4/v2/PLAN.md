# ROUND4 v2: plan, written before any outcome (25 December 2026)
Question: is version 2 (refine/safe2/SPEC_V2.md) computed correctly, where does it break, and what can one failed company cost? Kinds of finding: (1) arithmetic and (2) paired choices. No new-skill test, so no market test is added to the round's count. All prices end 30 June 2025 (asserted on load).

## Stage 1, blind ledger
Read before writing: SPEC_V2.md, external SPEC.md, PREREG, BRIEF, refine/bench/dd.py and prep.py, refine/REPORT.md, CORRECTIONS.md. Not opened: refine/safe2/code, safe/code, review/c/code, refine/forward.
Ledger: hourly; per place: exchange 1/2 (coins, dollars, contract), keeper 1/2 (coins in fund shares), gold fund 1/2, broker cash/T-bills, money on the way. Every flow is booked as from-place to-place or as a named income/cost account. Each hour: places = opening money + sum of all income accounts (tolerance 1e-9 of E).
Readings fixed now where the spec leaves room: contract profit is settled to exchange dollars hourly; 3% funding accrues hourly, real funding at the hours it was paid; T-bill money at exchanges earns nothing; the volatility in slippage is the deciding book's (00:00 book for daily corrections); fund purchases and sales at 00:00 fill at once in the replay of section H, and at the next New York session (15:00 UTC) in a second version; gold trades at the session close known at 00:00 of the next day.
Main number: growth a year / worst fall on daily closes for the 8 cells of section H, version 2. Pass: every gap at most .1; else the code is opened and the gap traced. Neighbours: check hours, 24/48/72 hour moves, session-only fund trades.
Cash: lowest T-bill balance in % of E, number of hours below zero.

## Stage 2, hostile
State = my ledger at 00:00 of every day from 1 Oct 2015 (and from 1 Jan 2020 separately). Closing test per exchange, hourly, at the high (short) or low (long): dollars + haircut x coins x mark < demand x |contract| x mark. Base: 95%, 1%, mark = price.
Boundary (main numbers): share of days closed and smallest closing size for instant moves of -90% to +300%; the same with only one exchange working; with haircut 95, 90, 80, 70, 60, 50%; mark 2, 5, 10% above; funding +/-.75% per 8 h for 1 to 14 days; repeated daily jumps with moves blocked 1, 3, 7, 14 days; order outage; coin auto-conversion; short closed against us, coins bare through the next 1, 6, 24, 72 hours of real prices; weekend; combinations.
Loss when closed: positions closed at the closing price plus a 1% fee, then the coins stay bare until the next moment a rule or person may act (1 h / 24 h), and the price falls back by all of the jump (worst) or stays.
Fixes, one at a time, each with yearly cost on both windows from my ledger: more coins at exchanges, smaller coin holding S, coins floor raised, standing stop orders, pair off in storms, shorter reach of the check. Paired error from 91-day blocks. Look-ahead free.
Base rate: hourly closes of 10 coins 2019-2025, share of coin-days followed by a rise of 20 to 100% in 1 h, 24 h, 7 days; also scaled to Bitcoin's own volatility. Assumption label on every probability.

## Stage 3, places and losses
Version 2 from my ledger; "full trend + crash orders" and "GROWTH" from their definitions in refine/final and grand3/portfolio, rebuilt on the same ledger with their extra parts placed. Mean and worst share by place. Loss = share lost x (1 - recovery) + the hole left (bare coins or missed trades) on past data at every start day; freezes 7, 30, 182 days; joint failures.
Parameters that are assumptions, not facts: recovery, broker shortfall, chance of failure.
Power: arithmetic; no significance claims except paired cost of fixes, where an effect under about 2 errors is called "cannot tell".
Amendments (after results began)
- Window since 2015 ends 26 June 2025, as section H does (found when tracing a .13 gap). First blind run kept in git.
- R1 to R3 (fund shares first, rebuy after the refill, floor .20) were chosen after looking at the first boundary table.
- "Refill before rebuying" acts only after a failure; a version acting always was dropped because on one day it closed at once at 50% coin value.
- Added after looking: an exchange opens more contract only against 5% own money (otherwise a ruined account could trade on); a false low of six cents on 15 April 2017 is removed; freezes are measured in % of the undisturbed account.
- "Pairing off in storms" was tested as a smaller coin holding (.25) while daily volatility is over 5%. Longer check reach was not tested.

