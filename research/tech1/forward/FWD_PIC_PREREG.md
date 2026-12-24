# FWD-PIC: the chart-picture reader on new days, on paper only
Registered 24 Dec 2026, before the first record. AP approved it on 24 Dec 2026, 03:35 UTC ("Yes, start it": funds, currencies and other markets, frozen rules, pretend money, MINT's portfolios unchanged). No account, key or order exists here.
## What is tested
The two frozen nets of TECH-1 B4 (weights.npz, trained on practice markets before 2015, coins before 2022; never retrained). In the exam (2015 to June 2025) their rank link with the next 10 sessions was .021 on all groups. On the markets followed here, measured the way evaluate.py does it: .017 (se .005).
## Record (reader.py)
- **Markets:** the exam's 189 US shares, and 83 funds, indexes and currencies (markets.csv). Left out: futures (contract rolls) and coins (link .005, lost money after costs). Markets that stop trading drop out; none are added.
- **When:** once a week, on Thursday between 00:00 and 14:30 UTC, from the bars up to Wednesday's close. No bar dated that Wednesday: the market is skipped that week. A row logged at or after 14:30 UTC is marked late and does not count. Missed weeks are never filled in. First week: 23 Dec 2026.
- A row holds the score, volatility, close, live quote, time and the hash of these rules. Nothing about results is worked out before a look.
- **Locked history:** the picture needs the last 60 bars and the volatility the last 230 days, so prices from the locked period are read as input, as in the other forward tests. No result from before 23 Dec 2026 is ever worked out, and nothing is fitted.
## Judging (evaluate.py)
- **Entry:** the first official open after the record; currencies at the live quote saved with it. **Exit:** 10th close after Wednesday. A market that stops trading ends at its last close. Dividends included. If the opening price is missing, that day's close is used. If the source has deleted a market or a day, the row is judged from the saved quote to the close saved two weeks later (or one week later; if neither exists, the result is zero), without dividends or splits.
- **Main test, skill:** each week, the rank link between score and result in units of volatility, inside shares and inside the other group, averaged by number of markets (at least 20 needed). One-sided t-test on 4-week averages.
- **Second test, profit:** funds, currencies and indexes only: best tenth bought, worst tenth sold, 0.04% a side, % per trade, same t-test. Fees for borrowing are not included. Indexes cannot be traded directly, so this is a paper measure.
- **Two looks:** after 104 weeks (from 4 Jan 2029), p < .02; after 208 weeks (from 2 Jan 2031), p < .04. Together that is a false-alarm rate of about 5 to 6% (5.1% if 4-week blocks are independent, 5.9% if they are mildly linked). No look in between.
- **More than 10% of weeks missing:** invalid. A failed download, a changed rule or an altered row stops the verdict.
- **Meaning:** both pass: may be proposed to AP for paper trading. Only skill passes: real but not useful yet. Only profit passes: treated as luck. A pass at the first look counts; the second look is then only for a part that has not passed. Neither at the second look: closed. A pass says nothing about Bitcoin or gold.
## Honest odds (simulated from past weekly spread)
| True strength | Skill shown by 2 years | by 4 years |
|---|---|---|
| as in the past | 36% | 76% |
| half of that | 12% | 32% |

Profit is harder still: the past average was +0.08% a trade (se .045). The two-year answer promised in the TECH-1 report was too hopeful.
## Checks before launch (check.py, data to June 2025)
An independent reviewer checked the code before the first record; the faults found were fixed before it.
Live code gives the study's pictures exactly on 1,500 random market-days, and the same scores. The judge finds the known past result (.017, p .0002). Random scores do not pass.
Files under the rules hash: reader.py, evaluate.py, markets.csv, weights.npz, this file.
