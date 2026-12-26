# Team A, releases: plan (24 Dec 2026, commit 15:36 UTC, committed before any price was compared with any release)
**Seen so far:** only event tables and source quality, no price outcome. Prices are downloaded but not opened.

## Data
- **Forecasts that were really published:** Forex Factory calendar (Hugging Face, MIT licence, 2007 to 7 April 2025) and the Investing.com archive (GitHub superpilot69, no licence file: used for checking and for April to June 2025, not redistributed). Both hold the survey figure shown on the calendar at release. First official values from ALFRED (vintage of the release day) agree with the calendar in 278 of 279 CPI, core CPI and payroll releases (the odd one is rounding in May 2020).
- **Fault found and fixed before any outcome:** many Forex Factory rows carry no clock time and are stamped midnight in Tehran, which is the previous day in New York. Dates now come from the Tehran date, times from the fixed New York schedule (8:30, 8:15 ADP, 10:00 ISM/JOLTS/confidence, 14:00 Fed), checked by the jump in minute volume.
- Cleveland Fed nowcast (last value dated before the release), Kalshi (last hourly quote before its 8:25 close). Fed: Jarocinski-Karadi futures surprises, window -10 to +20 minutes, so known 20 minutes after at the earliest. Intraday 2-year yields and gold futures are not available free; gold = PAXG token (from Aug 2020), with real gold leading it, probably.
- Philadelphia Fed and SF Fed hosts are blocked; not needed.
- Bitcoin spot 1m bars stand in for the contract.
## Surprise
Actual minus forecast, sign + = hawkish (hotter prices, stronger economy, fewer claims), divided by the mean absolute surprise of the 36 releases before, capped at 3. Families: CPI (.5 core m/m, .25 CPI m/m, .125 each y/y), payrolls (.5 jobs, .2 unemployment, .3 wages), claims, other. Weights fixed here.
## Costs
Bitcoin .05% a side; gold token and coins .10% a side. Added at entry: larger of 1bp and 10% of the high-low range of the entry minute; at exit 1bp (gold token 5bp at both ends). Checked against real quotes (bookTicker, 2023-24) if sizes permit. Always also at double cost.
## Split and tests
Design: August 2017 (gold August 2020) to December 2022. One look: January 2023 to June 2025. Errors: clusters by calendar week.
1. **Speed (descriptive):** slope of the return from -1 minute to +1, 2, 5, 15, 30, 60, 240, 1440 on the surprise, by period and by regime (last published CPI y/y above 3% or not).
2. **Trades.** Grid on design only: family {CPI, NFP, CPI+NFP, claims, all}, entry {+1, +5 min}, hold {30 min, 4 h, 24 h}, minimum size |s| {0, .5}, sign rule {A: hawkish = down always; B: sign of the slope of 60-minute returns on surprise in the last 24 release times of the same family, minimum 12; C: rule A but only when last CPI y/y > 3%}. Highest design t with at least 25 trades is frozen per asset. Reported with a shuffled-surprise p for the maximum.
 - **H1** Bitcoin surprise trade, **H2** gold-token surprise trade.
 - **H3** Bitcoin price only: sign of the first-minute move, families CPI+NFP or all, same or opposite direction, holds 30 min/4 h/24 h, minimum first move {0, 20bp}; **H4** same for gold token.
 - **H5** before the release: position from -5 minutes to +60 minutes against (nowcast minus published forecast), CPI only, sign rule as H1. Also reported: does the gap (nowcast or Kalshi against published forecast), or the nowcast's drift in its last 5 days, predict the surprise and the price?
 - **H6** transfer: coins (ETH, LTC, XRP, ADA, LINK, DOGE, SOL) and the gold token, entered at +1 minute in the direction of Bitcoin's first minute, held 5 or 30 minutes; residual after beta (past-only) also given.
 - **H7** staying out: MINT's Bitcoin half (30-day sign) flat from -1 to +60 minutes around CPI+NFP+Fed: return, variance saved, cost.
 Seven tests, one-sided on 2023 to June 2025, Holm across them (and the round's ledger).
3. **Fed days:** futures surprise against price; entry at +21 minutes; price-only entry at +1. Descriptive.
4. **Ceiling:** the same trades with the surprise known one minute before (oracle), and a perfect-direction oracle.
## Checks
Placebo: same clock time 7 days earlier when no major release; surprises shuffled. Planted: 30bp drift per unit of surprise added after entry on placebo days must be found.
## Power (one-sided 5%, 80%; guessed spreads of returns, no outcome used)
| Set, 2023 to June 2025 | trades | 30 min (sd .6%) | 4 h (sd 1.3%) | 24 h (sd 2.8%) |
|---|---|---|---|---|
| CPI + payrolls | 60 | 19bp | 42bp | 90bp |
| all release times | about 420 | 7bp | 16bp | 34bp |
Cost is about 13bp a round trip, so only a gross edge above about 30bp (30 min) on big releases, or 20bp on all, can be both seen and worth it. 24 trades a year at 30bp net = 7 points a year at full size; 100 a year at 7bp = 7 points.
## Value for MINT
Points a year = net basis points x trades a year / 100, at a position equal to all of the account during the trade (the book is otherwise not changed). Pass mark: Holm p < .05, positive at double cost.

## Amendment 1 (24 Dec 2026, about 15:38 UTC; design period to 2022 seen, 2023 on not opened)
- **Seen:** first design run. CPI: Bitcoin -29bp per unit in the first minute, -63 after an hour. Gold-token net results all negative.
- **Cause found:** the April to June 2020 payroll and claims misses blew up the past-only scale, so payroll surprises of 2020 to 2022 looked near zero. Remedy: each absolute surprise in the scale window is capped at 4 times the window's median (if that isn't zero).
- Maximum-of-grid p uses 500 shuffles of surprises inside each family.
- Rules for H5 to H7 chosen on design with the grids in `design2.py`; everything frozen in `out/frozen.json` before 2023 is opened.

## Amendment 2 (24 Dec 2026, commit 15:41 UTC; design to 2022 seen in full, 2023 on not opened)
- Two tests added, both from design: **H1b** (CPI, 30 minutes, rule A: shorter hold, much better power than the 24 h winner) and **H8** (the sign of Bitcoin's link with inflation changes with the regime; the first minute shows today's sign, so trade only when it agrees with the surprise). Nine tests, Holm over nine. H1 stays the main test.
- 120 shuffles were run instead of 500 (time). p for the best of 150 Bitcoin rules: .03 net, .20 gross; for the best of 108 gold-token rules .77 net.
- Everything frozen in `out/frozen.json`. The Cleveland nowcast gap didn't predict the surprise on design; H5 is run once anyway to close the question.

## Amendment 3 (24 Dec 2026, about 15:42 UTC; both periods seen)
- **Seen:** no rule passes on 2023 to June 2025. In that period the whole reaction to CPI is inside the first minute (-81bp per unit, 14), then nothing.
- **Cause to attack:** one minute is too slow. Aimed remedy: one-second bars of Bitcoin and the gold token on CPI and payroll days. Measure the share of the 60-second and 5-minute move done after 1, 2, 3, 5, 10, 20, 30 seconds; trade at 1, 2, 5, 10, 20, 30 seconds after release (rule A, |s|>0, out after 5 minutes) with costs as before plus the real quote spread (bookTicker 2023-24) if measurable. Because the later period is already open, the result is a lead at most.
- Also: Kalshi against the survey as forecast of the surprise; oracle ceilings.
(Clock times in this file were first guessed and later corrected from the commit log.)

## Amendment 4 (24 Dec 2026, about 16:02 UTC; written before the data below was fetched)
- **Seen:** a line that was only descriptive has the same sign in both periods: on Fed decision days, go with Bitcoin's first minute after 14:00 and hold 24 hours: +130bp gross (51) on 69 days, 2017 to June 2025. It was picked from about 40 descriptive lines, so its own p (.007) counts for little.
- **H10, one test on untouched data:** Bitstamp 1-minute Bitcoin prices (public GitHub archive), Fed announcements January 2013 to 16 August 2017 in the Jarocinski-Karadi list. Rule: sign of the open-to-open move from the announcement minute to the next minute (days with no trade or no move in that minute are skipped), enter at the next minute's open, out after 1440 minutes, cost 11bp and also 60bp (old fees). One-sided. Expected power is low (about 37 days with a spread near 400bp: error about 65bp).
