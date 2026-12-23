# SCALE-2: start small, add in steps set by the option-implied move
Registered 23 Dec 2026 before any option price was turned into a volatility here and before any result. Asked for by AP's brief of 23 Dec (scale-in "explicitly incorporating our validated Bitcoin option-implied move size"). Past data to 30 Jun 2025, Bitcoin only, paper only.
**What is known.** SCALE-1 (half, then full) did not pass: 0 of 4. On Bitcoin, July 2015 to June 2025, its best rule saved 7.6 points a year on losing trades and gave up 8.1 on winning ones (points of the Bitcoin half, before the hedge). The one-day option price forecasts how big the next day's move is, not its direction, and sizing with it did 4.6% a year worse (MI-1 D3).
**What changes.** Three steps instead of two, a first add much sooner (half a normal 10-day move, so less of a winner is given up), a stop while the trade is unproven, and distances set by the option price instead of past volatility. The option price sets distances only, never the size.
## Rule
At each decision t of a book (version 1 with SPLIT-1: four books at 00, 06, 12 and 18 UTC), with close P:
- Signal: 30-day momentum > 0, as today. Full size w = min(0.85, 0.40 / EWMA20 volatility), halved by the 15% brake, as today.
- Move unit at entry: M = v x sqrt(10), v = implied volatility / sqrt(365) of options 1 to 3 days from expiry, last known at 00:00 UTC. M is fixed for the life of the trade.
- Start: new signal, buy w/3 at P0. First add: ln(P/P0) >= 0.5 M, hold 2w/3. Second add: ln(P/P0) >= 1.0 M, hold w. Steps are never taken back while the trade is open; a jump past both levels goes straight to w.
- Stop: ln(P/P0) <= -0.5 M before the second add; ln(P/P0) <= 0 after it. Checked at the book's daily close. Sell all.
- After a stop, while the signal is still on: start again with a new P0 and M once a close is above the old P0.
- Exit: signal off. There is no trailing stop on a full position; those lost money on both assets in REV-1.
- Missing option price: last value up to 3 days old, then EWMA20 volatility.
Implied volatility: hourly traded prices 18:00 to 24:00 UTC, first expiry at least 32 hours ahead, 3 nearest strikes, Black-76 with that hour's spot price, volume-weighted median (as MI-1 D3).
## Test
Base: version 1's Bitcoin half with SPLIT-1. Period: 1 Jun 2020 to 30 Jun 2025 (coverage of option prices is thin before). Gain at equal risk, 91-day block bootstrap, 10,000 draws. Control, no mark: the same rule with past 60-day volatility instead of option prices.
**PROVEN** needs: gain > 0 with one-sided p < 0.05, and all of G1 to G4.
**GO to a forward test** needs all four: G1 gain at least +1.0 point a year; G2 better in at least 60% of calendar years and above zero without the best year; G3 keeps at least 90% of the base's profit from its five best trades; G4 worst fall no deeper than the base.
**NO-GO:** any of G1 to G4 fails. Then scale-in is closed on past data: no other fractions, distances or stops are tried.
Expected before the run: five years of data can probably show only gains of about 5 points a year or more, so PROVEN is unlikely even if the rule is good. This is try number 23 of 23 December.
## Outcome (23 Dec 2026, scored once, together with SCALE-3): NO-GO
Option prices on 1,855 of 1,856 days; they match MI-1's own series exactly on all 1,946 shared days. The first run stopped while saving, before printing any result; only the saving line was changed.
| | Gain at equal risk | se | p | Years better | Without best year | Best five trades kept | Worst fall, base / new | GO |
|---|---|---|---|---|---|---|---|---|
| SCALE-2 | +4.55 | 4.72 | 0.17 | 3 of 6 | +0.82 | 93.8% | -26.8 / -22.6% | **no, G2 fails** |
| SCALE-3 | +1.53 | 2.45 | 0.27 | 3 of 6 | +0.14 | 96.2% | -26.8 / -25.8% | **no, G2 fails** |
| SCALE-2 with past volatility (control) | +4.50 | 4.57 | 0.16 | 3 of 6 | +1.15 | 95.7% | -26.8 / -22.8% | control |
- SCALE-2 saved 10.1 points a year on losing trades and gave up 9.7 on winners. SCALE-3 saved 5.0 and gave up 6.0.
- SCALE-2 was worse in 2021, 2022 and 2023 and better in 2020, 2024 and 2025. Full entry scaled to the same average exposure fell 23.0% at worst, so the smaller fall comes from holding less.
- Option prices added nothing over past volatility (+4.55 against +4.50).
- The smallest gain this test could reliably see was 11.8 points a year, more than the 5 guessed beforehand. A real gain of a few points can't be ruled out. Scale-in is closed on past data under the rule set above.
