# MINT: every failed idea, re-examined

23 December 2026. Copy of the Claude Doc; charts are in the doc.

Most of MINT’s failed ideas were never properly answered. Of 338 past entries, 59 are truly ruled out and 204 were tested too weakly to say yes or no.

No rescued idea is ready to add to MINT. The +2.6 point big-winner result is real arithmetic but not proven skill. One new ability did hold up: MINT can measure its risk far more accurately. That makes it safer to run, not more profitable.

MINT’s running paper tests were not touched, and no market prices from July 2025 on were used.

## The +2.6 point result: inconclusive

The number reproduces at +2.63, but we can’t show that it comes from skill. The published table started in 2021. The same sizes exist from 2019, and over the full period they lose 0.4 points a year, with an error of 2.4.

*Chart: Big-winner sizing helped in only two of seven years (January 2019 to June 2025, historical simulation. Source: research/resurrect/inv1/out/inv1.json)*

- **Part of the gain was lower exposure.** The candidate held 18% less Bitcoin on average. Holding 18% less every day, with no intelligence, gives +1.06 of the +2.63.
- **The return was 20.3%, not 21.8%.** The 21.8% was 19.2% plus the 2.6 points at equal risk.
- **The drawdown did not improve.** Measured daily for 2021 to 2025, the worst fall was 10.8% against 10.6% for MINT. From 2019 it was 16.7% against 10.6%.
- **The lost 16% came from small bets in big rallies.** It bet only 0.68 and 0.78 of normal size on the September 2023 and February 2024 trades.
- **It doesn’t recognise winners well.** It scores .57 at telling good trades from bad ones, where .50 is a coin toss. Its highest-rated third of trades won 32%, less than the other two thirds.
- **One clue carries it.** Without the computing-power clue, the 2021 to 2025 gain becomes a loss of 0.6.
- **Luck can do this.** Randomly shuffled sizes did as well in 11% of tries for 2021 to 2025.

Keeping a fixed core position and adding a separate overlay kept 95% of the best months. It still earned 0.7 points less than the same average size without intelligence (error 1.6).

Confirming a true +2.6 on this account would take about 34 years. The published window had a 22% chance of showing it, so this failure doesn’t prove the idea is dead.

## Report 1: the resurrection matrix

The spreadsheet MINT\_resurrection\_matrix.xlsx has one row for each of the 338 entries, with all nine columns you asked for. The entries overlap and share the same price history, so they are not 338 independent experiments. New work in this audit bears on 105 of them; the rest were checked against their own result files.

*Chart: Six in ten past tests could not give an answer (Source: MINT\_resurrection\_matrix.xlsx, one row for each entry)*

An idea counts as rejected only if a useful gain falls outside its 90% range and the test had at least an even chance of seeing one. Of the 204 inconclusive entries, 49 lean towards no.

Points below mean percentage points a year at equal risk, with the error in brackets. “Chance” is the chance that the test would notice a useful gain. Every rescue used history that MINT had already studied unless the row says otherwise.

| Investigation | Original verdict | Verified root cause | Correction attempted | Synthetic result | Real-market result | Extra net profitability | Statistical power | Final verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Big-winner sizing | +2.6, not proven | Lower exposure, one clue, two good years | Equal-exposure twin, all years, size cap | Not simulated | 2019 to 2025: no gain | −0.4 (2.4) | 11% for +1 | Inconclusive |
| Core plus overlay | Not tested before | The score itself is weak | Core trend never cut | Not simulated | Keeps 95% of best months | −0.7 (1.6) | 15% for +1 | Inconclusive |
| Forecasting trade wins, net result, holding or waiting | Several failed | Links are close to zero | Nine new forecast targets on 17,299 trades | Not simulated | Best new link .017 (.014) | −0.4 to +0.6 | 30 to 63% for a small link | Inconclusive; win plus loss and net result rejected |
| Forecasting big losses | Predicts, no profit | Risky trades also hold the big wins | Added past return and volume to the comparison | Not simulated | Link .084 falls to .008 (.011) | −0.1 (.5) | Good | Predictive but not profitable |
| News direction and confidence | Failed | Few separate events; news is not a price forecast | News used for risk, open positions and staying out | Not simulated | Loss forecast 0.27% better (0.49) | Staying out: −6.6 to −9.6 in the Bitcoin book | 85% for strong links, 20% for weak | Inconclusive; staying out rejected |
| Volatility for profit | Predicts, no profit | Even a perfect forecast earns little | Faster forecast on nine other coins | Not simulated | Risk accuracy much better | −3.7 to −5.1 on those coins | 9 to 15% for +1 | Predictive but not profitable |
| Limited-risk options | Promising or no data | No free bid and ask quotes | Looked for complete trades within an hour | Not simulated | Found on 17 to 18% of days | Can’t be measured | None | Data deficiency |
| Buying dips | Promising | Profit shrank after 2018 | 189 unused shares from 1990 | Not simulated | Real before 2018, zero since | +0.4 (.5); since 2018 −0.6 (.9) | Good | Predictive but not profitable |
| Bigger bets on market-wide falls | New here | More risk at the same moment | Fixed rule, nine neighbours | Not simulated | All nine neighbours negative | −0.43 (.11) | Good | Genuinely rejected |
| False breakouts | Predicts, no profit | It mostly measures the size of the day’s move | Measured the most it could earn | Not simulated | Even the best third loses | At most 0.1% a trade | Good | Predictive but not profitable |
| 16 chart patterns | 0 of 16 passed | They look like ordinary price noise | Cited from today’s chart study, not rerun | Shapes as common in shuffled prices | −0.09% a trade after costs | None | 50% as a group | Rejected as a group; single patterns inconclusive |
| Funding, basis, carry | Profitable, then shrank | Competition and lower funding | Rebuilt; compared with T-bills | Not simulated | Reproduces, but already inside MINT | 0 extra | Good | Promising but unconfirmed |
| 27 income streams together | Not tested before | They fall in the same months as MINT | One fixed mix at 20% of risk | Not simulated | Sharpe .79 alone, .49 since 2018 | +1.0 (1.45) daily; −0.2 (1.3) weekly | 17% for +1 | Inconclusive |
| Self-learning | No gain | Clues too weak and too few markets | Eight learners against a frozen model | Helps only with strong, changing clues | −.005 link (.034) | None shown | Bitcoin alone: 13% at most | Inconclusive; too little data on Bitcoin and gold |
| Shadow clones | None rescued | Too little real evidence to learn from | New laboratory, four market generators | +1.34 (.08) with strong clues; −.14 with weak ones | No bets on Bitcoin, gold or 22 new markets | 0 | 11 to 36% for real-sized clues | Inconclusive |
| Cheaper orders | Small saving | Costs are already low | Repriced on MINT’s own 724 orders | Not simulated | 94% fill in 30 minutes | +0.01 to +0.09 (.05) | 100% | Real at most as a tiny saving; rejected as a route to +1 |

## Report 2: MINT against every corrected version

No version is proven better than today’s best MINT. That version is a trend rule on Bitcoin and gold plus a small funding income. It contains no forecasting intelligence, so it is also the “frozen version without intelligence” you asked for.

All rows cover January 2020 to 26 June 2025, after costs. This is simulated history, and MINT was designed on much of it, so its own figures flatter it.

| Version | Return a year | Extra points at equal risk (error) | Sharpe | Worst daily fall | Average of worst 1% of days | Turnover a year | Best Bitcoin months kept |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Original MINT | 16.2% | −10.4 (4.3) | 0.97 | 23.2% | −3.5% | 5.8x | 84% |
| Hybrid MINT, learning | 23.1% | −3.8 (1.5) | 1.46 | 13.7% | −2.8% | 14.2x | 98% |
| Hybrid MINT, frozen | 22.5% | −4.4 (2.1) | 1.41 | 13.3% | −2.9% | 16.6x | 101% |
| **Best MINT today** | **25.7%** |  | **1.73** | **10.6%** | **−2.6%** | **9.0x** | **100%** |
| Trend rule only, no funding income | 24.9% | −0.6 (0.1) | 1.69 | 10.8% | −2.6% | 9.0x | 99% |
| Big-winner sizing | 25.5% | +0.4 (2.4) | 1.76 | 10.8% | −2.9% | 9.5x | 89% |
| Big-winner sizing, size cap kept | 25.0% | +0.9 (2.3) | 1.80 | 10.4% | −2.7% | 9.5x | 91% |
| Same average size, no intelligence | 26.3% | +0.5 (0.5) | 1.77 | 10.1% | −2.6% | 7.6x | 97% |
| Core plus overlay | 28.3% | −0.4 (0.9) | 1.70 | 12.9% | −3.1% | 9.7x | 95% |
| Best MINT plus 27 income streams | 22.8% | +0.3 (2.3) | 1.76 | 11.3% | −2.4% | Not measured | 104% |
| Buy and hold, half Bitcoin half gold | 45.1% | −5.8 (4.4) | 1.31 | 49.9% | −6.3% | 0 | 86% |
| Buy and hold Bitcoin | 63.5% | −8.6 (4.2) | 1.10 | 76.6% | −12.3% | 0 | 85% |

Compare the “equal risk” column, not the raw return. Core plus overlay earns 28.3% only because it takes more risk. The original and hybrid rows also pay higher funding costs, which explains part of their gap.

**Market conditions.** Yearly pace of return, by calendar quarter sorted by what Bitcoin did in it:

| Version | 9 rising quarters | 7 falling quarters | 6 sideways quarters |
| --- | --- | --- | --- |
| Original MINT | 56% | −24% | 5% |
| Best MINT today | 61% | −4% | 0% |
| Big-winner sizing | 54% | 1% | 5% |
| Core plus overlay | 65% | −3% | 1% |
| Buy and hold, half and half | 115% | −34% | 24% |

**Confidence calibration.** The best MINT makes no confidence claims. The big-winner score is not calibrated: its thirds won 41%, 42% and 32% of trades, from lowest score to highest.

**Out-of-sample evidence.** No version has any yet. The 2012 to 2018 test of the big-winner sizes is not valid, because 68% of those trades lie outside the range the model learned from.

## Report 3: what MINT actually learned

**Real forecasting improvements**

- Risk can be measured much faster. The monthly miss against target risk fell from .192 to .083 on nine coins the model was not fitted on. It still passes after correcting for all 20 tests in this audit (corrected p .002). A plain average of the last three days of hourly moves does almost as well (.087).
- Loss limits work better when they use past losses instead of a bell curve. Bitcoin broke the 99% limit 17 times, close to the 18.5 expected, instead of 31.

**Real historical profit improvements**

- The best MINT beats the original by 10.4 points a year at equal risk (error 4.3). That came from simpler trend rules, risk control and spreading trades, not from prediction.
- Dip buying in single shares made money before 2018 and nothing extra since.

**Potentially useful but unconfirmed**

- The 27 income streams together: Sharpe .79 since 2006 and .49 since 2018. This misses the corrected mark (p .09) and has higher costs in practice than we charged.
- Coins leaving exchanges, the gap between forecasts and betting odds before US releases, and one-day option prices.
- Selling gold volatility, which needs real option quotes.

**Operational improvements**

- Patient orders save 0.01 to 0.09 points a year.

**Corrected research mistakes**

- Several ideas were marked as failed or refuted when the test was broken, too weak or short of data. Examples are news bursts, exchange flows and the combined clone.
- Trend was once called “not general” because of its hit rate. Trend wins only about 4 trades in 10 and earns from the size of its wins.

**Shown only in simulation**

- A cautious clone finds strong planted clues in worlds it never saw (+1.34 points a year, error .08). With clues as weak as real ones it loses 0.14.

**Still blocked**

- Limited-risk options, for lack of free bid and ask quotes.
- Bitcoin-only and gold-only learning, for lack of independent evidence.
- The true cause of most price moves, which can’t be observed.

**Credibly ruled out, as tested**

- Betting more when many shares fall together.
- Staying out of Bitcoin on contradictory news.
- News volume and event flags as volatility clues.
- Copying a model learned on some futures to others, or to gold.
- The 16 chart patterns traded as a group.
- A fast one-month trend rule across 27 markets.
- Better sorting of good dips from bad ones.

## Report 4: Ideal MINT progress

MINT is strongest at protecting capital and measuring risk. It still has no proven skill at predicting direction, picking winners or learning.

| Area | Best evidence today | Status |
| --- | --- | --- |
| Capital preservation | Worst daily fall 10.6% since 2020, against 23.2% for the original; 16% since 2015 | Good in history |
| Durable profitability | About 25% a year since 2015, but 3% a year in Bitcoin bear markets and in high inflation | Good in history, unproven forward |
| Directional intelligence | Best new Bitcoin clue right 50.0% of the time; always guessing “up” is right 53.0% | None shown |
| Magnitude prediction | Risk miss cut from .192 to .083 on nine coins | Proven for risk, not for profit |
| Opportunity identification | Extra link with winning trades .013 (error .013) | None shown |
| Confidence calibration | Loss limits broken 17 times against 18.5 expected; trade confidence not calibrated | Good for losses, poor for trades |
| Big-winner retention | Best MINT is the benchmark; core plus overlay keeps 95%, big-winner sizing 89% | Any skipping costs winners |
| Self-learning | Learning minus frozen −.005 (error .034) | None shown |
| Non-directional income | Funding pays about 2.3% a year against 4.2% on T-bills | Weak now |
| Execution quality | 94% of patient orders fill in 30 minutes; worth at most 0.09 points a year | Close to its limit |
| Independent validation | No idea has finished a forward test | Waiting on new market days |

## Report 5: what to do next

More searching through the same Bitcoin and gold history is not justified. Those tests can’t see the small gains that are left. New evidence can only come from more independent markets or from new days.

| Rank | Opportunity | Possible value | Evidence | Data | Chance of proof | Difficulty | Helps Ideal MINT with |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Leave the running paper tests alone: best MINT, fund dips, patient orders, one-day option prices | Confirms or ends four leads | Mixed | Arriving daily | Best available | Easy | Validation |
| 2 | Use the faster risk measure and past-loss limits in MINT’s risk reports | Safer, no extra return | Strong | Available | High | Easy | Capital preservation |
| 3 | Test clues that differ by market on 20 or more independent markets | +1 to +2 if a link of .05 exists | Weak | Partly available | Low to medium | Medium | Direction, learning |
| 4 | One fixed test of next-day news tone on silver, gold miners and gold before 2017 | Unknown | One uncounted link of .068 | Partly available | Low | Easy | News intelligence |
| 5 | Save free option quotes each day from now on | Unknown | Blocked today | Must be collected | Unknown until a year is saved | Medium | Income |
| 6 | Log the frozen big-winner sizes, with the size cap kept | Up to +2.6 if real | Inconclusive | Arriving daily | 11% a year | Easy | Big winners |

**Can be done now:** 2 and 4, on paper. The faster measure would be for reports only, because using it to size trades cost 3.7 to 5.1 points a year on the nine coins.

**Needs new information:** 3 and 5.

**Needs unseen market days:** 1 and 6.

**Stop working on:** sizing Bitcoin by forecast volatility, chart patterns as a group, transferred futures models, sorting good dips from bad, and news as a reason to stay out.

My recommendation is to approve item 2 for reports only and let item 1 run.

## Why so many tests gave no answer

Most profit tests could not see a gain of 1 to 3 points a year. This is the chance of noticing a true gain with ten years of Bitcoin history:

| Kind of change | +0.5 | +1 | +2 | +3 | +5 | +10 |
| --- | --- | --- | --- | --- | --- | --- |
| Trade size up or down 25% | 15% | 35% | 80% | 98% | 100% | 100% |
| Trade size up or down 50% | 9% | 15% | 33% | 56% | 91% | 100% |
| Skipping one trade in five | 8% | 11% | 22% | 37% | 71% | 100% |
| New income at 20% of risk | 12% | 23% | 57% | 87% | 100% | 100% |
| Better fill prices | 98% | 100% | 100% | 100% | 100% | 100% |

The independent review found slightly larger errors, so these chances are a little generous. They also fall sharply when many ideas are tried. The best of 20 useless size changes shows +2.2 points in 2021 to 2025, by luck alone.

Ten years of Bitcoin hold about 160 trend trades, but money is so concentrated that they count as about 21.

**How much skill would pay**

| Skill | Impossible perfect skill | Needed for +1 point a year |
| --- | --- | --- |
| Bitcoin direction, five days ahead | +72 points | Link of about .105 |
| Size of the next move | None | No level is enough |
| Skipping losing trades | +8.8 points | Score of about .70, where .50 is a coin toss |
| Spotting big winners | +5.6 points | Score of about .74 |
| Waiting for a better price | +3.6 points | Link of about .25 |
| A new income stream | Not applicable | Sharpe of .75 or more |

Being right more often is not the goal. A filter right on 55% of trades that misses the top tenth loses 19 points a year. One right on 45% that keeps them gains 2.2.

## Shadow Clone V3

The new laboratory shows how much evidence MINT needs before it can learn. Four different market generators were built and compared with real Bitcoin, gold and 19 futures. The clones then sat an exam on 1,000 worlds from generators they had not trained on.

- The best clone found 41% of useful clues and used 3.4% of useless ones. It noticed a dying clue after about 45 weeks and kept 96% of big winners.
- On real data it placed no bets on Bitcoin, gold or 22 new markets. No clue was strong enough.
- To find a clue, its link times the square root of (52 × years × independent markets) must reach about 4. Ten years of Bitcoin alone needs a link near .18. Twenty independent markets need about .04.

The generators are not perfect copies. They matched 39 to 46 of 54 real-market facts before 2021 and 29 to 37 after it, and most are too wild for today’s calmer Bitcoin.

## What the independent review changed

Two Devil’s Advocates rebuilt the main results with their own code. Every headline number reproduced, but several explanations did not survive:

- **Verdicts.** Only 53 of the 90 ideas first marked “rejected” met our own rule. One rule now applies to every entry, with one yardstick per unit, which leaves 59.
- **Income mix.** The +1.0 gain shrinks to +0.2 at full costs and turns negative when measured weekly.
- **Share dips.** The first +1.8 compared different risk levels. At equal risk it is +0.4.
- **Big-loss forecast.** It turned out to be a known effect: a jump on high volume is followed by wider swings.
- **Big-winner sizing.** The candidate broke MINT’s size cap on 241 of 1,539 days, up to 1.53 against a limit of 0.85. The 2012 to 2018 test also started each new size a day late. Both are fixed, and the verdict is unchanged.
- **Changes to MINT.** Our first reading was that they tend to do harm. The fair reading is that there is no sign they help.

## Limits

- Twenty new tests were counted. After correcting for all of them, two pass: the faster risk measure and share dips against holding, and the dips have earned nothing extra since 2018.
- The root causes in the matrix are judgements. The reported numbers were checked against the result files.
- Eight entries quote live MINT results from late 2026 that earlier reports had already published. Downloaded Yahoo files also carried one current quote each in their header, which was not used.
- The reviewers had seen some of our results before their own runs, so they were not fully independent.
- The big-winner rules were saved less than a minute before their results, so the saved history can’t prove which came first.
- No clue could be tested on truly unseen data, except the parts run on other markets.

## Files

- MINT\_resurrection\_matrix.xlsx: all 338 entries, with a second sheet holding the full inventory.
- Rules, code, team reports and both reviews: folder research/resurrect on branch claude/project-thread-1h8l8y.
