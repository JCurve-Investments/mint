# Z: what "Sharpe near 8" rests on (24 December 2026)
Sharpe = daily average above cash over daily swing, yearly. A first run used a different numerator (yearly compounded gain over swing) and read 9.1; corrected before use.
| Goal | Half of 5.5-year histories pass | Nine in ten pass | One year only, half pass |
|---|---|---|---|
| 30% / 1% | 7.9 | 9.1 | 6.6 |
| 30% / 3% | 4.3 | 5.1 | 3.4 |
| 30% / 5% | 3.2 | 3.8 | 2.4 |
| 25% / 5% | 2.8 | 3.4 | 2.1 |
| 25% / 10% | 1.8 | 2.2 | 1.3 |
| 20% / 5% | 2.4 | 2.9 | 1.8 |
| 10% / 1% | 3.6 | 4.3 | 2.9 |
| 5% / 1% | 1.6 | 1.9 | 1.2 |
**Which assumption matters (30%/1%):** payoffs with rare large wins 3.8; with rare large losses 15.5; swings that come in bursts, like real markets, 11.4; links between days 7.7 to 8.3; fall counted per calendar year 7.8. So 8 is no law: it holds for smooth, even payoffs. The one friendly change is a payoff that loses little often and wins much rarely, with a real edge.
**Limited loss alone does not help.** Holding T-bills and betting only the 1% room plus interest needs a gain of 760% on the money spent in options, or many bets with a very large edge: 1,000 bets a year with 160% expected gain per dollar at 30 to 1, or 20% at even odds; at 12 bets a year no edge tested was enough.
**A bound without a model:** in a fair game with smooth moves the chance of +30% before a 1% fall is 5 in a million million; with one jump at most 3.2%.
**Independent bets:** Sharpe 8 needs 63% winners at even odds with 1,000 separate bets a year, 53% with 20,000. Independent streams of Sharpe 1 reach 8 only if their links are below about .015.
**Feedback control works a little.** Size in proportion to the room left before a limit gives, on MINT's own blocks, 12.3% instead of 10.8% (middle) with a 5% limit, 20 to 21% instead of 15% with a 10% limit, for the same or a smaller bad-case fall. The limit itself is not broken in the blocks because sizes shrink as it nears; a gap could still break it, and slow recovery is the price.
