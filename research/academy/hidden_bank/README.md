# Hidden bank (do not open before the corrections are frozen)
`from bank import WORLDS,INFO,make; M,x=make(world,h)` then `lab.candidates(M,x)`. Import `lab` too: it sets the calendar. History h uses mechanism INFO[world]['mechanisms'][h % count]; `make(world,h,mech)` picks one. Use a multiple of 12 histories per world so every mechanism weighs the same.
Checks: `test_bank.py` (output test_output.txt), `realism.py` (realism.txt, realism.csv).
Crash orders: our own ladder on the simulated hours (see `ladder`); 10% book, points a year, ordinary world: see realism.txt, about .4 to .8 on average; negative where falls do not bounce. On the real hours the same ladder gives 2.4 (2015-19) and .54 (2020-25).
## What stays unrealistic
- 30-day momentum earns less than it really did in A, B and C (medians about .7 to .9 against 1.4), D is nearest. Deliberate: the bank must not flatter trend. Real spans of three years range from .5 to 2.0.
- Ordinary worlds still climb a lot (median about fourfold in three years); `sober` is the plain counterpart.
- A, B and C forget volatility after about two months faster than 2015-19 did; B has thinner daily tails than 2020-25 (no -40% day in ordinary worlds).
- Hours have fatter tails than the real ones in A, B and D (bounces are made of single hours).
- Funding averages about 4%, against 13% on the exchange in 2020-25: cautious for the short.
- C reuses real days, also 2020-25, so it is not new information, only a new order. Its gains from crash orders are cut by 35%.
- Shaped worlds are steered towards random milestones; the milestones are assumptions, not forecasts. The predator sees the book exactly, which nobody does.
- Gold: no daily jumps of its own, low of the day drawn, not simulated. No exchange failure in this bank (`ev` is empty); gen.py has one.
- Thin-book crash marks are 1.5 times the paper loss, an assumption.
