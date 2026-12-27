# Review 1 of PRESERVE-1: statistics and adversarial testing

**Answer. The code is right, but the case is weaker than the claims say.** My own rebuild matches the smaller-start sizes and CORE's New York account to the last digit. In the hidden bank the advantage is real, but it comes from one property: strong rises pay more than weak ones. With that property absent, the advantage is zero or negative. On real Bitcoin the property is likely since 2015 (8.8, error 4.5) and unproven since 2020 (5.1, error 5.8). **CORE's past gain is mostly luck of its order hour.** No version has earned "confirmed". CORE with A2 may be kept as "promising risk improvement, conditional on the link". CORE with A4 should not carry the headline.

Points of return a year, errors in brackets (91-day blocks on the past). "Rival": the same version made smaller.

| Claim | Verdict | My numbers |
|---|---|---|
| 1 CORE A4 | **Figures right, conclusion too strong** | Past 18.73/6.97 and 17.16/4.34 reproduced. At equal swing +.23 (.98) since 2015 and +.59 (1.13) since 2020; the claim leaves this out. Across 24 order hours the 2015 advantage averages -.33 and the fall is .19 *larger* than the unchanged version. Hidden +.60 (.12). Below zero in 4 of 24 worlds. |
| 2 CORE A2 | **Holds in the hidden bank; past gain is not evidence** | +.75 (.75) and +1.36 (.72). Chance for one test .16 and .05; allowing for the 35 tested pairs **.79 and .35**. Without 2020-21 +.68 (.84); without the five best trades +.14 (.58); 2015-19 -.03 (1.40). "No harm on 419 markets" holds only after costs. Before costs it is -.020 (.005), four errors worse. |
| 3 Full trend A2, A3 | **Holds in the hidden bank only** | By mechanism the errors are .24 and .37, not .10 and .15. On the past since 2015 A3 falls 11.35 where less Bitcoin of equal swing falls 10.50 and earns .7 more. In the calm-crash market used for the forensics A3 does not lower the fall (+.10). The return given up is .8 to 3.6, not 1 to 3.6. Neither beats plain F1 (+1.16). |
| 4 The link | **Right, and it is the whole case** | See the section below. |
| 5 B3 insurance | **Refused for CORE, unproven for full trend** | On the registered yardstick (ordinary return against a rival with the same crash fall): full trend +.02 (.06), CORE +.01 (.06). The typical crash fall changes by only .03 and .02. CORE's +.06 (.04) is 1.5 errors, and its past cost of .06 (.026) is 2.4 errors above the rival's; the plan allowed one. |
| 6 Forensics | **Right except one number** | 3.9 crashes, 13.5 on average, 25.5 at worst, and all Shapley shares confirmed. **The average crash is 35%, not 43%**: -.43 is a logarithm. The worst fall holds 3.6 crashes and lasts about 840 days. |
| 7 B1, B2, B4, B5, B6, A1 | **Mostly holds** | Training: B1, B2 and B5 lose by 2 to 5 errors. A1 is +.15 (.08) for CORE, so it is inconclusive, not ineffective. B4 beats smaller size in the calm-crash market (+.47 full trend, +.31 CORE), more than B3 does (+.09, +.05). |
| 8 Standards | **Usable after repair** | See faults 4 and 5. |

## Is CORE's gain its own, or luck?
**Mostly luck of the hour.** I moved CORE's single daily Bitcoin order through all 24 hours and changed nothing else.
- A2's advantage at equal swing averages -.18 since 2015 (range -1.74 to +.98) and +.32 since 2020. The hour in use ranks in the best 2 of 24 on both.
- A2 keeps the return (within .25) with a smaller fall from both starts in 5 of 24 hours; A4 in 4 of 24.
- The unchanged CORE itself ranges from 17.0 to 20.4 by hour, more than any effect claimed here.

"Better in all 76 start months" is worth about 1.4 independent tests: the windows share one end date, and a rule with no advantage wins all 76 in 22% of redraws.

## How much of the advantage is the link?
**All of it.** I built 12 markets (two kinds of swing, six pay patterns, 500 histories each) for the Bitcoin half alone, against the same book made smaller at the same typical fall. Ranges cover both swing kinds and both order rules; the two extra patterns (weak trend without link: -.6 to +.3; only strong rises pay: +2.4 to +5.6) agree.

| Pay of strong against weak rises | A2 | A3 | A4 | F1 |
|---|---|---|---|---|
| As measured since 2015 | +1.0 to +2.2 | +2.1 to +3.1 | +2.3 to +3.9 | +2.1 to +3.3 |
| Half of that | +.3 to +1.0 | +.2 to +1.6 | -.1 to +2.5 | -.8 to +1.2 |
| Trends exist, no link | -.7 to 0 | -1.9 to -.5 | -1.5 to -.7 | -2.7 to -1.2 |
| Reversed | -1.9 to -1.6 | -4.8 to -3.3 | -4.8 to -3.5 | -6.3 to -4.4 |

The 24 hidden worlds say the same. For the full trend with A3, advantage = .01 (.19) + .149 (.023) x link; for CORE with A2, -.08 (.08) + .062 (.010) x link. The hidden bank's link is 8.5 to 9.1 in three of four families, the full 2015-25 value. One of its mechanisms draws real days by their 30-day strength, so it copies the link in. **The bank therefore tests "if the link is as strong as in 2015-25", not whether it is.**

Real Bitcoin: 2015-19 13.0 (7.2), 2020-22 8.6 (7.3), 2023-25 1.6 (8.7). 2020, 2022 and 2023 are negative. It is positive at all 24 hours of the day since 2015. Ten coins together: 8.1 (4.3).

## Faults by severity
1. **High. The headline moved.** The plan named CORE with A2 and full trend with A3 as the main questions and called everything else description. Claim 1 leads with CORE A4 and gives no equal-swing figure for the past.
2. **High. The order hour was never varied**, though CORE's special result was the owner's direct question.
3. **High. The registered yardstick for B is not reported.** `table2.swap` cannot run on this bank: version 2 has no B3, which raises a KeyError. I ran it without version 2.
4. **High. The risk standard lets plain shrinking pass as "found".** CORE at 85% size lowers the fall in all four families and on both past starts, and by construction never loses to its rival. Require a win over the better rival by two errors, and compare the past fall with the equal-swing rival, not the unchanged version.
5. **Medium. "Confirmed" for risk is close to a coin toss.** A copy with its advantage removed passes in 48 to 73% of two-year windows. For profit, half a point at two errors needs about 90 years for A2. The insurance standard should name the registered yardstick. The standards were written after the past and training results were known; say so.
6. **Medium. The error between worlds is too small**, because the worlds share four mechanisms. By mechanism: CORE A2 .09, CORE A4 .11, full trend A2 .24 and A3 .37. All stay positive.
7. **Medium. Left out:** CORE A2 in training is -.04 (.05), -.34 in the crash family; A4 raises CORE's typical fall by .5 in the calm-crash market.
8. **Low.** The worst real crash-order day, -.3%, is of the crash dollars (.03% of the account); the assumed 30% is a hundred times that. Two of the four hidden result files were finished about half a minute before the freeze commit; the plan admits the overlap, and the order of reading can't be checked.

**Sound:** the rivals are fair. Straight-line interpolation errs by at most .1, no loan is used, and equal swing gives the same signs (CORE A2 +.19 (.04), full trend A3 +.56 (.07)). The bank's fingerprint matches the frozen one.

## Corrected wording
1. "CORE with A4: inconclusive on the past (+.2 (1.0) at equal swing), positive in the hidden bank. Its past figures depend on the order hour."
2. "CORE with A2: promising risk improvement, **if** strong rises keep paying more. The past neither supports nor refuses it."
3. "Full trend with A2 or A3: same condition; the past since 2015 is slightly against it."
4. "Without the link (reversed on 419 other markets, not shown on Bitcoin since 2020) the refinement is worth nothing or costs money."
5. "B3: no measurable value on the registered yardstick; refused for CORE, inconclusive for the full trend."
6. "3.9 crashes of 35%." 7. "None is shown to beat smaller size; A1 inconclusive; B4 helps only if crash orders lose heavily."

## Which version for a paper test?
**None as a test of profit. If one is wanted, CORE with A2, as a shadow calculation beside the unchanged CORE, not as a new portfolio.** It has the smallest error and does the least harm when the link is absent.
- **Primary measure:** return less that of CORE with less Bitcoin at equal swing, averaged over all 24 order hours. This cuts the past error from .75 to .46.
- **Second measure:** the link itself, on Bitcoin and the ten coins.
- **Time:** at the single hour, the error after one year is 2.4 points. An advantage of 1 point needs about 22 years and half a point about 90. Averaging the hours shortens this to about 8 and 33 years. The link needs about 10 years of new days at its past size.
- **One year can show** that orders, sizes and costs match the calculation, not that A2 is better.

Scripts: `own.py` (rebuild), `r1` to `r10`. I did not judge claim 9.
