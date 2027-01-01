# SETTLE: gold on its way to the 13:30 settlement after a large day. Frozen 1 January 2027, 06:27 UTC, before any price of 2004 to March 2009 was used
Origin: income/ found it after seeing 2009 to March 2025, second of 45 clocks in both halves (+7.8 (2.1) and +5.6 (1.7) bp before costs). So those years are no test. Economic reason: funds and hedgers valued at the settlement must finish the day's trade before 13:30; the larger the day, the more they must trade.
**Form, unchanged:** signal = log move from the previous day's 13:30 to 12:59 New York. Swing = root mean square of the signal over the 60 days before (at least 40). If |signal| is at least 2 swings: take its direction at the 13:00 price, leave at 13:30. Prices: first minute stamped within 5 minutes.
**Test data, never used in this project:** gold minutes 11 June 2004 to 13 March 2009 from an older public file (Kaggle/Hugging Face export of a broker). Clock to be found from the 08:30 news minute and from the overlap with HistData, never from this result.
**Pass:** mean before costs above two errors AND mean after 2 bp above zero. **Dead:** mean after costs at or under zero. Otherwise cannot tell.
**Power:** about 70 days; error near 3 bp; with a true value of 4 to 6 the chance to pass is about one in three to one half.
Described, not chosen: after 4 bp, by year, the same form at the other 47 half hours, silver 2009 to 2025 at its own 13:25.

## Clock, settled before the score: file time is Central European (New York +6, +5 in the weeks when the clocks change apart); 08:20 and 08:30 are the largest minutes, link with the gold fund .99 to 1.00.
