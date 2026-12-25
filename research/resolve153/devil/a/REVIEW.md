# Devil's Advocate, part A: the good news and the combined result (24 Dec 2026)
Own code in `code/`, data to 30 June 2025, paper only. Points = extra return a year for MINT at equal risk; errors in brackets. "After looking" marks what I chose after seeing a result.

| Claim | Theirs | Mine | Verdict | Why |
|---|---|---|---|---|
| FUND-MOMENTUM, reward for risk, open shares / reserve / indexes | .43 (.15) mixed / .40 (.16) / .40 (.17) | .50 (.17) / .31 (.18) / .38 (.17) | holds | Monthly rebuild from the raw Yahoo answers. My first run gave .11 for open shares: frozen prices got huge weights. With frozen prices left out (after looking) .50 |
| Survivor lists inflate it | feared | they **lower** it | fear not confirmed | Made-up shares without momentum: today's survivors give -.5 to -.15, never above 0. With real momentum the survivor list shows .19 of a true 1.09. Real placebos are also negative (-.15, -.16) |
| Both sides earn | not shown | long .56 (.20), short .54 (.17), equal weights | holds | The half of shares that did worse later also gives .29 (.17) |
| Costs of shorting abroad | .05% a side, .5% a year | at .20% and 2%: .33 (.19); at .30% and 4%: .08 (.19) | corrected | Ordinary retail costs remove nearly all of it. Without five hard-to-short countries .37 (.17) |
| Timing | one month skipped | not skipped .53, a month late .42 | holds | Books neutral inside each country: .48 (.17), so currency is not the source |
| 261 older US shares | -.10 (.18) | -.07 (.16) | holds | Counting them as a third source still gives an 86% chance |
| CARRY-K1K4 | +.30 (.04) | **+.17** against MINT as recorded | corrected | See change 1 |
| TM-CARRY, new places | +5.3% (2.2) | +5.3% (2.2); since 2022 +1.6 (1.3), at doubled costs -.5 (1.5) | holds | Class 5 is right |
| TM-BTC1M on coins | 30 days +.20 (.15), other lengths about zero | 30 days +.22 (.18); 10 to 90 days +.01 to +.24, all above 0 | holds, a little better | 30 is not a lone lucky length, but no length is proven |
| LIQUIDITY-BTC | +.66 (.64); 4 and 26 weeks lose | +.84 (.74); ten lengths from 4 to 52 weeks all above 0, average +.43 | class holds, reason corrected | Chance 78%, below the 80% line |
| Idle money in T-bills | +.9 to +1.4 since 2022 | +.13 (.22) for 2020-25, +.60 (.22) since 2022 | mostly a bookkeeping illusion | See change 5 |
| Honest engine | -4.3 (1.5) | same rules -4.0 (1.4); **repaired -2.4 (.8)** | sign holds, size wrong | See change 6 |
| Class 2 ideas together | +.44 (1.12) | +.44 (1.11) with their carry number; about +.3 with mine | holds | Link between the two -.02; 96% of the best months kept |

**Sample of 12 entries.** The saved accounts of all 153 ideas give the money number in their files, except CARRY-K8 (file +.05, account -.57; the file quotes an older review). From raw data I rebuilt five of the twelve: MI1-CAUSE-GOLDVOL .137 (.066) against .138 (.066); MARKETS1-COMPANY .046 (.052) against .045 (.050); POKER-BTC reserve -.006 (.012) against -.011 (.014); SCALE1-PROOF, gold's rule only, +.002 against -.003; S6-H5 +.0096 (.0015), 15 of 16 markets better, against +.0033 (same sign; my list has more rate futures).

## Changes that must be made
1. **CARRY-K1K4: stay in class 2, gain +.17 instead of +.30.** The +.30 is measured against a simulation that pays 1.23% a year in costs. MINT's record charges a flat 1%. Resting orders cost .58%, with bad fills and 5% missed orders .67%, which leaves +.17. If bad fills are three times worse, +.08. The error of .04 is far too small: the real doubt is the fee list and the fills. Call it a cost saving, not income. The test on unused data (p .011) belongs to the switching rule, which adds nothing on Bitcoin, so it does not support this gain.
2. **REV1-STATE: class 2 by the rules, extra gain 0.** Own .32 (.21) and all new markets .12 (.07) pool to .20 (.13), a chance of 86% after shrinking. The script used an old fallback number (45%). It is the same bet as TM-BTC1M and already inside MINT: count the two as one. Its new evidence is before costs; say so.
3. **TM-CARRY: class 5, new reason.** Pooled properly the chance is 74%, not 45%, still below 80%. As an exchange for MINT's own funding part it earns +.13 (.21) and loses .63 at doubled costs.
4. **LIQUIDITY-BTC, FUNDING-PARK, Q3-VALUE: agree with class 5.** LIQUIDITY-BTC misses the line narrowly; drop "neighbours disagree" as the reason and put it first on the waiting list. FUNDING-PARK is a condition: at the 62% that Deribit paid its gain is +.04 (.18). Q3-VALUE's profit is FUND-MOMENTUM's and must not be counted twice.
5. **"Idle money in T-bills" is not a new source of profit.** The gold half already earns T-bills on its idle money. The Bitcoin half has 75% in coins for the funding trade and 25% as margin. The 3% charge is the assumed funding on the trend position, not interest on a loan. Trend in plain coins with the rest in bills gives +.54 (.22) for 2020-25 with no extra fee, +.13 (.22) with .05% a side more, -.27 with .10% more and -2.4 at Kraken's list price. Measured above T-bills, the reward for risk does not change (1.55 and 1.56). Against one book on funding paid in full it loses 1.05 (.58). Only the margin is unpaid: 12.5% of the account, worth **+.31 a year (+.47 since 2022)**, and only if the exchange accepts T-bills as margin. List that as a question about the exchange, not as a finding.
6. **Combined test: repair `combine.py` and replace the headline -4.3 with about -2.4 (.8).** SWITCH had traded on one single day before 2021. The engine took that for near-zero risk, gave it the largest size (3 times), and added risk in 2021 became .89 of MINT's. That is why the total is .38 against a cap of .30. Asking for at least 20 past trading days (after looking) gives -2.4 (.8) at .18 added risk; 250 days gives -2.0 (.8). Copies without skill average -1.3 with a spread of 2.0, and 32% do as badly. So the fair sentence is: "choosing ideas by their past record did not help, and did no worse than luck." Do not say the ideas destroy 4 points.
7. **Sensitivity (after looking).** With the fault left in, eleven other settings give -1.5 to -4.5. With SWITCH out, one strict setting (cap .10, proof at t 2, stronger shrinking) gives +.31 (.14) at only 3% added risk. It is one of many tries and no lead. "No change to MINT" stands.
8. **FUND-MOMENTUM: class 2 is fair.** Replace "survivors flatter it" with "costs decide it": break-even is near .30% a side plus 4% a year for lending. Since July 2020 it added only +.17 (1.12) to MINT. It needs about 43% of the account on top of what MINT already uses.

## Not checked
- Seven of the twelve sampled entries from raw data (ANT-WIDTH, CLONES-FOUR, HYB1-INTONLY, S1-STATE, NEWS-FADE71, S6-H7, SLOW-DRIFT): only their saved accounts.
- Real lending fees, taxes and lists with dead shares; none is free. My survivor worlds are made up.
- Real fills of two legs together; I used the team's own fill numbers (.014% an order, 5% missed). Whether any exchange takes T-bills as margin.
- The three central banks behind LIQUIDITY-BTC, and the raw prices behind MINT's own record.
- `d6b.py` also holds a repair that cut each idea's early history by mistake (-.9). I do not use it; `d6c.py` is the right one.
