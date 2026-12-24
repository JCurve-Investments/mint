# Team rules: plan for 21 ideas, written 24 December 2026 before any outcome on new data
Seen before writing: all RESOLVE-153 and Project 226 texts and numbers, and the first and last dates and row counts of the new files. No return or rule result of the new data.
## New evidence (all requests end 30 June 2025)
| Panel | What | Why it is new |
|---|---|---|
| EARLY | CoinMetrics daily prices: every coin with a price before 2024; for coins that are also in the Binance file only the days BEFORE they were listed there | years 2010 to 2018 and coins never in any study of these rules, dead ones included |
| BTC0 | Bitcoin itself, 18 July 2010 to 19 July 2015 | before MINT's window; seen only for "one month against holding" |
| GOLDLIKE | gold share funds from the 1980s and about 90 gold miners never used | the nearest free thing to gold; the metal itself has no free daily price before 2000 |
| MINESHARE | listed Bitcoin miners and the like | Bitcoin-like, short |
| SHARES2 | about 300 US and 190 foreign shares never used, plus the never opened quarter of the RESOLVE-153 share files | shares |
| HOUR0 | hourly prices of Binance coins from listing to November 2021, without Project 226's eleven | "coins before 2022 by the hour" was the named gap |
| FUNDS | trend-following funds that people really could buy | real money with real costs, never used |
| VALUE0 | US value and strength factors 1949 to March 2017, all shares with the dead ones, real book values (a copy inside the `linearmodels` package) | real value was never tested |
| COINBREAKS | chart breaks on 400 Binance coins | shape rules never run on coins other than Bitcoin |
Turnover, volume and lists are today's lists for shares: failed ones are missing. Coins include dead ones.
## A. One paired panel: MINT's rule with and without the change
Ideas: TM-BTCOTH, REV1-TRAIL, SCALE1-TIME, SCALE1-PROOF, BEHIND-HALF, SLOW-DRIFT, Q2-JUMP, Q6-HIGH, MI1-E-REGIME, MI1-E-CONF.
Rules, sizes and costs unchanged from RESOLVE-153 (`timing.py`; `f3.py` for the last two, REGIME on books already sized by volatility because MINT's are; that comparison was unplanned there and is the planned one here). Coins .15% a side (EARLY .20%), shares .05%, funds and miners .10%.
**Primary number:** what the change is worth for MINT in points a year = 13.5 x D(Bitcoin) + 4.6 x D(gold) (the second only if the idea changes gold), D = change in yearly reward for risk.
D(Bitcoin) and D(gold) come from one model with three levels: market, class (coins, gold-like, shares, indexes, raw materials, money), all classes. The TRUE spread between markets inside a class and between classes is estimated from the data, and its uncertainty is averaged over (flat prior on 0 to .5), never set by hand. Errors: 91-day blocks for all markets together; the part shared by all markets of a class stays in the error of the class. Bitcoin is a draw from the class of coins, joined with BTC0 and with MINT's own history; gold is a draw from the gold-like class, joined with MINT's own history. Old markets are pooled in; the new panel alone is the confirmatory test.
**Read-out:** rejected if the 95% upper end is at or below +.10 (rule 2b) or the chance after shrinking is 5% or less (2a); supported only by rule 1 with p < .05 after Holm on the new panel; else awaiting or exhausted by `status.settle`.
**Practice on made-up markets** (seeds 10,900,001 up): 150 linked coins with bursts of volatility, 5 years, real sizes of noise. (i) no effect: how often does the test cry wolf; (ii) prices in which the first ten days of a trend truly pay less, tuned so that SCALE1-TIME is truly worth +.10, +.5 and +1 point: how often is it seen, and how often is it wrongly rejected.
## B. Waiting
WAIT-BTC on HOUR0, same rule and error as before, joined by the same three-level model (coins only) with the 128 old coins and MINT's own number.
## C. Two books: RISK-SPLIT, SWITCH, TM-BANDIT
Trend book of each EARLY coin and BTC0 beside a trend book of gold (gold share funds before 2004, GLD and the gold future after), same weights as RESOLVE-153, .15% a side on the coin share. Pairs share gold, so the error comes from blocks by date over all pairs. New for the idea: a coin really paired with gold, before 2018. Joined with the 246 old pairs through the measured spread, and with MINT's own number.
## D. Separate books and forecasts
| Idea | Test | Primary number and what decides |
|---|---|---|
| MATCHED-YEARTREND | frozen reserve rule: rank link inside the same month, on SHARES2 and GOLDLIKE | link > 0, one-sided: confirmation as a forecast. Money: the old book on the new markets, points for MINT as a 20% book |
| TECH-ACCOUNT | same 16 shapes, ten days, on COINBREAKS, less the coin average, .05% a side on perpetuals. Three quarters open, one quarter reserve | mean gain after cost > 0 on the reserve. New part: coins move four times as much as shares, so the same small forecast could beat the cost |
| COIN-DIPS | dip trades less an ordinary up-trend five days of the same coin, on EARLY | > 0; and the book beside MINT |
| DIP-HEDGE | dips in the losing months of the 30-day trend rule, on EARLY coins (MINT's own kind of trend) | mean in those months; smallest useful size +.20% a month at 10% risk |
| Q3-VALUE | value and strength at equal risk against strength alone, VALUE0; monthly, 1.5% a year cost for value, 3% for strength | what value ADDS to a book of MINT and strength, in points |
| Q5-FROG | same rule on SHARES2 with the old foreign shares; made-up share markets with failures to see which way missing dead shares push it | reward for risk of the book |
| MI1-D5 | equal mix of FUNDS, monthly, above T-bills, as a 20% book beside MINT | points for MINT. Funds that closed are missing, which flatters it |
Reserve: only TECH-ACCOUNT has one, opened once. All other new data are used once, with frozen rules. No rule is tuned on them. Anything added later is marked "after looking".
Confirmatory p values: ten (A), one (B), three (C), seven (D) = 21.
## Amendments
1. (Before any outcome.) MI1-E-REGIME and MI1-E-CONF are put on MINT's own trend rule with its own sizing, not on an always held market as in `f3.py`: that is how MINT would use them. MINESHARE starts in 2017. Q2-JUMP is slow, so at most 60 to 80 names a class by alphabet.
2. (Before any outcome.) A fault of ours: a metadata check of the old engine store printed one Bitcoin and one gold-fund price of December 2026. They were not saved or used.
3. (Before any outcome.) FUNDS leaves out CCRSX (a plain raw material index) and FUTS (not a trend fund). TECH-ACCOUNT's book holds each break ten days, sized to equal risk, set against the average coin. DIP-HEDGE also uses the Binance coins, which were never asked this question. MINT buys funds at .5% a year of extra friction (1% when doubled).
4. (After looking at the first reading of part A, applied to all ten rules alike.) Two faults in the three-level model repaired. A market's own error is small exactly when the rule hardly acted there, so such markets got huge weights; now a market's error is the typical one of its class for its number of years. Q2-JUMP needs 500 days of learning; markets where it never acted (difference exactly zero) are left out. The first reading is kept in `out/A_read_first.json`.
5. (After looking.) `frog2.py`: does choosing today's large shares with hindsight push Q5-FROG down in made-up markets? For DIP-HEDGE the size that pays is also stated as a link with trend: a book that earns nothing pays +.10 only if its monthly link with trend is -.12 or lower.
