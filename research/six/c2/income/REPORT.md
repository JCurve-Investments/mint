# A separate income from forced trading at the close
1 January 2027. Paper only, prices to 21 March 2025. bp = hundredth of a per cent of the position; errors in brackets, months as blocks. Sharpe = reward for risk.

**Answer: no income passed. Following the day into the close paid before 2017 and is gone after costs. Buying the closing sell-off for the night came close, but missed its mark and was no better than being long every night. One gold lead is left.**

## 1. Design one: follow the day into the last half hour
21 markets, each with its own closing or settlement clock. 15 cells tried on data to 2016. The best, oil sized by the day's move, was frozen and opened once.

| Oil, frozen cell | To 2016 | 2017 to March 2025 |
|---|---|---|
| Before costs, bp | +7.83 (1.84) | **-3.71 (1.92)** |
| Sharpe after costs | 1.16 | **-1.18** (-3.6 errors) |
| At twice the cost | .61 | -1.71 |
| Rank among clocks | 1 of 47 | last of 45 |

After publication (2019 on): -1.29. Without March to May 2020: -1.31.

**All markets, every day, before costs (description)**

| | To 2016 | 2017 on | Cost |
|---|---|---|---|
| Indexes | +1.23 (.46) | +.63 (.30) | 1 |
| Oil | +4.76 (1.37) | -.23 (1.07) | 2 |
| Gold, silver | +1.95 (.69) | +.83 (.41) | 2, 4 |
| Currencies | -.01 (.12) | +.32 (.11) | 1, 4 |

All 15 cells lose after costs from 2017 on.

**Why it failed**
1. **Not the wrong hour.** The settlement minutes still show the jump in movement, in the right minute, in both periods.
2. **Decay.** The push halved in indexes and metal and vanished in oil. Crowding or better hedging: I cannot say which.
3. **Too small for a fee.** What is left sits in the last ten minutes: indexes +.62 (.17), against a fee of 1.
4. **Wild days no longer help.** With VIX over 28 the evening before, indexes gave +9.7 (3.3) to 2016 and +1.1 (1.6) after. So "trade only on days known beforehand" fails for indexes too.

## 2. Design two: stand against the closing sell-off
Payer: those who must sell at the close. Dealers take the other side and want a reward until Europe opens. 8 cells to 2016. Frozen: after a falling last hour buy S&P, Nasdaq and Dow at 16:05, sell at 03:00 New York.

| | To 2016 | 2017 on | Mark |
|---|---|---|---|
| Before costs, bp | +4.11 (1.86) | +5.61 (2.22) | |
| Sharpe after costs | .73 | **.45** (1.5 errors) | .5 and two errors: **missed** |
| At twice the cost | .52 | .28 | above 0: met |
| Rank among clocks | 8 to 12 of 45 | 9 to 14 of 42 | best tenth: **missed** |
| More than always long, same hours | 2.1 errors | .9 errors | above 0: met, but weak |

From 2021, after publication: .65 (1.6 errors).

**A data fault changed this table.** The first opening gave -.19, because `udxusd` holds the Dow only to 14 December 2018 and the **dollar index** after it. I cut the wrong part and ran the frozen scripts again, unchanged. The repair came after the opening and helped the result, so trust it less. The oil verdict did not change.

**Root of the failure:** always long in the same hours gave .48 from 2017 on, and .15 before. So since 2017 the signal adds nothing visible; the rest is mostly pay for holding shares at night.

**It does not gain in panics.** Scaled to a yearly swing of 4% of the account:

| | |
|---|---|
| Worst night | **-4.35%** (Friday 21 August 2015 to Monday): more than a whole year's swing |
| Worst month / fall; largest position | -3.9 / 6.0; 4.1 times the account |
| 2018 / March 2020 / 2022 | -1.95 / -.76 / +2.26 |
| Link with the Bitcoin and gold halves | -.02 and -.02 (.09) |
| MINT's 45 losing months | +.06 (.14) a month; all months +.14 |

**What it would do beside MINT** (formula, half the reward = .22, same growth as fused MINT at 52%, 12.9% by this formula):

| Its swing | MINT size | Chance of a losing year | Ten-year fall, rough |
|---|---|---|---|
| none | .52 | 12.9 | 10.3 |
| 2% | .48 | 11.9 | 9.6 |
| 4% | .45 | 12.3 | 10.0 |

One point better at most, against a mark of three. The formula leaves out nights like August 2015.

**Scenario, not a proposal:** about $120,000 for one micro S&P contract at a 2% swing, more for all three; a futures account with overnight margin.

## 3. Standing
Problems 3, 5 and 6: Unsolved.

**What would reopen it**
- Design two, as frozen: index futures minutes from before November 2010. It must pass two errors AND beat always long. On new days alone a true .45 needs about 20 years.
- Design one: public daily figures of dealers' hedging need, tested on new days.
- **Best loose lead, picked after seeing all data, so no evidence yet:** gold only, only on days when it has moved over two of its 60-day swings by 12:59 New York: follow from 13:00 to 13:30.

| Gold lead | To 2016 | 2017 on |
|---|---|---|
| Before costs, bp a trade | +7.8 (2.1) | +5.6 (1.7) |
| Sharpe after 2 bp / 4 bp | .84 / .48 | .76 / .39 |
| Rank among 45 clocks | 2 | 2 |

About 15 days a year, known 30 minutes ahead. On a position equal to the money: +.7% a year, swing .8, worst day -.4, March 2020 +.2, 2018 +1.4, 2022 +.1. Links .15 with the Bitcoin half, .04 with the gold half. At half the reward, and with a 4% swing (almost five times the account in gold for half an hour), the formula takes a losing year from 12.9 to 10.5: under the mark of three points. **It needs unused gold minutes from before March 2009 or after March 2025, form exactly as here.**


## 4. Limits
One provider's quotes, no spread or volume. WTI ends December 2023. Costs are assumed. I knew the published results. No second author yet.
**For other divisions:** `udxusd` and `etxeur` must be cut after 14 December 2018; `grxeur` runs at Euro Stoxx level from 15 June 2020 to 1 December 2023. `fixed.py` does it.
