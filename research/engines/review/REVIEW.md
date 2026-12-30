# Review of ENGINES-1 (independent, 30 December 2026)
Errors in brackets are one standard error. Real prices end 30 June 2025. No paper test was touched. My code: c1.py to c4.py in this folder.

**Verdict.** The decision (change nothing, keep E1) stands. But the exam gain of the Bitcoin selector is mostly a look-ahead fault and must not be quoted as +4.9. The gold record depends on one lucky pair of averages. Three phrases need changing.

## What was rebuilt, and how far
- Claim 1: own code from raw prices. Exact match (51,396 quarters, 421 markets, same shares).
- Claim 2: own E1 and own ledger. Match within .1.
- Claim 3: own scoring, own switch charge, new exam seeds (300 to 319), selector learned again. The 15 specialists, the inputs and the exam markets are the team's; I did not rebuild those.
- Claims 4 to 6: partial checks. Oracle numbers were read from arch_btc.txt and arch_gold.txt, not rebuilt.

## 1. SERIOUS: the selector sees today's funding before today happens
- `runw.feats` gives the selector the funding of day t at the start of day t. In the exam markets that funding is computed from the price move of the same day (link .22). In the training markets with "positive" funding it contains the sign of the hidden drift: funding alone names the hidden phase right on 95% of days (base 37%).
- Gain against a smaller E1 at equal typical fall, Bitcoin, 20 new histories a family:

| | 24 hard families | 6 ordinary |
|---|---|---|
| S2 as examined | +5.7 (.9) | -4.6 (3.5) |
| S2 sees yesterday's funding | +2.3 (.8) | -9.3 (3.7) |
| S2 acts one day later | +1.8 (.8) | -8.7 (3.2) |
| learned again without funding | +2.4 (.8) | -10.4 (3.8) |

- The fault is worth 3.4 (.3) a year in the same hard markets. About +1.5 of the reported +4.9 would be left (my estimate, not run on their histories).
- Development was lifted too: +13.6 (1.2) in positive-funding markets, +3.9 to +5.7 in the other three classes.
- All other inputs, and all positions, passed a test: changing later prices changes nothing earlier. Learning targets are clean. The frozen file is one fit on bank 1.
- Smaller faults: a switch between specialists is charged the normal cost and is possible during outages. Running the mix through the real ledger changed S2 by +1.4 in hard markets and +1.1 on real Bitcoin, so this did not flatter it.

## 2. Is the real-Bitcoin test fair to the selector? Yes, nearly
- Rebuilt: -8.3 (3.5) since October 2015, -11.6 (4.2) since 2020. Swing of S2 is .98 and .91 of E1, so E1 is not geared up and dearer borrowing changes nothing.
- Unfair in two ways, neither saves it. Funding was fixed at 3%: with real funding (from May 2021 only) it is -8.8 (3.7). Bitcoin prices start 21 July 2015, 72 days before the test, while inputs look back 365 days: from August 2016 it is -8.6 (3.7).
- Learned again without funding: -8.1 (3.5) and -11.0 (3.9). It beat full E1 in one year of eleven (2017).
- In its favour: the made-up markets reuse real Bitcoin moves up to 2025. It still lost.
- "209 other real markets: no skill" was a DIFFERENT model: gold settings, six specialists, one choice at a time. The Bitcoin type (15 specialists) was tried on 49 other futures and currencies: -3.5 to -5.5 (.4) per 10% swing after costs, link of forecast and result .01. Quote that one. Errors there ignore that markets move together.
- "It learned the simulators": fair, but incomplete. It learned the simulators and a leak. "Do not adopt": right.

## 3. Conditions (claim 1): holds, with limits
- Up-share after an up quarter minus after a down quarter: -2.1 points (3.0), calendar quarters drawn whole. Other start day -.3 (2.2); limits .4 and 1.0: -1.3 (2.4), -2.4 (2.4); half a year +1.0 (2.9). Windows do not overlap.
- One month: -2.6 (1.2), a slight turn BACK, only in shares and funds (-3.0 (1.2)); futures and currencies +.1 (1.5).
- 51,396 is not 51,396 separate facts: markets move together. The honest error is 2 to 3 points, not .5.
- Bitcoin alone (34 pairs): link .10, chance error .17. Gold alone (93 pairs): .00, error .10. Too few to say anything.
- Calm and wild: 62% and 38% rebuilt; the base shares are 28% calm and 11% wild and must be given. Measured against each market's own middle swing: 46% (base 14%) and 57% (base 20%). Holds at one month, half a year and a year.
- It does not say trends do not exist. E1 lives on moves of 20 to 40 days INSIDE quarters.

## 4. E1 halves (claim 2): right, but gold is fragile
- Rebuilt: Bitcoin 49.6/18.6 and 38.6/18.6; gold 7.7/14.3 and 11.8/14.3; half and half 27.9/9.5 and 25.3/7.1; both lose in 6 of 39.
- Falls use one price a day. At the 6-hour points Bitcoin's worst fall is 20.8, at the lows inside bars 23.3.
- **Gold uses 50/200 CALENDAR days = 35/138 sessions, not the usual 50/200 sessions.** Usual 50/200 gives 4.9/17.8. Of 42 nearby pairs, 35/138 ranks first since 2015; the middle pair gives 6.3/14.7 (range 4.9 to 7.7). Plan with 6.3, not 7.6. ECON.md and ADVERSARY.md call it "50/200 days".
- Dates: gold's move from close d to the next close is booked on day d, nearly a day early against Bitcoin. Booked on the later day the daily link is .07, not -.01. Still small; returns do not change.
- Later orders (Bitcoin 6 hours, gold a session): 49.2 and 8.0. Costs doubled: 47.9 and 7.6. Robust.
- Drawing the past again in 91-day blocks (5 to 95%): Bitcoin 27 to 78 a year, gold 3 to 13, half and half 18 to 40. In 90% of draws the worst fall of half and half was deeper than 9.5 (middle 11, one in twenty 15.5).
- The half-and-half line resets to 50/50 daily without cost.

## 5. Fixed mixes (claim 4): true for what was tried
- Tried: a quarter of each specialist added to E1, four learned mixes, equal six, H25, H50, T3. That is not "no fixed mix". My own search over long-only mixes for both weightings found none either: best +.1 equal with -.2 realistic, or -.1 with +1.5 (no errors computed). A quarter of "slow" is a tie: +.1 (.1) and +.8 (.2).
- "Realistic" weighting mostly pays for holding (+11.8 (1.5)); it says little about choosing.
- Gold: half E1 half hold +.30 (.66) on futures since 2002, but -.08 (.70) on GLD since 2006. No evidence either way.
- One textbook setting each, one size rule, one cap: this rejects THESE forms, not the ideas. E1 itself was chosen on the past, the others were not, so real-past comparisons favour E1.

## 6. Knowing the direction (claim 5)
- +36/+20/+8/+3.6 holds for equal weights only. With realistic weights the same table says +28/+23/+15/+11, but plain holding gets +12 there, so 60 days late is worth nothing extra. Give both or say "equal weights".
- Too high because: we drew the drift ourselves, in clean phases; the oracle knows false breaks and turns the same day; it pays only a small charge. Too low because: it picks one specialist, never sizes by the strength of the move, never borrows. So it is NOT an upper bound, and PREREG should not call it one.

## 7. Never-seen conditions (claim 6)
- The sum is right: 94% (6) Bitcoin, 45% (7) gold, .2% pool. The method allows 972 boxes and 35 quarters, but the answer mostly counts boxes. With 54 boxes Bitcoin gives 26% (11), with 27 boxes 17% (8), with 9 boxes 6% (4). Any ordinary market's last 35 quarters give 71% (middle).
- It assumes quarters are independent draws from an unchanging world. The pool's .2% is for an average share or fund, not Bitcoin. Outer boxes are open: a fall of 80% shares a box with one of 25%. A new KIND of event (exchange failure, ban) is not in the boxes at all.

## 8. Ledger and tries
- T-bills on idle money, funding for shorts, exchange loss and the order of events are right. Shorts earn no interest on their margin (hard on them). Benchmarks above full size borrow at the T-bill rate (easy on E1).
- Crash orders: up to four 10% orders can fill in one day; 45 of 146 real fills came within a day of another, so more than 10% was at work. They sell even during an outage. Gold's trigger is a fixed 3%, not "3 swings" as the comment says.
- Tries: 35 forms per asset in cycle 1, two weightings, three measures, nine selector versions on real markets, cycle 2 on top. Holm over two exam forms does not count these. A pass at two errors would have been weak.

## Allowed
- "Over 421 markets, the direction of one quarter told us nothing useful about the next (error 2 to 3 points). Calm and wild tend to last."
- "A selector learned on made-up markets lost about 8 points a year (error 3.5) against E1 on real Bitcoin. Part of its exam gain was a fault: it saw the day's funding too early. Rejected."
- "None of the mixes we tried beat E1 under both weightings."
- "In our made-up markets, weighted equally, knowing the hidden direction was worth 36 points a year, 8 when told 20 days late. Real markets may differ; nobody has this knowledge."
- "Bitcoin's history is too short: with our fine grid of 972 boxes almost every quarter lands in a new box. Most of those boxes were seen in other markets."
- "Gold half: about 6 a year on nearby settings, 7.6 on ours."
## Forbidden
- "The selector gains 4.9 in hard markets" without the fault. "Proven", "upper bound", "no mix can beat E1".
- "94% chance of an unseen danger" or "only .2% risk of something new".
- "Markets are random" or "trends do not exist". "Bitcoin and gold are independent". "The worst fall is 9.5".
- "Tested over the whole range of market conditions": only over the conditions we wrote down.

## To do
Shift funding by one day in `runw.feats`, learn again, and mark the exam table as faulty; the opened exam bank cannot serve as a sealed exam again. Correct "50/200 days" and the gold dates.
