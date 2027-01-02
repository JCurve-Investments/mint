# Review of PAYER (barrier 12), 2 January 2027
Nothing from July 2025 on was read. All results are simulations, no evidence of profit. Cells: change of typical ten-year fall / points of losing-year chance. Marks: -10% and -3.

## How it was done
- **Blind first.** I wrote my plan and first simulator from PLAN.md, REPORT.md and the reports they rest on, without opening code. I knew the published answers.
- **Different on purpose:** blocks of random length, bears by chance, own storm law (one great storm of 20 to 52% every 35 years).
- **The blind run did not match:** D3b at the 10% plan gave -35% / -10, not -13 / -5.8. Two causes, found only in the code:
  1. The files let the gold half earn about 2.4 points above bills; I read "6%" as 4.
  2. **Fault in an old simulator:** dollars in the gold half are charged with *coin-exchange* failures at the same rate as Bitcoin dollars. This hurts any mix with more gold.
- I then took over (1). "Corrected" = exchange failures only on the Bitcoin half. "Harsh" = the files' failures, and bears that hit both halves: close to the report.

## Verdict on each claim (12 runs: 4 seeds x 3 block lengths; 6 runs for D3; spread in brackets)
| Claim | Report | Corrected | Harsh | Verdict |
|---|---|---|---|---|
| D1, 10% | -4.5 / -2.0 | -9.6 (2.0) / -2.6 (.3) | -10.7 (1.4) / -2.4 (.2) | **Holds**: misses losing years |
| D1, 14% | -1.1 / -.7 | -1.5 / -1.4 | -3.5 / -1.3 | **Holds**: misses |
| D3b, 10%, same median | -13.3 / -5.8 | -27.0 (2.7) / -9.4 (.7) | -16.0 (1.4) / -6.9 (.5) | **Holds with a correction** |
| D3b, 10%, same average growth | -10.1 / -5.3 | -25.7 (2.3) / -9.2 (.7) | -13.0 (1.3) / -6.5 (.5) | same |
| D3b, 14% | +1.5 / -1.1 | -3.0 (1.4) / -3.3 (.4) | -.1 (1.5) / -2.1 (.3) | **Holds**: misses the fall |
| D3, 10% | -18.4 / -6.9 | -31.2 / -10.8 | -20.1 / -8.0 | **Holds** |
| D3, 14% | .0 / -1.4 | -4.9 / -3.8 | -1.8 / -2.5 | **Holds**: misses the fall |

My D1 holds the full 20%.

**The correction for D3b.** Seeds and blocks do not threaten it, three assumptions do:
- **Redrawn records** (six): fall -3 to -31%. The report redrew only D3, never D3b, and its own -10.1 has an error of .7.
- **The cut to a 10% plan falls on Bitcoin only.** Gold stays at 6%. Cut both halves alike: **-8.2 / -3.6, fall mark missed**. Gold at 4.5%: -6.7 / -3.0.
- **Hindsight in sizes.** Sizes from 2015-19, lived in 2020-25: **fall +29%, years -.6**. Gold hardly moved before 2020, so the formula buys far too much.

## What comes from where (10% plan)
| | Corrected | Harsh |
|---|---|---|
| Free halves alone | -23.3 / -7.2 | -9.4 / -4.9 |
| Disaster bonds, halves equal (D1) | -9.6 / -2.6 | -10.7 / -2.4 |
| **D3b against a smaller MINT with equally free halves** | **-4.9 / -2.2** | **-7.2 / -2.1** |

Free halves alone give 60 to 85% of D3b's gain. **The comparison is not fair:** re-weighting needs no new payer. With equal freedom, disaster bonds miss both marks. The report's own numbers agree (about -8 / -1.9).

## Can the 14% plan pass?
Disaster bonds needed after fees, for both marks: about 3.3 points (corrected) or 3.7 to 4 (harsh). The report's 3.7 **holds**. Mild storms: -7.5 / -3.6, missed. Gold planned at 7.5% passes (-16.8 / -7.3), but without the bonds too: that is a kinder MINT, not a payer.

## Is 2.0 / 1.2 right?
- **2.0 is fair, a little harsh.** Its price route gives about 2.4, its record 2.1; a real fund made 3.9 in 2009-19, without a Miami storm. I would accept 2 to 2.5.
- **1.2 is harsh:** its price route gives 1.65; the other .45 is a judgement.
- The simulator takes another .4 a year on top (shared bad day), so 2.0 is really 1.6. Put inside the plan: 14% gives -5.0 / -3.7, still missed.

## Is "barrier 12 is not solved" right?
**Yes for "solved". But CRITERIA.md's own word is "partial":** mark met at one of the two plans.
- **The cleanest case is not D3b but the report's "D2 without the shares"** (halves equal, 20% disaster bonds, bond rule, money at most 100%). The team filed it as a cause check: -16.8 / -4.7 at 10%. Mine: **-18.1 (2.8) / -4.8 (.6)** corrected, -19.0 / -4.4 harsh, also met at the same average growth. No re-weighting, so the comparison is fair. 14%: -2.0 / -1.8, missed.
- **Weak spot:** the bond rule's .20. At .10 it falls to -7.3 / -2.5. Since 2015 it lost (-.39), and it failed the worst-months test. Planned reward of both payers: .32, under .35.
- CRITERIA asks for the mark of problem 5 **or** 6; the team demanded both. Under "or", corrected D3b touches -3 years at both plans (-3.3 at 14%), but -2.1 in the harsh world, and only -1.2 against free halves.

**My one design, unconfirmed (D4):** D3 plus small trend, currency carry and hedged reinsurers at shrunk rewards. 14% plan: about -5 / -4.0 corrected, -2 / -2.6 harsh. **Rejected:** the money runs out first.

## My own faults
My bond rule was at first twice too strong; those lines of out_main.txt and its CSVs are void, out_main2.txt replaces them. D4 and the single-assumption checks ran on one or two seeds.
