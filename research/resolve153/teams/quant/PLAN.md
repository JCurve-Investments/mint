# Quant team: plan for 27 ideas, written 24 Dec 2026 before any outcome was computed
Seen before writing: everything Project 226 wrote on these ideas, and only the first and last dates and the row counts of the new files. No return, link or rule result of the new data was looked at.
## The new evidence (code/fetch.py, /tmp/e8/raw/r153_quant)
| Panel | What | New for |
|---|---|---|
| F-SHARES | about 230 shares of 15 countries outside the US, 55 more US shares | all 27 ideas |
| F-INDEX | about 40 share indexes not in the old file (S&P 500 from 1927 to 1984, Nasdaq from 1971, gold-mine indexes from 1983, sector and country indexes) | all, except S&P 500 for MONTH-TURN (used) |
| F-RAW | 14 more futures (cocoa, coffee, rice, steel, milk and others) and Fed spot prices of oil, gas, fuel before 2001 | all |
| F-MONEY | 16 exchange rates 1971 to 2000 (used only for interest carry from 1985) | all price rules |
| U-SHARES | the 261 US shares of the old file | the timing rules only (old timing tests used funds, futures, coins) |
| COINS | 540 coins, dead ones included | rules tested on ten survivors only. NOT new for SCALE1-*, BEHIND-HALF (used by SCALE-1 and the recovery study), MATCHED (used) |
Turkey is left out (high inflation makes every price rule look good or bad for a money reason). Brazilian shares are turned into dollars. Shares are today's survivors: this flatters holding and buying dips; comparisons of two timing rules suffer less. Series are cleaned with the old `repair`; T-bills are charged on shares and indexes.
**Reserve.** Every market whose name's md5 number divides by 4 (about a quarter of each panel) is set aside now. It is opened once, at the end, only for rules frozen after seeing the other three quarters. If no rule deserves it, it stays shut.
**Error.** Blocks of 91 calendar days are drawn for all markets together. Never counted per market-day.
## A. Timing rules: new rule against MINT's rule on the same prices
Measure: for each market the yearly reward for risk of the new rule minus that of the old one, both sized to constant risk, decided at a close and filled at the next (coins: next day), after costs. Average over markets (weight: root of its years) inside five classes (shares, indexes, raw materials, money, coins); classes joined by precision. Costs a side as PREREG (foreign shares .10% as an extra caution in the doubled-cost line). In points: difference x the half's share of MINT's risk x 14. Own history = Project 226's number, reused.
Old rule: one-month rule (21 sessions; 30 days for coins) for ideas about Bitcoin; 50/200 average for ideas about gold; for ideas about both halves each market carries half of each.
**MINT-like state, fixed now:** days on which the market's last 250 sessions had a yearly volatility of at least 40% and a move of at least one normal yearly move, both known two days before. Shown for every timing rule. If a rule loses overall but gains more than 2 errors in this state, that is a lead for the reserve.
Primary use for all of these: original (replace). Class rule: 4(c), or 2.
| Code | Question, mechanism (who pays) | Primary test on new markets | Own part |
|---|---|---|---|
| TM-BTC1M | Does a one-month trend beat holding? Slow buyers and forced sellers pay | 30-day rule against always holding, on coins (the most Bitcoin-like); all classes shown; lengths 10, 20, 45, 60, 90 on coins show if 30 was luck | ablation +4.36 (2.86) |
| REV1-STATE | Are trend-on days better than trend-off days? | next-day return in volatility units, on minus off, both MINT rules, all classes | ablation +4.36 (2.89) |
| GOLD-MOM12 | 12-month sign instead of 50/200 | 252 sessions against 50/200, all classes but coins | P226 |
| TM-BTCOTH | Vote of 1, 3, 12 months and 50/200 instead of one month | same vote, all classes | P226 |
| REV1-TRAIL | 5-volatility trailing stop | same state machine as P226 (tl.rs), both halves | P226 |
| SCALE1-TIME, SCALE1-PROOF, BEHIND-HALF | half size early, until proven, or while behind | same state machine; coins shown but not counted | P226 |
| SLOW-DRIFT | hidden slow drift instead of one month | P226's fitted model of each year, frozen (before 2019: the median of the seven fits) | P226 |
| Q2-JUMP | trend only in the good state of a jump model | same code, penalty 50; to keep to the time limit at most 40 markets a class, chosen by name order | P226 |
| Q6-HIGH | nearness to the 52-week high | same code | P226 |
| WAIT-BTC | wait 12 h, then buy only at or above the signal price | hourly prices of the coins in h1.parquet that P226 did not use (Dec 2021 on), equal-weight basket of single-coin differences | P226 |
| GOLD-CALM | gold out when volatility is above its one-year median | the filter on the 50/200 rule against the same rule at the same average size | P226 against twin |
## B. Income mechanisms: the registered rule unchanged on markets never opened for it
Primary use: T1, a separate book at up to 20% of MINT's risk (`res.judge`), here built from the NEW markets, so own-history money and new evidence are both new markets. The new evidence is the reward for risk after costs over all years. Pooled with P226's own stream. Class rules: 2, 4(a) or 4(b).
| Code | Question, mechanism (who pays) | Primary test |
|---|---|---|
| Q5-FROG | slow news is underrated, so smooth winners go on | same rule, monthly, inside the foreign shares; coins (dead included) shown, 30-day version |
| Q3-VALUE | cheap against 5 years ago plus 12-month strength; pays for discomfort | same formula in groups: foreign shares (ranked inside each country), new indexes, exchange rates 1971-1998 |
| FUND-MOMENTUM | slow reaction | 12-1 month rule on the new indexes and foreign shares ranked against the country mean. Survivors: shares are a stand-in |
| GOLD-REV | forced sellers of metals come back in a month | against the 30-day move on raw materials other than the five metals (old and new files) and on gold-mine indexes and shares less the share market, equal risk |
| GOLD-DIPS | buying 5-day falls in an up-trend | frozen dip rule on gold-mine indexes and shares and on non-metal raw materials; excess over an ordinary up-trend week shown; all new markets shown |
| COIN-DIPS | the Bitcoin dip rule on other coins | original, not hedged, on coins ranked 41 to 150 by trading (never opened). Judged against holding the same coins in up-trends at the same average size |
| MATCHED-YEARTREND | falls in yearly winners recover better | rank link with the next 10 days on F-SHARES, F-INDEX, F-RAW; needed link from costs; then its book |
| DIP-HEDGE | dips earn when trend loses | dip rule without trend condition on new indexes; its result in months when the one-month trend book on the same markets loses, minus the other months; all years |
| TECH-ACCOUNT | chart breaks go on | all 16 shapes, 10 sessions, on F-SHARES, F-INDEX, F-RAW, less the class average; needed edge from costs. At most 150 markets by name order |
| MONTH-TURN | salaries and funds buy at the turn of the month | last session and first three on share indexes of countries never opened for it, 1987 on; stream net of .03%; years from 2013 separately |
| HYBD-PREM | investors want pay for announcement risk | all US jobs and inflation days 1955 to July 2000 and Fed days 1994 to July 2000 (dates: ALFRED, Fed web pages) on the S&P 500: release day against other days, net of .03% a side |
| S6-H3 | run-ups before a release are overdone | against the 5-session run-up, 5 sessions, on new indexes, raw materials and money, 1971 on; link on release days minus ordinary days; needed link from costs |
| MI1-D5 | trend on many markets | average sign of 1, 3, 12 months, weekly, long and short, on F-INDEX, F-RAW, F-MONEY; before and after 2015 separately |
| BUSY-MOVES | thin moves are noise, busy moves are news | same formula on foreign shares with volume, own part against the country average, 4 weeks |
## Methods
Return by Death: worst ten losses of the dip and trailing ideas, one correction tested on other losses. Pokemon: the MINT-like state above. Shikamaru: P226's trade tables are reused, not repeated. First principles: payer named above. Shadow Clones: P226's made-up markets are reused; no new ones, because they cannot say if an edge is real.
## Confirmatory tests (for Holm)
The 27 primary tests above on new data are all confirmatory for "better than the old rule or than nothing", one-sided, sign as in the original.
## Amendments
1. (Before any outcome.) Indexes that only repeat a market already used in the same years are cut to the years before it was used: US indexes (Dow, Nasdaq, NYSE, Russell, transport, utility, chip, bank, oil, biotech indexes) end in December 2000, the S&P 500 ends in 1984, the Australian All Ordinaries in 2000. The index futures ES, NQ, YM, RTY, NKD, the Nikkei 300, the Bovespa and the Brazilian real future are dropped (used or duplicates).
2. (After the first results.) A mistake of ours in Q3-VALUE and MI1-D5 divided by a zero spread in the first days of a series; repaired, no rule changed.
3. **Frozen for the reserve, written after seeing the open three quarters and before opening the reserve.** Five rules, all unchanged from the primary tests unless said: (R1) FUND-MOMENTUM book; (R2) the strength half of Q3-VALUE is NOT tested apart, it is the same clue as R1; (R3) MATCHED-YEARTREND: the link in the same month on reserve shares, indexes and raw materials, and its book made market-neutral (each position is set against the average of its class, because the same-month link was the surer one; this change was chosen after looking); (R4) TM-BTC1M on reserve coins, 30 days against holding; (R5) REV1-STATE one-month rule on reserve coins. MONTH-TURN has only two reserve countries, so no reserve test is possible. Nothing else is opened.
4. (After looking, labelled secondary everywhere.) Checks added to attack our own leads: relative strength by country, without the hand-picked US list, and with an old signal as a placebo (strength of 2 to 3 years ago: if today's winners were simply picked with hindsight, the placebo would earn as much); the one-month rule on Bitcoin's own years 2011 to July 2015; the risk use (worst fall and worst 5% of months at the same average holding, class 3 of PREREG) for seven timing rules on new markets.
5. R1 on the reserve uses shares only: eight reserve indexes are too few to rank. After the reserve was opened, FUND-MOMENTUM and MATCHED-YEARTREND were also run on open and reserve markets together (secondary).
6. Differences from the plan: counts are 204 open and 86 reserve shares, 33 and 8 indexes; `6R=F` (Russian rouble future) stands wrongly among the raw materials; COIN-DIPS starts in 2020, when enough coins are ranked 42 to 151 (Bitcoin has rank 1); GOLD-CALM uses 'same rule at the same average size', which for reward for risk equals the plain rule; the made-up markets were not run again; GLD itself was also given the T1 form for GOLD-REV; class 4(c) is read on the comparison itself, and the strict pooled range (extra spread .15) is shown beside it.
