# Team risk: can MINT cut exposure when the downside is too large for the reward?
**Answer: not in a way that beats simply holding less.** None of eight tests is supported or promising. The best (CONT) gains +.09 return per point of worst fall (rpf; MINT 1.47), p .15, and does not repeat on other markets. The three rules that react to losses already made, or to profit at risk, look harmful. October 2015 to June 2025, all costs included.

| Test | Own return / worst fall (MINT 29.1 / 16.3) | rpf gain (error) | p | Smaller fall: from holding less / beyond it | Second evidence, rpf gain (error) | Class |
|---|---|---|---|---|---|---|
| CONT: risk level also in calm markets | 20.6 / 10.6 | +.09 (.11) | .15 | 5.6 / 0.1 | coins -.006 (.008), others -.004 (.005) | Unproven |
| LIQ: smaller when the market is thin | 29.0 / 15.7 | +.03 (.09) | .28 | 0.2 / 0.4 | coins -.006 (.034) | Unproven |
| ACCT-VOL: one volatility target, 15% | 26.0 / 13.8 | -.01 (.15) | .52 | 2.5 / -0.1 | accounts of other markets -.006 (.007) | Only holds less |
| DOWNVOL: falls only as risk | 30.2 / 16.9 | -.02 (.19) | .54 | -1.1 / 0.5 | coins +.05 (.06), others .000 (.004) | Unproven |
| MAXVOL: larger of 5- and 60-day volatility | 26.7 / 12.8 | -.02 (.15) | .57 | 2.1 / 1.4 | coins -.04 (.04), others -.004 (.005) | Only holds less |
| CUSHION: smooth cut as the account falls | 25.4 / 14.6 | -.15 (.13) | .91 | 1.6 / 0.0 | -.013 (.010) | Harmful |
| GIVEBACK: smaller far above the exit level | 23.9 / 14.4 | -.19 (.22) | .84 | 2.7 / -0.9 | coins -.03 (.05), others .000 | Harmful |
| ACCT-BRAKE: brake on the account, 7.5% | 26.4 / 15.5 | -.22 (.21) | .88 | 0.3 / 0.5 | -.014 (.010) | Harmful |

"Holding less" is MINT resized to the same volatility. "Harmful" follows the script (chance of being better below 20%); it is not proof of harm. Smallest gains these tests could reliably find: .22 (LIQ) to .54 (GIVEBACK), or 15 to 37% of MINT's rpf. **Smaller true gains cannot be ruled out.** Doubled cost and one step late change no sign.

## Five worst falls, at equal volatility
Points saved on the way down, then points missed in the rebound (negative = earned more).

| Test | 2018 | early 2017 | mid 2024 | 2022 | late 2019 | Sum |
|---|---|---|---|---|---|---|
| CONT | 0.5 / 2.1 | 0.0 / 1.4 | -0.2 / 0.9 | 0.8 / -0.8 | 0.3 / -1.0 | 1.4 / 2.6 |
| LIQ | 0.8 / -0.2 | -0.1 / -0.1 | 1.4 / -0.6 | 0.0 / 0.0 | 0.4 / 0.1 | 2.5 / -0.9 |
| ACCT-VOL | -0.2 / 2.5 | 0.6 / -2.2 | -1.0 / -0.2 | -1.9 / -2.2 | -0.2 / -5.5 | -2.6 / -7.6 |
| DOWNVOL | 0.6 / -0.7 | 0.3 / 1.3 | 0.3 / -0.2 | -0.1 / 0.4 | -1.9 / -1.5 | -0.8 / -0.7 |
| MAXVOL | 1.8 / 0.1 | -0.3 / -2.5 | -1.7 / -0.7 | -1.1 / 1.6 | -0.9 / -4.1 | -2.2 / -5.6 |
| CUSHION | 0.0 / 0.3 | -0.4 / 2.2 | -1.2 / -0.3 | -1.3 / -0.6 | -0.9 / -2.7 | -3.7 / -1.0 |
| GIVEBACK | -1.2 / -0.1 | 4.9 / 0.2 | -2.4 / 0.8 | -2.4 / -3.1 | -0.8 / -4.4 | -2.0 / -6.6 |
| ACCT-BRAKE | 0.6 / -1.3 | -1.0 / 4.7 | -0.6 / 0.4 | -0.8 / -2.6 | -1.8 / 1.5 | -3.5 / 2.7 |

Protection mostly did come back in time. The problem is earlier: a rule that reacts to losses meets each fall at full size.

## What we learned
1. **Calm markets are not the problem.** Lower caps made rpf worse (cap .6: -.20, p .91; cap .4: -.16, p .77). Described afterwards: with Bitcoin held and volatility under 47%, MINT's Sharpe was 4.0 against 1.2 on all other days (difference error .9), with 19% of the losing points. The cap makes MINT hold *less* risk in calm markets than its target; CONT removes that.
2. **Correlation is no warning.** Bitcoin-gold correlation stayed between -.07 and +.12 on 80% of days. Using it changed the account target by -.01. A cut on correlation alone gave +.03 (p .08) but left the worst fall at 16.3%.
3. **The present brake is about right.** Book limits of 10, 20 and 25% gave -.06 to -.08; account limits of 5, 10 and 15% gave -.07 to -.19; none gave -.10 (on/off already seen before this study).
4. **MAXVOL is the tempting trap.** Its worst fall on the real path is 1.4 points better than holding less, and return at a 10% fall is 21.4 against 18.6%. All of that is the 2018 fall. On redrawn histories its typical fall at equal volatility is worse (16.1 against 15.3%), its second half is worse, and 7 of 10 coins disagree.

## Neighbours (all shown in results/, none chosen)
CONT: only the no-limit form was tried at .625; a finer band gave -.02. LIQ: +.05, +.01, +.04; volume alone .00. ACCT-VOL: 10% -.12, 12% -.04, 18% .00. CUSHION: five versions, -.08 to -.13. DOWNVOL: expected shortfall -.17, slower -.08. MAXVOL: -.17 to +.05. GIVEBACK: 7% -.36, 15% -.05, opposite sign -.02.

## Checks, faults and limits
- Look-ahead: prices and volumes after four marks were changed under 45 rules; no earlier holding moved. With the brake at 15% my account simulator equals dd.py to 16 digits.
- Repaired before scoring: daily volatility was used against a yearly target in ACCT-VOL and the account simulator. Repaired after the first scoring run: the first day of a fall was missing in the five-fall table, and my "days cut" description used holdings from inside the day. Neither touched a primary number.
- Dropped: a separate correlation test (inside ACCT-VOL). The suggested reward-to-shortfall rule became GIVEBACK, because sizing on trend strength had been tried.
- Two-market evidence: the main set is 60 pairs of non-coin markets. Shorter coin sets were kinder but noisy: Ether with 22 funds +.19 (.16) and +.18 (.16) for ACCT-VOL and CUSHION, +.03 (.07) for ACCT-BRAKE; 220 coin pairs since 2022 +.09 (.11), +.08 (.08), -.01 (.05).
- LIQ uses Binance hours only, from late 2017. Free trading in 2022-23 inflated its volume. The 175 other markets had no volumes here.
- dd.py: no fault found. Two notes: `late` delays Bitcoin only, not gold; `rpf_gain` is the median of differences, so it is not rpf_new minus rpf_mint.
**Suggestion:** keep MINT's size rules and brake. If less fall is wanted, hold less. CONT could be watched on paper; it is not evidence for a change.
