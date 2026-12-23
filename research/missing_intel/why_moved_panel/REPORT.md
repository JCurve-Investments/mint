# MI-1 Track C2: do forced or thin-volume moves reverse in other coins?
23 Dec 2026. Paper research, free data, HISTORICAL. Holdout not touched. `PREREG.md` was pushed (commit db2fb88) before any altcoin post-move return was
computed. Both tests were added after Track C's results; the campaign family now has 23 tests. Numbers: `results.json`, `out/*.json`.

## Answer
**No. 0 of 2 tests pass, and this time the sample was large.** 156 coins, 13,619 moves, 252 weeks, Bitcoin excluded.
- **P2, thin volume: no effect.** -0.01 [-0.08, +0.06], raw p 0.39. Bitcoin's -0.33 is not repeated, and a reversal of 0.15 (the size that matters) lies well outside the range.
- **P1, forced moves: small and not established.** -0.08 [-0.20, +0.04], raw p 0.16. The largest effects are excluded; 0.15 is not.
- **Fading either kind of move lost money:** forced -0.42% per trade [-0.75, -0.10], thin -0.84% [-1.08, -0.59], after costs.
- Two secondary patterns are leads, not findings: forced *down* moves, and thin moves of 5 sigma or more. Neither clearly pays after costs.

## Registered tests
Units: later 24 h return net of Bitcoin, signed by the move, in forward standard deviations (1 unit = about 4.3%). Negative = reversal. Ranges are 90%, whole calendar weeks resampled.

| | P1 forced | P2 thin volume |
|---|---|---|
| Moves (in class) / coins | 9,909 (1,977) / 140 | 13,619 (3,775) / 156 |
| Calendar weeks / effective weeks / effective days | 185 / 117 / 351 | 252 / 182 / 785 |
| **Coefficient [90%]** | **-0.076 [-0.202, +0.045]** | **-0.013 [-0.081, +0.061]** |
| **Raw one-sided p** / placebo p | **0.158** / 0.082 | **0.391** / 0.355 |
| Before 2023 / from 2023 | -0.085 / -0.073 | +0.016 / -0.018 |
| Rule before costs, per trade | +0.30% [-0.03, +0.62] | -0.02% [-0.26, +0.22] |
| Cost, two hedged legs, round trip | 0.74% | 0.82% |
| **Rule net, costs x1** | **-0.42% [-0.75, -0.10]** | **-0.84% [-1.08, -0.59]** |
| Rule net, costs x2 | -1.16% [-1.49, -0.83] | -1.66% [-1.89, -1.41] |
| Smallest detectable effect, planned / realised (p < 0.05) | 0.09 / 0.19 | 0.07 / 0.11 |
| Realised, at campaign level | 0.28 | 0.16 |
| Pass | No | No |

P1 was noisier than planned because of a few collapses (below). With outcomes clipped at 1% and 99% it is -0.02 [-0.12, +0.08]; clipping also shrinks any true effect in the tails.

**Raw moves (Track C's definition, secondary):** forced 0.00 [-0.10, +0.10], thin +0.02 [-0.06, +0.10]. Fading forced raw moves, unhedged: +0.17% per trade [-0.30, +0.64] at costs x1, -0.23% at x2.

**Bitcoin alone, same code (secondary):** forced 0.00 [-0.23, +0.23], n 162 of 422; thin -0.37 [-0.63, -0.11], p 0.011, n 73 of 426. This reproduces Track C, on the same data, so it is
not new evidence. The gap between Bitcoin and the other coins is about 2.2 standard errors. Best reading (inferred): Bitcoin's number is mostly the luck of picking the most extreme of seven tests.

## By year, liquidity, delay and horizon (coefficients, secondary)
| | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 H1 |
|---|---|---|---|---|---|---|
| P1 forced | no data | 2 moves | -0.07 | -0.19 | +0.03 | -0.06 |
| P2 thin | -0.13 | -0.01 | +0.08 | **+0.19** | -0.08 | **-0.26** |
| Fade forced, net | | | -0.27% | -0.29% | -0.49% | -1.26% |
| Fade thin, net | +0.25% | -1.26% | -0.91% | -1.08% | -0.60% | -0.22% |

Bold: 90% range excludes zero. The two bold years point in opposite directions.

| Liquidity rank | P1 forced | P2 thin | Fade forced, net | Fade thin, net |
|---|---|---|---|---|
| 1-10 | +0.10 [-0.09, +0.28] | -0.04 [-0.14, +0.06] | -1.15% | -0.79% |
| 11-25 | -0.10 [-0.29, +0.09] | +0.03 [-0.07, +0.13] | -0.27% | -0.78% |
| 26-40 | -0.17 [-0.32, -0.03] | -0.04 [-0.14, +0.06] | -0.08% | -0.94% |

If the forced effect exists, it sits in the least liquid coins, which is what theory says and the opposite of where Bitcoin and gold are.

| | Entry 0 / 5 / 15 / 60 min | Hold 1 / 4 / 24 / 72 h |
|---|---|---|
| P1 | -0.07 / -0.08 / -0.06 / -0.04 | -0.12 / **-0.20 [-0.34, -0.05]** / -0.08 / -0.11 |
| P2 | -0.02 / -0.01 / -0.01 / 0.00 | -0.04 / +0.01 / -0.01 / -0.02 |

## Checks on the two nulls
| Check | P1 | P2 |
|---|---|---|
| Same-day comparison (day fixed effects) | -0.09 [-0.19, +0.02] | +0.01 [-0.06, +0.08] |
| Drop the 5 days pushing hardest towards reversal * | +0.01 | +0.03 |
| Drop the 3 such coins * | -0.03 (OM, PEOPLE, DYDX) | +0.01 |
| Drop one single move (OM, 13 Apr 2025) | -0.05 | -0.01 |
| Coins still trading only / delisted coins only | -0.04 / -0.38 [-0.71, -0.07] | -0.01 / 0.00 |
| Entry and exit at the bar's average price | -0.06 | -0.01 |
| Weight 1/sqrt(n) and 1/n per day | -0.05, -0.04 | 0.00, +0.02 |
| Cut-offs | open interest 1% to 20%: -0.04 to -0.09 | volume 0.5 to 1.5: -0.06 to +0.02 |
| Continuous variable, per SD | open-interest fall: -0.02 [-0.07, +0.03] | log volume: 0.00 [-0.05, +0.05] |

\* Selected on the outcome, so biased towards zero or above by construction. It shows how much a few days carry, not a fair estimate.

**One move matters.** OM lost most of its value after its 13 April 2025 signal (+75 units of continuation). It was in neither class, so it sits in the comparison group and flatters P1.
Delisted coins hold 12% of the forced moves but carry about 40% of the P1 estimate (-0.08 falls to -0.04 without them).

## Two leads, attacked
**1. Forced *down* moves reverse; forced *up* moves do not.** Down: -0.19 [-0.35, -0.03], n 1,579. Up: +0.20 [+0.02, +0.36], n 398. Track C saw the same split on Bitcoin
(-0.16 and +0.40, class averages) and blamed a rising market. That explanation is weaker here, because these returns are net of Bitcoin (though not of altcoin-wide rallies). At 4 h the down effect is -0.28 [-0.46, -0.11].
Against it: without OM and LUNA -0.15 at 24 h and -0.23 at 4 h; clipped -0.11 [-0.23, +0.02]; an hour's delay cuts it to -0.12. **Buying the coin after a forced fall: +0.57% before costs [+0.16, +0.97], -0.13% after
[-0.54, +0.27]; at 4 h -0.29% [-0.54, -0.01].** Unhedged it is +0.40% [-0.28, +1.07], and that includes market direction. Only a long is needed, so coin borrowing is not the obstacle; cost is.

**2. Very large moves on thin volume reverse.** At 5 sigma: -0.32 [-0.52, -0.13], p 0.003, n 270 of 4,303, 66 effective weeks; at 4 sigma -0.12 [-0.25, 0.00]; at 3 and 2.5 nothing.
It gets stronger with thinner volume (-0.55 at cut 0.7, -0.18 at 1.15), which theory wants and Track C's Bitcoin result lacked. It keeps its sign in both halves, without OM and LUNA (-0.29), clipped (-0.29) and an hour late (-0.27).
Against it: it was the most striking of about 250 secondary numbers; dropping five days gives -0.18; it is absent in raw moves (-0.05, n 76); 2023 and 2024 class averages are near zero.
**Fading it earns +0.20% [-0.58, +0.97] at costs x1 and -0.64% at x2.** Bitcoin gives about 15 moves of even 4 sigma on thin volume in five years.

## What this means for Bitcoin and gold
- **Bitcoin.** The thin-volume lead (B3) should be dropped as a 3-sigma rule: it failed with 50 times more thin-volume moves. The forced-move idea is not ruled out at modest size,
  but whatever there is weakens as coins get more liquid, and Bitcoin is the most liquid. Nothing here supports adding "why it moved" by volume or open interest to MINT.
- **Gold.** No gold data were used. The only inference is that a liquidity effect too small to trade in altcoins is unlikely to be larger in gold. That is an argument, not evidence.
- **Next, if anyone returns to this:** forced falls held about 4 h and thin moves of 5 sigma are the two forms worth one registered test each, on data not used here
  (another exchange or forward paper), with measured spreads and cheaper maker execution. Not on this sample again.

## Verified, inferred, missing
- **Verified:** 400 random outcomes recomputed in separate code from the exchange's official 1-hour bars (no entry delay): all identical. No bar after 2025-06-30 is loaded (asserted in code).
- **Assumed:** spread and slippage tiers (0.03%, 0.05%, 0.08% per side) were not measured from order books. P2 loses before costs, so they do not matter there. For lead 1 the hedge leg is close to half the cost.
- **Data gaps:** altcoin open interest starts December 2021, so P1 misses May 2021. Funding is missing for 93 moves (ICP, TLM) and set to zero. 11 outcomes fell in archive gaps. FORCED is the same weak label as in Track C and was not checked against liquidations for altcoins.
- **Universe:** 40 most traded coins per quarter, from the bucket's own list. A coin that Binance removed from the archive itself would be invisible; I could not check for that.
- **Placebo:** the rotation placebo is narrower than the weekly bootstrap for P1 (0.055 against 0.076). The registered p uses the wider one.
- **Rule 8 of the campaign** (plain trend rule, buy-and-hold) was registered only for a positive rule. Both rules were negative, so it was not run.
- About 250 secondary numbers were computed, uncorrected. `attack2.py` and `attack3.py`, and the forced-down section of `attack.py`, were written after seeing the results.

Reproduce: `universe.py`, `fetch.py`, `panel.py`, `power.py`, `run.py`, `attack.py`, `attack.py verify`, `attack2.py`, `attack3.py`, `collect.py`. Needs Track C's EUR/USD file in /tmp/mi1/why_moved.
Data: [Binance Vision](https://data.binance.vision).
