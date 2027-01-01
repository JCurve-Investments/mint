# GOLD BY THE MINUTE. Plan written 1 January 2027, before any result of these forms
Question: does the minute path show something that pays after 2 bp, or that makes MINT's gold half better?
Seen before: ../../goldmin (push and other side at 4 clocks, all years). So 2017 to 2024 gold minutes are not fully unseen, but none of the 12 forms below was ever run on them.
Data: hd.py minutes. A session runs 18:00 to 17:00 New York and carries its end date; Monday to Friday, at least 1,000 minutes for gold. All clocks New York; London opens at 03:00 (an hour off in the few weeks when summer time differs). Entry is always the open of the minute AFTER the one that gives the signal. Exit at a clock.
News dates: events.csv (ALFRED and Federal Reserve; scheduled meetings only), 08:30, 14:00 (14:15 or 12:30 before 2013).
Development: to 31 December 2016. Examination: 2017 to 21 March 2025, opened once for at most two frozen forms.
## The 12 counted forms, one-unit bets in bp
| Form | Reason, written first | Rule |
|---|---|---|
| N1 news, carry on | News takes time to be read, dealers hold back size; the other sign would mean stops overshoot | Sign of the first 5 minutes after jobs, CPI, Fed; held from minute 6 to minute 90 |
| N2 news premium | Holders want pay for a known danger | Long from 16:00 the day before to 16:00 on the news day, less the average of other days |
| S1 Asia range, genuine break | Asia is thin; London brings the real orders, so its break carries information | First minute close outside the 18:00 to 03:00 range, between 03:00 and 12:00; follow to 16:00 |
| S2 Asia range, false break | Those who bought the break are trapped and must sell | After S1's break, first minute close back beyond the range MIDDLE before 14:00: take that side to 16:00 |
| S3 20-day break, two hours later | A genuine break is defended by new orders, a false one is not | Price passes the high or low of the last 20 sessions between 20:00 and 13:55; two hours later: on the far side follow, back inside take the other side; held to 16:00 next session |
| S4 London to New York | Large orders are split over the day | Sign of 03:00 to 08:15, held 08:16 to 16:00 |
| J1 jump in busy hours, carry on | A jump between 03:00 and 15:00 carries news | 5-minute move over 6 times its usual size (root mean square, last 20 sessions), not within 10 minutes after the three news types; follow for 60 minutes; next jump only after the exit |
| J2 jump in thin hours, return | From 18:00 to 03:00 nobody takes the other side; the price overshoots | Same trigger; against it for 60 minutes |
| L1 thin market, return | Who supplies trades when minute ranges are wide for the move is paid for it | Each hour 19:00 to 15:00: mean minute range against the mean of the same hour in the last 20 sessions, in its top fifth (limit from the last 250 sessions of that hour); against that hour's move for the next hour |
| D1 smooth path | Split orders of the informed make smooth days, noise makes jagged days | Smoothness = net move over the sum of 30-minute moves. Day in the upper half of its last 250: follow its sign to the next 16:00 |
| D2 busy against quiet hours | Moves of the busy hours carry information, the quiet ones do not | When 03:00 to 16:00 and 16:00 to 03:00 have opposite signs: take the busy side to the next 16:00 |
| D3 minute swing in the engine | A better measured swing keeps the bet at its planned size | Engine 50/200 with size by 20 days of 5-minute moves against size by daily moves; gain at equal swing |
Two-sided: the opposite sign counts as the same form, and its adoption needs the reversed reason to be plausible.
Error: larger of single bets and month blocks. Correction: Holm over 12 (about 2.9 errors for the best). Silver (cost 4) is the replication; then other metals/currencies only for what passes in gold.
## May be frozen (at most two)
Development: net of 2 bp above zero, at least 2 errors before costs, same sign in silver. Nothing passing: nothing is opened for that form. **Examination pass:** net of 2 bp above two errors (Holm for two) and silver of the same sign. Then problem 1's mark: +.5 point a year at equal swing added to the gold half.
## Shown, not counted, cannot pass
News kinds apart, holding times, years, twice the cost; loss of hours of execution for the engine (trades a year times the gap between hours); the clues at the engine's own entries (problem 4: false-rise loss a tenth smaller with 90% of the ten best trades kept).
## Power
Errors expected on development: N1 (about 250 events) 3 bp; N2 7; S1 2; S2 3; S3 8; S4 2; J 5 or more; L1 .6; D1 and D2 3 to 4. So about 3 errors: session effects under 5 bp a trade cannot be confirmed, except L1.
## If all fail
Find the root (size of move against cost, or no link at all), then ONE materially different design, written as an amendment before it is run.

## Amendment 1, after development of the 12 forms, before design 2 is run (1 January 2027)
Development: none of the 12 reached 2 errors in gold. Best S3, +15.7 (8.1) bp, silver +9.1 (13.1). By the rule nothing is frozen and no form is opened on 2017 and later.
**Root, as seen so far.** Inside the day the link is real-sized nil to 3 bp while a round trip is 2; only bets held a day or more have moves far above cost, and there one market gives about 55 breaks a year, so the error (8 bp) hides anything under 16.
**Design 2, materially different: many markets instead of one, move measured in own swings.** The reason of S3 (a genuine break is defended by new orders, a false one is not) holds in every traded market. Rule of S3 UNCHANGED (form 13), on the 28 other markets in /tmp/g7/h, where it has never been run. Each bet is divided by the market's own day swing (last 20 sessions), all markets equal; cost in the same unit. Breaks and entries need a real quote within 5 minutes. A session needs 500 minutes.
Error: larger of day blocks and month blocks over all markets together.
Step 1, to 2016: at least 2 errors before costs AND above zero net. Else closed and nothing is opened. Step 2, only then: 2017 to March 2025 once, on the same 28 and on gold and silver. Pass: 28 markets net above two errors, gold of the same sign. Then problem 4 and the gold half.
Power: about 1,500 breaks a year, perhaps 7 independent markets: error about .03 swing (3 bp of gold). Gold's own figure would be .15, so it is visible at a third of that size.
Shown: breaks that held against breaks that failed, both in the direction of the break; holding 5 days.
