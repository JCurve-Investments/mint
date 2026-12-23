# CLONE-1 result (23 Dec 2026): trained MINT is NOT kept. Fails E1, E2 and E3.
Pre-registration f75d8c7dd; trained rules frozen in out/trained.json before the exam. Nominee M2 (all four futures at once); M1 (four specialists averaged) also fails.
About 150,000 clone settings tried (128 per generation, 40 generations, 3 restarts, 5 populations, 2 assets).

| 4,000 unseen futures, 50/50 account | old MINT | trained (M2) | specialists merged (M1) |
|---|---|---|---|
| average year | +10.9% | +9.6% | +5.7% |
| average worst fall | 10.8% | 8.8% | 10.1% |
| Bitcoin: rise / drop / drop-rise / rise-drop | 36.9 / -9.9 / 22.1 / 26.0 | 26.6 / -7.1 / 20.2 / 21.5 | 30.6 / -16.3 / 13.5 / 14.4 |
| Gold: same order | 12.9 / -4.5 / 4.0 / 3.6 | 10.1 / -3.1 / 5.0 / 6.3 | 7.6 / -6.5 / 1.9 / 2.6 |
| sideways year (never trained on) | -1.1% | -1.3% | -0.2% |

- E1 fail: -1.26 points a year (needed +1), fall 2.05 points smaller. E2 fail: Bitcoin better in 1 of 4 futures, rise year 10.3 points worse.
- E3 fail, 27 real markets: M2 -3.3 points a year (90% range -7.0 to +0.1), crypto -6.6, others -0.1; average fall 2.9 points smaller. Average Sharpe
  unchanged: crypto 1.09 -> 1.10, others 0.03 -> 0.03.
- **Why (diagnose.py, descriptive):** on new futures built from the *training* weeks the Bitcoin clones gain +8.7 score points; on futures built from
  *other* real weeks, -0.4. That fits learning quirks of the 2020-25 half-years they practised on. The gap stays with smooth pushes, so it is not
  caused by the generator's uneven weekly pushes. Gold's gain did carry over between weeks (+1.5 -> +1.3), but not to the 18 other real markets.
- Reaction speed: Bitcoin position halved 5 days after a top instead of 14; back in 14 days after a bottom instead of 15. Leaving sooner cut losses
  in drops and gave up more in rises.
- Compared with old MINT simply betting 20% less (same average fall), trained MINT earns about 1 point a year more in made-up futures (9.6 v 8.6). Unregistered, and
  the unchanged real-market Sharpe does not support it.

Limits: old MINT here is the core trend rule, without news or macro inputs. The four-way equal mix of futures is our choice. Sizes came from search summaries of
published targets. Legs are forced to end on target. Longs pay assumed funding (Bitcoin 8%, others 5% a year on real markets) and idle cash earns nothing.
The survivors among coins flatter both rules alike. FX closes more than 5% away from both neighbours were dropped as bad ticks (decided before results).
**Spent now:** the test weeks/seeds 777001-777003 and the 27 real markets for this rule family. Do not retune against them.
