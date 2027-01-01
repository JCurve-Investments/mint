# Track C plan: another architecture? Written 1 January 2027 before any result (only market names, dates and file lists were looked at)
Paper only. Nothing dated 1 July 2025 or later is read.

## Common ground
- **Markets.** Yahoo daily panel, E1's rule on closes, as in six/learner/shares.py (excess return, T-bills separate, cost .05% of value traded). Sorted by name inside each kind (shares; funds and indexes; futures and currencies) and dealt out 5 : 3 : 2 into TRAIN, UNSEEN, SEALED. SEALED is kept for the one repair. Coins (daily closes, 400 or so) are a second unseen panel, 2019 on. GC=F, GLD leave the panel (gold is judged apart). Bitcoin and gold: bottle2 base files, the real E1.
- **Split.** Development: TRAIN markets to end 2016 (choices: fitted to 2010, compared on 2011-16). Bitcoin to end 2018. UNSEEN and SEALED markets are not scored before 2017 and no choice rests on them. Later part opened ONCE for all designs together: UNSEEN 2017 to June 2025, gold 2017 on, Bitcoin 2019 on, coins 2019 on.
- **Timing.** All inputs are closes known at the decision; the trade is at that close, as E1's (gold engine: a session later). Yearly relearning uses data to 31 December before. FRED noon rates were on dealers' screens before the futures close. Bitcoin features use the holding at the day's start.
- **Main number.** Gain in points a year over E1 at equal swing, E1 run at its own swing, scaled to 10% in the panel (so 1 point = .1 of reward). (i) mean of the three kinds, UNSEEN. (ii) half Bitcoin, half gold, on the account. Errors from half-year totals common to all markets (17), t with 16 degrees.
- **Rivals.** E1; a smaller E1 at the same worst fall; the frozen twin (parameters, beliefs or weights fixed at the split); the design's own average held still (shows whether the gain is mere holding). Costs doubled.
- **Pass.** Holm over six designs on (i), one-sided .05; above frozen twin and above held-still by two errors; double cost above zero. "Useful for MINT": also (ii) at least +.5 and two errors. Worst case: lowest wealth of design / E1 over all markets, and any proven limit.
- **Power.** Equal-swing differences of a changed E1 usually have a yearly error of .3 to .6 points in this panel (six/learner, fundamental/arch), so about +1 to +1.5 is visible in (i); in (ii) about 3 to 5 points: real history cannot prove +.5 there. Exact values printed by the planted tests.

## Part 1. Decision audit (original piece)
Every decision becomes a daily stream: what the alternative would have earned less what E1 earned, from the decision to its natural end, costs in.
| Decision | Alternative | Natural end |
|---|---|---|
| Enter | skip this trade | the trade's end |
| Size | twice or nothing, in proportion to belief | 5 days |
| Add | do not make this increase | next change |
| Cut | do not make this decrease | next change |
| Leave | stay with the last holding | 20 days or re-entry |
| Stay out | hold at full planned size | 20-day pieces of time out |
| In or out now, each day | nothing while in, full while out | 1 day |
| Which half | move half of the lesser half's holding | 1 month |
| Do nothing | let the order wait a day | 1 day |
Clue = normal score of the true outcome x link + noise. The user knows the link and the past mean and acts when the believed value is above zero (size: in proportion). Everything at equal swing. 60 draws. Output: number a year, account moved by one decision, perfect value, link and hit rate for +.5 and +1, years to prove that link (7.85 / (n link^2)). Real past: Bitcoin 2015-2025, gold 2006-2025 (all seen; description). Others: TRAIN to 2016.
Best skill here: ridge on seven price facts, TRAIN to 2016, measured on UNSEEN 2017 on (at the opening), beside the best on file. Binding = needed link / best link.

## Part 2. Designs
Facts x: strength at 5-10, 20-40, 100-200 and 365 days (moves in swings, +-2), swing against own median (log), distance below the yearly high, in/out.
| | Design | Settings and how chosen | Differs from what was done |
|---|---|---|---|
| a POLICY | holding = clip(t0 x E1 + room x (t1 + t.x), 0, 1); t maximises sum of (profit - cost - risk price x variance) over all TRAIN market-days at once; each market's own t is pulled to the common t | pull strength from 4 on 2011-16; yearly | fundamental/arch C1, F forecast first, then size; intel1/engines learnt a selector on made-up data. Here money after costs is the training goal, E1 is the starting point, real markets |
| b BAYES | state of each market's E1 reward = common part (drifts) + own part (drifts), filters, hyper-parameters not fixed but averaged by their likelihood; size = mean / (1 + doubt), 0 to 2 | grid 4 x 4 x 4, no choice | grand3/learner: shares between incomes, one guessed death rate; c2 R: one slope between two halves. Here size, drift speed and doubt integrated, common part apart |
| c SELECT | 54 cells of facts x actions OUT, 1.5 x, HOLD; act only if the mean value less z errors (half-year blocks) is above 0, else E1 | z 1.64 main; 0, 1, 2.33 drawn as coverage curve | round4 Q5 bounded a single outcome (never clear of zero) and defaulted to cash. Here the bound is on the expected value and the default is E1 |
| d SPECIALISTS | fast, slow, breakout, hold, T-bills, each at E1's past swing, and CROWD (weights from all TRAIN markets); D-Prod rule (Sani, Neu, Lazaric 2014) with E1 as the fixed benchmark | rate 4 of {2,4,8}, start .7 on E1 | six/learner shared wealth: evidence grows at half the squared gap, never noticed. Here bets on differences at 4 times, one more specialist learnt from breadth; proven limit: summed return at most ln(1/.7)/4 = 8.9 points behind E1 for ever, before switching costs. Leads m1s and m2b as a side reading only (found on those years) |
| e STATE | E1 x clip(t0 + t.y, 0, 2); y = last 30 days' move split by rolling betas into dollar, rates, shares (driven part) and own part; for raw materials the share of 12 currencies with a 20-day high too | trained as a | c3/crowd, macro clue studies forecast return; nobody split a trend by cause. Breadth in currencies: new (devil's no. 4) |
| f META | each market's mix of E1, slow, hold moves by daily gradient steps of size A and returns to the common mix at speed B; A, B, start mix learnt on TRAIN markets | A 6 values, B 4 values, scored 2009-16 | round4 Q1, c2 R learnt how much to trust the past; here the speed of adaptation itself is learnt elsewhere. A=0 is the frozen twin |
**Breadth test apart (devil no. 4):** 22 raw materials, first close at a 20-day high after 10 days without; link of breadth with the next 5 days' move / swing. 2000-12, then 2013 on once. Error by half-years. Needs a plus. Counted as a secondary test.

**Planted proof.** Real facts and holdings; returns moved by random years (link to facts broken), plus a planted reward: none; (a,d,f) slow trend pays, E1's own does not; (b) 1/3 of markets pay double, others nothing; (c) pays only in calm; (e) pays only the own part; (f) the paying rule changes every 3 years. Size: reward .5 and 1 of the paying rule. 20 worlds each. A learner that finds nothing when strongly planted is void; false alarms shown.

**Repair.** After the exam: cause, root, one second design for the most informative failure, developed on TRAIN (to 2016; 2017 on also allowed and said so), judged once on SEALED 2017 on.

## Part 3. Which of the six problems another architecture gets round, and what information or payer it needs first.
**Note before the first result.** Bitcoin's E1 is an average of 20 books and changes a little most days. So "add" and "cut" are weekly: holding now against five days ago (change over .05); the alternative is to keep the old holding five days more. "Leave": keep the mean holding of the last five days, up to 20 days or re-entry. The user may also ask for a margin above zero (best of 0, .25, .5, 1 spread, or never), so the links needed are lower limits.
