# ACADEMY learn: plan, written 26 December 2026, about 17:56 UTC, before any result of mine
Paper only, nothing after 30 June 2025. The learner is `learner.py` of branch 9qlxga (private copy, frozen rules). Points = % of the asset's own book a year, unless "MINT" is said (Bitcoin book = half of MINT).

## A. Learner in worlds with a known truth
Program: a numba copy of the learner; it must give the same sizes and journal counts as `learner.py` on real rows and 5 worlds before use.
Rows: 60-day pieces of the real Best MINT book; situations from other pieces, so that nothing links them; then one lesson is planted. The planted situation is drawn at random among stormy, young, weak, losing ("hold half").
| World | Planted worth (points a year at full strength) |
|---|---|
| none | 0 |
| strong | 20 always |
| weak | 5 always |
| misleading | +20 in years 1-3 (looks proven), then -10 |
| fading | 20 for 5 years, then falling evenly to 0 at year 10 |
| reversing | 20 for 10 years, then -20 |
20 years. Decisions per year: x1 (Bitcoin as it is), x10, x50 (independent copies of the same market learned together, clock of the learner unchanged); gold x1 (about one trade a year).
Rivals: frozen twin; simple rule without learning (half size after 120 losing days, for ever); cash; learner without skill (same program, situations drawn from other days). Also the one who knows the truth, for scale. Money = gain at equal yearly swing over the frozen twin; cash = the book's own gain over T-bills.
Measures: right lesson in force after 5 / 10 years; proven (confirmed); months to first use and to proof; wrong lessons proven (no signal, and share of all proofs); months from change to undoing; loss after the change; share of the best tenth of trades' profit kept.
Seeds: training 7100+, development 8100+, evaluation 9100+ (opened once, after freezing).
Second world, built differently: prices from a 3-state switching process with bursts of swing and fat days; MINT's own rule trades them, situations are read from the same prices; then the same six plants. Used only at evaluation.

**Corrections, at most three, each one setting.** Candidates written before any look at the worlds; training decides which three, development decides yes or no:
a) stopping a trial: the 20% limit is read again every day, so a true lesson is thrown out by bad luck sooner or later -> stricter limit;
b) memory: evidence never ages -> half-life in years;
c) evidence counted in raw gains: a few wild days decide -> cut a day's evidence at k usual days (danger: great winners are such days);
d) dying strategy: the filter needs too long -> other start limit;
e) start at 80% chance: many trials from nine lessons -> stricter start.
**Pass marks for a correction (evaluation seeds, against the unchanged learner, same worlds):** right lesson in force after 10 years (mean of strong and weak) +10 points of percentage and over 3 errors, OR undoing at least 25% faster; money over the six worlds together not lower, no world worse than -.25; wrong proofs with no signal at most 5%; undone within 4 years at least 90%; best trades kept at least 90%. The same signs in the second world. One miss = rejected.

## B. Forecasts
1. Eight skills with the standard's own `measure.py` marks: "before".
2. Better swing reading: 20-day half-life swing from (i) one close a day (today), (ii) hourly moves, (iii) daily high-low range, (iv) mean of ii and iii. For Bitcoin; ten coins: closes against range (daily data only). Skill: (a) size of the next 5 days' move, standard's skill, mark 5% over today's; (b) fall of 10% in 10 days, link, mark .245. Money: MINT's Bitcoin rule with the new swing in its size, gain at equal swing, mark +.3 a year of MINT and over 2 errors, on real Bitcoin AND same sign on ten coins AND made-up worlds of gen.py. "Volatility sizing" is closed; only the question "is the skill gain real, and does it reach the money" is new. No setting is tuned: half-life stays 20 days, each reading is only rescaled to the past mean level of today's reading.
3. Trend continuation: (a) needed strength from planted forecasts (worth.py); (b) best existing: one fixed model from age, strength, swing (logistic, pulled to zero, learned only from finished trades), against the past share; (c) honest confidence; (d) "ignore me": silence rule of the standard; (e) money at equal swing with size 0.5 to 1 by the forecast; best tenth of trades kept >= 90%. Bitcoin and ten coins (learned across coins, tested on later years).
Verdict words as in BRIEF.md. Real history is used up: a gain there is not proof.
**Notes about 17:57 UTC, still before any world was run.** The numba copy gives identical sizes and gains to the original on 7 cases (out/check.json). The ten-coin file holds daily closes only, so the high-low and hourly readings cannot be tested on coins; there a two-speed closes-only reading (mean of half-lives 5 and 60) is used, and the high-low range is tested on the liquid futures and funds in yahoo.parquet instead.
In the second world the natural links of the four situations are first set to zero with a 3,000-year run, then the same plants are laid on.
**Amendment about 17:59 UTC, after the training bank only.** Candidate a) (the 20% limit) is refuted: it never throws out a true lesson. 75 to 81% of true weak lessons are thrown out by another rule, "the trial cost 2%". Why: it counts plain money, while evidence is counted at equal swing; "hold less" in a book that earns 42 a year always costs plain money. And even at equal swing 2 points is a fifth of one year's chance swing of a lesson (about 9), so a true lesson of 5 a year meets it by luck with probability exp(-2*5*2/81) = 78%. New candidate f): the cost limit counted at equal swing, its size to be chosen once. It replaces a). Candidates c), d), e) showed nothing in training and are dropped. b) (memory) helps after reversals and is kept.
**Development step, written about 18:01 UTC before opening the development seeds.** Two corrections go on: M = memory with a half-life (forms 3 or 2.5 years), F = cost limit at equal swing, 5 points instead of 2 plain. Rule of choice: the form that meets most pass marks, then most money over the six worlds. In worlds with x10, x50 the memory is in calendar years. After this step both are frozen (FROZEN.json) and the evaluation seeds are opened once. No third learner correction: the rest is lack of information (see REPORT).
**Frozen about 18:02 UTC:** M2.5+F (see FROZEN.json). It met more marks on development than M3+F (undoing 36% faster against 24%), but both already miss one mark there (strong world -1.0 and -.5). The rule of choice is kept as written, so the evaluation is expected to be a rejection unless the strong world was bad luck. Metric fault corrected before evaluation: proving "hold more" in a situation whose sign has turned counts as right, not wrong.
(Clock times above were first typed as guesses that ran ahead of the clock; corrected at 18:12 UTC. The order of the steps was never different.)
