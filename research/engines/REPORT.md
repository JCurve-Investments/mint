# Two engines: Bitcoin and gold across many kinds of market

30 December 2026. Research only. No paper portfolio and no rule was
changed.

**Result: none of the 12 changes we tested is a confirmed improvement.
The two halves of fused MINT remain our strongest engines for Bitcoin
and for gold.** The limit is not the number of strategies. It is that we
cannot tell in advance which direction the market will take.

The simple picture is in the [Two engines
dashboard](https://claude.ai/artifact/CfBaPFzvof8sGYKtkr4tNc). It shows
where each engine wins, loses and should stay out.

**How to read the figures.** “25.3 / 7.1” means a return of 25.3% a year
with a worst fall of 7.1%. Four kinds of evidence are kept apart: real
past, made-up markets, plan for the future, and live paper results.

## 1. The market possibility mindmap

The drawing is in the tab "Two engines" of The Road to Ideal MINT.

These parts give 3,981,312 possible Bitcoin markets and 995,328 possible
gold markets. A program chose the combinations. Every pair of values was
covered, and about 99% of all groups of three. This is wide coverage,
not complete coverage.

Each engine had its own market generator, its own strategies, its own
learner and its own simulated \$10,000 account. In total we used 5,140
Bitcoin and 5,040 gold histories for training and development.

## 2. How often do these conditions happen?

We sorted 51,396 real quarters from 421 markets, Bitcoin and gold among
them.

|                      | Falling | Sideways | Rising | Calm | Normal | Wild | With jumps |
|----------------------|---------|----------|--------|------|--------|------|------------|
| Bitcoin, 35 quarters | 23%     | 31%      | 46%    | 23%  | 63%    | 14%  | 31%        |
| Gold, 94 quarters    | 12%     | 51%      | 37%    | 20%  | 70%    | 10%  | 11%        |
| All 421 markets      | 17%     | 51%      | 32%    | 28%  | 61%    | 11%  | 15%        |

**Limits of these estimates:**

- Bitcoin’s history is too short. With our fine grid of 972 boxes,
  almost every quarter lands in a new box. Most of those boxes were seen
  in other markets.

- Failures of an exchange, and shocks that have never happened, have no
  known probability. We assumed them.

- Over 421 markets, the direction of one quarter told us nothing useful
  about the next. The error is 2 to 3 points.

- Calm and wild tend to last. After a calm quarter, 62% are calm again,
  against 28% normally.

## 3. Results in each condition

These are made-up markets from our training set. Figures are average
pace in log points a year, after costs. They compare methods with each
other and do not forecast profit. “Best” was seen only afterwards.

### Bitcoin engine

| Condition        | Present engine | Hold  | Slow trend | Breakout | Short trend | Best method          |
|------------------|----------------|-------|------------|----------|-------------|----------------------|
| Rising           | 21.9           | 37.6  | 29.9       | 23.5     | -3.0        | Hold                 |
| Falling          | 0.6            | -33.4 | -1.9       | -2.2     | 12.4        | Short trend          |
| Sideways         | 2.5            | 1.2   | 0.7        | 1.2      | -2.1        | Crash orders, 4.3    |
| Mixed            | 13.2           | 14.9  | 12.7       | 15.6     | 0.6         | Fast trend, 16.4     |
| Moves last days  | 11.6           | 10.8  | 14.9       | 10.8     | 1.8         | Slow trend           |
| Moves last weeks | 16.5           | 18.9  | 17.3       | 19.1     | 0.7         | Fast trend, 19.8     |
| Moves last years | 5.3            | 0.3   | 6.5        | 3.5      | -0.4        | Slow trend           |
| Calm             | 5.1            | -4.7  | 4.6        | 4.6      | 4.1         | Trend both ways, 6.9 |
| Wild             | 12.0           | 15.6  | 14.8       | 13.3     | -0.6        | Hold                 |
| Up and down      | -0.5           | 6.2   | 2.9        | -7.0     | -4.7        | Range trade, 8.1     |
| False trends     | 5.5            | 2.1   | 5.3        | 5.1      | 0.1         | Present engine       |
| Reversing trends | 5.8            | 3.3   | 5.3        | 4.8      | -1.0        | Present engine       |

### Gold engine

| Condition        | Present engine | Hold  | Slow trend | Breakout | Short trend | Best method          |
|------------------|----------------|-------|------------|----------|-------------|----------------------|
| Rising           | 6.7            | 6.5   | 6.1        | 5.2      | -1.8        | Present engine       |
| Falling          | -0.7           | -15.4 | -0.5       | -0.8     | 9.0         | Short trend          |
| Sideways         | 0.7            | -2.4  | 0.8        | 0.8      | -0.9        | T-bills, 2.3         |
| Mixed            | 2.9            | 1.7   | 2.8        | 3.4      | -0.8        | Breakout             |
| Moves last days  | 3.4            | -4.5  | 3.5        | 3.4      | 3.2         | Trend both ways, 4.7 |
| Moves last weeks | 2.0            | -2.4  | 2.0        | 2.4      | 0.2         | Breakout             |
| Moves last years | 2.3            | -1.4  | 1.9        | 0.7      | 1.8         | T-bills, 2.3         |
| Calm             | 1.0            | -4.8  | 1.1        | 1.1      | 1.1         | T-bills, 2.3         |
| Wild             | 3.6            | -0.8  | 3.4        | 2.8      | 3.1         | Trend both ways, 4.5 |
| Up and down      | 0.9            | -2.0  | -0.3       | -2.3     | -0.3        | Range trade, 2.4     |
| False trends     | -0.2           | -3.5  | 0.0        | 0.4      | -0.9        | T-bills, 2.3         |
| Reversing trends | 2.2            | -0.6  | 1.9        | 1.5      | -1.3        | T-bills, 2.3         |

T-bills paid about 2.3 in these markets. Where T-bills are best, staying
out is right. That protects capital, but we do not count it as trading
success.

### The same question on real quarters

| Pace of the present engine | Falling | Sideways | Rising |
|----------------------------|---------|----------|--------|
| Bitcoin                    | -16     | -7       | +93    |
| Gold                       | -3      | +1       | +18    |

**Who pays for the profit?** We found a clear payer for only three
sources: funding is paid by contract by borrowed buyers, crash orders
are paid by traders who are forced to sell, and T-bills are paid by the
US government. Trend profit has no such named payer, so it can fade.

## 4. Can MINT know which strategy to use?

This was the hardest question in your brief. We compared three designs
in made-up markets. The figure is the gain a year over the present
engine, held at the same typical fall.

| Design                                    | Bitcoin | Gold    |
|-------------------------------------------|---------|---------|
| Perfect knowledge of the hidden direction | +36     | +12     |
| The same, told 5 days late                | +20     | +6      |
| The same, told 20 days late               | +8      | +3.5    |
| The same, told 60 days late               | +3.6    | +2.2    |
| Realistic selector, in training markets   | +8.0    | +1.7    |
| Best fixed mix of strategies              | about 0 | about 0 |

These markets are weighted equally. Real markets may differ, and nobody
has perfect knowledge. It is also not a ceiling, because another set of
strategies could do better.

**The selector failed its real test.** A selector learned on made-up
markets lost about 8 points a year (error 3.4) against the present
engine on real Bitcoin. On real gold it lost about 1 point (error 0.3).
Our made-up markets contain phases that a computer can learn to spot.
Real markets show far less of this.

| What can be known beforehand in real markets | Skill, from 0 to 1 |
|----------------------------------------------|--------------------|
| How much prices will swing next quarter      | 0.17               |
| Direction, jumps, or a change in the swing   | 0.02               |
| Kind of path                                 | 0.01               |
| Whether a move speeds up or slows down       | 0.00               |

**The cost of a wrong call.** A chooser must get the quarter’s direction
right about 63% of the time for Bitcoin and 62% for gold just to equal
the present engine. Always guessing the commonest direction is right 46%
and 51% of the time. Turns are also confirmed late. For Bitcoin’s 50%
turns it took 2.3 months in the middle case, and for gold’s 20% turns it
took 8 months.

**So MINT stays uncertain and sizes its risk.** It already does this by
holding less when prices swing more, when they are below the long
average, and after a loss.

## 5. Hidden and hostile markets

A separate builder made 56 new kinds of market that we did not see
beforehand. The Bitcoin selector was then repaired and run again on
fresh histories of the same kinds, so its figures are a correction, not
a sealed exam.

| Present engine, ten-year histories | Return a year | Typical worst fall | Bad fall, 1 in 10 | Losing years |
|------------------------------------|---------------|--------------------|-------------------|--------------|
| Bitcoin, hard markets              | 14.1%         | 19.0%              | 27.2%             | 41%          |
| Bitcoin, ordinary markets          | 22.4%         | 18.3%              | 22.3%             | 24%          |
| Gold, hard markets                 | 2.3%          | 12.3%              | 18.1%             | 44%          |
| Gold, ordinary markets             | 4.0%          | 11.3%              | 16.3%             | 37%          |

A hostile builder then designed 8 worlds against each engine. Bitcoin earned clearly less than T-bills in 6 of them and gold in all 8. Holding half the size was better in all 16. The worst for Bitcoin were a failing stablecoin (a loss of about 12% a year), years with no trend, and a price pinned in place (losses of about 8% a year each).

**Bitcoin has a wide margin for error and gold a thin one.** It takes
about 6 extra false rises of 20% a year to remove Bitcoin’s gain over
T-bills. About one really happened each year. For gold, half to one
extra false rise of 10% a year is enough, and about one every three
years really happened.

## 6. Did each improvement survive?

Points a year against the present engine at a size with the same risk.
The error is in brackets.

| Change                                            | Hard markets | Ordinary markets | Real past  | Survived?   |
|---------------------------------------------------|--------------|------------------|------------|-------------|
| Bitcoin: learned selector, repaired               | +2.1 (0.9)   | -8.1 (2.7)       | -7.8 (3.4) | No          |
| Bitcoin: add a quarter of steady holding          | -4.2 (0.8)   | -4.2 (1.6)       | -0.4 (2.0) | No          |
| Bitcoin: mix three trend methods                  | -0.8 (0.2)   | -0.1 (0.7)       | -0.9 (1.9) | No          |
| Bitcoin: breakout instead                         | +0.3 (0.6)   | +0.9 (0.8)       | -0.1 (2.8) | Cannot tell |
| Bitcoin: size by the larger of two swings         | -0.4 (0.1)   | -0.6 (0.5)       | -2.4 (1.4) | No          |
| Bitcoin: half size after 90 days without progress | -0.7 (0.1)   | +0.1 (0.3)       | +1.5 (1.6) | No          |
| Gold: learned selector                            | 0.0 (0.1)    | -0.8 (0.1)       | -1.0 (0.3) | No          |
| Gold: add half steady holding                     | -0.4 (0.3)   | +0.3 (0.2)       | +0.3 (0.7) | Cannot tell |
| Gold: mix three trend methods                     | +0.5 (0.2)   | +0.1 (0.1)       | -0.5 (0.5) | No          |
| Gold: breakout instead                            | +1.1 (0.4)   | -0.3 (0.1)       | -1.8 (1.2) | No          |
| Gold: size by the larger of two swings            | 0.0 (0.0)    | +0.1 (0.1)       | +0.2 (0.4) | Cannot tell |
| Gold: five pairs of averages                      | -0.1 (0.1)   | +0.4 (0.3)       | -0.6 (0.4) | No          |

For the two sizing changes, the 90-day change and the five pairs, “hard
markets” means the hostile set.

**Independently checked.** A reviewer who built none of this confirmed
the main results and found one real fault: the Bitcoin selector saw each
day’s funding too early. We repaired it, and part of its earlier gain
disappeared. The reviewer also showed that our gold settings are lucky
ones. Gold earned 7.6% a year since 2015 on our settings and about 6.3%
on the middle of the nearby settings. Please plan with about 6%.

## 7. Root causes of what remains unsolved

| Weakness                  | Why?                                         | Deeper why?                                                   | Kind of limit                                      | What it would take                             |
|---------------------------|----------------------------------------------|---------------------------------------------------------------|----------------------------------------------------|------------------------------------------------|
| No trend for years        | Moves end within one to four weeks           | The engine needs a move to last longer than its 20 to 40 days | Design, and it is the price of catching long moves | A separate income that needs no trend          |
| False breakouts           | The engine buys and must sell lower          | A false rise looks the same as a true one at the start        | Missing information                                | New information from outside the price         |
| Crash out of a calm rise  | The position is largest when prices are calm | Calm says nothing about the day of a crash                    | Unavoidable uncertainty                            | A smaller size, or insurance bought in advance |
| Failed exchange or outage | Nothing can be sold                          | The money sits with one company                               | Operation                                          | Less money at each company, decision 3         |
| Gold’s slow losses        | One switch turns months late                 | The pay for gold’s risk is small, about 5 points over T-bills | A small reward                                     | A smaller size                                 |
| Choosing a strategy       | The selector learned our made-up phases      | Real direction shows almost no pattern beforehand             | Missing information                                | A clue with real skill, not more strategies    |

## 8. The strongest engines, exact rules

### Bitcoin engine

1.  Look at the price four times a day, at 00:00, 06:00, 12:00 and 18:00
    UTC, over 20, 25, 30, 35 and 40 days. This gives 20 small books.

2.  A book holds Bitcoin only if its change is above zero. Otherwise it
    is in T-bills.

3.  The size is 40% divided by the yearly price swing. The swing gives
    recent days more weight, with a half-life of 20 days.

4.  A new position starts between half and full size, depending on the
    strength of the rise.

5.  Halve the size below the 200-day average. Halve it again while the
    book is 15% or more under its own high.

6.  A book never holds more than 85%. It adjusts only when it is off by
    more than 20 points, or when a rule above changes.

### Gold engine

1.  Hold gold while its 50-day average is above its 200-day average.
    These are calendar days, about 35 and 138 trading days.

2.  The size is 12% divided by the yearly price swing.

3.  Halve the size while the engine is 15% or more under its own high.

4.  Otherwise hold T-bills.

The Bitcoin hedge that collects funding and the crash orders of full
MINT are counted only once, in the combined account. They are not part
of these two engines.

## 9. The combined result

| Real past, after costs, before tax        | Since October 2015 | Since January 2020 | \$10,000 from January 2020 to June 2025 |
|-------------------------------------------|--------------------|--------------------|-----------------------------------------|
| Bitcoin engine                            | 49.6 / 18.6        | 38.6 / 18.6        | about \$60,000                          |
| Gold engine                               | 7.6 / 14.3         | 11.7 / 14.3        | about \$18,000                          |
| Half in each                              | 27.9 / 9.5         | 25.3 / 7.1         | about \$34,000                          |
| Fused MINT, with funding and crash orders | 28.7 / 9.5         | 25.8 / 6.7         | not run here                            |

- **Within the day, falls were deeper.** They were about 21% to 23% for
  the Bitcoin engine and 11% for the two together since 2015.

- **Losing years of the pair:** 2018 (-2.1%) and 2022 (-1.3%). All other
  full years from 2016 to 2024 were positive.

- **Quality of the return since 2020:** the Sharpe ratio was 1.70 and
  the Sortino ratio 2.77. The longest wait for a new high was about 10
  months.

- **Do they fail together?** In 6 of 39 quarters both lost. Bitcoin lost
  in 19 and gold in 11. Their quarterly link was slightly negative, but
  they can still fall together in a crash.

- **Sharing the money:** half and half stays reasonable. More Bitcoin
  raises both the return and the fall. Less than about 40% Bitcoin did
  not make the past fall smaller.

**The past fall of 9.5% is not the worst to expect.** When we shuffled
the same past in blocks, 9 in 10 versions fell further.

## 10. Return against fall

| Real past, share of Bitcoin | Since 2015  | Since 2020  |
|-----------------------------|-------------|-------------|
| 75%                         | 38.6 / 14.1 | 32.1 / 11.0 |
| 60%                         | 32.1 / 11.4 | 28.0 / 7.4  |
| 50%                         | 27.9 / 9.5  | 25.3 / 7.1  |
| 40%                         | 23.7 / 7.7  | 22.6 / 7.1  |
| 25%                         | 17.5 / 8.0  | 18.5 / 8.0  |

| Made-up hidden markets, half in each | Return | Typical fall | Bad fall, 1 in 20 | Losing years |
|--------------------------------------|--------|--------------|-------------------|--------------|
| Ordinary                             | 13.9%  | 10.0%        | 14.5%             | 17%          |
| Hard                                 | 8.8%   | 11.0%        | 19.0%             | 33%          |
| Hostile                              | -2.7%  | 20.2%        | 38.2%             | 65%          |

| Plan for the future                | Return        | Fall                             |
|------------------------------------|---------------|----------------------------------|
| Fused MINT at full size, unchanged | about 14%     | 15% to 17% typical in five years |
| Live paper test                    | no result yet | it opened on 29 December 2026    |

## 11. The gap to Ideal MINT

| Goal                                | Target   | Where we stand                         | Why the gap remains                  |
|-------------------------------------|----------|----------------------------------------|--------------------------------------|
| Return a year                       | 30%      | 25.8% to 28.7% past, about 14% planned | Two markets and little skill per bet |
| Worst fall                          | 1%       | 6.7% to 9.5% past, 15% to 17% planned  | Crashes come without warning         |
| Return at a 1% past fall            | 30%      | 4.4% to 5.7%                           | The same two reasons                 |
| Profit every year                   | Yes      | 2 losing years in 9                    | Years with few long trends           |
| Forecasting skill                   | Reliable | Swing only, not direction              | Missing information                  |
| Learning that beats the fixed rules | Yes      | Not reached, it lost on real prices    | It learned our simulator             |

## 12. Roadmap, most important first

1.  **Leave both engines as they are** and let the live paper test
    gather new days.

2.  **Answer decisions 1 to 3:** country and exchanges, account size,
    and the largest loss you accept from one failed company. They
    address the one danger we can really reduce.

3.  **Put new work into separate incomes with a clear payer,** in the
    order given in the tab “Solving Ideal MINT”.

4.  **Look for new information from outside the price** before testing
    any further strategy or selector.

5.  **Judge every learner on real markets first.** Success in made-up
    markets misled us again.

This study asks for no new decision. Its hidden markets are now used up,
so any new form needs new ones.

## Where the work is

GitHub still refuses saving. All code, results and the review are in the
project files under engines, and on the list of work to save later.
