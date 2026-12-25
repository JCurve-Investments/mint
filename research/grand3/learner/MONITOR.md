> **DO NOT USE.** A reviewer found faults (../review/minds/REVIEW.md). Not frozen, not running, not mended.

# Income monitor, specification (paper only; it reports, it changes nothing)
**Job.** Once a day, for each engine, say *alive*, *doubtful* or *dead*, with the belief behind it. No order, size or stop may depend on it until a separate decision.
**Input.** The engine's daily return above T-bills after all costs, from its own forward record, joined to its research history up to 30 June 2025. The two parts are marked, and the state from the forward part alone is shown beside the joint one. Missing days stay missing.
**Sum (frozen, `post()` in rules.py).**
1. z = return / standard deviation of the last 250 days ending two days earlier; cut at 4 on both sides. Crash orders are idle most days: use all past days instead of 250.
2. Sharpe grid from -4 to 8 in steps of .25. Prior: half around -.2 (spread .35), half around .8 (spread .5).
3. Each day: belief = (1 - h) x yesterday's belief + h x prior, h = .1 a year; times exp(-(z - S/root A)^2 / 2); scaled to sum 1. A = 252 or 365 days.
4. Report E = average Sharpe under the belief and Q = chance that the Sharpe is zero or less.

**Words.** *Dead*: E below 0. *Doubtful*: Q above 50% and E not below 0. *Alive*: the rest. A dead engine keeps being measured on paper and can return.
**Beside each word: the cause**, printed, not used in the sum. Reserve: basis on the screen to the next roll less T-bill and roll cost. Funding: 30-day average funding less T-bills. Crash orders: number of falls that opened the gate, fills, average profit a fill, share that snapped back within the hour. SHRIX: yield less expected loss. MINT: Bitcoin part and gold part apart; cost apart from gross. If the cause is at zero or below, print "cause gone" at once whatever the word.
**Never.** No refit, no new prior after a bad month, no engine dropped from the list, no word changed later. Log one line a day: date, engine, z, E, Q, word, cause.

**State on 30 June 2025, and months until it would notice** (from that state; engine's own days in blocks; middle case, brackets hold the middle half; 800 futures of 12 years)
| Engine | E / Q | "Doubtful" if it earns nothing | "Dead" if it earns nothing | "Dead" if it pays back half of what it earned | Best possible in theory, same two cases | Wrongly called dead within 5 years: as good as before / half as good |
|---|---|---|---|---|---|---|
| Best MINT | 1.0 / 5% | 29 (19 to 44) | 39 (25 to 63) | 22 (16 to 32) | 26, 15 | 1% / 20% |
| Regulated reserve | .6 / 15% | 67 (52 to 91) | over 144 | 50 (42 to 61) | 36, 22 | 0 / 0 |
| Fund reserve | .5 / 23% | 60 (45 to 80) | over 144 | 57 (47 to 69) | 44, 28 | 0 / 0 |
| Crash orders, contracts | 1.7 / 10% | 9 (6 to 13) | 16 (11 to 24) | 6 (5 to 8) | 8, 4 | 0 / 3% |
| Crash orders, coin pairs | 1.5 / 5% | 7 (5 to 11) | 10 (7 to 14) | 6 (4 to 9) | 24, 14 | 0 / 52% |
| SHRIX | 1.2 / 3% | over 144 | over 144 | 136 (68 to over 144) | 87, 61 | 0 / 1% |
| Funding book | 1.1 / 26% | 1 (1 to 5) | 3 (2 to 8) | 2 (1 to 5) | 7, 4 | **88% / 99%** |

"Best in theory" allows one false alarm in 20 years with even, independent days; the coin-pair and funding rows beat it only by raising more false alarms.
**Reading it.** For the reserves and SHRIX the return is too slow a witness: the cause line is the monitor there. For the funding book the words are useless (its income comes and goes with the market), so again use the cause. For MINT expect two to three years. "Alive" therefore means "no proof of death", not "safe".
**Review.** After 12 months compare the log with the running tests; change nothing before.
