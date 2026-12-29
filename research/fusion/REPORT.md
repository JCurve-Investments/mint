# Strategic fusion, 29 December 2026

**The strongest fusion found is Full Trend with the gentler start and
five trend lengths instead of one. It gives about the same return with
slightly smaller falls. It is a small gain in steadiness and not a new
source of profit.** We call it fused MINT here. The planned return does
not change, and all official paper portfolios stay as they are.

- **Real prices since October 2015:** 28.7% a year with a worst fall of
  9.5%. Since January 2020 it is 25.8% with 6.7%.

- **Against the main challenger, Full Trend with the gentler start:**
  that one made 29.0% with 10.4%, and 26.6% with 7.9%. So fused MINT
  earned a little less and fell a little less.

- **In 3,900 hidden histories of difficult markets:** falls were about
  one twentieth smaller at the same return. For the same fall that is
  worth 0.3 to 0.6 points a year.

- **Ideal MINT is still far away.** Shrunk until its past worst fall is
  1%, fused MINT earns 4.4% to 5.7% a year.

Returns are after costs and before tax. Nothing after June 2025 was
used. Made-up markets show how a rule behaves, not what it will earn.

## The architecture

<img src="media/image1.png" style="width:6.5in;height:4.79762in"
alt="The parts of fused MINT, and what was left out" />

Only the five trend lengths are new. Everything else already existed in
Full Trend with the gentler start.

## The starting figures hold

An auditor rebuilt all five versions from raw prices with separate code.
Each pair is the yearly return and the worst fall, in percent.

| Version                   | Your figure | Checked since 2020 | Since October 2015 | Worst fall inside the day, since 2020 |
|---------------------------|-------------|--------------------|--------------------|---------------------------------------|
| Refined MINT              | 26.6 / 11.9 | 26.6 / 11.9        | 31.0 / 15.3        | 13.7                                  |
| Refined GROWTH            | 24.3 / 8.5  | 24.3 / 8.5         | 28.6 / 9.7         | 10.0                                  |
| Refined CORE              | 16.5 / 5.7  | 16.5 / 5.7         | 18.6 / 7.7         | 7.4                                   |
| Full Trend                | 27.4 / 9.6  | 27.4 / 9.6         | 31.6 / 11.8        | 11.2                                  |
| Full Trend, gentler start | 26.6 / 7.9  | 26.6 / 7.9         | 29.0 / 10.4        | 10.3                                  |

The figures depend on these assumptions:

- **Funding is set at 3% a year.** Actual funding would add 1.5 to 1.9
  points. Zero funding takes 0.7 to 0.9.

- **Double trading costs** take 0.7 to 1.6 points.

- **Income from crash orders is modelled,** and worth about 0.6 points.

- **A tax of 20%** would take about 5 points.

- **Most of the profit comes from a few trades.** Without its ten best
  trades, every version loses a little.

## 1. Component results

Each line shows what happens to fused MINT when that one part is taken
out. The first number is since October 2015, the second since January
2020. “Same risk” compares it with fused MINT at equal price swings, so
it shows skill and not just a smaller position.

| Part taken out                 | Return changes by | Worst fall changes by | At the same risk |
|--------------------------------|-------------------|-----------------------|------------------|
| Trend signal for Bitcoin       | 0.0 / -2.7        | +3.3 / +6.8           | -1.0 / -3.3      |
| Five lengths, back to 30 days  | 0.0 / +0.8        | +1.4 / +1.0           | -0.6 / -0.2      |
| Gentler start                  | +2.0 / +0.8       | +1.1 / +0.8           | +0.4 / -0.5      |
| Size that follows price swings | -5.9 / -5.1       | +2.1 / +0.2           | -2.9 / -1.0      |
| Drawdown brake                 | +2.9 / +2.3       | +0.8 / +0.4           | +1.7 / +1.2      |
| 200-day rule                   | +0.1 / +0.2       | +1.4 / +2.1           | -0.1 / +0.1      |
| Crash orders                   | -0.3 / -0.7       | 0.0 / +0.3            | -0.4 / -0.7      |
| Gold half                      | -3.8 / -5.3       | -0.1 / +1.6           | -1.3 / -2.2      |

The next table answers your other questions for all fifteen parts.

| Part                              | Problem it solves                         | When it fails                             | Skill or just less exposure?                                                                                    | Clashes with                                |
|-----------------------------------|-------------------------------------------|-------------------------------------------|-----------------------------------------------------------------------------------------------------------------|---------------------------------------------|
| Trend identification              | Being out in long falls                   | Short false rises, no trends              | **Skill,** the clearest of all                                                                                  | Nothing                                     |
| Entry and exit rules              | When to act                               | Late exits after a sharp turn             | Part of the trend                                                                                               | Nothing                                     |
| Gentler start                     | Losses from false starts                  | Sudden strong recoveries                  | Mostly less exposure                                                                                            | Brake and 200-day rule cut at the same time |
| Position sizing                   | Keeping one trade from ruling the account | Calm before a crash                       | Less exposure                                                                                                   | Nothing                                     |
| Size by price swings              | Large bets in wild markets                | Calm before a crash: size is then largest | **Skill**                                                                                                       | Nothing                                     |
| Drawdown brake                    | Long chains of losses                     | Recoveries after a fall                   | Mostly less exposure. It costs return on real prices, but in hard markets the fall grows by 3 points without it | Gentler start                               |
| 200-day rule                      | Long bear markets                         | Recoveries that begin below the average   | Mostly less exposure                                                                                            | Gentler start, brake                        |
| Crash orders                      | Small income from panics                  | Chains of crashes                         | Income, but the figure is assumed                                                                               | Loses when Bitcoin and gold lose            |
| Bitcoin funding hedge             | Idle coins earn funding                   | Funding below about 1.5% a year           | Income, not skill: +0.4 at 3%, -3.2 at -10%                                                                     | Needs money on an exchange                  |
| Gold                              | A second source of trend profit           | Both markets crash together               | **Spread of risk** on real prices. In made-up markets it helped little                                          | Nothing                                     |
| Reserve (CORE’s frame)            | Smaller falls                             | Strong markets                            | Less exposure: 9 to 11 points less return, 3 to 4 less fall                                                     | Crash orders use the same money             |
| Trading-cost control              | Too many small orders                     | Fast changing markets                     | A real saving. Fused MINT pays 0.9% a year, Full Trend 1.1%                                                     | Nothing                                     |
| Protection from a failed exchange | Losing the money there                    | Nothing on the past shows its worth       | Insurance                                                                                                       | Less funding income                         |
| Predictive intelligence           | Knowing true rises from false             | Always so far: skill near zero            | None found                                                                                                      | None used                                   |
| Adaptive learning                 | Dropping rules that stop working          | Too few trades to learn from              | 98% of its cuts repeat other parts                                                                              | Brake, 200-day rule                         |

Across all 128 combinations of seven main parts, only size by price
swings and the brake showed effects in hard markets that were clearly
larger than the error. The brake’s effect is protection paid for with
return.

## 2. Leaderboard

Return and worst fall on real prices. For made-up markets, return and
typical worst fall in three years. The last column compares each with a
smaller Full Trend with the gentler start that has the same typical
fall.

| Version                                | Real, since 2015 | Real, since 2020 | 26 hard markets | Ordinary markets | Against the smaller rival |
|----------------------------------------|------------------|------------------|-----------------|------------------|---------------------------|
| **Fused MINT**                         | 28.7 / 9.5       | 25.8 / 6.7       | 13.4 / 10.0     | 15.4 / 9.2       | **+0.6 (error 0.1)**      |
| Full Trend, gentler start              | 29.0 / 10.4      | 26.6 / 7.9       | 13.4 / 10.5     | 15.4 / 9.7       | 0                         |
| Fused MINT, half through US coin funds | 29.0 / 9.7       | 25.9 / 7.2       | 12.8 / 10.0     | 14.5 / 9.4       | -0.2 (0.2)                |
| Full Trend                             | 31.6 / 11.8      | 27.4 / 9.6       | 14.0 / 12.1     | 16.0 / 11.3      | -0.7                      |
| Refined MINT                           | 31.0 / 15.3      | 26.6 / 11.9      | 14.4 / 12.6     | 16.4 / 12.1      | -1.1                      |
| Refined GROWTH                         | 28.6 / 9.7       | 24.3 / 8.5       | 12.2 / 10.4     | 14.5 / 9.8       | -1.1                      |
| Refined CORE                           | 18.6 / 7.7       | 16.5 / 5.7       | 8.4 / 6.8       | 9.6 / 6.7        | -1.6                      |
| Best MINT                              | 29.1 / 16.4      | 25.0 / 12.6      | 11.8 / 14.7     | 15.0 / 12.7      | -4.6                      |
| Half Bitcoin, half gold, held          | 53.4 / 57.5      | 44.1 / 50.3      | not run         | not run          |                           |
| Bitcoin, held                          | 87.2 / 83.2      | 63.5 / 76.6      | 32.4 / 74.5     | not shown        |                           |
| US T-bills                             | about 2          | 2.7 / 0          | 2.8 / 0         | not shown        |                           |

The second reviewer used a stricter rival, where only the Bitcoin half
is made smaller. Against it the gain is 0.3 points (error 0.1).

## 3. The 26 market scenarios

Each family has 150 hidden histories of three years. “Bad fall” is
exceeded in one history out of twenty. Losing years are out of 100. All
other numbers are percent.

| Market                        | Fused: return | Typical fall | Bad fall | Losing years | Full Trend: return / fall | Best MINT: return / fall | Bitcoin: return |
|-------------------------------|---------------|--------------|----------|--------------|---------------------------|--------------------------|-----------------|
| 1 Strong bull                 | 36.9          | 8.9          | 12.8     | 2            | 40.4 / 11.0               | 39.0 / 11.3              | 210             |
| 2 Slow bull                   | 13.2          | 8.7          | 12.3     | 13           | 13.3 / 10.6               | 12.7 / 11.9              | 29              |
| 3 Long bear                   | 7.5           | 8.3          | 13.4     | 27           | 7.4 / 10.4                | 6.2 / 12.9               | -30             |
| 4 Gradual decline             | 5.6           | 8.2          | 14.1     | 28           | 5.2 / 10.1                | 4.2 / 12.4               | -23             |
| 5 Sideways                    | 5.7           | 8.6          | 13.9     | 31           | 4.9 / 10.4                | 3.8 / 12.3               | 0               |
| 6 Repeated false breakouts    | 10.7          | 10.1         | 14.5     | 15           | 11.5 / 11.8               | 10.1 / 13.1              | 14              |
| 7 Sudden crashes              | 13.2          | 9.8          | 16.8     | 16           | 13.7 / 11.8               | 13.0 / 12.8              | 33              |
| 8 Sudden recoveries           | 15.6          | 8.3          | 12.4     | 6            | 16.5 / 10.2               | 14.3 / 10.9              | 51              |
| 9 V-shaped recoveries         | 16.9          | 9.5          | 12.6     | 8            | 18.0 / 11.3               | 17.4 / 12.1              | 44              |
| 10 Crash and recovery cycles  | 12.3          | 10.4         | 15.5     | 15           | 12.5 / 12.4               | 13.4 / 12.8              | 12              |
| 11 Extremely volatile         | 16.2          | 8.0          | 11.8     | 9            | 16.9 / 9.8                | 14.4 / 9.6               | 26              |
| 12 Calm, then crash           | 9.8           | 10.7         | 19.0     | 24           | 9.9 / 12.8                | 9.0 / 14.9               | 12              |
| 13 No profitable trends       | 3.1           | 10.5         | 18.8     | 48           | 0.9 / 15.4                | -0.3 / 17.5              | -1              |
| 14 Fast changing regimes      | 15.7          | 8.5          | 12.4     | 15           | 16.5 / 10.5               | 14.2 / 11.7              | 40              |
| 15 Bitcoin up, gold down      | 18.3          | 9.1          | 12.6     | 8            | 20.2 / 11.2               | 19.3 / 12.1              | 104             |
| 16 Gold up, Bitcoin down      | 11.8          | 7.7          | 12.0     | 14           | 11.9 / 9.5                | 10.7 / 10.8              | -23             |
| 17 Both up                    | 26.5          | 9.3          | 13.0     | 3            | 28.4 / 10.9               | 27.2 / 11.7              | 108             |
| 18 Both crash                 | 10.7          | 10.9         | 17.4     | 23           | 10.9 / 13.1               | 10.3 / 14.8              | -2              |
| 19 Links change               | 15.1          | 9.0          | 12.9     | 14           | 16.2 / 10.8               | 14.9 / 11.9              | 39              |
| 20 Long negative funding      | 9.4           | 12.2         | 20.8     | 31           | 10.5 / 14.1               | 9.7 / 15.6               | 36              |
| 21 Trading costs jump         | 15.9          | 9.8          | 13.7     | 15           | 16.5 / 11.6               | 13.2 / 14.4              | 60              |
| 22 Thin markets, wide spreads | 15.2          | 9.2          | 13.7     | 14           | 15.8 / 11.4               | 14.4 / 13.1              | 31              |
| 23 Exchange fails             | 8.7           | **20.0**     | **28.0** | 29           | 9.1 / 21.9                | -10.1 / 55.3             | 29              |
| 24 Forced closing             | 12.0          | 8.9          | 13.0     | 19           | 12.3 / 10.9               | 11.2 / 12.1              | 19              |
| 25 Missing data, late orders  | 15.7          | 8.8          | 12.9     | 14           | 16.4 / 10.5               | 15.3 / 12.1              | 33              |
| 26 Many troubles at once      | 7.2           | **16.8**     | **28.7** | 29           | 7.6 / 19.1                | -0.3 / 22.5              | -8              |

Against the smaller rival, fused MINT is ahead in 25 of 26 families and
level in sideways markets. The file matrix_exam4.csv holds the other
measures you asked for: worst fall inside the day, worst year, Sharpe
and Sortino ratios, recovery time, costs, exchange share and the chance
of each fall.

**At full size, a fall above 1% happened in every history.** A fall
above 10% happened in 43 of 100 hard histories, and above 20% in 4 of
100.

## 4. Failures and their root causes

| Failure                                   | Why                                    | Root cause                                      | Repair tried                       | Result                                                                                                      |
|-------------------------------------------|----------------------------------------|-------------------------------------------------|------------------------------------|-------------------------------------------------------------------------------------------------------------|
| A failed exchange: typical fall 20%       | Up to 35% of the account sits there    | Funding income needs money on an exchange       | Half through US coin funds         | Typical fall 15.6% instead of 20.0%. It costs about 0.2 points a year in hard markets. **Useful insurance** |
| Calm, then crash: bad fall 19%            | Size is largest when markets are calm  | Nothing known before the crash warns of it      | Resting crash orders for five days | Misses the rebounds. Refused                                                                                |
| No trends: 48 of 100 years lose           | Repeated false starts                  | True and false rises look the same at the start | Five lengths, gentler start        | Fall 10.5% against 15.4% for Full Trend. **Kept**                                                           |
| Recoveries partly missed                  | Three protections cut at the same time | Each reacts to the same past loss               | Use only the strongest cut         | Lost 0.6 points a year in new histories. Refused                                                            |
| One trend length may be the wrong one     | 30 days was picked from the past       | No one can know the best length                 | Average of five lengths            | **Kept.** This is the one change that works                                                                 |
| Brake costs return on real prices         | It cuts before recoveries              | It cannot know if a fall is over                | No brake                           | Fall grows by 3 points in hard markets. Refused                                                             |
| One order a day in funds can be exploited | Everyone can know the hour             | One fixed time                                  | Orders at three hours              | Little gain in ordinary markets. Refused                                                                    |

We ran four cycles with 16 fused forms. The second and fourth each came
from a failure in the one before.

**One fault was mine.** The fund half of an account was valued at
another hour than the exchange half. This made mixed accounts look
calmer than they were. I repaired it and ran all affected tables again.
A reviewer confirmed the repair.

## 5. Before and after

|                                                 | Full Trend  | With gentler start | With five lengths too |
|-------------------------------------------------|-------------|--------------------|-----------------------|
| Return / worst fall since October 2015          | 31.6 / 11.8 | 29.0 / 10.4        | 28.7 / 9.5            |
| Return / worst fall since January 2020          | 27.4 / 9.6  | 26.6 / 7.9         | 25.8 / 6.7            |
| Reward for risk (Sharpe) since 2015 and 2020    | 1.83 / 1.62 | 1.81 / 1.67        | 1.83 / 1.68           |
| Hard made-up markets                            | 14.0 / 12.1 | 13.4 / 10.5        | 13.4 / 10.0           |
| Repeated false breakouts                        | 11.5 / 11.8 | 10.7 / 10.7        | 10.7 / 10.1           |
| Profit kept from the great winners, made-up     | 100%        | 87%                | 85%                   |
| Profit kept from the ten best trades since 2020 | 100%        | 93%                | 88%                   |

The benchmark of 90% for great winners is missed. That is the price of
the smaller falls.

## 6. What was independently confirmed

| Finding                                                           | Who checked                                  | Verdict                                                                 |
|-------------------------------------------------------------------|----------------------------------------------|-------------------------------------------------------------------------|
| The five starting figures                                         | Auditor, own code                            | Hold                                                                    |
| Five trend lengths make falls smaller                             | Two reviewers, own histories and own rebuild | **Found, not yet confirmed.** Status: promising risk improvement, small |
| Half through US coin funds halves the damage of a failed exchange | Funding specialist and adversary             | Holds as insurance, not as profit                                       |
| The gentler start stays useful with five lengths                  | Hidden examination                           | Weak: 0.1 points, about the size of the error                           |
| The first fused favourite, with three changes                     | First reviewer, 240 new histories            | Fell from 0.5 to 0.2 points. Not kept                                   |

The reviewers also set these limits:

- Half to three quarters of the gain is simple smoothing. It appears
  even in markets without any trend.

- On real prices the gain at equal risk is 0.7 points since 2015 and 0.2
  since 2020. The errors are 0.9 and 1.3, so real history allows the
  gain but does not prove it.

- On ten other coins, five lengths did worse than 30 days alone, by 0.7
  points (error 0.7). On 419 other markets they did 0.4 points better.

- Not every set of lengths works. A set from 30 to 50 days lost 0.3
  points.

- Real prices could take centuries to prove a gain this small.

## 7. The gap to Ideal MINT

| Objective               | Target                | Fused MINT, full size                                      | Gap                                        | Main cause                                                                                                                         |
|-------------------------|-----------------------|------------------------------------------------------------|--------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------|
| Yearly return           | 30%                   | 28.7% since 2015, 25.8% since 2020                         | 1.3 to 4.2 points on the past              | Future trends are likely to be weaker than past ones. My rough estimate for the future is about 14%, in line with the current plan |
| Worst fall              | 1%                    | 9.5% and 6.7% on the past. About 15% is a fair expectation | 6 to 14 points                             | Market uncertainty: crashes and false rises cannot be seen in advance                                                              |
| Both together           | 30% with 1%           | 4.4% to 5.7% with a 1% fall                                | About 25 points                            | Too little skill and too few separate incomes                                                                                      |
| Every year positive     | All                   | 7 of 9 full years. 2018 lost 2.3% and 2022 lost 1.6%       | 2 years                                    | Bitcoin fell for the whole year                                                                                                    |
| Predictive intelligence | Reliable extra skill  | Best measured link with next moves about 0.02              | About 0.12 needed for 1 extra point a year | Missing information                                                                                                                |
| Adaptive learning       | Beats its frozen twin | -0.1 to -0.2 points at equal risk                          | Not reached                                | Too few trades. Its cuts repeat the brake                                                                                          |

**Better forecasts alone cannot close this gap.** Even perfect knowledge
of Bitcoin’s next five days would earn only about 18% to 20% a year at a
1% fall. Several separate incomes would be needed as well. The skill
figures were measured on a close relative of fused MINT.

### Return against fall

This is fused MINT at different sizes, with the rest in T-bills.

| Size      | Real since 2015 | Real since 2020   | Hard made-up markets | Bad fall there |
|-----------|-----------------|-------------------|----------------------|----------------|
| 100%      | 28.7 / 9.5      | 25.8 / 6.7        | 13.4 / 10.0          | 15.3           |
| 85%       | 24.4 / 8.1      | 22.2 / 5.7        | 11.8 / 8.4           | 12.9           |
| 70%       | 20.2 / 6.7      | 18.5 / 4.7        | 10.1 / 6.7           | 10.5           |
| 55%       | 16.1 / 5.3      | 15.0 / 3.7        | 8.5 / 5.1            | 8.1            |
| 40%       | 12.1 / 3.9      | 11.5 / 2.7        | 6.9 / 3.6            | 5.7            |
| About 10% | 4.4 / 1.0       | about 5 / under 1 | 3.8 / 0.7            | 1.3            |

A past or made-up worst fall is never a guaranteed limit.

## 8. Exact rules of fused MINT

1.  **Split the account into two halves,** one for Bitcoin and one for
    gold.

2.  **Bitcoin signal.** Four times a day, at 00:00, 06:00, 12:00 and
    18:00 UTC, look at the price change over 20, 25, 30, 35 and 40 days.
    This gives 20 small books, one for each hour and length. A book
    holds Bitcoin only if its change is above zero.

3.  **Bitcoin size.** Start from 40% divided by the yearly price swing,
    never above 100%. The swing gives recent days more weight, with a
    half-life of 20 days.

4.  **Gentler start.** Multiply the size by a number between 0.5 and 1.
    It is 1 when the rise is at least as large as a usual 30-day swing.
    Shorter and longer lengths are first scaled to 30 days.

5.  **200-day rule.** Halve the size while the price is below its
    200-day average.

6.  **Brake.** Halve the size while that book is 15% or more below its
    own high.

7.  **Limits.** A book never holds more than 85%. It trades on an entry,
    an exit, a crossing of the 200-day average, a change of the brake,
    or when the size is off by more than 20 points. The Bitcoin half
    holds the average of the 20 books.

8.  **Gold.** Hold gold while its 50-day average is above its 200-day
    average. The size is 12% divided by the yearly swing, at most 85%.
    The same brake applies.

9.  **Idle money.** Coins worth 37.5% of the account are kept with a
    futures hedge that sets the wanted Bitcoin amount and collects
    funding. Crash orders use 10% of the account, last in line for cash.
    The rest is in T-bills.

10. **After a forced closing,** no hedge is opened again before the
    money is there.

## 9. Recommended next experiments

1.  **Score fused MINT once a year on new prices,** first in January
    2028, beside the three preserved versions. It is frozen now. This
    needs your approval, decision 33.

2.  **Decide how much one failed company may cost you.** That sets
    whether half of the Bitcoin should go through US coin funds. This
    belongs to decision 3.

3.  **Measure real fills of crash orders,** because their income is
    still assumed.

4.  **Look for separate incomes and new information,** not for more
    versions of the same trend. The fusion shows that rearranging
    existing parts now gives only tenths of a point.

Past examinations three and four are used up. Any new form needs fresh
hidden markets.

## Where the work is

GitHub cannot save work at the moment. All code, results and reviews are
in the project files under fusion, and they are on the list of work to
save once access returns.
