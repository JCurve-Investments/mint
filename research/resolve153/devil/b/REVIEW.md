# Devil's Advocate, part B: the bad news, buried ideas, the statistics

Own code, raw data to June 2025. PLAN.md was committed before any run. Brackets are one standard error. "Points" are % a year on MINT. "Reward for risk" is yearly return over yearly swing.

| Claim | Their number | Mine | Verdict | Why |
|---|---|---|---|---|
| Timing rules BEHIND-HALF, Q2-JUMP, Q6-HIGH, GOLD-CALM are class 4 | new markets clearly below 0 | upper ends for MINT's own market: +.3, +.1, +.6, +1.3 points | wrong | Below zero only if other markets count as if they were Bitcoin or gold, which PREREG forbids |
| SWITCH, TM-BANDIT class 4 | comparison just below 0 | upper ends about +.45, +.25 points (rough) | wrong | Same rule, same reason |
| FULLMODEL-GOLD class 4 | -.36 (.22), upper end -.004 | about -.30 (.20), upper end about +.03 (rough) | wrong | Its second data set covers the same years, so it is not separate evidence |
| JUMPS class 4 | pooled below cost | Bitcoin +.054 (.021), new coins -.067 (.039) | wrong | 2.7 errors apart: Bitcoin contradicts the pool |
| NEWS-RULES class 4 | upper end below need | Bitcoin's own upper end .071, need .032 | wrong | Rests on word lists on share news, a stand-in |
| DIP-HEDGE class 4 | used "need 0" | money upper end +2.2 points | wrong | No class 4 rule is met. The hedge claim itself is false: -.94% (.17) in trend's losing months |
| S6-H1 class 4 | true surprise -.101 (.040) | theirs reproduced exactly; starting one session earlier -.016 (.045); 30 markets -.031 to -.086 | holds, reason corrected | Money range ends at -1.0. The -.101 depends on the start day, but no version drifts upward |
| S6-H3 class 4 | "MINT's number agrees" | links +.017 and -.032, 2.9 errors apart | holds, reason corrected | The links disagree; both books lose (joined -.56 (.14)) |
| DIR-H8, NEWS-DIR class 4 | -1.60, -2.66 | reproduced exactly; held 5 days, upper ends +.22, +.11 | holds as tested | True for next-day use only |
| Other class 4s resting on res.book with a 5-day hold | overstated costs feared | none found | holds | TM-RLS, HYB1-INTONLY and S6-H8 lose before costs. DIR-H10, BUSY-MOVES and S6-H3 use other books |
| FOLLOW-0, R3, R5 and LIVE-A, B, D lose | blind reading right 53% | still lose if the AI were right 65% | holds | Veto code matches MINT's on 100% of calls. LIVE-C was not re-tested for accuracy |
| FOLLOW-R2 loses | upper end below 0 | upper end +.16 at 65% right; without the veto -.25 [-2.1, +1.6] | holds, narrower | True with MINT's veto and a reading like ours |
| "Order book never sets the direction" | true | true for headlines, false for market-triggered events | corrected | Those take their direction from volume and buy/sell pressure; not replayed |
| needed_link | break-even | within 7% for 1-day clues, 18% for 5-day | holds | The registered book is harsher: 5-day clues at the "needed" link recover only 20 to 35% of costs |
| 90% upper ends | too low 5% of the time | 5 to 8% in six made-up settings | holds | Slightly tight for 40 linked coins |
| VV-FULL class 3 | +.0099 (.0016) | +.0236 (.0031), 12 of 12 markets, without own volume; +.0008 (.0016) without the fear index | holds | Bitcoin +.002 (.007); gold +.004 (.004), not proven by me |
| S6-H5 class 3 | +.0033 (.0007), 23 of 29 | +.0019 (.0012), 20 of 29; about 0 to 2012 | weaker | Mostly Treasury futures. Bitcoin .0000 (.0014); gold +.0012 (.0007) |

**The other class 4 verdicts:** I read all 48 entry files against PREREG. Those not named above or below hold on their stated numbers; I did not rebuild each one.

**Ideas that may be wrongly buried (three registered checks, corrected for three tries): none passed.**
- **Buying sharp 15-minute falls**, 60 more unused coins: +.58% a trade after costs (.31), p .031, .093 corrected; +.28 at doubled costs. This is the best lead. A small account beside MINT gained only +.28 points (1.32) on the pooled perpetual coins, nearly all from 2021 (added after looking).
- **DIR-H2 on coins ranked 101 to 250:** reward for risk +.04 (.43). It does not carry over.
- **AI's raw vote, hourly:** -.33 (.50) after costs, +.73 (.51) before. It breaks even at .07% a side; we assume .10%.

**False alarms (made-up ideas, own history plus new markets):**

| True reward for risk | Wrongly or rightly class 2 | Class 4 |
|---|---|---|
| 0 | 6% wrongly promoted | 6% |
| .2 | 36% rightly promoted | .3% wrongly buried (1.5% if the spread between markets is ignored) |

So class 4 rarely buries a real gain, but about two in three small true gains end as class 5. Class 5 does not mean "no".

## Changes that must be made
1. **BEHIND-HALF, Q2-JUMP, Q6-HIGH, GOLD-CALM → 5.** Write: "It loses on average elsewhere; a small gain for MINT cannot be excluded; not worth more data."
2. **SWITCH, TM-BANDIT → 5**, by the same yardstick. SWITCH also makes bad months 14% larger, so do not use it.
3. **FULLMODEL-GOLD → 5.** The upper end is about zero and the second data set is not independent.
4. **JUMPS → 5.** Class 4 is right for other coins only; Bitcoin's edge is about equal to its cost.
5. **NEWS-RULES → 5.** Bitcoin's own rules are too imprecise and the share word lists are a stand-in.
6. **DIP-HEDGE → 5.** Write: "It does not protect in trend's losing months; as extra income it is open."
7. Class 4 falls from **48 to 38**, class 5 rises from 100 to 110, before part A's changes.
8. **Q3-VALUE and FUNDING-PARK (5)** meet every number for class 2 (chances 91% and 95%). Make them 2 or publish the reason. Suggested reasons: Q3-VALUE's value half loses (-.40 (.16)), so it repeats FUND-MOMENTUM; FUNDING-PARK turns to -.25 if funding is paid in full.
9. **S6-H1, S6-H3 (stay 4):** replace the reasons as in the table.
10. **DIR-H8, NEWS-DIR (stay 4):** add "for next-day use". **FOLLOW-R2, FOLLOW-R5 (stay 4):** add "with MINT's veto; the exit itself was not shown to be bad (+.12% a trade (.08) and +.11% (.09))".
11. **LAT-SPEED (stays 4):** it tested waiting, not the value of seeing news sooner. **VV-AVG (stays 4):** drop "worse"; on Bitcoin and gold it was +.008 (.005) better.
12. **S6-H5, VV-FULL (stay 3):** say "no use for Bitcoin shown". S6-H5: quote +.002 to +.003, mostly Treasury futures. Neither earns money.
13. State that the AI vote was Claude's blind reading, and that market-triggered events were not replayed.

## Not checked
- The real stored AI votes, which are not available here. The live model also sees similar past events and sources.
- Q2-JUMP's reserve data: the file was missing, so I used the open part (159 markets).
- SWITCH, TM-BANDIT and FULLMODEL-GOLD were recomputed from the teams' published numbers, not from raw data.
- VV-FULL with own volume; its bad-month claim (2% smaller).
- Running paper tests were not opened.
