# The keeper test: fused MINT's Bitcoin half in funds (2 January 2027)
Paper only, nothing from July 2025 on. Points = % a year on the account, errors in brackets. Falls are simulated; all years were seen before.

**Answer.** The sealed test **fails**: at the planned cost the typical ten-year fall is 7.4% smaller at the 14% plan (mark 10), 13.1% at the 10% plan. Even that needs a 1.9% failure rate and the loss of the whole Bitcoin half; the files support neither. What improves is the rare fall: 1 life in 20 falls 57% with one exchange, 27% with funds (35 to 29 if half is lost).

## 1. Facts
**a. Does the 14% plan contain failures? No.** round4/explain12, section 4: "never in the 12% ... shown separately". Its code adds them only with `fail=True`. Here they come on top.

**b. Cost, sealed first: +.37 a year at $50,000, range -.17 to +1.08; +1.18 at $10,000.**

| Part | Points |
|---|---|
| Orders and fund fee (.25%), less E1's own trading costs | -.17 |
| One order a day, no weekends: -.60 (.35) measured, shrunk to the plan | +.24 |
| Real funds below the model, -.12 (.27), added by caution | +.10 |
| $1 an order, 101 order days a year, at $50,000 | +.20 |

- Measured at 16:00 New York, without commission: **-.63 (.42)** since October 2015, -1.27 (.60) since 2020, -1.57 (.82) since 2022. My plan is kinder than this record.
- A 1% fund fee adds .10. Tracking otherwise matched the fee, after a launch premium of about 1%.
- **Nothing of E1 must stay on an exchange:** it never shorts. Only the hedged pair (planned at zero) and the crash orders (not in E1) need one.

**c. Failure rates.** **1.9% is not measured.** It is what Bitcoin funding paid above T-bills since 2022, so the rate that cancels it (barrier/devil). Older files assume 1% for an exchange, .2 or .5% for a keeper, .1% for a broker. I used .5% for each of two coin and two gold keepers, .1% for the broker with a tenth missing. Harsher: one failure takes all coins (1%); broker .5%, half missing.
**What stands there?** Sealed case: 50% of the account. On file one exchange with the hedge holds 26%, close to "half lost". Coins alone: 14%.

## 2. Ten-year lives (4 x 8,000, same middle return)
Change of the typical fall at the planned cost. "Even": yearly cost at which the mark is just met, no commission.

| Case | 14% plan | Even | 10% plan | Even |
|---|---|---|---|---|
| **Sealed: 1.9%, all lost** | **-7.4% (.3)** | .25 | **-13.1% (.6)** | .50 |
| Half lost | -.6 | -.14 | -1.3 | .10 |
| Coins only | +5.8 | -.50 | +8.3 | -.22 |
| Size .5, all lost | -1.8 | .16 | -4.1 | .41 |
| Size .5, half lost | +4.5 | -.18 | +6.3 | .06 |
| Exchange rate 1% | +2.9 | -.33 | +2.8 | -.04 |
| Harsher keepers | -4.8 | .12 | -9.4 | .37 |
| World B (level unknown, crashes) | -9.7 (1.0) | .39 | -18.1 (1.4) | .69 |

| Full size, all lost | Return | Typical fall | 1-in-20 | Losing years |
|---|---|---|---|---|
| 14%: one exchange | 12.7 | 17.9 | 56.8 | 19.9 |
| two exchanges | 12.7 | 19.9 | 39.4 | 21.1 |
| **funds, $50,000** | 12.7 | **16.6** | **26.9** | 19.4 |
| funds, no commission | 12.7 | 15.9 | 25.8 | 18.6 |
| funds, $10,000 | 12.7 | 19.6 | 31.4 | 22.4 |
| 10%: one exchange | 8.8 | 21.3 | 59.0 | 27.6 |
| two exchanges | 8.8 | 24.3 | 44.7 | 29.1 |
| **funds, $50,000** | 8.8 | **18.5** | **29.9** | 26.6 |

- High cost: falls 6.4 and 11.1% larger.
- Record redrawn 20 times: -9.3 (2.3) and -14.7 (2.0); mark met in 8 and 20.
- With one shared keeper the 1-in-20 fall stays at 51.
- Check: E1's days, no keeper failures, no cost: -21.7%, as in d2.py. Keeper failures take away about 5 points of it, the fund's own days 2.5.

## 3. Real days

| Since | Exchange, return / fall | Funds |
|---|---|---|
| October 2015 | 27.9 / 9.5 | 27.1 / 9.8 |
| 2020 | 25.4 / 7.1 | 23.8 / 9.0 |
| 2022 | 22.1 / 6.4 | 20.2 / 9.0 |

Weekends and holidays cost .52 a year, other days .11. Worst closed stretch: -4.3 (July 2019; exchange -4.4). August 2024: -3.5 against -1.4.

## 4. Verdict
- **Problem 5: unsolved.** Met only at the 10% plan, under the sealed loss and rate.
- **Barrier 14: unchanged, partly solved.** No exchange can lose anything, but this costs .37 and is no income. **Barrier 12: unchanged.**
- **Not a new finding:** a measured price for the fund form already on file (grand2 B, next1). Buy it against ruin, not for the typical fall.
- **Who can use it:** accounts allowed to hold spot Bitcoin funds, from about $50,000 at $1 an order; at $10,000 only without commission ([one such tier is for US residents](https://www.interactivebrokers.com/support/faq/content/commission-structure-ibkr-lite-76128825), search extract). Country, access and tax unknown. The funds need different keepers.
- **Reopens with** a measured failure rate near 2% for large exchanges and a total cost under about .25.

## Faults
Runs were cut by the time limit and a restart; missing cells were rerun. One run repeated the 14% plan as 10% and was removed. Fund orders are charged .05% against E1's .08%, my assumption. Keeper rates are guesses. Not rebuilt by a second person.
