# Closing-hour rule, frozen 31 December 2026. For ONE look, only with the owner's yes (decision 35)
1. Days: regular US share trading days. New York time, summer time included. Early-close days count as normal days.
2. x = log(Binance BTCUSDT spot open of minute 15:55 today / open of minute 16:00 on the trading day before).
3. At the open of 16:01 take minus sign(x). Out at the open of 17:00. Pay in bp = -sign(x) x log(P17:00 / P16:01) x 10,000.
4. Main number: mean pay before costs over 1 July 2025 to 31 December 2026 (about 377 days). Error from single days and from months; the larger counts.
5. Verdict: CONFIRMED before costs if above two errors. DEAD if below 2 bp. Otherwise CANNOT TELL and new days from January 2027 go on counting.
6. Money: only if the mean less the owner's real round-trip cost, taken both times, is above two errors.
7. Chance to confirm: about 65% if the true value is 7 bp, 28% if it is 4. No other hour, day filter or asset is looked at. Nothing about MINT's trend is computed or printed.
