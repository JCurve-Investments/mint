# RESURRECT-1 predict: objectives other than direction (inv 2) and self-learning (inv 6). Written 23 Dec 2026 before any outcome was compared with a clue here
**Seen before writing:** the old reports; counts, ranges and averages of the THREE-1 pool; my error and power runs, which use outcomes re-dealt in time (`pred.py blind`, `learn.py sims`, numbers in out/). Data end 30 June 2025. All of it was used by earlier studies: whatever happens, **gate C cannot be passed here**, a good result is exploratory.
## What was already tested, and what it showed
| Study | Its objective | Same as | What it showed |
|---|---|---|---|
| U3-ML | chance a trade wins, take if >= .5 | win | learning 1.43 against frozen 1.38 Sharpe on Bitcoin; +2.7 points over its base, 90 years needed to prove: undecided |
| REV-1 U1, U2 | size by expected net; trailing stop | net; a fixed form of hold | -9.7 and -4.3 points; -4.5: failed. Links under .6 invisible on one asset |
| MI-1 decision | full distribution of returns, six actions | net + cash + risk | 0 of 4; learned shapes slightly worse; errors of 5 to 15 points |
| EIGHT-1 Poker, RECOVERY R1 | real or fake breakout | win at entry | links -.02, +.005; 301 true breakouts +.044 (p .26) |
| EIGHT-1 Shikamaru, R6 | many-step plan including holding and cash | hold + cash on two assets | -4.2, -8.1: its drift estimate was wrong; not a test of a held-day forecast |
| THREE-1 W1-W5 | top-tenth result; price-only path model | big | AUC .584 but big losses rank as high, no money |
| FILTER-1 | skip fakes at the buy | win/loss at entry | 0 of 8 |
| EDGE-1 inv2 | winner minus loser as ONE score, new clues | near ev | AUC .491; price model .551 with no money |
| EDGE-1 inv3 C1, V1, V2 | weekly continuation and expected value on futures | near hold and net | links .013 to -.015 |
**New here:** (1) *hold*: each day inside an open trend trade, is the next stretch worth holding, with the trade's own age, open profit and give-back as clues, on 100+ markets and 200,000 held days; (2) *wait*: entry now minus the same trade entered three days later; (3) *ev*: separate forecasts of big win and big loss joined into money, scored only for what is left after the volatility-and-trend rival. The other objectives are old and rerun only to stand in one table; they get no p-value.
## Data, clues, splits
THREE-1 pool: 48 funds, futures and indexes (tested 2008-2025), 368 coins (2021-2025), 21,616 trades. Bitcoin and gold (own trades of the same rule) are scored with the shared models and never train them. Costs a side: .04% futures and indexes, .05% funds and gold, .10% Bitcoin, .15% coins. Decision at a close, action at the next close. Clues: 12 price, volume and breadth clues, last result, time since the last trade; for hold also age, open profit, give-back. Rival: volatility, volatility ratio, 30- and 90-day trend, same kind of model. Yearly refits on outcomes closed before the year, by kind; and again with each market family left out of training.
Outcomes, in units of usual 30-day size: direction (10 days up?), win (net > 0), net, big (top tenth), loss (bottom tenth), excursion (best plus worst point), wait, cash (net minus T-bills), ev, hold (next 10 days or until the rule leaves, minus T-bills, per day of volatility).
## Models, statistic, rule
Ridge, logistic for yes/no; penalty 300 rows. Gate A statistic: rank link (inside kind and year) with the outcome beyond the rival, months resampled. Gate B rule, one for all: size = 0.5 + place of the forecast among training forecasts. Wait: that share (0 to 1) now, the rest three days later. Hold: re-read daily, moved when it changes by 0.25. Books of funds/futures and coins joined at equal risk, 10% volatility, profit above T-bills.
## Counted p-values (4, one-sided)
P1 hold, P2 wait, P3 ev: extra link > 0. P4: the forgetting learner (three-year half-life) has a higher link than the frozen model on the hold task, 2008-2025.
**Pass marks.** A: p < .05 after Holm over these four, extra link >= .02, positive with families left out. B, only read as a pass if A passes: gain >= +1 point a year, 90% range above 0, better than the daily twin (same average size each day) and than 95% of 200 random twins, positive without the best year, costs doubled, one day late. Neighbours, all shown: penalty 30 and 3000, one small tree model (7 leaves, 80 trees, rate .05), and for hold leaving when the forecast is below zero.
## Learning, inv 6
Same hold task with 13 scale-free clues; frozen at end 2007. Learners: yearly refit; online fast (step .10) and slow (.01) a month; forgetting; change-detecting (restart when the last year is 2.5 errors below its past); switching off clues whose last three years contradict their weight; risk-only (learns only how far to trust the frozen model, 0 to 1.5); shared with shrunk own part per family, five times the penalty; Bitcoin and gold each alone. Control task: size of the move, where something is known to be learnable. Shown: link, difference to frozen, calibration by period, rising and calm volatility, Bitcoin, gold.
Planted signals inside real clues with re-dealt outcomes: never changes, dies, turns round, is born, dies and returns, drifts.
## Power, from re-dealt outcomes
| Test | Error | Chance to find a planted extra link of .03 / .05 / .10 |
|---|---|---|
| P1 hold (planted values lose about a third on the way) | .012 | 12% / 88% / 100% (8 worlds each) |
| P2 wait | .012 (spread .016) | 50 / 100 / 100% |
| P3 ev | .013 | 62 / 88 / 100% |
| P4 learning minus frozen | .028 | planted .05 that turns round 54%, .10 100%; that drifts 17%, 38% |
| Gate B gain | .47 hold, .31 wait, .51 ev points a year | +0.5: 28, 49, 25%; +1: 69, 94, 62%; +2: 99% or more |
False alarms in 16 no-effect worlds: 2, 1, 0. The errors for gains are for the pooled book; for Bitcoin or gold alone they are many times larger and any failure there is inconclusive.
## Amendment 1 (23 Dec 2026, after the first results)
The daily twin was charged for moving its size every day, which flattered every rule against it (wait +1.7). The twin now pays the same trading costs as the rule it is compared with; the comparison gets harder. The money code also failed on four trades with no day in the market (crash before any number). Added, descriptive, no p-value: waiting without any clue; money of the hold model with families left out. No pass mark, statistic or p-value changed.
