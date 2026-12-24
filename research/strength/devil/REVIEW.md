# Devil's Advocate review of STRENGTH-1
Own code: `check.py`. Nothing dated 1 July 2025 or later was used. Errors are in brackets. Gains are points a year beside MINT at equal risk.

## Numbers
| | theirs | mine | |
|---|---|---|---|
| 17 old groups before costs: all / 2015+ / Jul 2020+ | .80 / .75 / .57 | .80 / .75 / .57 | holds |
| the same, base costs | .53 / .25 / .12 | .53 / .25 / .12 | holds |
| 22 new countries before costs | .91 / 1.56 / 1.27 | same | holds |
| the same, base costs | .39 / .67 / .52 | same | holds; fails after Holm (p .14) |
| 18 shortable before costs | .79 / .70 / .52 | same | holds |
| the same, base costs | .56 / .40 / .25 | same | holds |
| beside MINT, base | +.82 (.74) | +.80 (.74), p .14 | holds |
| beside MINT, before costs | +1.63 | +1.61 (.75) | holds |
| beside MINT, heavy | +.01 | -.01 (.73) | holds |
| bought side less index, base | +1.05 (.71) | +1.04 (.71), p .07 | holds |

The monthly check uses the same factor file as theirs. The daily check is rebuilt from the tercile files.

## Faults, by importance
1. **The status does not follow from the evidence it waits for.** With an all-in cost of 1% a year the gain has p .04; at 1.5% it is .056. For "Rejected" by the gain rule, costs would have to be nearly 10% a year. "Supported" also needs test 2 to pass (it fails after Holm) and the registered heavy-cost case to pass (it is zero). So no plausible cost quote settles the plain rule.
2. **The gain comes from the smaller markets.** Big five (US, UK, Germany, France, Japan): -.02 (.68). The other 13: +1.12 (.77). The gap was not tested for significance. Small markets are where a flat .10% and a 1% fee are least certain. My harsher guess for the ten smallest (.25%, 2% fee) cuts +.80 to +.41.
3. **Costs left out.** The book's own resizing (3.0 units a year by their count) and country resizing (.4) are reported but not charged. Charging both plus .5% for financing (my assumption) gives +.51 (.74).
4. **"All years" after costs is flattering.** It starts in 1931, for decades with the US only, at today's costs. From 1990: 17 groups .49 (.22), shortable .56 (.22). Still positive.
5. **"Final losses inside" is too strong.** Outside the US the documentation sets the final loss to -30% for two delisting codes and to 0 for all others. It is an assumption, not a record. US figures use recorded final returns.
6. **Small data fault.** IMTM has a false price on 12 February 2015 (-16%, then +26%). `money.py` drops the rise and keeps the fall. It is before the money window but enters the early sizing. Effect not measured.

## Checked and found fair
- No look-ahead found. Two days late gives +.89. Signs are right. Both legs are in dollars, so currency mostly cancels.
- 10.2 units a year counts buys and sells on both sides, and cost per unit is applied correctly. It comes from equal weights on surviving shares, not these portfolios. At 13 units: +.68.
- Dividend tax on the bought side only is right. The 1% fee is a guess: the weak third holds many very small shares.

## November 2020
- The arithmetic holds. Since July 2020: .52 (.59); without that month 1.23 (.44); January 2015 to June 2020 was .87 (.36).
- Leaving out the worst month always helps: the median 60-month window gains .28. Here it gains .70, which only 5% of windows match. So the month is unusual, but the choice is hindsight, and such crashes belong to this strategy.
- The weakening itself is not established (-.40, error .65). Their own table shows a larger drop from 2009 (1.24 to .52, p .10). The US (.28) and big five (.44) are weak since 2015 without any help from the start date.

## Bought side with an index hedge
- Not hidden size: hedging with the capped market, which has the same weighting, gives +1.11. Size exposure is there (+.69) but paid only .09% a year.
- Not market exposure: that is slightly negative. Removing it gives +1.44 (.66), found after looking.
- Mostly the same strength bet (.43 of the full rule, t 23) with a tilt to expensive shares.
- "As well" means "not distinguishable": +.24 (.36) against the plain rule. It ties up twice the money (.59 against .30). In the big five it loses: -.38 (.68). It assumes a cheap index hedge in all 18 markets.

## Wrongly buried?
- Own strength (market, size, value removed) is the best lead before costs: .88 (.26) since 2015, and +2.42 (.91) beside MINT on monthly data. At base costs +.20 (.89). Its spread is about .65 of the plain rule's, so costs weigh more. Its trading (11.8 units) is assumed, not measured. Measure that before closing it.
- Strength with value: +.45 (1.20). Not buried wrongly.
- Plain rule with market sensitivity removed: +1.17 (.66), p .03. After looking, one of several tries, not a finding.

## Wording to change
- Status: "Research exhausted on free history: positive but unproven; reopen with measured costs for the bought-side version". Not supported, and not rejected.
- "Weakening is mainly one month" to "the low figure since July 2020 depends heavily on November 2020; whether the rule weakened is not settled".
- "Does as well without shorting" to "not distinguishable from the plain rule, using twice the money".
- Add: "none of the gain is visible in the five largest markets".

## Not checked
Real spreads and lending fees, the turnover measurement from raw shares, the fund results beyond currencies and price jumps, their nine-way choice, short bans, the account-size figures.
