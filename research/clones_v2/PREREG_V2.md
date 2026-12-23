# SHADOW CLONE V2 pre-registration (23 Dec 2026, before any result)
AP's request of 23 Dec 2026, 12:27 UTC. Paper only; nothing dated 2025-07-01 or later; no portfolio or running test touched. Second generation: each family starts from the weakness CLONE-5 found and is examined on data it has not used. Forecast results and trading results are judged separately, as AP asked.
## Data split
| Family | Practice (may be tuned) | Exam (opened once, finalist only) |
|---|---|---|
| Volatility | worlds resampled from 21 futures and Bitcoin; seeds 61xxxx | worlds with seeds 99xxxx; then 9 markets with their own option index: euro, silver, gold miners, energy, emerging markets, Brazil, China, small shares, Dow |
| Dips | 37 funds already used, year by year; worlds seeds 62xxxx | 32 other funds and 72 large shares, 2008 on, each year judged by a model trained on earlier years of the practice funds only |
| Signals | 21 futures, 2001-2012 | the same futures 2013 to June 2025 |
| Fast | Bitcoin minutes; share/bond funds to 2013 | Ethereum, XRP, Solana, BNB, Dogecoin minutes; share/bond funds 2014 on |
| News | headlines and Bitcoin minutes Nov 2019 to 2022 | 2023 (hourly use is new, the headlines were seen by daily tests); the 2024 pages if enough arrive |
Shares are today's survivors, so only the difference between rules counts there, never the level.
## 1. Volatility
Worlds: six years, four markets at once drawn from the same dates (so they move together), true returns in blocks. Types: long blocks (60 days); short blocks (15 days, trends fade); **no direction** (every block's sign is random: clustering stays, trends are luck); reversals (a strong block is followed by its mirror image); wild both ways (blocks starting with high volatility get a random sign); thin (trading cost five times higher on the 5% wildest days). Option forecast = next 21 days' true volatility blurred until its error matches VIX and GVZ. Realism check against the real markets: volatility, tails, clustering, trend-rule result.
Clones = 300 random settings of: weight on the option forecast, use of trend strength, cut when forecast is far above the past, smoothing, and a gate that sizes by how the trend rule itself did at similar volatility. Score = mean gain over world types minus twice the loss in "no direction". Top 20 are perturbed (100 each), best is the finalist.
Exam marks: E1 (forecast) option index improves the 21-day variance forecast beyond past volatility; E2 (trading) finalist's gain over today's sizing at equal risk; E3 (risk) closeness of realised to target risk.
## 2. Dips
Known at entry: depth, speed, volatility jump, volume jump, distance above the 200-day average, share of funds in a dip that day, VIX, VIX against 3-month VIX, credit funds' and Treasury fund's 5-day moves, previous dip's result. Clones: own-price clues, market clues, volume clue, all; each as skip (predicted loss) and as size. Worlds: seven dip types of AP's list, each with a noisy footprint in those clues, plus a world where clues say nothing; tests whether the learner can learn. Exam E4: finalist against taking every dip, same average money used. Shown: losses avoided, profits given up.
## 3. Signals
Weekly, long and short in their own right (CLONE-5's lesson). Clues: 1, 3 and 12-month trend, 1-week move, traders' positions (level, 4-week change, commercial hedgers), volatility change, dollar, VIX, same month in past years. Positions data is used from the Monday after release. Clones: equal votes with textbook signs; pooled ridge; ridge after removing overlap and what price already shows; the same with fading of unreliable clues; the same split by calm and wild markets; positions data only when fresh. Choice on 2001-2012. Exam E5: finalist against trend votes alone, equal risk, 2013 on.
**Minimum strength:** for 1, 2, 21 and 100 markets and holding times of 1, 5 and 21 days, the link a clue needs to pay its costs and to be proved within 10 years.
## 4. Fast information
- E6 laggards: Bitcoin jumps (5 usual sizes in 5 minutes); buy or sell the coins that have moved less than half their usual share, hold 60 minutes, resting order against market order. - E7 month-end: when shares beat bonds over the month so far, funds must sell shares; hold bonds against shares for the last 4 sessions (and the reverse). - E8 cheaper orders: MINT's own four daily decision times; post a resting order, fill only if the price trades through it by 0.01%, market order after 30 minutes; saving against an immediate market order, including moves missed. - E9 risk: after a jump against a held position, does halving for 24 h improve the worst days compared with the same average size? Also shown: 24 hours before Fed decisions (few events).
Costs: market order 0.05% fee + 0.01% spread a side, resting order 0.02%.
## 5. News
Hourly. Headlines are sorted by fixed rules and by a word model trained on 2019-2021 (choice on 2022) into fresh or repeated, talk or event, for or against the trend, already moved or not. - E10 (forecast): do the sorted headlines improve the forecast of the next 4 hours' variance beyond past volatility, hour and weekday? - E11 (warning): ranking of the wildest 5% of 4-hour periods. - E12 (trading): Bitcoin trend rule halved on warnings, against the same average size. Reading skill is also checked on 150 headlines labelled blind (no dates or outcomes) before the sorter is scored.
Also run if the news source answers: CLONE-5's missed test (N9 on oil, metals, shares, euro).
## Judging
Holm over E1-E12. **Rescued** = its trading test passes; **partially improved** = forecast or risk test passes; **inconclusive** = positive but not significant; **fundamentally limited** = zero or worse where the test could have seen a useful effect. 91-day blocks (weekly data 13 weeks; events by day). Only parts whose trading test passes are tried inside MINT. Independent review before the report.
## Amendment 1 (before any exam was opened)
- Volatility: in realistic practice worlds the best clone of all four teams became today's sizing itself (no clone beat it). The exam would then compare a rule with itself, so the exam uses the best clone that actually uses the option forecast: half forecast, half past volatility. It counts as E2.
- News: the archive's site shows new pages only as an error and its download host is blocked here, so 2024 is not available and the news exam is 2023 alone.
## Amendment 2 (before the signals exam, and before the two follow-up tests)
- Signals: the "same time of year" clue looked strongest in practice (link 0.06), but these futures prices jump when one contract replaces the next, at the same weeks each year. The clue can read that jump, which nobody can earn. It is removed, practice is rerun, and the finalist chosen again.
- Fast, follow-up E13 (from the "shown only" Fed table, where Bitcoin rose 1.2% and shares 0.27% before 44 meetings since Nov 2019): the same trade on meetings not looked at. Shares: close before the decision day to that day's open, 2000 to Oct 2019, cost 0.06%. Bitcoin: from 24 hours to 5 minutes (hourly data: 1 hour) before, 2015 to Oct 2019, cost 0.12%. Mark: pooled as two p-values, both counted (E13a, E13b).
- Fast, follow-up E14 (month-end flows were good in practice and weaker in the exam): the same rule on 1970 to mid-2002, with bond returns worked out from the 10-year yield (duration 8 years, plus yield earned). Older years, so support only.
- Holm now runs over E1-E14.
## Amendment 3 (correction round, fixed before these exams)
- News E10b: sorted headlines forecasting the next 24 hours (best correction on 2022), examined on 2023.
- Cheaper orders E8b: missed resting orders gave the saving back. Bitcoin practice picks the waiting time; judged on five coins not used anywhere in this study (ADA, LTC, LINK, TRX, ETC).
- Risk cut E9b: protected the worst days on the first five coins but cost return. Bitcoin practice picks a shorter or conditional cut; judged on the same five new coins.
Holm over all 17 p-values.
## Notes after the independent review
- Bug fixed after the exam: the dip exam did not sort the practice dips by date, which scrambled the learner's week weights. E4 was rerun; the first result (funds +0.03 a year, shares +0.15) is replaced. The dip exit is "first close above the 5-day average or 10 sessions", not rule D0's.
- Holm runs over 18 p-values, not 17 (E13 is two). E3 reports steadiness of risk instead of closeness to target; the reviewer computed the registered measure and it fails too (4 of 9 markets, p .59).
- Laggards practised on Ethereum to 2021, not on Bitcoin. The seasonal clue was removed as a precaution; it is not proven to come from contract changes.
- The first risk cut was rerun on the five new coins at the reviewer's suggestion (not counted as a new test).
- CLONE-5's missed news-tone test was not run: the source still refused.
