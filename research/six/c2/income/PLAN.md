# INCOME, second cycle. Plan, 1 January 2027, before any return was computed
(Seen so far: only how many minutes exist per hour and year.)

## Who pays
Option dealers who are short gamma and leveraged funds must buy after rises and sell after falls before the close. They pay for speed. So the move from yesterday's close to 30 minutes before the close should go on in the last 30 minutes, most on wild days.

## Design 1
Signal: price 31 minutes before the clock against the price at the clock on the previous trading day (gap at most 5 days). In at the minute 30 before, out at the clock. Side = sign of the signal. First minutes' opening prices, 5 minutes' tolerance; a day without all prices is dropped (this also drops half days).
Clocks (own time zone): S&P, Nasdaq, Dow 16:00 New York; DAX, CAC, Euro Stoxx 17:30 Berlin/Paris; FTSE 16:30 London; Nikkei 15:00 Tokyo (15:30 from 5 Nov 2024); Hang Seng 16:00 Hong Kong; WTI 14:30 New York; Brent 19:30 London; gold 13:30, silver 13:25 New York; currency futures EUR GBP JPY CHF CAD AUD NZD MXN 15:00 New York (CME settlement, 14:00 Chicago).
Costs bp a round trip: indexes 1, gold and oil 2, silver 4, seven large currencies 1, MXN 4. Always twice as well.
Sizing: 1 / trailing 60-day swing of that half hour (days before only). Group = mean of its markets; book = mean of its groups.
Forms (3): F1 all days; F2 only days when the move is over 1 trailing 60-day swing of that move; F3 size in proportion to move/swing, cap 2.
Universes (5): index, oil, metal, currency, and index+oil+metal. 15 cells in all.
**Choice:** the cell with the highest t of the NET result on days to 31 Dec 2016 is frozen (FROZEN.md, checksum). Then 2017 to 21 March 2025 is opened once; the frozen cell is the verdict, the other 14 are description.
**Pass:** on 2017-2025, net Sharpe at least .5 AND net result above two errors (errors from monthly sums) AND above zero at twice the cost AND gross above 90% of the placebo clocks.
**If even the best development cell has a net t below 1, it is still opened once, but only for description: verdict failed in development.**
Placebo: F-form and universe frozen, every other half-hour clock of the day at which the market is quoted, same 24-hour signal. Other checks: terciles of the move; VIX known the evening before; years; before and after publication (paper out 2018: after = 2019 on).
Power: 8.2 years. Sharpe .5 gives on average 1.4 errors, so a true .5 passes only about 3 times in 10; Sharpe 1 about 8 in 10; 1.5 nearly always. Published gross Sharpes were 1 to 1.7, so the published effect would be seen. A miss does not prove zero; the error is reported.

## Design 2 (only if design 1 fails)
Chosen after the cause of failure is known, with its own payer, written down here as Amendment 1 before its first result. No more than one.

# Amendment 1: design 2. Written after design 1 failed, before any result after the close was computed for 2017 on
(Seen: to 2016, ten-minute pieces up to one hour after the close, averaged per group: part of the push is given back in the first ten minutes. Nothing after the close seen from 2017 on.)
**Why design 1 failed:** the clock is right, but the push is now .6 bp on indexes against a cost of 1, sits only in the last ten minutes, and is partly given back. A half-hour trade is too small for its fee, even with perfect fills.
**What can be changed:** who pays, and how long one fee is used. Payer now: whoever needs to trade AT the close. Market makers take the other side, carry it through the night and hand it on when Europe opens (Boyarchenko, Larsen, Whelan, New York Fed 2020, journal 2023). They want a reward; we stand beside them. One fee buys 11 to 17 hours of movement.
Markets: S&P, Nasdaq, Dow. In at 16:05 New York, AGAINST the signal; cost 1 bp, also twice. Size = signal / its 60-day swing, cap 2, divided by the 60-day swing of the hold; mean of the three.
Cells (8): signal = day's move to 16:00, or last hour 15:00 to 16:00; out at 03:00 or 09:30 New York next trading day (weekends included); both sides, or only after falls (buying).
Choice: highest net t to 2016. Frozen, then 2017 to 21 March 2025 opened once. After publication = 2021 on.
Pass: the four marks of design 1; a buy-only cell must ALSO beat "always long the same hours with the same average size" by more than zero. Placebo clocks: same rule begun at each other half hour, same hold.
No third design.
