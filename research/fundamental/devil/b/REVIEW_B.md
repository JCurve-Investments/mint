# Devil's Advocate, part B: teams method, pros, info (24 December 2026)
Own code, raw data to 30 June 2025, no team code imported. Brackets = error. Points = points a year beside MINT at equal risk. **The numbers mostly reproduce. Several headlines say more than the numbers do.**

## Findings
| Finding | Theirs | Mine | Status |
|---|---|---|---|
| Power: true +1 as stream, at p<.05 / after Holm over 226 | 35% / 2% | 34% / 3% | REPRODUCED |
| Power: true +1 as resizing | 13% | 14% (planted link .15, gain +0.99) | REPRODUCED |
| Better statistics gain almost nothing | 36% to 37% | 28% to 44-48% in one planted world, to 31-33% in the other | REPRODUCED WITH CORRECTION |
| Link .07: own book / resizing | +0.7 / -1.3 | +0.7 / -1.4 | REPRODUCED |
| "Resizing destroys the clue" | the formula | mostly bet size and trading | REPRODUCED WITH CORRECTION |
| Pile before costs: ideas with t>1.645 | 25, p .040 | 25, p .045 | REPRODUCED WITH CORRECTION (meaning) |
| Pile after costs | 14, p .45 | 14, p .44 | REPRODUCED |
| MINT above T-bills; middle variant; best half / other half | 1.54; 1.27; 1.76 / 1.18 | 1.54; 1.27; 1.76 / 1.18 | REPRODUCED |
| Middle variant on shuffled days | .79 | .83 (spread .34); -.08 with the rise removed | REPRODUCED WITH CORRECTION |
| MINT shrunk to 0.9; learner table; ten-market row | | | NOT CHECKED |
| Bond carry, 22 countries: all years / since 2005 | .40 (.16) / .12 | .41 (.16) / .12 (.28) | REPRODUCED WITH CORRECTION (breadth) |
| Four factors: before / after costs; since 2015 | 1.73 / .40; .07 | 1.73 / .40; .08 | REPRODUCED WITH CORRECTION (cost is an input) |
| Multi-style funds hedged | +0.6 (1.3) | +0.7 (1.4) | REPRODUCED |
| pros C2, C3; info C2 | | | NOT CHECKED |
| Treasury auctions before / after costs | .53 / .10 | .54 / .11 (.21); break-even .062% | REPRODUCED |
| Fed even weeks 2017-25; 2000-16 | -.76; .67 | -.76 (.35); .67 (.23) | REPRODUCED |
| "No early free source" | headline | not what the three tests tested | NOT REPRODUCED as a test result |

## Where the claims break
1. **"Better statistics barely help" depends on the shape planted.** Dividing each day by its recent volatility and trimming extremes raises the chance of seeing a +1 from 28% to 48% at equal false alarms, if the reward does not rise with volatility. If it does, the gain is only 29% to 33%. The method team never tried this on streams. On 129 real streams the same step multiplies the test statistic by 1.18 in the first case and .89 in the second. So 35% would become about 44% or 30%: helpful sometimes, never a cure.
   - *Sequential test:* on average 62% of the fixed length if the gain is real, 43% if not. The team's 44 years becomes about 27.
   - *Bayesian:* uses the same evidence, so it cannot raise power at equal false alarms. It improves the decision (small weights), not the sight.
   - *Paired:* the present test already is paired.
   - "Only more markets help" is arithmetic from an assumed link of .15 between markets and equal clue strength. With half strength elsewhere it gives 41% against 36%. It is not an established result.
2. **Resizing.** Full resizing adds 38% of MINT's risk, the own book 20%, and only the book smooths its trades. At the same 20%, resizing gives -0.2 raw or 0.0 smoothed, against +0.5 or +0.8 for the book. About 0.7 points is truly the format; the rest is size and trading. Say "full-size, unsmoothed resizing".
3. **The pile.** "Before costs" is net plus (net minus doubled-cost result). That is an equal-risk figure added to a plain one. Putting both on one scale gives 26, p .034; keeping the 15 wrong signs changes nothing. The line is not lucky: above t 2 there are 18 against 7 expected, p .022. But carry and order ideas carry it (without them p .15), and each entry was already the best of several versions, which the null ignores. Holm over all teams: .48.
4. **"Cost decides" in factors is partly put in.** Their trading was assumed. Trading alone leaves 1.36. The fixed yearly charge alone (lending, dividend tax, financing) leaves .77, so it is the larger part, yet the report blames expensive trading. If the four styles are one merged book and 40% of trades and positions cancel (my assumption), the result is .93 (.27), and .60 (.33) since 2015. With my lower unit costs too: 1.16 and .83. Break-even is only 1.06 times their cost since 2015. The honest finding is "undecided between .1 and .8 since 2015", and unusable for a small account because it needs thousands of shorts. **Wrongly buried for a small account? I found nothing.** Slower without momentum: .32, then -.12 since 2015. Long-only: I did not rebuild their factor-fund test (-.43).
5. **Bond carry rests on small, high-rate countries.** Without South Africa .29; without Korea, South Africa, New Zealand, Portugal and Ireland .17 (.16), p .14; on nine countries I take to have liquid bond futures .17, and .02 since 2005. It could not have been held as shown.
6. **Multi-style funds** are one firm's funds: AQR only +0.9 (1.4), the others -0.3 (1.2).
7. **"No free early source".** None of the three registered tests is about early information. Two are calendars, one is forced sellers. The headline rests on older studies, and a +1 edge would have been found only 25 to 61% of the time. Fair wording: "three scheduled or forced-seller sources did not pay after costs; older studies found no early one."
8. **Owning is more than half.** Holding 34% Bitcoin and 53% gold constantly scores 1.22 above T-bills over 2020-25, against MINT's 1.54.

## Holm over all fourteen registered tests
taxcost C2 .0028 (mechanical, not a profit); pros C4 .104; method C1 .48; pros C1 .54; verify C1 .84; all others 1. Without taxcost C2, nothing changes. **No profit finding is confirmed.**

## The lead's conclusion
- *Too few independent bets:* true as arithmetic, untested as a cure. Every extra stream the teams added gave about zero or less. Say "limited by the lack of further **paying** bets".
- *Tests cannot see small gains:* established. But then **"not lack of cleverness" does not follow**. If 10% of the ideas were good, the pile test would notice 26% of the time. Blind tests cannot clear the signals. Say "no evidence that cleverer signals would help, and we could not have seen a small one".
- *Costs, fees, legal form:* costs about 2.5 points; legal form matters only after tax, under rules no team confirmed.
- *Well under 25%:* the verify team's middle case is 17 to 18%, but it also gives a 27% chance of matching 25.7% over five years. Say "about 18%, very wide". I did not check that forecast.
- *What would refute it:* one clue that works on ten untouched markets at the strength planted; a new stream with Sharpe .5 after costs in new years; or a volatility-weighted re-test finding hidden winners. I tried the last: after costs 10 ideas pass the line (14 before), and only CARRY-K1K4, FUNDING-PARK and Q8-CARRY survive correction. All three are carry-type, which this weighting flatters because their losses come in storms. The first was not tested by the teams I reviewed.

## Overlooked (exploratory, used history)
**Simply owning US shares beside MINT.** I found no earlier MINT test of it, after a quick search only. Link with MINT .07; Sharpe .50 (.16) since 1993. At 20% of MINT's risk: +1.1 (1.0) with daily sizing, but **+0.5 (1.3)** with monthly sizing and a fund fee. At 10%: +0.5 (0.6), chance of being positive 74%. World shares +0.3 (0.9). Below the 80% bar, so not a lead, but cheaper and better supported than anything the pros team tested.

## Breaches and wording
- pros ran its controls with or after its results and used 30 worlds, not 60 (it says so). method saw C1's count in a trial run before the registered one (it says so).
- pros quotes p "corrected for our four" (.03) for C4. The rule asks for all teams: .104.
- A quarter of pros C1 is share strength, already tested in STRENGTH-1. Without it: .15 after costs. Info C3 contains the night before the Fed (V2-PREFED). Both reports should say "partly repeated".
- info: "MINT already owns the best of it" is opinion. MINT holds neither option selling nor currency carry.

## Required corrections, in order
1. Lead: replace "not lack of cleverness" as above. 2. info: reword the headline. 3. pros: call the cost result an assumption, name the fixed charge, show the merged book. 4. method: limit "better statistics" and "only more markets" to the shapes planted. 5. pros: state C4's Holm .104 and its dependence on five small markets. 6. method: "full-size resizing", and the meaning of "before costs". 7. method: owning gives 1.22 of 1.54.

## My own faults
My first pile run used 500 redraws and gave p .062; I raised it to 2,000 (the registered number) after seeing that. The 40% cancellation is my guess. Shares were chosen knowing they rose. The first shares figure left out the fund fee and used daily sizing; the second corrects it.
