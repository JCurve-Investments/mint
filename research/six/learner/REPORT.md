# Division B: sharing the money instead of deciding (31 December 2026)
Paper only, nothing after June 2025. Points = % a year against the frozen engine at equal swing; errors in brackets. One author, not rebuilt.

## Answer
1. **Problem 2 stays Unsolved for MINT.** The cost of learning can be bounded beforehand: the lowest was .904 of the frozen engine's wealth, as promised. But the learner neither protects nor earns.
2. **Root cause: sharing does not get round the lack of information.** It replaces the test, not the evidence. Wealth is itself a test, and a slow one.
3. One form gained clearly on 206 held-out markets (+.72 (.13)). **I do not count it**: the gain is holding shares through 2010 to 2025, not learning.
4. The hourly swing learner forecasts better on unseen coins, but earns nothing and does not lower the fall.
5. No learner.py: no form met all marks.

## Forms
| | Rule |
|---|---|
| A Share | 90% engine, 2.5% each: T-bills, half holding, half-size engine, opposite horizon. Never moved |
| B Track | A, plus 1/3650 of the money back to the start spread daily |
| C Track with floor | B, money outside the engine at most 5 x (1 - .9 x engine/learner) |
| P Pooled | C, weights also follow the other markets' wealth, counted as five witnesses |
| BET (the one repair) | the 10% bets against the engine at 0, 1, 2, 4, 8 times. Net only a smaller engine |

P1-D left out: Bitcoin and gold only, and 2% in it moves .005 a year.

Theory: [switching portfolios](https://arxiv.org/pdf/1301.7413), [coin betting](https://arxiv.org/pdf/1602.04128) (read in part); [fixed share](https://arxiv.org/pdf/1202.3323.pdf), [Cover's portfolio](https://arxiv.org/pdf/1212.2129) (search extracts).

## (a) Planted worlds, 10 years, 2,000 each, Bitcoin half (account feels half)
| | A | C | BET | Decider on file ("shrink to the believed ratio") |
|---|---|---|---|---|
| Nothing changes: gain | -.18 | -.19 | +.07* | -.40 |
| Nothing changes: plain return given up | .6 | .7 | 1.2 | 3.2 |
| Dies in year 3 / 5 / 8 | +.5 / +.2 / -.1 | +.5 / +.2 / -.1 | +.7 / +.2 / .0* | +2.0 / +1.6 / +.3 |
| Reverses in year 3 | +1.5 | +1.3 | +3.1* | +6.6 |
| Under half on the engine within 3 years of a death in year 3 / a reversal | 0 / 0% | 0 / 0% | 37 / 52% | 73 / 88% |
| Falsely under half, nothing changes | 0% | 0% | 73% | 60% |
| Lowest learner / engine wealth | .91 | .90 | .90 | .48 |

Errors .01 to .17. **Years to protect: never within the ten years** for A and C, even after a reversal (1% for A).
\* **Not to be trusted.** These worlds reuse real 60-day pieces, so a loss is followed by more loss inside a piece. With single days shuffled, BET without its floor gives -.2 where nothing changes (before +.2). The decider keeps its protection there (+1.5 after a death, +5.9 after a reversal).

**Why.** Money on two shares separates at most at half the squared gap in ratio: .36 a year for .85 against 0. The start odds (90 to 2.5) alone need about ten years at that best speed. And an engine that only stops earning hardly falls behind T-bills, so it keeps its share.

## (b) Real markets
| Gain | Bitcoin half | Gold half | Yahoo, odd, to 2009 | **Yahoo, even, 2010 on (exam)** | Coins, odd, to 2022 | **Coins, even, 2023 on (exam)** |
|---|---|---|---|---|---|---|
| A | -.05 (.50) | -.03 (.04) | +.30 (.09) | **+.72 (.13)** | -.05 (.40) | **-.09 (.38)** |
| C | -.05 (.52) | -.04 (.04) | +.26 (.07) | **+.41 (.08)** | -.02 (.41) | **-.08 (.37)** |
| P | - | - | +.62 (.35) | **+1.42 (.36)** | -1.13 (.63) | **-.67 (.39)** |
| BET | +.15 (.31) | -.28 (.23) | -.52 (.15) | **-.19 (.09)** | -1.26 (.54) | **-1.75 (.53)** |

Fused MINT with A: -.13 (.24) since 2015; worst fall 9.7 instead of 9.5.

**Beats frozen, and beats holding less?** Both on the Yahoo exam (A +.83 (.18) at the same fall). Neither on Bitcoin (-1.7 (.4)) or coins (-.26 (.35)).

**Why the Yahoo gain is not learning (looked at after the exam):**
- Without the half-holding share it is +.04 (.03).
- Giving every market the average weights of its kind does better by .08 (.03). What a market learnt about itself was worth less than nothing.
- Half holding earned more than the engine on every share in the exam: survivors in a rising market.
- Without shares: +.25 (.08), only +.05 (.05) against the same spread held still.
- A failed the planned mark "better than its own average weights held still" (-.21 (.07)). That rival knows the winners, so before the exam I added a fair one, the start spread held still: Yahoo +.48 (.10), coins -.17 (.04).

## (c) Pooled or alone
- P beats C by 1.03 (.29) on the exam, but by .44 (.37) without shares, and loses on coins.
- It broke the floor (.889; earlier .869), because one day's gap was larger than the limit allows.
- Decay planted on all markets from 2015: money on the engine by mid 2025 goes from .89 to .87 (C), .61 to .57 (P), and up from .90 to .94 (BET). **Nobody leaves.**

## (d) Learning the swing
Forecast, gain over the frozen measure (mark met on coins, not on Bitcoin):

| | Hourly variance (QLIKE) | Next day's log loss |
|---|---|---|
| 124 other coins, 2023 on | **+.063 (.015)** | **+.012 (.005)** |
| Bitcoin since 2016 | +.061 (.026) | **-.062 (.036)** |

**Why faster size cost money (nine seen coins).** Where the learner's swing was under .85 of the frozen one, the engine's ratio was at most .3; over 1.25, it was 1.8 or more. A swing that rises during a trend marks its best days. A faster size cuts there. The upper limit makes the same cut, so I predicted a loss.

| Used for | 124 coins, 2023 on: gain | Typical yearly fall, equal swing | Bitcoin, seen |
|---|---|---|---|
| Size | -.44 (.63) | 1.03 x | +.5 (1.6) |
| Upper limit (over 1.25 x frozen) | +.06 (.23) | 1.01 x | +1.05 (.53) |
| Loss lines | 5% line broken on 5.0% of days (frozen 5.2), 1% line .9% (1.05) | - | 4.9 (5.2), .9 (.8) |

- **The limit lost nothing, so my prediction was too gloomy, but it gained nothing and lowered no fall. Refused.** Bitcoin's figure is one seen market, its fall unchanged.

## Failures and their roots
| Failed | Root cause | Can it change? |
|---|---|---|
| A, B, C protect nobody | profit is the evidence, and it comes too slowly | only with much more independent profit evidence |
| BET, the repair | larger bets see the same noise larger: 73% false alarms, then the 10% is gone when the change comes | no |
| Swing learner makes no money | the risk it sees is paid | no as size |

**What is left.** A bounded cost and quick protection exclude each other at this evidence. Protection against decay has a price: a decider costs .4 at equal swing, 3.2 of plain return on the Bitcoin half when nothing is wrong. That is the owner's choice.

## Limits
- All data were seen in earlier studies; only the learners were new to them. Yahoo names are survivors.
- The held-out split used one list for shares and coins, so a few names common to both changed sides (206 or 209 markets).
- The filter for dead coin prices was corrected after a first absurd result; later versions agree.
- My first run started another study's script by a name clash. It rewrote `engineer/lab/out/real_windows.csv`; the file is identical to two older copies.

Code and tables: this folder.
