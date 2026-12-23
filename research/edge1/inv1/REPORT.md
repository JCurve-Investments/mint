# EDGE-1 inv1 report: new information (23 Dec 2026)
**No clue passed. Nothing here adds to today's rule.** 10 clues in practice, 6 exam p-values (the maximum), none below .29. Rules: PREREG.md with one amendment, both committed before the numbers they cover. Code: fetch.py, clues.py, run.py, check.py; numbers in out/.

Link = rank link with the next 5 days after removing past trend and volatility. Points a year = size change of the simple book at equal risk after costs (standard error).
| Clue | Practice link, p | Exam link (se), p | Exam points a year | Up/down right at 5 / 21 days (always "up") | Why it failed |
|---|---|---|---|---|---|
| hash: miners recover | +.088, .0002 | +.014 (.038), .35 | -0.9 (2.0) | 50.0 / 54.4% (53.0 / 52.6) | luck in practice: neighbours disagree |
| adr: active addresses | +.046, .12 | -.014 (.051), .61 | -0.1 (5.5) | 47.3 / 49.7% (same) | wrong idea: price leads |
| iss: low miner income | +.030, .16 | -.045 (.059), .77 | -3.0 (3.1) | 50.8 / 51.8% (same) | 61% is the past price |
| hash+adr+iss | | -.047 (.044), .86 | -1.9 (1.9) | 48.8 / 51.8% (same) | sum of three failures |
| gbtcR: high fund premium = lower returns (exam 2019 to Jan 2024) | +.131, sign learned here | -.080 (.050), .94 | -1.1 (3.1) | 54.3 / 56.7% (same; it always said up) | sign flipped |
| oi20: open interest, traders, concentration, 20 futures | no own practice | +.005 (.009), .29 | -1.3 (2.6) on the trend book | not measured | no effect: 12 of 20 markets right |

Stopped in practice, no exam: liqB dollar liquidity on Bitcoin +.028, p .23; liqG on gold +.018, .32; cur exporters' currencies on gold +.021, .28; oi on gold +.002, .47; mvrv -.010, .61; usdt lira and real premium -.048, .83; gbtc as forced buying -.131, 1.00.

## The six questions, by source
| Source | Not priced in because | Public | Known from past price | Free point-in-time history |
|---|---|---|---|---|
| Fed, Treasury account, reverse repo | dull weekly data | Thursday 16:30 New York | 15% (Bitcoin), 3% (gold) | yes, 2002; the 2014, 2018, 2020 and 2022 vintages show no revision (2009 returned nothing) |
| Coin Metrics | slow holders and miners | next day | hash 9%, adr 20%, mvrv 57%, iss 68% | from 2010; only today's version |
| USDT in lira and real | capital controls | same day | 36% | yes, 2019-20 |
| GBTC premium | 6-month lock | same day | 38% | 2015 to Jan 2024, now gone |
| CFTC traders and concentration | rarely read | Friday, used Monday | 31% | yes, 1986; late reports dated by hand |
| Currencies | exporters see demand first | same day | 4% | yes, 2003 |
Profit in practice, own position and size change, is in out/practice.json: no size change was above +1.4 points a year.

## Checks
- Planted clues in the Bitcoin exam window: a link of .10 is seen 71% of the time, .15 96%, .20 always. Pure noise is "seen" 8% of the time, so the registered p-values are slightly generous.
- Shifting the real clues in time gives hash a practice p of .03, not .0002, and gbtcR .025. With 10 tries that is ordinary luck.
- One day late changes no verdict.

## Faults and disclosures
- The first exam run stopped on a code error before printing a number; fixed, nothing else changed. oi20 ran before the exam of the other five.
- gbtcR's sign was chosen after seeing practice (amendment 1). In 2019 to 2024 the first, rejected sign (+.080) would have looked better: the sign is unstable, not a lead.
- Not tested: Wikipedia page views (host refused here), macro trends (g/f of the brief: old vintages cost about 8 s a call, and inflation and jobs were already used).
- A failure means "not visible": Bitcoin links below about .1 could still exist.
