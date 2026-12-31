# Division B, adaptive learning: plan (written 31 December 2026, before any run)
Paper only. Nothing dated 1 July 2025 or later. Own folder only. Points = % a year.

## Idea and its known limit
Do not decide whether the edge died; share the money. A share's size after t days = start x its own wealth. This is Bayes' rule with wealth as likelihood.
**Expected weakness, stated now.** The guarantee is arithmetic, but the speed is not free. Two shares separate at most at (gap in ratio)^2/2 a year: .36 for .85 against 0. A tenfold change of odds then needs about 6 years, and only if the shares are run at their best size. An engine that merely stops earning loses no wealth against cash, so its share hardly shrinks. I expect a bounded cost and very slow protection.

## Shares (same five on every market)
F frozen engine; C T-bills; H steady half holding; S engine at half size; O opposite horizon, the same rule at 100, 150, 200 days (engine: 20 to 40).
P1-D is left out: its rows exist only for Bitcoin and gold, and on the past it stands .24 (.18) a year from its twin, so 2% in it could move the total by .005.

## Forms (step sizes from theory, one value each)
- **A SHARE.** Start 90% F, 2.5% each other. Never moved. Floor .90 of F's wealth, exact but for its own costs. (Cover 1991; Blum and Kalai 1999.)
- **B TRACK.** The same, and each day a = 1/3650 of all money goes back to the starting spread (one change expected in ten years, the figure of the earlier monitor). Fixed share, Herbster and Warmuth 1998; Singer 1997. Floor .9 x (1-.1a)^days: .87 after 3 years, .81 after 10.
- **C TRACK WITH FLOOR.** B, but the money outside F is at most 5 x (1 - .9 x F/W). Holds .90 always unless F gains over 20% on the rest in one day.
- **P POOLED.** C, with the weight of a share multiplied by (mean wealth of that share on the other markets of the same day)^5. Five = independent witnesses on file for the panel. Compared with C, each market alone.
- References, not candidates: FIX = the average weights of the learner held still (does learning add anything to mixing?); SMALL = less F and more T-bills; DECIDER = "shrink to the believed ratio" (institute/learn_predict).
- **If A to C fail, the one repair, named now: BET.** Same rule, other shares: 90% F and 10% spread equally over T-bills + k x (T-bills - F's excess), k = 0,1,2,4,8. They bet against the engine, so they grow fast when it loses. Net it is only a smaller F, 0 to 1, no short. Theory: coin betting, Orabona and Pal 2016; Cover's portfolio over the bet size. With re-spread and floor as in C.
Moving money costs .10% of the amount moved.

## Tests
(a) Worlds: 10 years, 2,000 each. Real joint days of the five shares (Bitcoin since 2015, 60-day blocks), means taken off, then ratios set: F .85, O .5, H .5. Kinds: stays; dies in year 3, 5, 8 (F and O to 0); reverses in year 3 (-.5); dies in 3, returns in 6; no edge (all 0). Measured: yearly gain against F at equal swing; the same against SMALL at the same typical fall; share of worlds and years until less than half of the money rides on F; the same in "stays" (false alarm); lowest W/F.
(b) Real: Bitcoin half, gold half. Then coins and Yahoo markets with the same trend rule. **Split:** markets by name order, odd = first look, even = held out; years: Yahoo up to 2009 first look, 2010 on held out; coins to 2022, 2023 on. Exam = even markets in the late years, opened once after the first look. Yahoo is scaled to a planned swing near 18%.
(c) P against C on the same exam. Also decay planted into the panel (F's mean set to 0 on all markets from 2015): who leaves sooner?
(d) Swing. Experts: hourly variance with half-lives 5, 10, 20, 60 days, each scaled to daily moves by the coin's own past ratio, and the frozen measure. Weights by past log-loss of the next day's 24 hourly moves, re-spread 1/365 a day. Score: log loss of the next day's move and QLIKE of the next day's hourly variance. Money: engine with (d1) learner as size, (d2) learner only as an upper limit when it is over 1.25 x frozen, (d3) not used for size, only for loss lines (share of days beyond the 5% and 1% line). First explain on the nine seen coins why the faster size cost money, then predict d2, then run it on the others.

## Pass mark (learning, STANDARDS.md)
On the exam, all four: gain against F at equal swing above two errors; above FIX by more than zero with two errors (else it is mixing, not learning); not behind SMALL at the same typical fall; W/F never under .90 (.895 with costs). Errors from years as blocks (coins: half years). In worlds: cost in "stays" at most .3.
Swing: better log loss and QLIKE by two errors on held-out coins and years; money: typical yearly fall a tenth smaller at equal swing and return not lower by over one error.

## Power
A differs from F by a tenth of the money, so by about 1.8 points of swing a year. One market over ten years: error .6, hopeless. Yahoo 35 years x about 6 witnesses: .12; exam of 15 years: .19. So only gains over .4 can be seen on the exam. Planted worlds: error about .04.
Coins: 5 half years: about .4 to .8, hopeless except for large effects.

## Added after the worlds and the first look, before the exam (31 December 2026)
- FIX uses the learner's own average weights of the scored years, which already know who won. That favours FIX. Second, fair rival added: **HELD** = the starting spread 90/10 put back every day. Pass now asks for two errors above HELD as well; FIX stays on the list as planned.
- Seen so far: A, B, C hardly move in the worlds (none ever leaves the engine after a death), P broke the .90 floor once (.869, one day's gap). BET moves, but on noise. No form is changed. All six forms go to the exam once.

## (d) Why the faster swing cost money, and prediction (written before the held-out coins were looked at)
Nine seen coins, days with a trend on, by learner swing / frozen swing: under .85 the engine's ratio was -.2 to .3; .85 to 1: .9; 1 to 1.25: 1.4; over 1.25: 1.8 and more. **When the swing rises during a trend, the trend pays more than the extra risk.** A faster size cuts exactly there and adds in the calm days that pay least. An upper limit makes only that cut, so it does NOT escape the cause.
Prediction for the other coins: learner forecasts better; as size about 0 or worse; as limit below 0 at equal swing, falls smaller only as much as a smaller engine's; as loss line closer to 5% and 1%.
Days with little trading (over 30% unchanged hours) leave a coin out; limit loosened from 20% before any result, because DOGE was wrongly dropped by a price-jump filter (it did rise tenfold in a day).
