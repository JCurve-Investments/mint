# P226 mind: 48 entries on learning and combining clues (24 Dec 2026)
All figures are points a year against best MINT at equal risk on used history (mostly July 2015 to June 2025), so every result is "estimated". Number in brackets = error. Nothing here is ready for MINT.
## What was learned
- **There is little to learn from.** Six theory-chosen public clues on 21 futures have links of .009 (.008) or less with the next week. In made-up worlds a size rule on Bitcoin needs about .05 to break even, a 20-market stream about .02.
- **Learning against its frozen or no-learning copy** (16 cases): 6 better, 10 worse, none that survives a check. The biggest, TM-LEARN +1.28 (.66), comes from holding more in rising markets; against a frozen copy with the same tilt +0.37 (.46).
- **Why the learners failed (method L):** not only too little data. With 23 markets instead of one the judge (U-MIND), trade-success model (U3-ML) and trees still show links of -.02 to -.05.
## Shadow Clone: twelve rivals, eight clues, one real or none (settings frozen on another world maker)
Gain in made-up worlds; error .1 to .4. Months = time until the bet on a dead clue has halved.
| Learner | 1 market: strong / moderate / weak / none | 12 markets: same | Strong clue reverses, 12 markets | Months, 1 / 12 markets |
|---|---|---|---|---|
| Frozen | +1.8 / -.4 / -1.6 / -1.6 | +11.5 / +3.7 / +.3 / -1.3 | -1.5 | never |
| Monthly refit | +2.4 / 0 / -1.4 / -1.4 | +11.7 / +4.3 / +.6 / -1.2 | -1.3 | never |
| Forgetting | +2.2 / -.1 / -1.4 / -1.4 | +11.3 / +3.6 / 0 / -1.3 | +7.3 | 39 / 27 |
| Daily (RLS) | +2.1 / -.2 / -1.3 / -1.3 | +11.3 / +3.7 / +.1 / -1.2 | +7.6 | 23 / 25 |
| Evidence gate (t above 3) | +1.7 / +.2 / 0 / 0 | +12.1 / +4.9 / +.3 / 0 | -1.3 | 39 / never |
| Expert weights | +1.3 / -.9 / -1.3 / -1.3 | +12.0 / +3.9 / -.4 / -1.3 | +10.8 | 4 / 7 |
| Bandit | -.6 / -1.3 / -1.3 / -1.5 | +8.4 / +1.0 / -1.1 / -1.2 | +8.0 | 1 / 1 |
| Small trees | +1.9 / -1.0 / -2.3 / -1.6 | +10.8 / +3.6 / -.6 / -2.2 | -1.6 | not measured |
- **False alarms:** with no clue at most 3% of worlds looked significant, but every learner without a gate still bet all the time and paid 1.2 to 2.2 points. The gate bet on 0 to 1% of days and paid nothing.
- **Lesson for MINT:** if a learner is ever used, gate it (act only on proof) and use expert weights to leave a clue that turns. No learner fixes a weak clue on one market. Regime refit (Pokemon) equalled the monthly refit in worlds and lost to frozen on gold (-.37 (.29)).
## Best leads (all small, none proven)
| Entry | Points | Remark |
|---|---|---|
| S2-V1 | +2.92 (.71) over the OLD rule; +.90 (.68) with equal financing | Already in MINT; not new |
| BRK-MONTH | +1.14 (.85) | Holding all month does nearly as well; effect gone in shares since 2005 |
| MI1-D6 | +.89 (.91) | Option premiums; -2.1 with one more volatility point of cost |
| TM-LEARN | +.71 (.64) | Long tilt, not learning |
| TM-BTCFAC, BREADTH1 | +.52 (1.16), +.37 (.93) | The first is -.16 without its best year |
| VV-FULL | -.12 (.17) in money | Better risk forecast in 22 markets (p .012 before correction), about half a percent |
The best of 48 would look this good by luck, so none should be read as a find.
## Clear negatives
ALL-TOGETHER -8.0 (2.5): four of five parts lose alone. MI1-CAUSE-RULE -4.6 (1.0): unexplained moves went on and explained ones reversed, the opposite of the idea; sign not turned. V2-D3: other markets' reactions worsen the event forecast. DIR2-T2: the flight to havens happens the same day. Q7-EXPERTS: learning over trend speeds equals an equal vote (-.01 (.02)).
## Errors found in old work
- TM-LEARN never compared equal average holdings. PLANNER-GOLD's planner has only learned to stay in: always holding gold gives +.59 against its +.36.
- CLONES-FOUR's score mostly says "up, not down": link .126 over all breakouts, .008 (.022) among upward ones.
- S2-V1 credited assumed cheaper financing to the rule. DIP-HEDGE without the trend condition is still no hedge (-.39% (.33) in MINT's losing months).
## Failed, changed or not done
- My first replacement test favoured MINT and was rebuilt (PLAN, amendment 1). Other changes are in PLAN.md.
- **Stand-ins:** U-MIND without live news; C5-NEWS uses a word list; MI1-CAUSE-RULE labels causes by other markets and release dates; CLONES-FOUR uses 55-day breakouts; ALL-TOGETHER uses stand-ins for two parts; gold premium uses a volatility index; FULLMODEL has no news tone; 12 markets stand for 20 in the lab.
- Not done: doubled cost for ENGINE, months-to-drop for trees, any forward test. Trade errors in `real.poker` treat overlapping trades as separate, so they are too small.
- 421-market tests use today's survivors, which flatters buying.
