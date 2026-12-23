# Stage 2: Ideal MINT version 1 (written before any Stage 2 result, 23 Dec 2026)
AP asked for plans for the five problems and then Stage 2. Loss limit 20% (working default, AP can change it). Paper only; no data after 2025-06-30.
"Never give up" = the next listed try runs when one fails; marks do not move. Every try is counted and reported.
"Today" = CORE, 50/50 account (SIM-1). Design worlds: seed 11 (2020-25 weeks). Test worlds, opened once for the assembled version: seed 9001 (2020-25 weeks)
and seed 9002 (2014-2025 weeks). 4,000 one-year paths per economy, the 10 SIM-1 economies.

## Fix A, flat markets (problem 3)
Trend signal candidates (Bitcoin / gold): A0 today; A1 mean of three speeds (30/91/182 days; SMA 50/200, 91, 250 days); A2 enter when the move exceeds 0.5 of its
own noise (30 days; 100 days), leave below 0; A3 enter when 30/100-day path efficiency exceeds the random-walk value 1/sqrt(k), leave below 0 momentum;
A4 50-day high in, 25-day low out; A5 today's signal after 3 identical days.
Pick on design worlds only: flat-year median loss at least one third smaller, "as history" median at most 1.0 point lower; among those, highest mean of the 10 medians.
Next tries, only if none qualifies: A6 half size when path efficiency is below random walk; A7 the best two candidates averaged.
## Fix B, costs (problem 4)
B1 gold bought outright (no funding; 0.25% fee + 0.07% slippage + volatility slippage per side); B2 Bitcoin one book: 75% of the Bitcoin half in spot, hedged by a perpetual whose size the
trend sets, i.e. + 0.75 x funding - 1.0% a year for upkeep (CARRY-2 measured about 0.8%), funding on the trend's own position as today; B3 trade band 0.2 instead of 0.1;
B4 T-bill rate minus 0.25% on the idle part of the gold half. Mark: costs + net funding at most half of today's, also with funding scaled to 3% a year.
Bitcoin exposure cap 0.9 of its half (from the crash result). The gold brake uses only known prices.
## Fix C, learning (problem 1)
Each clue is tested alone, and alone x direction of the latest shock (a day beyond 2 daily volatilities within the last 10 days), against the next day's
volatility-scaled return, on all past data, every quarter. Newey-West t (20 lags), two-sided 5%, Bonferroni over 2 x number of clues. A clue acts while it passes.
Use: long if the acting clues' fitted next-day move is > +0.03 daily volatilities, flat if < -0.03, else the trend rule.
Mark, SIM-1 part D worlds with fresh seeds (300+), 200 runs: found (acting on >= 50% of the last two years) >= 80% of D1 and of D3b; an irrelevant clue acting that long in <= 5% of D0 runs.
Next tries if it fails: C2 the same with rank-transformed returns; C3 pooled over markets.
If it passes: one run on the real HYB-1 feature set, both assets, 2020-01..2025-06, as one family. Any acting clue is a lead for version 2, not a pass, and is not added to version 1.
## Version 1 marks, on the test worlds (V1 = chosen A + B + cap)
- V-1 survive: >= 95% of years fall less than 20% in every economy; every SIM-1 shock costs <= 20% within 30 days, also in the worst 1 in 20.
- V-2 win: real 2020-25 profit positive with its best three trades removed and with costs doubled; their share of profit below 66%.
- V-3 cash: on real days fully out of a market, that market earned less than the T-bill rate (both assets, 2020-25).
- V-4 better: higher median than today in at least 8 of 10 economies; flat-year loss at least one third smaller; costs mark from B.
- V-5 real history not used to choose rules: 2015-2019 growth and worst fall no worse than today's rules. (Earlier studies trained on these years; the resampled full-history worlds contain them.)
- All judged with funding scaled to 3% a year as the headline, because carry income has shrunk; historical funding also shown.
## Amendment 1 (23 Dec 2026): Fix A, second round
Round 1 on design worlds: none of A1-A7 cut the flat-year loss by a third (today -11.3%; best A3 -9.7%, A5 -10.1%; A5 improves it without giving up normal years). Marks unchanged. Second round,
all on top of A5 (3-day confirmation), window 120 days fixed in advance: A8 stand aside while the rule's own practice profit over the last 120 days is negative (practice continues on paper, costs
ignored); A8h the same at half size; A9 stand aside while prices zigzag: variance ratio of 10-day to 1-day log returns over 120 days below 0.8.
## Amendment 2 (23 Dec 2026): third round for Fix A, second for Fix C
- Fix A round 2: A8 -8.4%, A8h -9.2%, A9 -6.1% in flat years, but normal years lose 2-5 points; none qualifies. Round 3 (last on these worlds): A10 = A5, but while the A9 zigzag test is on, hold
  only when the price is below its 20-day average (buy dips) instead of standing aside; A10h the same at half size. If neither qualifies, version 1 takes the candidate that passes the
  "normal years" half of the mark with the highest mean of medians, and Fix A is reported as FAILED.
- Fix C round 1: D1 87.5%, any clue acting with nothing planted 5.0%, D3b 40.0% -> fails on D3b. Round 2: C2 as registered (ranks, seeds 500+). Round 3: C2b = first-round learner, but the
  "latest shock" is simply the largest move of the last 10 days in daily volatilities (no 2-volatility cut-off), seeds 700+.
## Amendment 3 (23 Dec 2026)
- Fix A round 3: A10/A10h cut the flat-year loss to -5.5% but cost about 3 points in normal years. Fix A FAILS its mark on all 11 candidates. Version 1 takes A5 (rule from amendment 2).
- Fix C: C2 (ranks) finds D1 99.5% and D3b 85.0% but something acts in 8.0% of runs with nothing planted (mark 5%; "irrelevant" counts every clue in D0) -> fails narrowly. C2b fails (D3b 36%).
  Round 4: C2 with the overall error level set to 2.5% instead of 5%, 400 fresh runs per case (seeds 1100+) for precision. Same marks.
- Version 1 is now fixed: A5 + B1 + B2 + B3 + B4 + 0.9 cap. Test worlds are opened once, next.
## Amendment 4 (23 Dec 2026): version 1 try 2, written after try 1's results and before try 2's test worlds
- Try 1 (A5 + B + cap) on the test worlds, low funding: V-1 passes (closest shock -19.9%); V-2 fails (best three trades 81% of profit, mark 66%); V-3 fails (both assets earned more than T-bills on
  days out of the market); V-4 fails narrowly on the flat year (loss 28% smaller like for like, mark 33%), its other parts pass; V-5 fails (2015-19 growth 27.8% vs 31.5% a year, worst fall -18.0 vs -17.1).
- Ablation on design worlds and real history (ablate.py): the 3-day wait (A5) is what hurts real history; the cost fixes help everywhere. Try 2 = today's signal (A0) + B1 + B2 + B3 + B4 + 0.9 cap.
- Fresh test worlds, opened once: seeds 9101 (recent), 9102 (full), 9103 (shocks). Marks unchanged. Real-history marks V-2, V-3 and V-5 are NOT independent for try 2, because the ablation had
  already shown its growth and worst fall on both periods; a pass there is descriptive only.
## Amendment 5 (23 Dec 2026): try 2 result, try 3, and the real clue retrial's details (written before either ran)
- Try 2 on fresh test worlds, low funding: V-1 fails by a hair (Bitcoin -40% overnight, worst 1 in 20: -20.2%; years within 20% pass everywhere, lowest 95.7%); V-2 fails (72%, mark 66%); V-3 fails for
  Bitcoin, holds for gold; V-4 median higher in 10 of 10 and costs mark pass, flat-year loss only 18% smaller (fails); V-5 holds (descriptive).
- Try 3 = try 2 with the Bitcoin cap at 0.85 of its half instead of 0.9. Seeds 9201/9202/9203. It targets V-1 only; V-2, V-3 and the flat-year mark are not expected to change.
- Retrial: features(D) of the HYB-1 engine as built (WS-D and WS-C columns included), both assets in one family: overall two-sided error 2.5% split over all clues and shock interactions of both
  assets; ranks; expanding data from the start of each series; decision rows only; each outcome used only once its execution close is known; quarterly refit; judged 2020-01-01..2025-06-30.
  A clue is a lead if it acts on at least 50% of days from 2023-07-01, the same definition as in the made-up test. Run once.
## Stage 2 outcome, 23 Dec 2026 (version 1 = try 3; independent review done)
- Try 3, low funding: V-1 PASS but marginal (flat year 95.2%; 16 fresh seeds 94.6-95.9%; worst shock -19.2%); V-2 FAIL (70.2%); V-3 FAIL for Bitcoin; V-4 median 10/10 PASS, flat year 18% smaller FAIL,
  costs PASS except full-history "costs x2" (50.3%, just missed; try 2 likewise 51.5%, not stated in amendment 5); V-5 holds, descriptive. Version 1 does NOT pass Stage 2 and does not go to the holdout exam.
- Review: no look-ahead or accounting error. Much of the edge over "today" is the assumed constant 5% gold funding and no idle interest for today; with equal interest and gold funding 1.8% the typical-year edge is
  +0.6 to +0.9 points, and real 2020-25 reverses (25.6% vs 24.3%). The 0.85 cap also applies to gold (0.1 points; the text says Bitcoin only). Try 1's 28% flat-year figure is the recent worlds; full history 22%.
- Not covered by the shock test: Bitcoin up about 33% overnight while the hedge is full (margin), and exchange failure (about 50% of the account).
- Real clue retrial: 0 of 232 tests. Only 114 had enough data for at least half the judged window; 80% power needs a daily rank correlation of about 0.08 (Bitcoin) or 0.10 (gold). Weak clues are not rejected.
## Design change, 23 Dec 2026: try 4 = try 3 + Bitcoin traded in four equal parts at 00:00, 06:00, 12:00 and 18:00 UTC (SPLIT-1 passed, see split/PREREG_SPLIT1.md)
Not judged on new test worlds: they are daily and cannot show it. V-2, V-3 and V-4 failures of try 3 stand. No locked-data exam.
