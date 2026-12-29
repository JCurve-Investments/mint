# Independent review of INSTITUTE-1, 29 December 2026
I built nothing here. Points = percent of the account a year. Errors in brackets. Nothing after 30 June 2025 was used; no rule was tuned.

## Verdict
**The conclusion stands: nothing passed, E1 stays.** One published number is wrong in meaning: the guard's -.41 is mostly a fault of the ruler. The guard still does not pass.

## 1. Hidden bank 5 and the guard
Own code on the 121,800 rows. Hard worlds, same typical fall:

| Against E1 with ... smaller | everything | only Bitcoin | only gold |
|---|---|---|---|
| J1 | +.12 (.10) | -.09 (.11) | -.03 (.03) |
| J2 | +.19 (.11) | -.03 (.12) | +.05 (.05) |
| gb | -.04 (.09) | -.20 (.10) | .00 (.16) |
| portD | +.14 (.09) | -.25 (.04) | +.18 (.28) |

- All the study's figures reproduce. With mean falls, falls paired by history, or equal swing, J1 never reaches two errors. No price mechanism rescues it.
- The placebo (E1 at half size) gives .00, so the ruler is sound. J1's costs (.82 against .77) are charged fairly. The Bitcoin-only rival was fixed beforehand and is fair.
- J1 had about +.3 to +.4 in training. "Not confirmed" is right; "proven useless" is not. At equal swing in the ten-year worlds J1 is above zero in all six (+.07 to +.23; per path +.14 (.03)). This was not a planned question and earns nothing.

**Guard.** The rule in long5.py is the same as in learn_predict; my own code gives the same result to 1e-14. The averaging differs:
- learn_predict divides the mean return of all histories by their mean swing (pooled). long5.py matches the swing inside each history and then averages.
- Inside one finished history the mean is fixed, so bad months are followed by better ones on average. A rule that cuts after losses must look bad, even with nothing wrong.
- **Proof: plain random days with a constant ratio of .85 give -.44 per history and -.12 pooled.**

| | L1 | L2 | L3 | L4 | L5 | L6 | Six together |
|---|---|---|---|---|---|---|---|
| As reported, per history | -.43 | -.35 | -.39 | -.43 | -.48 | -.39 | -.41 (.015) |
| Builder's own measure, pooled | -.22 | -.03 | -.08 | -.09 | -.21 | -.11 | **-.13 (.03)** |

- "More than .3 lost in L1 and L6" is not true on the builder's measure. The main condition (above zero by two errors) still fails. At the same typical fall it is -.49 (.13), so the failure is real.
- **"Dead" is not dead.** With strength 0 E1 still earns a ratio of .68 (L3), .69 (L4), .78 (L5), because the market's own rise stays. Alive it is about 1.1. In random days where the ratio really falls to 0 the guard gains +.63 pooled. So this bank could not test insurance against true decay. Status: **not passed, untested against real decay**, not "refuted".
- Scale of z (13.2 assumed, about 10.8 in the bank): changes little (+.02 to -.03 pooled). Clipping at 1 and first months: same in both studies, not the cause. Months are linked by +.13. Shuffling the months in L1 takes pooled -.22 to -.02, so the order of months costs something there; I did not explain it further.

## 2. Code
- **macd and att** written again from the published text, in bank 3 (28 worlds, 6 histories): holdings equal the lab's to 1e-9. Equal swing: macd -1.08 (.51), att -1.02 (.18) lab, -.98 own. Not rejected by a fault.
- macd uses E1's strength curve, not Man's published one. With the published curve (long side only): -1.16 (.42). Same verdict. The text should say "crossover with E1's sizing", not "Man AHL's method".
- own, corr, hump, clip, floor match METHODS.md; floor (5%, 500 days, at least 100) and attenuation (2 - 1.5 x rank, 2,500 days, span 10) match Carver's code. The nine settings do hold each pair once. No use of later prices found.
- **Fault, harmless: port/portD** use the average of all four Bitcoin decisions of the day from its first hour on, so up to 18 hours early. Without that the ratio is .015 (.002) higher, so it did not flatter the rule.
- att divided by 1.25, corr's size of a half and gb's 4.5% are the team's own choices, not published.

## 3. AP's figures (own account from raw files, project's crash income added)
| | Jan 2020: given / own | Oct 2015: given / own |
|---|---|---|
| Full Trend | 27.4/9.6, 27.8/9.6 | 31.6/11.8, 32.0/11.4 |
| Gentler entry | 26.6/7.9, 27.0/7.9 | 29.0/10.4, 29.4/10.3 |
| Five lengths (E1) | 25.8/6.7, 26.1/6.7 | 28.7/9.5, 29.0/9.4 |

Confirmed; the .3 is lower cost in my account. Limits: without the modelled crash income E1 is 25.5/7.0. With gold averages in trading days it is 24.0/7.9 and 27.7/9.4. Falls are at closing; inside the day E1 fell 9.4 since 2020.

## 4. Execution
- **K1 confirmed, tiny.** Their engine again: +.048 (.007) / +.051 (.008). My own ledger of the exchange's dollars: +.03 / +.03 at 22 transfers a year against 6. It rests on the assumed charge of T-bills + 5%. For a small account it is worth nothing.
- **Shortfall confirmed.** 885 orders in 24 random months, prices read by me: same delays to the last digit. Fee 5 bp. Delay a year: 1 min -.03 (.03), 5 min +.07 (.06), 60 min +.13 (.15). Spread of 3 bp stays an assumption; no order book was read.
- **Smallest order.** Under 100 dollars at 10,000: 71% of orders since 2015, 65% since 2020 (they say 67%). These hold 33 to 37% of the traded money. At 25,000: 25 to 31%. At 100,000: 3 to 4%.
- Public rules (search summaries; the exchanges' sites are blocked here, so check before use):
  - Binance BTCUSDT: 100 USDT since 2 November 2023, orders that only reduce a position are exempt.
  - Bybit: the larger of .001 BTC and 100 USDT in its help example, closing orders exempt from the 100.
  - OKX: .001 BTC since 25 April 2024.
- So "100 dollars" is right. E1 holds a short contract, so its buys usually reduce it and escape the 100 limit, though not the .001 BTC step. 67% is an upper figure.

## 5. Warning table
Own resampling, true ratio .85, T-bills 3%, 6,000 paths, blocks of 60 days:

| Fall over | 15% | 20% | 25% | 30% |
|---|---|---|---|---|
| 3 years, mine (theirs) | 48 (48) | 16 (16) | 5 (5) | 1 (1) |
| 10 years, mine (theirs) | 93 (92) | 55 (55) | 23 (24) | 8 (8) |

Confirmed. Blocks of 180 days give the same; single days give less (10 years: 84, 43, 17, 5). The report's 22 / 70% and 5 / 34% belong to the joint signs "or 24 / 36 months without a new high", not to the fall alone.

## 6. Literature (13 claims checked)
**Supported:** CFM drawdown constants 1.50 and 2.14 (text read); crossover formula in Lim and others (text); CFM two centuries, .89, .075, 1/S^2, .8 and .57 (text); Toth, square-root law (text); Carver's constants (code, through a page reader); from search summaries only: Harvey 2018, AQR trading costs, McLean and Pontiff, Winton 2013, Millennium's 5 and 7.5%.

**Wrong or too strong:**
1. PREREG calls gold's 4.5% brake "CFM fall formula". It is E1's own 15%/40% carried to gold. CFM's formula gives 18% for a 12% swing at Sharpe 1, for ten years.
2. Donier and Bonart: the card says about a third of the impact fades. That is the theory they cite. Their own finding for Bitcoin is an almost complete long-term fading.
3. Goulding and others: the working paper says Corrections are followed by worse returns and severe falls. The card uses it as support for holding on. The test's failure agrees with the paper; it does not refute it.
4. Man's 10% lower slippage is a remark in an interview; Risk.net wrote then that the saving could not yet be measured.

## 7. What may be said
**May:** 13 published ideas and combinations were tested. None beat simply holding less, in a hidden test. E1 stays. The three figures are correct sums of the past. A fall of 20% within ten years is about an even chance even if the plan holds. Orders need no speed or slicing.

**Must not:** that methods of Renaissance, Citadel or others were tested (nothing usable is published); that Man's, CFM's or Carver's methods "do not work" (they were tested on one coin and gold only, partly changed); that the guard was refuted at -.41 or "loses even when the premium dies"; that E1 is optimal; that K1 raises profit noticeably; that 9.5% or 6.7% is the worst fall to expect.

**Overlooked:** E1 itself loses to E1 with less Bitcoin only. With Bitcoin at 70% and gold unchanged, against all smaller, same typical fall: bank 5 +.56 (.14), bank 4 +.79 (.15), bank 3 +.36 (.24), training bank -.37 (.16). At equal swing on the past: -.09 / -.01, so nothing there. This is no candidate (the split is closed, and made-up gold may be too kind). But it explains why every gain against "all smaller" shrinks, so **only the figure against the better rival should be quoted**.

## Limits of this review
Same raw price files and, for sections 1 and 2, the lab's ledger. The guard's worlds were made again with the sealed code. Two searches listed papers from July 2026; I did not open or use them. E1's part of section 3 extends the audit's account, whose author had read the engine.
Files: a_pickles, c_guard, d_macd_att, e_guard, f_rebuild, g_exec, h_warn, i_more, j_port (.py), d_out.txt.
