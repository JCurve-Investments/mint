# Methods of professional firms tested on MINT, 29 December 2026

**No published method we could test beat fused MINT in the hidden examination. Fused MINT stays the strongest form, and its rules do not change.** It is Full Trend with the gentler start and five trend lengths. The planned return stays the same, and no paper test was touched.

- **Your three figures are correct.** A reviewer rebuilt them from raw prices.

- **Fused MINT already uses most of what these firms publish:** size that follows price swings, several trend lengths, a no-trade zone and limits on size.

- **Three things are useful now:** a warning table for the live paper test, the likely smallest account size, and proof that trading costs are nearly as low as they can be.

- **The gap to 30% with a 1% fall is not closed by better handling of the same two trends.** It needs separate incomes.

## The figures you gave

These are historical results, before tax, with funding set at 3%. Each pair is the yearly return and the worst fall, in percent.

| Version                 | Your figure | Reviewer, since 2020 | Our record, since October 2015 | Reviewer, since October 2015 |
|-------------------------|-------------|----------------------|--------------------------------|------------------------------|
| Full Trend              | 27.4 / 9.6  | 27.8 / 9.6           | 31.6 / 11.8                    | 32.0 / 11.4                  |
| With gentler entry      | 26.6 / 7.9  | 27.0 / 7.9           | 29.0 / 10.4                    | 29.4 / 10.3                  |
| With five trend lengths | 25.8 / 6.7  | 26.1 / 6.7           | 28.7 / 9.5                     | 29.0 / 9.4                   |

Two assumptions matter for the last line. Without the modelled income from crash orders it is 25.5 / 7.0 since 2020. If gold’s averages count trading days instead of calendar days, it is 24.0 / 7.9.

## 1 and 2. What the firms publish, and what it means for MINT

Many company sites block our computer. “Read” means we read the paper or its main parts. “Extract” means we saw only a summary in a search result.

| Firm                            | What is documented                                                                                                                                                                                                                | Seen                                                                      | Use for MINT                                                 |
|---------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------|--------------------------------------------------------------|
| Man AHL, Man Group              | [Size by price swing](https://people.duke.edu/~charvey/Research/Published_Papers/P135_The_impact_of.pdf), [trend speed](https://www.man.com/insights/need-for-speed-trend-following), three crossover speeds                      | Extract. Formula from an [Oxford paper](https://arxiv.org/pdf/1904.04912) | Crossovers and the account-wide risk target were tested      |
| Man and Duke University         | [Fast and slow trends that disagree](https://people.duke.edu/~charvey/Research/Published_Papers/P167_Breaking_bad_trends.pdf)                                                                                                     | Extract                                                                   | Holding on in a pullback was tested                          |
| Capital Fund Management         | [Two centuries of trend](https://arxiv.org/pdf/1404.3274), [when to worry about a fall](https://arxiv.org/pdf/1707.01457), [market impact](https://arxiv.org/pdf/1105.1694)                                                       | Read                                                                      | Signal tested, warning rule used                             |
| AQR                             | [A century of trend following](https://www.aqr.com/insights/research/journal-article/a-century-of-evidence-on-trend-following-investing), [real trading costs](https://www.aqr.com/Insights/Research/Working-Paper/Trading-Costs) | Extract                                                                   | Several lengths and shortfall measure, already in use        |
| Winton                          | [Very fast trend systems lost their skill](https://www.trendfollowing.com/whitepaper/d.pdf)                                                                                                                                       | Extract                                                                   | Supports lengths of 20 to 40 days                            |
| Aspect Capital                  | [Three months or more is the most common speed](https://aspectcapital.s3.amazonaws.com/documents/Aspect_Capital_Insight__Series_-_Trend_Following_-_How.pdf)                                                                      | Extract                                                                   | A wider spread of speeds was tested                          |
| Robert Carver, formerly Man AHL | [Open code](https://raw.githubusercontent.com/robcarver17/pysystemtrade/develop/sysdata/config/defaults.yaml): floor under the swing, smaller size in storms, no-trade zone                                                       | Read                                                                      | All three tested                                             |
| Bridgewater                     | [Balance risk over growth and inflation](https://www.bridgewater.com/research-and-insights/the-all-weather-story)                                                                                                                 | Extract                                                                   | Needs many markets. MINT has two                             |
| Two Sigma                       | [Models of market regimes](https://www.twosigma.com/articles/a-machine-learning-approach-to-regime-modeling)                                                                                                                      | Extract                                                                   | Needs many markets and years                                 |
| Renaissance                     | [Senate record](https://www.govinfo.gov/content/pkg/CHRG-113shrg89882/html/CHRG-113shrg89882.htm): tens of millions of small trades a year, with large borrowing                                                                  | Extract                                                                   | Cannot be copied. MINT makes about 510 Bitcoin orders a year |
| D. E. Shaw                      | [Leverage and risk are different things](https://www.deshaw.com/assets/articles/DESCO_Market_Insights_vol_2_no_1_20100302.pdf)                                                                                                    | Extract                                                                   | Supports not borrowing                                       |
| Citadel, Citadel Securities     | About 500 stress tests a day, by press and encyclopedia accounts                                                                                                                                                                  | Extract                                                                   | MINT’s stress tests follow the same idea                     |
| Jane Street                     | [Teaches expected value and adverse selection](https://www.janestreet.com/static/pdfs/trading-interview.pdf)                                                                                                                      | Extract                                                                   | No trading rule published                                    |
| Systematica                     | Nothing concrete found                                                                                                                                                                                                            | None                                                                      | None                                                         |

We did not test the secret strategies of any firm, and nobody outside can. The failures below are failures inside MINT, with one Bitcoin and one gold market. They do not show that these methods fail for firms that trade hundreds of markets.

## 3. Experiments run

**Three training cycles covered 31 versions in about 20,000 made-up histories.** The training markets came from three separate builders. A fourth builder made the hidden markets without knowing what would be examined. The plan and the pass marks were written down first.

The number is the gain in return a year against a smaller fused MINT with the same typical fall, in hard training markets. The error is in brackets. “Real prices” compares at equal price swings, since 2015 and since 2020.

| Method                                         | Training           | Real prices | Verdict                                |
|------------------------------------------------|--------------------|-------------|----------------------------------------|
| Three crossover speeds (Man AHL)               | -2.7 (0.3)         | -4.1 / -4.8 | Turns too late after sharp tops        |
| The same, faster and rescaled                  | -0.8 (0.1)         | -2.4 / -2.3 | Better, still worse than now           |
| Half size in a pullback                        | -1.7 (0.2)         | -1.3 / -3.7 | Every bear market starts as a pullback |
| The same, only above the 200-day average       | -0.4 (0.1)         | 0.0 / -1.6  | Still worse                            |
| Trend lengths from 10 to 160 days              | -0.2 (0.1)         | -1.1 / -2.6 | Slow lengths leave too late            |
| Each day’s move divided by its own swing (CFM) | -0.2 (0.0)         | 0.0 / -0.2  | No gain                                |
| Smaller size in stretched trends (Man AHL)     | -0.2 (0.0)         | +1.7 / +0.5 | Cannot tell                            |
| Smaller size in storms (Carver)                | -0.4 (0.1)         | +0.9 / -0.4 | Cannot tell                            |
| Floor under the swing (Carver)                 | 0.0 (0.0)          | -0.1 / -0.1 | No effect                              |
| Account-wide risk target, up and down          | -0.7 (0.1)         | +0.8 / +0.5 | Adds size just before crashes          |
| Account-wide risk limit, only down             | -0.1 (0.1)         | +0.8 / +0.7 | Cannot tell, **kept on file**          |
| Tighter brake for gold                         | +0.3 (0.1)         | -0.3 / -0.2 | To the examination                     |
| Average of nine settings for both halves       | +0.3 to +0.4 (0.1) | -0.1 / -0.4 | To the examination                     |

### The hidden examination

It was opened once, with 150 histories of three years in each of 28 kinds of market. A pass needed a gain of two errors against all three rivals.

| Form                            | Against all parts smaller | Against less Bitcoin only | Against less gold only | Result         |
|---------------------------------|---------------------------|---------------------------|------------------------|----------------|
| Average of nine settings        | +0.12 (0.10)              | -0.09 (0.11)              | -0.03 (0.03)           | **Not passed** |
| The same, with single jumps cut | +0.19 (0.11)              | -0.03 (0.12)              | +0.05 (0.05)           | **Not passed** |
| Tighter gold brake              | -0.04 (0.09)              | -0.20 (0.10)              | 0.00 (0.16)            | **Not passed** |

In 12 hostile markets built to break MINT, the average of nine settings also did no better than a smaller fused MINT.

### Trading costs

We measured the implementation shortfall on real one-minute Bitcoin prices, for about 510 orders a year. It is the difference between the price at the decision and the price achieved, with missed trades included.

| Part of the shortfall since 2020         | Points a year          |
|------------------------------------------|------------------------|
| Fees                                     | 0.27                   |
| Spread, assumed at 0.03%                 | 0.15                   |
| Waiting 5 minutes                        | 0.05                   |
| Waiting 60 minutes                       | 0.11, within the error |
| Missing one decision in ten              | 0.05                   |
| Own market impact, \$10,000 account      | under 0.01             |
| Own market impact, \$100 million account | 0.45                   |

- **Fewer orders save fees but lose more.** Wider no-trade zones, one-day waiting and trading to the edge of the zone all lost 0.1 to 1.4 points a year in made-up markets.

- **The price does not run away in the first hour.** After three days it is 0.35% further in the direction of the order. So send orders within the hour, and still send a missed one at the next decision.

- **At double costs** fused MINT loses 1.2 points a year. Full Trend loses 1.6.

### Idle money

- **Little money is idle.** On average 38% is in coins, 27% in the gold fund, 25% in T-bills and 10% behind crash orders. Less than 1% waits at the exchange without interest.

- **Moving exchange cash earlier** saves 0.03 to 0.05 points a year. This is confirmed, but it pays only above about \$160,000.

- **Gold contracts instead of the fund** would cost 0.2 to 0.5 points a year.

- **More money behind crash orders** adds only modelled income and deeper falls inside the day.

### Forecasts and learning

- **Chance of a severe loss:** professional tail methods state the size of rare losses better. They do not say when they come. Sizing by them gave no dependable gain.

- **Trend failure, learned on 427 markets:** the model senses that a large move is near, but not its direction. Beyond what fused MINT already uses, the link is 0.05. About 0.12 is needed for one point a year.

- **Unusually good moments:** none could be recognised. Betting more on them lost 0.2 to 3.2 points.

- **Five ways to detect a dying strategy** were compared. None clearly beat a plain rule on the depth of a fall.

- **A guard that shrinks MINT when its results weaken** did not pass. It lost 0.1 points a year in ten-year hidden markets. Those markets did not contain a truly dead MINT, so this question stays open.

## 4. Root causes

| Failure                                  | Why                                                                          | Deeper cause                                                            | What we tried next                                                 |
|------------------------------------------|------------------------------------------------------------------------------|-------------------------------------------------------------------------|--------------------------------------------------------------------|
| Crossovers lose                          | They leave late after sharp tops                                             | They are smoothed twice, and firms offset this with hundreds of markets | Faster speeds and the right scale repaired two thirds of the loss  |
| Pullbacks lose                           | Half size stays on as a bear market begins                                   | Nothing at the start separates a pullback from a bear market            | Only above the 200-day average. Still a loss                       |
| Account-wide risk target loses           | It grows in calm markets                                                     | Calm says nothing about the next crash                                  | Only cutting. It helps on real prices, not in made-up ones         |
| The risk limit helps only on real prices | On real prices, wild times paid less for the risk                            | We cannot tell a lasting feature from one decade of luck                | Faster, slower and higher limits gave the same split               |
| Gold brake fades in the examination      | It gains when gold falls and Bitcoin rises, and loses in the opposite market | It is a bet on which market weakens                                     | Averaging nine settings kept little                                |
| Forecasts do not pay                     | The signal is far smaller than the noise                                     | Too few separate trades, and price holds little that MINT does not use  | Learning from 427 markets. They count as only 5 to 9 separate ones |

**The common limit:** even if we knew which kind of market comes next, picking the best of the 13 methods would add only 0.4 to 0.5 points a year. The way we follow these two trends is close to its limit.

## 5. Findings that independent checks support

1.  **The three starting figures,** as sums of the past.

2.  **The cost table.** The reviewer checked 885 orders in 24 random months.

3.  **The saving from earlier transfers,** though tiny.

4.  **The warning table below.**

5.  **The refusals.** The reviewer rebuilt two of the methods with separate code, and both lost again. My first figure for the guard was too harsh, and the corrected one is used here.

### Warning table for fused MINT at full size

This assumes that MINT keeps earning at its planned rate, which is about half as good for the risk as its past.

| Sign                                         | What to do              | Chance within 3 years although all is well | Within 10 years |
|----------------------------------------------|-------------------------|--------------------------------------------|-----------------|
| Fall of 15%                                  | Nothing. This is normal | 48%                                        | 92%             |
| Fall of 20%, or 24 months without a new high | Look for causes         | 22%                                        | 70%             |
| Fall of 25%, or 36 months without a new high | Halve the size or stop  | 5%                                         | 34%             |
| Fall of 30%                                  | Stop                    | 1%                                         | 8%              |

A MINT that has truly stopped earning would reach the third line within three years in 41 to 57 of 100 cases. This table is a guide for reading paper results. It changes no rule.

### Account size

**A \$10,000 account could not place about two thirds of its Bitcoin orders** if the smallest order is \$100. These small orders are about a third of the traded money. We found this minimum for two large exchanges in search summaries only. Orders that merely reduce a contract may be exempt. Please check it with your own exchange before any real use.

## 6. Before and after

|                                    | Before: fused MINT | Best refinement: average of nine settings |
|------------------------------------|--------------------|-------------------------------------------|
| Historical, since October 2015     | 28.7 / 9.5         | 26.8 / 9.4                                |
| Historical, since January 2020     | 25.8 / 6.7         | 23.6 / 6.5                                |
| Simulated, hidden hard markets     | 10.6 / 10.4        | 10.1 / 9.5                                |
| Simulated, hidden ordinary markets | 14.0 / 9.1         | 13.4 / 8.2                                |
| Simulated, 12 hostile markets      | 0.4 / 18.7         | 0.4 / 14.4                                |

The refinement earns less on real prices for almost the same fall, so it is not adopted. In the hostile markets, one world with an extreme price squeeze makes most of the difference.

## 7. Return against fall

Each line is fused MINT at a smaller size, with the rest in T-bills.

| Size      | Historical since 2015 | Historical since 2020 | Simulated, hidden hard | Simulated, hidden ordinary |
|-----------|-----------------------|-----------------------|------------------------|----------------------------|
| 100%      | 28.7 / 9.5            | 25.8 / 6.7            | 10.6 / 9.8             | 14.0 / 9.1                 |
| 85%       | 24.4 / 8.1            | 22.2 / 5.7            | 9.4 / 8.2              | 12.3 / 7.6                 |
| 70%       | 20.2 / 6.7            | 18.5 / 4.7            | 8.2 / 6.6              | 10.6 / 6.2                 |
| 55%       | 16.1 / 5.3            | 15.0 / 3.7            | 7.0 / 5.0              | 8.9 / 4.7                  |
| 40%       | 12.1 / 3.9            | 11.5 / 2.7            | 5.8 / 3.5              | 7.3 / 3.3                  |
| About 10% | 4.4 / 1.0             | about 5 / under 1     | not run                | not run                    |

Simulated falls here are the middle of all histories together. The table in section 6 averages the kinds of market, so its first figure is 10.4.

## 8. Exact rules of the strongest candidate

**They are the ten rules in the tab “Strategic fusion”, section 8, without any change.** In short:

1.  Half of the account follows Bitcoin and half follows gold.

2.  Bitcoin is checked four times a day over 20, 25, 30, 35 and 40 days, which gives 20 small books.

3.  A book holds Bitcoin only while its change is above zero. Its size is 40% divided by the yearly swing.

4.  New positions start between half and full size, depending on the strength of the rise.

5.  The size is halved below the 200-day average, and halved again while the book is 15% under its high.

6.  Gold is held while its 50-day average is above its 200-day average. Its size is 12% divided by the yearly swing.

7.  Coins with a hedge collect funding, 10% of the account backs crash orders, and the rest is in T-bills.

## 9. The remaining gap

|                                     | Yearly return | Worst fall              | Kind of evidence                       |
|-------------------------------------|---------------|-------------------------|----------------------------------------|
| Ideal MINT                          | 30%           | 1%                      | Target                                 |
| Fused MINT, past                    | 25.8 to 28.7% | 6.7 to 9.5%             | Historical                             |
| Fused MINT, hidden markets          | 10.6 to 14.0% | 9 to 10% in three years | Simulated                              |
| Fused MINT, future                  | about 14%     | about 17% in five years | Projection with a wide range           |
| Fused MINT, live paper test         | none yet      | none yet                | Forward. It opened on 29 December 2026 |
| Fused MINT shrunk to a 1% past fall | 4.4 to 5.7%   | 1%                      | Historical                             |

**A fall of 20% within ten years is about an even chance, even if the plan holds.** The past falls of 6.7% and 9.5% are therefore not the worst to expect.

The gap has three causes:

- **Too few separate bets.** Large firms spread risk over hundreds of markets. MINT has two.

- **Too little skill per bet.** The best measured link with the next moves is about 0.02 to 0.05.

- **Sudden crashes** that nothing announces.

## 10. Recommended next actions

1.  **Leave fused MINT as it is** and let the live paper test run. Read it with the warning table.

2.  **Stop refining the same two trends on the same past.** What is left there is tenths of a point.

3.  **Answer decisions 1 to 3:** your country and exchanges, the account size, and the largest loss you accept from one failed company. They now also decide whether the small orders can be placed.

4.  **Put new work into separate incomes,** in the order given in the tab “Solving Ideal MINT”.

5.  **Test the guard against a truly dead MINT** only if you want protection against a lasting loss of the trend profit. It would cost return if nothing changes.

This study asks for no new decision. The fifth hidden bank is used up, so any new form needs new hidden markets.

## Where the work is

GitHub still refuses saving. All code, sources, results and the review are in the project files under institute, and on the list of work to save later.
