# GOLDMIN: forced trading in gold at known minutes, on real gold minutes. Written 1 January 2027 before any result
Why reopen: flows/ used a gold token with no trade in 14 to 30% of minutes from 2020, and named this data as missing. Spot gold by the minute from 2009 is new here.
Data: spot gold (XAU/USD) one-minute, HistData export on Hugging Face (licence unknown: used on this machine only, not copied to the project). Ends 2024, before the protected time. Dukascopy, the source asked for, refuses downloads (429) and was not pushed further.
Data checks first (no direction): biggest minute must be 08:30 New York in summer and winter; daily link with the gold fund above .9; a day counts only if each needed minute has a price within 5 minutes.
Same two forms as for Bitcoin, no new choices. H = 13:30 New York, the futures settlement. US share trading days.
- **M, with the push:** sign of the move from yesterday 13:30 to today 12:30, held 12:31 to 13:30.
- **R, taking the other side:** minus the sign of the move from yesterday 13:30 to today 13:25, held 13:31 to 14:30.
Cost 2 bp a round trip (futures), 4 for the fund.
First half 2009 to 2016, second half 2017 to 2024. **Pass:** all years net of 2 bp above two errors after Holm for 2, both halves positive net. **Power:** hour swing about 25 bp, 3,900 days: error .4 bp, so 1 bp is visible.
Described, never chosen: the same two forms at 16:00 (fund close), 10:30 and 15:00 London. Errors: larger of single days and months as blocks.
If both fail the question of gold at known minutes is closed. Year totals of 2020 to 2024 partly overlap with the token test.

## Amendment 1 (before any result): the clock check failed in summer (largest minute 09:30). The export had treated New York clock time as winter time all year. Repaired in t.py, check repeated.
