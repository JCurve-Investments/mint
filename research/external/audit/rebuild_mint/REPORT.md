# Independent rebuild of Best MINT from the written rules (24 December 2026)
**Update, 18:45 UTC: REPRODUCED.** Yahoo answered one request at 18:41 UTC. `engine.py`, committed at 17:06 and unchanged since, was then run on the real gold future. This second step was run by the coordinating session, which knew the published figures; the program itself was written without them. The file matches the project's own gold prices exactly on 3,894 days, so the source is the same one, not a second opinion on the prices.

| Growth / worst fall | Rebuilt | Published | Within the limits set beforehand (1.0 / 1.5) |
|---|---|---|---|
| Best MINT, 2020 to 26 June 2025, 3% funding | 25.8 / 11.1 | 25.7 / 10.6 (11.0 with gold on the right day) | yes |
| same, left-out costs added | 25.3 / 11.2 | 25.1 / 11.1 | yes |
| Best MINT, October 2015 to June 2025, all costs | 28.5 / 17.0 | 29.1 / 16.3 | yes |
| 200-day rule, October 2015 to June 2025, all costs | 29.7 / 11.1 | 29.6 / 11.1 | yes |
| 200-day rule, 2020 to 26 June 2025, all costs | 24.7 / 8.9 | no separate figure compared | |

**What the same program says against MINT** (all costs, `attack_gcf.json`):
- Without its best 5 of 56 holding periods, growth in 2020 to 2025 is 1.5% a year.
- Holding the same average sizes all the time earned 16.9% with a 20.8% fall. MINT's extra 8.4 points has an error of 6.1 (chance of no gain 6.5%). Over ten years it is 10.1 with an error of 4.5 (0.8%).
- The gold signal adds nothing that can be seen: 11.0% against 10.2% for always holding (error 2.2), and 6.7% against 6.9% over ten years.
- The 200-day rule earned less than MINT in 2020 to 2025 (24.7% against 25.3%), with a smaller fall. Its ten-year fall is 14.3% on hourly lows.
- Doubled costs take off 2.2 points. Six hours of delay cost nothing.

The original report, written before gold was available, follows unchanged.

---
# Independent rebuild of Best MINT from the written rules (24 December 2026)
**Verdict: not yet reproduced and not refuted. The full test could not be run.** The written rule needs the gold future GC=F from Yahoo. Yahoo answered "429 Too Many Requests" to every request we made between 16:37 and 18:40 UTC. The brief forbids working around a refusal, so we did not. There is therefore no rebuilt figure for Best MINT or the 200-day rule to hold against the PREREG tolerance (1.0 point of growth, 1.5 points of fall).

Two partial rebuilds were made and committed before any published figure was opened. They are not substitutes for the headline.
- **"bills":** the Bitcoin half exactly as written, with the gold half in T-bills. Full windows.
- **"paxg":** the gold rules on the token PAXG (Coin Metrics, weekdays). This departs from the written rule and is readable only from October 2020.

The brief itself quotes about 25% growth, 11 to 13% fall and Sharpe 1.6, so the author was blind to the code and detailed tables but not to the rough answer. All returns are simulated.

## First numbers (3% funding, without the two left-out costs)
Growth a year / worst daily fall / Sharpe / Sharpe above T-bills.

| Account | 2020 to 26 Jun 2025, gold half in bills | Oct 2015 to Jun 2025, gold half in bills | Oct 2020 to Jun 2025, PAXG |
|---|---|---|---|
| Best MINT rules | 20.7 / -12.9 / 1.52 / 1.31 | 25.4 / -16.6 / 1.73 / 1.58 | 27.9 / -11.3 / 1.81 / 1.60 |
| same, left-out costs added | 20.5 / -13.0 / 1.51 / 1.30 | 25.3 / -16.7 / 1.72 / 1.57 | 27.4 / -11.4 / 1.79 / 1.58 |
| same, real funding, no left-out costs | 22.1 / -12.3 / 1.61 / 1.40 | 26.3 / -16.6 / 1.78 / 1.63 | 29.5 / -11.2 / 1.91 / 1.69 |
| 200-day rule | 20.0 / -9.9 / 1.55 / 1.33 | 26.5 / -10.9 / 1.85 / 1.70 | 28.4 / -9.0 / 1.86 / 1.65 |
| 60% + 40% T-bills | 13.4 / -7.2 / 1.65 / 1.31 | 15.8 / -9.5 / 1.83 / 1.58 | 17.6 / -6.5 / 1.96 / 1.60 |
| Buy and hold 50/50, reset daily | not valid without gold | not valid without gold | 41.8 / -50.6 / 1.25 / 1.16 |

In the bills columns the left-out costs are the daily resets only, because no gold is held. The error of growth from 91-day blocks is 7 to 10 points. Binance prices instead of Coinbase move the 2020 to 2025 growth by 0.1 point or less for MINT. A second download into an empty folder gave identical output.

## Against the published reports
- **Published:** 25.68% / 10.59% / Sharpe 1.731 (2020 to June 2025) and 27.42% / 16.01% (2016 to June 2025). With costs from October 2015: 29.1% / 16.3%, and 29.6% / 11.1% with the 200-day rule.
- **What gold must have done.** Given our Bitcoin half, the gold half has to earn about 11.1% a year (2020 to 2025) or 9.2% (2016 to 2025) for the published growth to hold. PAXG gave 11.6% from October 2020. That is plausible, but it is an inference from the published answer and not a reproduction.
- **Side findings that agree.** Real funding adds 1.4 points here against 1.3 published. Our Binance average is 13.5% a year, as published. A one-hour delay costs 0.3 (published 0.4 to 1.0), and two or six hours cost about nothing, as published. The 200-day rule cuts the ten-year fall from 16.7 to 11.0 (published 16.3 to 11.1).
- **No gap could be traced,** because there is no like-for-like pair. The next step is `python engine.py cache out.json gcf` from a connection Yahoo accepts.

## Where the written rule is silent (change in growth, Best MINT, bills account, 2020 to 2025 / 2015 to 2025)
| Unclear point | Chosen | Other reading |
|---|---|---|
| Hourly candle for the 06:00 decision | the one that closes at 06:00 | the one that opens at 06:00: -0.1 / -0.5 (200-day rule -1.0 / -1.1) |
| How four books make a daily return | four 6-hour steps, multiplied | added: -0.1 / 0.0 |
| Which trades the daily reset includes | net Bitcoin size only: -0.2 / -0.2 | also both legs of the hedged pair: -1.1 / -1.3, fall 0.9 / 1.4 deeper |
| T-bill quote is a discount rate | used as it stands | true yield: 0.0 / 0.0 |
| Day the T-bill rate is known | same day | next day: 0.0 / 0.0 |
| T-bills in the 60/40 mix | no fee | less 0.25%: -0.1 / -0.1 |
| Gold brake, gold cost and gold start date | filled size, decision day, July 2015 | 0.0 with PAXG; **untested on GC=F** |

Also unsaid: Coinbase has no unbroken hourly prices before 20 July 2015, so the "earlier prices to warm up" do not exist there. We gave no signal for the first 30 days and no 200-day halving for the first 200. Real funding before January 2020 is not in the archive, so 3% was used.

## Attacks (costs included unless stated)
- **Plants passed.** Changing all later prices moved no earlier decision. A planted cheat was caught at 3 of 5 dates. Two hand-worked cases match. A slow second version of the 06:00 book is identical. On 60 random walks the rule earned -0.1% before costs (error 0.6).
- **Costs.** Doubling costs takes off 1.5 points (2.1 with PAXG), tripling 2.9 (4.2 with PAXG). Late fills hardly matter.
- **Choosing the settings, without left-out costs.** Among 3,564 neighbouring Bitcoin settings the chosen one ranks 792nd on growth in 2020 to 2025 (20.7% against a middle value of 17.2%) and 911th over ten years (25.4 against 22.4). It is good but not the peak. About 3 points a year may be luck of choosing. Trend lengths of 10 and 90 days are clearly worse (11.7% and 12.3%). The 50/200 gold pair has the best Sharpe and smallest fall of 39 pairs on PAXG: growth 27.9 against a middle value of 26.4. Tables: `neighbour_grid_*.csv` and `results.json`.
- **Few trades carry it.** In 2020 to 2025 there were 49 Bitcoin holding periods. Without the best 5 growth is 0.0%; without the best 10 it is -3.8%. Any trend rule looks bad on this test, but it shows how few independent bets there are. Without 2020 growth is 14.1%. 2022 lost 10.3%, 2018 lost 10.1%, and the first half of 2025 was flat.
- **Simplest explanation.** Always holding the same average size (34% of the Bitcoin half) earned 13.4% with a 19.1% fall. MINT's extra 7.1 points has an error of 6.0, so it is not proven for 2020 to 2025. Over ten years the extra is 9.5 with an error of 4.4.
- **Other coins.** The Bitcoin book was run unchanged on 23 coins, eight of which stop trading in the archive before July 2025. The middle coin earned 5.0% a year, Sharpe 0.34, fall 28.6%. The same average size held always earned 3.7%, Sharpe 0.33. An equal mix from 2019 beat constant size by 4.8 points (error 3.9). A reader should expect a far smaller edge than Bitcoin shows. Bitcoin on the same basis gives Sharpe 1.35. Survivorship: only coins Binance listed are seen, we picked the list by name, and archives stop before a coin's last losses.
- **Gold signal (PAXG only).** It beat always holding gold at equal swings by 2.4 points (error 2.6): not proven.
- **Fall inside the day.** For MINT the hourly fall is 0.3 to 0.6 points deeper than the daily one. For the 200-day rule over ten years it is 14.3% against 11.0%. The worst drop within a day was 9.4%. Gold is marked once a day only, so these are lower limits.

## Which conclusions rest on model choices
Funding (each point of yearly funding is worth about 0.25 points of growth), costs, and ignoring trades on the hedged pair are model choices. The size of the edge rests on one asset, few trades and settings chosen on the same history.

## Files
`engine.py`, `phase1_readings.py`, `attack.py`, `first_numbers.json` (plus parts), `results.json`, `expected_outputs.json`, `neighbour_grid_1w.csv` (PAXG), `neighbour_grid_2w.csv` (bills). Run `python engine.py cache out.json bills` or `paxg` and compare with `expected_outputs.json`. The `gcf` entry is empty until Yahoo answers.
