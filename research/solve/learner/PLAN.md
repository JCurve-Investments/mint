# Learn what gives strong feedback, earn through size by swing. Plan, 2 January 2027, before any result
Barrier 13, problem 2. Paper only; nothing dated 1 July 2025 or later is read. "Reward" = return above T-bills per unit of yearly swing. Points = % a year at a 10% swing = reward x 10. Seen before writing: old reports, names, first and last dates of files. No price of a fresh market has been looked at.

## Earlier tests of swing measures, and what differs here
| Test on file | Result | Differs here |
|---|---|---|
| doors/panel P2: size by 20-day swing against constant size, 749 markets | +.76 (.18) before costs, +.56 (.16) after | This is the part we improve, not test again |
| doors S1, preserve B1, engines, playground C1: larger of two swings | -.05 (.06); Bitcoin -.4 to -2.4 | Not a better forecast, only a smaller size |
| resurrect V1 (HAR, options), 9 coins + MINT | forecast much better, Bitcoin -3.1 (2.7) | Nine coins and two markets; here about 800 unread markets |
| conf1 C3, C2 | no | Split between halves, releases |
| institute1 learn_predict | better swing on Bitcoin -.5/-.8, E1 in made-up | MINT only |
| academy I1, preserve I1 hourly swing | +.6 (.4) / -.1 (.7) | MINT only |
| six/learner swing (hourly moves, learner), 124 coins | forecast +.063 (.015), money -.44 (.63) | Coins only, error .63; here error expected .05 to .15 |
| six/c2/learn S (5-minute moves), 29 markets | Bitcoin -2.1 (1.3), gold +.11, others +.14 (.12) | 27 markets; also the swing known perfectly gave -2.8 (2.5) on Bitcoin |
| resolve153 VV-AVG, MI1-E-LEARN | learning helps forecast on shares, not coins; gain in "risk pair" only | No trend engine money on unread markets |
| six/learner, barrier/arch, grand3, six/c2 R | learners that learn from profits | Here profit is never the teacher |
**Known warning:** on coins and Bitcoin a faster swing measure cut the best days. I expect design 1 to fail on Bitcoin. The open question is the many other markets.

## Data
- **Development (all years seen):** the doors panel, 749 markets, 1985 to June 2025 (opened for size by swing). Any number of looks; every form is counted in LEDGER.csv.
- **Exam A (unread):** fresh markets in names.py, written from memory before any price was fetched, without every name that occurs in any earlier program of research/ that reads Yahoo: about 200 US shares, 500 shares abroad, 20 futures/currencies, 20 funds, 57 small coins; all their years to June 2025. Same calendar years as development, other markets.
- **Exam B (unread years):** the development markets that have daily prices before 1985 (from 1962, some indexes earlier), only to December 1984. No earlier program sized trend positions on them by swing; p226/early read the S&P index from 1928 and refine/adapt may have read some old shares, for other rules.
- Exams are opened once, together, after FROZEN.md and FROZEN.sha. MINT's own Bitcoin and gold years are all seen: shown apart, never counted as proof.
- Survivors, no delisted names: a paired comparison of sizes on the same market and same signal suffers little.
- Cleaning fixed now: a market needs 1,512 days (coins 500); a day's move over 60% (coins over 400%, currencies 20%) is set to zero; spells of 10 unchanged closes end/skip the market-years (share of unchanged closes over 15% in the past year: no position). High and low used only if high >= close >= low and high > low.

## Design 1: swing learner against frozen twin
Engine: E1 on daily closes in both halves' forms (doors/panel/parts.py): **B** Bitcoin's form, **G** gold's. Both run on every market; main = mean of the two forms. Target = .7 x market's past median swing. Twin: size = target / swing by 20-day half-life. Learner: same, but the swing is exp(sum w_k log c_k + b), candidates c_k = half-lives 3, 5, 10, 20, 40, 80 days of squared closes, the same of the day's range (high/low), long-run median. Weights w start at the twin (1 on 20 days) and move each day by the forecast loss (QLIKE of the next 5 days) pooled over all markets of the kind; only finished days used. Development may choose: memory, learning rate, horizon, candidates. Trading band and costs as the twin's.
**Shown both:** (1) forecast: QLIKE gain, and log error s; (2) money after costs at equal swing, twice the costs, one day late; typical yearly fall at equal swing.

## Design 2: shadow clones scored without profits
Cause expected behind a failure of 1: a better swing is worth reward x (1 - exp(-s^2/2)) at most, and nothing where storms are paid. So learn the whole setting, not the forecast. About 60 clones of E1 in each market: 5 speeds x 4 bands x 3 shapes (size ~ 1/swing^p). Each day each clone gets a grade that does not contain the sign of the price move: reward S x expected pay of its holding (pay ~ swing^a) less cost actually paid, divided by its measured risk. Everything except a is measured with strong daily feedback. The learner follows the best clone pooled over the markets of the kind. Questions: does the sign-free grade foretell money between clones (development)? How many years until it knows, against grades from profits? Then exam against the frozen twin.
## Design 3 is fixed only after the cause of 1 and 2 is known (PLAN3 section below, sealed before its exam).

## Floor (all designs)
Holding = twin + d, with |d| <= cushion x .85, cushion = 1 - .9 x twin wealth / learner wealth. Checked in every market: lowest learner / twin wealth >= .90.

## Power
Years to know = 4 / (gain / spread a year)^2 for two errors, by kind; by theory, by resampling development half-years, and in planted worlds (storms unpaid, paid, overpaid; cost up; nothing). P2 itself has t = 3.5 after 40 years with 749 markets. A difference between two speeds should have error .03 to .08 over 800 markets, so .1 to .15 is visible. By the formula a cut of s from .45 to .35 is worth about .035 of reward, .1 point at reward .3. **So design 1 can at best be seen just above two errors and is small.**

## Marks
Exam number: learner less twin, points after costs, equal swing. Kinds are weighted by inverse variance measured on development (written in FROZEN.md) because the question is paired; equal weights of kinds beside it. Errors: half-years common to all markets. Pass: above two errors on exams A and B pooled, Holm over the main tests (one a design, at most 3), above 0 at doubled costs, never under .90 of the twin. It must also beat **the learner's own average setting held still** (else it is a better setting, not learning); both statements are reported. Solved needs MINT's markets too; years of those are seen, so the highest status here is "partly solved / promising".
## Number of tries
Main tests 2 to 3. Development forms counted in the ledger.
