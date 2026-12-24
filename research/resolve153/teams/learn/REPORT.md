# Learned models, clones and adaptive weights: what we now know

**In one line.** Of 25 ideas, 7 can be closed as unprofitable, 18 stay unresolved, and none is confirmed or good enough to be called promising. Learning finds small real facts about price moves. In our tests none of them reliably paid after costs.

All gains are in percentage points a year at MINT's risk. The number in brackets is the error. A result needs to be about twice its error before it means much.

## What was resolved, and how

We stopped asking only "did MINT earn more?", which is too noisy. We compared each learner with its own simpler copy over up to 388 markets these learners had never seen. We then repeated the comparison on 340 more shares, fetched later from a free source. That second set covers the same years, so it is a check on the markets and not on the period.

**Closed as unprofitable (7).** Their conclusions changed from "inconclusive":

| Idea | Why |
|---|---|
| TM-RLS | Loses in its first use (-3.03 (1.05)) and as a small separate book (-1.64 (0.83)). |
| HYB1-INTONLY | Same: -9.5 (4.1) and -1.43 (0.60). On 388 markets it only copied always holding. |
| S6-H8 | Loses in both uses; the small book -1.56 (0.87). |
| FULLMODEL-GOLD | Worse than its simpler copy: -0.36 (0.22). **Thin margin**: the range ends at about zero, and on the second set it ends just above zero. |
| MI1-A-GOLD | Its filter costs a tiny but clear amount, and has dropped no trade since 2015. |
| PLANNER-BTC | On other coins -2.01 (0.85), and costs are not the reason. |
| DIR-H10 | The strongest link the data allow (0.023) is below the 0.032 the book needs. |

## Best leads (none proven)

1. **U3-LEARN**, learned book on Bitcoin and gold: +1.11 (0.80), and +0.91 at doubled costs. But learning did not beat the frozen copy (-0.16 (0.19)), and new shares gave nothing. The most it deserves is a paper watch.
2. **U-MIND as a ranking of shares.** We froze it before getting the second set. The forecast held (link 0.020 (0.003)). The money test **failed**: reward for risk 0.50 before costs, 0.14 (0.25) after, p 0.29.
3. **ENGINE**, learned weights over equal weights: +0.68 (0.24), better in 14 of 15 countries. About half of this is trading less. On MINT itself it gave -0.25 (1.11), so it is a lesson about costs more than a gain.
4. **REV1-SIZE**: the pattern appeared in both share sets (+0.054 (0.017), +0.057 (0.019)). The deciding test, on years before October 2004, **failed** (-0.026 (0.030)).
5. **DIR-H6** on coins: reward for risk +0.61 (0.37), p 0.047 before counting the other tests; the forecast link itself was negative.

After correcting for the 25 ideas, only S2-CLUES and REV1-SIZE pass on their main comparison, and both then failed on money or on unused years.

**S2-CLUES** has an answer to its own question: yes, some clues can be trusted in shares. We ran 46 tests with 23 stand-in clues. Fading last week's move passed on both new sets. It does not pay: reward for risk +0.15 (0.17) and -0.35 (0.15). It did not show in coins, Bitcoin or gold.

## Why learners fail

- **Little information.** The best combination has a link of about 0.03 in new markets. Our made-up markets say about 0.04 is needed to pay on 20 markets, and more on two.
- **Learners overfit.** Training links near 0.05 fell to 0.01-0.03.
- **Costs take the rest.** Waiting for proof before trading avoided losses, but the gate almost never opened, so it earned nothing either.

## What each method showed

- **Shadow Clones:** no false alarms when there was no signal. Monthly relearning beat a frozen learner only with a link of 0.03 or more. Fast-adapting and regime learners lost to simple ones even when a real clue was present. This says what a design needs; it is not evidence of profit.
- **Return by Death:** fixes chosen from old failures (dips, dropped trades, sizing) did not hold up on new data.
- **Byakugan:** the share facts look like prices bouncing back after a short push; trading them costs about what they earn.
- **Observation Haki:** more clues raised the fit in training far more than in new markets.
- **Shikamaru:** trading less was the only change that helped widely.
- **Pokemon:** results flipped between shares, miners and coins, so "works in this type" was mostly chance or unproven.
- **First principles:** working out the link needed to pay closed DIR-H10 and explains most of the others.

## Faults found

- Project 226's saved accounts for C5-DIPS and ENGINE are larger than the size it reported. We rescaled them to 20% of MINT's risk; the combined test must use ours. TRANSFER-BTC's saved account has the same fault.
- `res.book` with `hold=5` trades daily, not in slower steps.
- In `bench` and `res.book`, a Friday gold clue can be filled at Friday's close unless days are counted in trading sessions.
- `res.gate` almost never opens at its set level.

## Failures, weak points and what was not done

- One verdict nearly went wrong: Q7-EXPERTS was -0.41 (0.13) on the first set and +0.19 (0.17) on the second. We kept it unresolved. Errors within one set of markets are too small.
- Share lists contain only survivors, which flatters buying dips and holding.
- Stand-ins: CLONES-FOUR (55-day breakouts), U-MIND (no live news), ENGINE (share books), DIR-H6 on coins (no open interest or option prices), S2-CLUES (23 clues for 116).
- Three energy futures keep small jumps where contracts change.
- Not done: the chance limit and many-clue average in MI1-E-OTHERS, the gate and extreme-only forms for ideas that replace a rule, and any forward test. The 18 open ideas mostly need new years, which only a forward paper test can give.
