# MINT: evidence package for an independent check (24 December 2026)
**Status: no outside AI system or person has checked this package.** Two fresh teams of the same AI family rebuilt the results from SPEC.md without seeing MINT's code first. That is weaker than a check by a different system.
MINT is a paper-only research project. Every return here is simulated. Nothing is advice.

## How to use it
1. Read SPEC.md and write your own program from it. Do this before you open scripts/ or results/. Data links are below.
2. `python3 check.py` recomputes the claims from data/daily_returns.csv (no network, a few seconds). It should report C7 as the only claim outside its limits.
3. `python3 scripts/engine.py cache out.json gcf` rebuilds Best MINT and the 200-day rule from fresh downloads. `python3 scripts/reserves.py cache2 out2.json` rebuilds both reserves. Compare with results/expected_*.json. Both need numpy, pandas and curl. If Yahoo answers "429", wait, or put your own file `gold_gcf_daily.csv` (columns date, close) into the cache folder.
4. Then attack. PROMPT.md holds a ready request for another AI.

## Files
| File | What it is |
|---|---|
| SPEC.md | Exact rules, costs, windows, statistics, and where the rules left room |
| claims.json, check.py | Published figures, limits set before the rebuild, offline check |
| data/daily_returns.csv | Daily returns from the rebuild. "3pct" is fixed 3% funding, "real" the exchange's own. The two reserve columns are the extra above T-bills |
| scripts/ | Rebuild and attack programs. attack_reserves.py also needs the project's folders and is there to be read |
| results/ | Expected outputs, 3,564 neighbouring settings, assumption map, stress scenarios, remedies, outside benchmarks |
| TEST_STANDARD.md | The project's rules for new tests |

## Where the data come from
| Data | Source | Notes |
|---|---|---|
| Bitcoin, hourly | Coinbase public candles; Binance public archive as second source | Two sources change growth by .1 point |
| Gold | Yahoo GC=F daily closes | Front contract, unadjusted for contract changes. No second source for gold itself |
| T-bills | FRED DTB3 | Discount rate used as it stands |
| Funding | Binance public archive | Starts January 2020 here; 3% a year before |
| Bitcoin future | Yahoo BTC=F, nearest contract | Changes contract at expiry |
Raw prices are not in this package because their owners' terms may not allow copying. The programs download them.

## Costs assumed
Bitcoin contracts .08% of each trade + .02 x daily volatility. Gold .32% + .02 x daily volatility, gold fund .4% a year. Hedged pair 1% a year. Reserves .15% to open, close or resize both legs, .05% at each contract change. No tax. No loss from a failed exchange, broker or custodian.

## What we already know is weak
- **One bet.** 49 Bitcoin and 7 gold holding periods since 2020. Without the best five, growth is 1.5% a year.
- **Bitcoin's own rise.** With Bitcoin's average return cut to 0 to 20% a year, growth over ten years falls from 28.5% to 12 to 15%, and that still flatters MINT.
- **Not proven since 2020.** MINT beat holding the same average size by 8.4 points with an error of 6.1.
- **The gold signal** shows no gain over always holding gold.
- **On 23 other coins** the same rule gave a middle result of 5.0% a year against 3.7% for constant size.
- **Rules were chosen on the same history.** The idea ledger has 338 entries. How widely their results spread was never recorded, so a proper correction for luck cannot be finished.
- **The 200-day rule** was picked after seeing 2018 and 2022. At equal risk it adds 1.7 points (error about 1.2) over ten years and .6 since 2020. On hourly prices its ten-year fall is 14.3%, not 11.1%.
- **Crypto reserve.** 89% of its gain came in 2020 and 2021. Its margin would have been used up on 6 days.
- **Regulated reserve.** Without T-bill interest on the margin money its gain since 2022 is below zero. One contract is too large for an account under about $54,000.
- **"30% with a fall under 1% needs a Sharpe near 8"** is a model result. Ordinary payoffs give 6 to 11, payoffs with rare large losses up to 17, rare large wins 1 to 4.

## Errors found earlier, and what was done
| Error | Effect | State |
|---|---|---|
| Daylight saving shifted gold dates | gold slightly better after repair | repaired 21 December |
| Gold profit booked one day late in the published engine | -.1 point a year, fall 10.6 becomes 11.0% | disclosed; this rebuild dates it correctly |
| Free daily resets, no gold fund fee | -.5 to -.6 a year | included in "allcosts" |
| Two brake rules were only in the code | rebuilds gave 23.1% instead of 25.7% | written down, in SPEC.md |
| First regulated reserve had too little margin (+2.7) | true figure +1.4 | corrected |
| Crypto reserve quoted at +7.8 since 2020 | rebuild gives 9.2; no source found for 7.8 | open |
| Binance open-interest files read in the wrong order from January 2024 | noise in three earlier studies, 16% off on 5 March 2024 | found today, studies not rerun |
| News archive clock 3.5 to 4.5 hours ahead | earlier news tests saw late news | corrected in later tests |

## The locked period is partly seen
Days from 1 July 2025 are meant to stay unseen. Known contacts: studies of 18 December 2026 used prices up to December 2026, and one of them scored a one-month Bitcoin trend, close to MINT's core rule. Best MINT's exact rules were not scored there in any record found. Live paper tests read later prices to warm up their averages. On 24 December 2026, while this package was made, a few later values appeared on a researcher's screen (one Solana price, one Bitcoin fund value and coin count, some funding and flow rows). None entered a result. **Only days after 23 December 2026 are fully unseen for the Bitcoin trend.**
