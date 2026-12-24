# Independent review of TRACK-2, 24 Dec 2026
Own code: r1.py, r1b.py (items 1, 5), r5.py, r5b.py (item 2), r234.py (items 3, 4). Outputs beside them (*.txt).
Imported only bench.mint(). Nothing dated 2025-07-01 or later used. The stored "elsewhere" evidence and fault facts were taken as given.
No number was found to be miscalculated. Statements that must change are marked MUST.

## 1. The 29 mixed: holds with change
- Mix of the 29, July 2020 to June 2025: mine +9.12, yours +9.12. Same picking rule on real data: +9.47 in both; 23 of 29 the same.
- My copies: MINT's days stay fixed, each 91-day block of the ideas' own part gets a random sign.
  Average +8.4 (sd 1.3, 95% mark 10.7). As good as the 29: 28%. As good as the same rule: 19%. Blocks of 30 or 180 days: 32% and 24%.
- Your method in my code: +8.9 (sd 1.8); 38% beat +9.47, 44% beat +9.12.
- MUST 1a: your 39% belongs to +9.47 (rule-picked set), not to +9.1. For the 29 themselves it is about 44%.
- Your copies are slightly noisy: 16% of idea days turn into empty days. This adds about .5 point and widens the spread. Conclusion unchanged.
- Fair? It is the strictest fair null (every true value exactly 0). It has little power:
  29 truly good ideas of reward for risk .2 / .3 / .5 hidden in the pool are noticed 13% / 32% / 79% of the time.
- It is too harsh if useless ideas lose their costs. Real pool: 44 ideas between 0 and 3 points; zero-skill copies: 64 to 66.
  Copies with no idea above 0 but losers as your prior suggests: average +5.6 (95% mark 8.3); only about 1% reach +9.1.
  That null depends on your fitted prior: a hint that SOME ideas are above 0, not proof, and not which. Tuning inside each idea is not paid for (too lenient there).
- MUST 1b: write "the +9.1 is no evidence of skill; cannot tell", not "the ideas have no skill". Do not quote +9.1 as an expected gain.
  The honest yearly choice (C1, -.3 (1.1)) and C4 (+.1 to +.9) are the planning numbers. I did not rebuild C1 or C4.

## 2. A5 trend-fund clue: number holds, reading holds with change; status "cannot tell"
- Futures: mine .0176 (.0076), 18 of 20; yours .0176 (.0077), 18 of 20. Neighbours identical (.0044, -.0018, .0013, -.0033).
- Why the neighbours vanish: the clue is almost only "minus the 5-day move that happened k days ago" (rank link .95 for one look-back).
  Other look-backs read other weeks. Rank link of the frozen clue with the four neighbour clues: -.04, -.07, .07, .16.
  So they are not neighbours but nearly separate clues. Real neighbours are 1 to 3 days away:
  19/61/124/250 -.0005; 20/62/125/251 .0077; 22/64/127/253 .0227; 23/65/130/255 .0203; 24/66/129/255 .0165. The bump is about 5 days wide, as overlap alone gives.
- 120 random sets of four look-backs: average -.0004, sd .0082; 1.7% are as good. Own minus the four neighbours: .0174 (.0072).
- Contract rolls: no. Same days in funds without this Yahoo roll: silver .068 (future .059), copper .061 (.070), oil .057 (.060), gold .031 (.024).
  Removing jumps above 6 or 4 usual days: .0175 and .0174.
- Calendar season: no. With each market's month average from other years removed: .0199.
- Other markets never used: 135 funds and indexes .0039 (.0097), 80 right; 261 shares -.0028 (.0056), 118 right. No support (these overlap each other).
- Most likely chance. A small real effect at the standard 1, 3, 6, 12 month windows in futures cannot be excluded.
- p .011 times 5 tests = .056: not confirmed in your own Holm family.
- Money: -.31 (.10) in mine and yours. Without costs +.06 (.10): costs eat it; the clue does not point the wrong way.
- Coins: .0332 (.0205), 47 of 56; neighbours -.048, -.014, -.017, .003. Bitcoin alone draws the same curve, so 56 coins are nearly one bet.
  One or two days matter: 19/61/124/250 +.052; 24/66/129/255 -.047. Random sets as good: 7%. Chance is enough to explain it.
- MUST 2: do not say "neighbours fail, so an artefact". Say: "holds in 20 futures, does not repeat in funds or shares, too small to pay costs, probably chance".
  "18 of 20 right" is not 18 independent votes.

## 3. A4 currency carry 1973 to 1985: holds
- Mine -.02 (.41 with my 12-month blocks), yours -.02 (.33). Upside down gives 2.66, so the correction in Amendment 1 is right.
- Direction: January 1980 levels match known rates for 9 of 9 currencies (dollars for one unit).
- Timing: the yen file matches the daily month END (gap .16%), not the month average (.71%). Rate used is one month old: no look-ahead. Fresher rate: +.02.
- Fragile: equal money instead of equal risk +.39 (.26); seven freer currencies +.20 (.36); 1980 on +.18 (.40).
- Several "rates" are official discount rates (Austria 4.1% while the US had 13.4%); Netherlands, Ireland, Portugal, Greece have none in January 1980.
- MUST 3: status "cannot tell", not "no": the error cannot exclude the .55 seen since 1986.

## 4. A2 and A3: numbers hold; A3's reading changes
- A2: mine -.109% (.080), 1 of 10 right; yours -.092% (.083), 2 of 10. Month ends and signs are right. Control +.01% (.06).
  Small look-ahead: the US yield closes after Asia and Europe. With the bond one day older -.080% (.082), 4 of 10. Same answer.
  The same code on August 2002 to June 2025 gives +.43% (.10), 10 of 10, control -.05%. So the code can see the effect; it was absent before 2002.
  Status: no, for 1977 to 2002. The later effect may be real but new; US bonds are a stand-in for local ones.
- A3: mine -6.7 bp (4.9), same as yours. All 48 dates match my own list; the night is the right one.
  Without the 2 best and 2 worst nights the Fed nights earned 2.5 bp against 7.9 on other nights. Same answer.
- MUST 4: the pre-Fed rise did exist in 1994 to 1999, in other hours: the day session before +20 bp (11), the full day before +31 bp (13), decision day +21 bp (14).
  So the fresh years speak against the chosen hours (previous close to open), not against the mechanism. I looked at these hours afterwards: a clue only.

## 5. Posterior table: holds; no idea is a lead
| Idea | mine: value, chance | yours | verdict |
|---|---|---|---|
| BRK-MONTH | .165, 83% | .165, 83% | not a lead: timing not shown over holding all month (+.17 (.99)) |
| TM-LEARN | .218, 80% (79.7) | .218, 80% (79.8) | not a lead: earned less than a constant holding |
| INDEX-DIPS | .220, 79% | .220, 79% | below the mark |
| NEWS-BURST | .247, 78% | .246, 78% | below the mark |
| Q8-CARRY | .166, 77% | .166, 77% | below the mark |
| V2-PREFED | .071, 62% | .071, 62% | below the mark |
- Prior -.25 / .46 (yours -.25 / .45). Averaging over all plausible priors, or treating the parts as 3 times fewer: changes under 1 percentage point.
- BRK-MONTH passes 80% only by a soft choice. Evidence from 21 futures or 261 shares is treated as if it were one market.
  If it counts as about 10 separate markets (my assumption), 77%. The added error of .25 was also chosen after the first run.
- MUST 5: print TM-LEARN as 79.8%, not 80%; give BRK-MONTH "cannot tell" with the failed check named.
