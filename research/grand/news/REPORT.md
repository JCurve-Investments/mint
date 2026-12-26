# News: where the step from headline to profit breaks
Paper research on headlines from Oct 2019 to 1 Feb 2025; no price after June 2025 was read. Rules were fixed first (PLAN.md, one amendment). Every number is in results.json. "±" is one standard error.

## Answer
**The main break is too little information.** An ordinary headline, even one that three or more sources carry, moves Bitcoin no more than a random moment does. The rare news that does move it has mostly done so before a headline exists. Neither a better reader nor a faster scan of the same headlines repairs that.

## Clock
The known fault is confirmed, but it is not always 3.5 hours. Stamps are Tehran local time: 3.5 hours ahead, and **4.5 hours ahead in the Iranian summers of 2020, 2021 and 2022**. The evidence is clear for 2022 (inflation headlines come an hour later) and thinner for 2020 and 2021. I found the same offset wherever a source could be checked against a known event, but small sources could not be checked one by one. Blockworks had one impossible stamp and was dropped.

## Three tests
| Test | Result | Reading |
|---|---|---|
| N1. Bitcoin moves more in the 2 hours before a big story than in the 2 hours after (1,090 stories) | Extra movement 21% before, 5% after; gap 16 ± 17 points, p .17 | Cannot tell |
| N2. Coin moves with news continue more than equal moves without (592 events, untouched coins, 24 h) | +0.43% ± 0.40, p .14; 72 h: +0.04% ± 0.54 | Cannot tell |
| N3. Bitcoin moves with a confirmed story continue more (336 events, 24 h) | −0.24% ± 0.21, p .88 | No |

These p values are before the Holm correction; none would pass even alone.

## The leak map (Bitcoin, big stories)
Share of the move from −2 h to +24 h that is done:

| | at stamp | +1 min | +5 | +15 | +60 |
|---|---|---|---|---|---|
| Big stories | 7.6% | 7.8% | 8.0% | 9.1% | 13.0% |
| Matched random times | 8.8% | 8.9% | 9.2% | 10.0% | 13.9% |
| Time alone | 7.7% | 7.8% | 8.0% | 8.7% | 11.5% |

First reports, repeats and price talk look the same. In the first hour 9.5% of big stories beat all 20 of their own random times; random moments do so 7.9% of the time. So roughly 2 in 100 big stories visibly move Bitcoin.

**News that does matter: 47 US inflation releases.** The average first-hour move is 1.6%, against 0.5% at random times. Of that move, 46% is done in 1 minute, 59% in 5 and 74% in 15. The first headline giving the result comes after about 8 minutes (median), and where it came within the hour 61% was already done.

## The four suspects
- **Too little information: the main break.** The extra movement a story leaves from 10 to 60 minutes is about 0.11%, at most 0.20%.
- **Costs: the second break.** A round trip costs 0.20%, so even a perfect reader of the average story earns nothing in that hour.
- **Late publication: real for scheduled releases, unproven for ordinary stories.**
- **No record of what was expected: not tested.** We hold no history of forecasts.

## The perfect reader
Knowing the sign of Bitcoin's next move would pay well, but equally well at any random minute, so it isn't news skill. Accuracy needed to break even:

| Hold | News (entry 0 to 60 min) | Random times | Left after costs if always right |
|---|---|---|---|
| 1 h | 73 to 75% | 74 to 75% | 0.21 to 0.23% |
| 4 h | 61 to 62% | 62% | 0.64 to 0.68% |
| 24 h | 55% | 55% | 1.66 to 1.69% |

Waiting an hour costs such a reader almost nothing. For the part that news itself adds in the first hour, no accuracy is enough at any delay on the best estimate; at the top of the range a reader entering at 10 minutes needs 99%. Over 24 hours the range is too wide to say. After inflation releases about 0.68% of extra movement is left from 10 to 60 minutes, so a reader needs about 65%. With 12 releases a year, being right 75% of the time would earn about 1.7% a year before risk.

## The coin lead
The sign was the same in both halves: all 1,737 events give +0.28% ± 0.20 at 24 hours. It is not usable. After 0.30% costs the untouched half keeps +0.21% ± 0.34 and the other half loses 0.07%. A regression on the other half shows nothing (−0.07%), and the gap was negative in 2023. Settling a 0.3% effect needs about 4,500 events; 2024 gave 711.

## Risk tool
Adding news to a next-day volatility model made it 0.9% ± 0.6 worse. No use.

## Constraint and the design that avoids it
By the time something is a headline, it is either not news to the price or already in it. A design that avoids this would not read headlines. It would go to the original source at a known release time, compare the number with a forecast saved beforehand, and act within about a minute. MINT's 5-minute scan and 8-minute delay rule that out today, and the gain is small. My advice is to stop looking for direction in headlines. The one cheap step is to save forecasts before scheduled releases, so that surprise can be tested later.

## Faults and limits
- My first market measure (hourly medians added up) loses about 1% a day by itself and made every coin event look profitable. It was fixed after the first N2 run (amendment 1). N2 was +0.47% before and +0.43% after.
- The "beats all 20 random times" count looks impressive against its textbook 4.8%; random moments score 7.9%, so I use that.
- Coins were picked because they were named in 100 or more headlines, which uses hindsight about fame. Prices are Binance spot, downloaded for this test, because the hourly file held only 243 named events.
- About 90% of big stories date from 2023 and 2024. "Big" is known only hours later and is used for the map alone. Posts on X were not studied.
