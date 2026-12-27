# Review A, adversary: plan. Written 2026-12-27 06:05 UTC, before any result of attack.py
**Question:** do claims 2 (F1), 3 (C2) and 4 (C1) survive markets built to hurt them? Rules are frozen; nothing here chooses or tunes a rule. Paper only, real data cut at 30 June 2025.

**Method.** attack.py, 16 markets, 3 counted years each, seed 31001 with the market's name in it, two new kinds of raw days (h % 2): a market clock that runs fast and slow, with falls making the clock faster; and spells of days borrowed from ten other coins, scaled to Bitcoin's swing. All lengths are random on a log scale. 120 histories a market. Version 6 with F1, C2, shield (F1 + C2), C1 and plain size .85, .7, .55; versions 2, 3, 4 with and without shield. Measures as in train.py. "Same fall" = the plain version made smaller until its typical fall equals that of the shield; the difference in return is what the shield is really worth. Error over histories; markets are averaged with equal weight.

| Market | Attacks | Mechanism | Expected at equal swing |
|---|---|---|---|
| creep_then_blowoff | F1 | long climbs tied to a rising line at .3 to .65 usual swings a month, ended by a fast rise that collapses | F1 worse by 1+ |
| rocket_then_glide | F1 | 20 to 45% in 1 to 4 days, then months of slow climb while the swing reading is still high | F1 worse by 1+ |
| top_tick | F1 | sees the 30-day move; turns down once it has reached 1 to 1.3 swings, nine times in ten | F1 worse |
| book_hunter | F1 | rises while F1 is small, falls once F1 is full (weak daily push) | F1 worse by 2+ |
| prize_after_loss | C2 | a losing crash day, then 2 to 4 profit days within five days | C2 slightly worse (bounded: best real day 3.7% of crash dollars) |
| waits_for_bids | C2 | the next crash comes only when C2's orders are out again | C2 about 0 |
| just_under_alarm | C2 | rows of days losing .4 to .95%, never 1% | C2 exactly 0 |
| storms_end_at_once | C1 | 1 to 3 wild days, then at once the rise | C1 worse by .5 |
| loud_up_quiet_down | C1, 6 | rises are wild, falls are quiet | C1 worse, all poor |
| decision_hour_pusher | 6 | sees the four books near the crossing; pushes the price over the line for one hour at decision time | 6 poor, F1 much better |
| gold_and_bitcoin_tops | all | top_tick for Bitcoin, gold climbs until it is held, then drops 8 to 15% | shield can't help on gold |
| cap_and_gap | all | calm, size at its cap, move just past one swing, then -25 to -45% in under 20 hours with gold, costs, funding and crash orders all bad, a rebound while MINT is out | shield no help beyond crash orders |
| news_shelves | fair | news jumps with a slow, fading follow-through | F1 -.5 to 0 |
| plain_premium | fair | no pattern, only a yearly premium | 0 |
| borrowed_coin | fair | real three-year stretches of other coins, pace reset | F1 near 0 |
| changing_tide | fair | value grows at a slowly changing pace, noise around it | F1 -.5 to 0 |

**Marks.** A claim "holds" if its wording stays true here; "corrected" if a number or limit must be added; "refuted" if its verdict must change. F1/shield is worth having only if at the same fall it beats plain smaller size, in the attacks and in the fair markets separately. C2 "supported as insurance" must not lose more than .25 a year anywhere here, attacks included.

**Worst fall.** Deepest and 9-in-10 fall per version in each market; "realistic" excludes book_hunter and decision_hour_pusher, which need somebody who sees MINT's books.

**Plausibility.** On real Bitcoin (2015-06/2025, and since 2020): count climbs of 60+ days with the 30-day move positive but under one swing; trades whose highest move ended at 1 to 1.3 swings; days +20% in 4 days followed by a slow climb; crash-order profits in the 5 days after the worst crash-order days; storms that ended within 5 days followed by a rise; swing on rising against falling months; crossings within 2% of the line at decision hours; falls of 25%+ in a day from capped size.

**Known limits set now.** The bank mixes attacks by my choice, so its average is no forecast; crash-order losses are assumed; histories within a market share the real raw days.

**Change after the first run (06:09 UTC), made after seeing results.** The first run (120 histories, kept as results_run1.csv) showed falls of 60 to 100% in single histories, also in fair markets and in every version. Cause: my raw days put a whole day's rise into one hour (up to +57%; the real record since 2015 is +17% at the close and +28% at the peak), and the coin arbitrage's short side is then wiped out. That is a fault of my bank, not of the refinements. Repair: no hour closes above +17% or below -26%; the rest of the day's move is spread over its other hours. Nothing else is changed; all 16 markets are run again with 200 histories. Added: a separate test of one violent hour, since the first run found that weakness by accident, and the cost of C2 per event, because prize_after_loss has far more profit days than reality.

**Second repair (06:14 UTC), after the second run (200 histories, results_run2.csv).** The first repair did not work and its cause was only half right. Falls near 100% stayed. Traced: rocket_then_glide history 12 rises 221% in one day (noise and my added lumps fell on the same day; the real record is +27%). The engine then closes the short side of the coin arbitrage, opens it again the next hour without money and loses at every hourly peak, 24 times a day. Repair two: no day rises more than the real record +27%; the rest is spread over the next ten days. Third and last run: 200 histories, same seeds. All three runs are reported beside each other. hour_test.py measures the engine's weakness itself.

**Added after the third run (06:21 to 06:24 UTC, exploratory, not registered):** extra.py (worst market taken apart, C2 per event), trimmed.py (same-fall reading without the 4 best and 4 worst histories, because single borrowed manias earned 350 to 750% a year and carried some averages). hour_test.py: one hour of up to +50% hurts no version, so the wipe-outs of runs 1 and 2 need several such rises on one day (+221%), far beyond the record.
