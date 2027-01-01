# Devil's advocate: what is wrong with the four reports and the experiment
28 Dec 2026. Tags: [E] measured here or in a named MINT study, [A] my judgement, [U] unresolved. All data end 30 June 2025. No trading rule was run. Code and output: `da_code/`.

## Short answer
- The arithmetic is mostly sound. I rebuilt it with separate code and it reproduces. **The conclusions drawn from it are often too strong.**
- The main recommendation ("more markets turn 60 years of proof into 1 to 3") hides an assumption: a strategy far better than anything MINT has found.
- The same gains are listed in up to three reports.
- The experiment cannot show that the incomes are safe together.
- **Realistic total: about +1 point a year (range -0.5 to +2.5), of which only about +0.5 is not already in MINT's plans [A].**

## 1. Rebuilt figures [E]
| Claim | Theirs | Mine | Verdict |
|---|---|---|---|
| Gold, weekly variance explained | 30% (29 adjusted) | 30% (29) with 8 drivers | Holds |
| Gold per typical week: dollar / real yield | -1.2 / -0.8 | same | Holds |
| Bitcoin, outside drivers | 25% | 25% | Holds |
| Unexplained: gold / Bitcoin | ~70% / 61-75% | 71% / 63-75% | Holds |
| **Bitcoin outside share, 2020-22 to 2023-25** | **33% to 3%** | **Wednesday weeks: 33 to 3. All five week-ends: 15-33 to 3-15; average 25 to 9. Daily: 18 to 12** | **Overstated** |
| Next week, all drivers, unseen data | gold -5%, Bitcoin -17% | -5%, -13% | Holds |
| Independent markets in the 26 | 8.7 learning, 4.5 holding | 8.7-9.5 and 4.5-5.2 over five week-ends | Holds |
| One trend rule on the 26 | 10.9 | 9.8-11.5 | Holds |
| Experiment: links; effective incomes, nine long / all twelve | as filed; 7.7 / 10.9 | same table and links; 7.7 / 11.0 | Holds, but see section 2 |

**Next-week forecasts.** The top drivers' links, averaged over five week-ends, are +.01 (dollar), -.05 (real yield) and -.06 (two-year yield) for gold, error .03. For Bitcoin: +.04 (technology shares), .00 (funding), +.01 (expected inflation), error .06. But "all drivers do worse than the average" partly blames a crude method: many inputs, few weeks. With heavy shrinkage the results are +0.2% and -0.8%, which is about zero, not harmful.

**The 33% to 3% headline.** Direction is probably right (block-shuffle p .035 on their own weekday), size is not. Technology shares' link in 2025 is .57, as high as in 2022. Say "weaker and unstable", never "gone".

## 2. The panic experiment
**Is a low link just idleness, late prices or bad alignment?**

| Check | Result [E] |
|---|---|
| Idle weeks | Matters for two. Bitcoin dips act in 25% of weeks: link with Bitcoin .18 filed, **.41 when active**. Index dips: with shares .40, .49 when active. Month-end acts in 41%, still about .05-.10 |
| Late or smoothed prices | Matters for some. Share link this week, then summed over five weeks: catastrophe .10 to .30 (error .16), funding gap .14 to .38 (.17), MINT .11 to .24 (.08), carry .17 to .30 (.15) |
| Monthly | Catastrophe .09 to .26, MINT .11 to .24; share strength more negative (-.38) |
| Alignment | Index dips tracks **yesterday's** US session (.41), not today's (.06). Partly Asian hours, partly date stamps [U]. Moved one trading day, weekly link .40 to .49, panic result -.89 to -1.00. Other series line up |
| Effect on the count | Small: 11.0 to 10.7 |

**What is wrong with it**
1. **The significance test answers a different question.** The plan compares panic weeks with an ordinary straight-line link. The p-values instead test panic results against zero, which any correlated income fails. Testing the *extra* loss, only one of 24 pairs survives correction, MINT against Bitcoin, and it is *milder* than the line. The funding gap is the only hint of extra harm (-.26, corrected p .26).
2. **"No extra panic" is not shown.** The smallest visible extra effect is about .35 of a typical week. There are 51 panic weeks, in about 24 episodes.
3. **The count in SPY's worst fifth is nearly meaningless.** It re-centres each income inside the bad weeks, erasing their common fall. It gives 6.8 and 9.3; *random* fifths give 7.3 and 9.6. Counting falls together in the worst tenth gives **5.1 of 9 and 6.7 of 12** (holding: 3.1 and 5.2). A bell-curve world gives 5.6 and 7.4, so most of the drop is ordinary linkage.
4. **They do fall together.** Three or more of the nine fell sharply in 26 weeks; unrelated incomes would give 12. An equal-risk basket of the nine averaged -1.6 typical weeks in shares' 26 worst weeks. Without the four share-like incomes (index dips, breadth trend, mergers, floating notes) the excess mostly vanishes: 4 weeks against 2.
5. **Survivors on paper.** Most of these series were kept because they looked slightly positive, and none is confirmed. Unrelated but unpaid adds nothing.
6. **The worst shared trigger is absent.** No series contains an exchange, broker or stablecoin failure striking MINT, dips, funding and crash orders together.

**It supports:** weekly links are mostly small, and four incomes are partly shares in disguise.
**It cannot support:** "eleven independent incomes", safety in a crisis, or any profit figure.

## 3. Errors in the reports, by severity
**1. Breadth does not buy cheap proof (statistics B, adaptive 2).** Years of proof = 7.85 ÷ reward². Extra markets help only by raising the reward. The tables quietly assume:

| Link | Independent markets | Implied reward before costs | Years |
|---|---|---|---|
| .05 | 1 | 0.36 | 60 |
| .05 | 20 | 1.6 | 3.0 |
| .05 | 50 | **2.5** | 1.2 |
| .01 | 50 | 0.5 | **30** |

MINT plans on 0.8. A believable neutral income (0.5) has a link near .01, so proof takes 30 years, not 1.2. Breadth **rejects big claims quickly**; it does not prove modest ones. Statistics asks for 20 independent markets; adaptive finds 416 symbols give only 9 for a plain trend rule.

**2. A pass mark that is already met (quant 3).** The trend test passes if the combined estimate exceeds 0.2. The combined estimate *before any new data* is 0.236. A worthless new market set would still pass about 37% of the time, more if its error is larger.

**3. Double counting.**
- Cheaper trading appears three times: +.5 to 1.1, +.3 to 1.1, +.1 to .5. The "+1.1 for half costs" is one history. About +.4 to .5 already sits in refined MINT's 14.5% plan through cheaper holding. INTEL-1 found about 0.1 point per .01% saved an order, so the proposed .02% pass mark is worth about **0.2**, not 1.1. If the owner's venue charges entry-level fees, true costs may be *higher* than the record (RESTING-1: -0.55 on the funding trade).
- Event bids and crash orders appear in quant 4, micro 2 and 3, adaptive 5. Both were already in Round III's plans.
- Futures basis: quant 6 = micro 5. New listings: quant 7 = part of micro 4.

**4. Old ideas renamed.**

| "New" idea | Already |
|---|---|
| Fast-feedback brain | FWD-ORDERS plus the fill record |
| Event reader | READER-R1/R2 |
| Slow-flow ledger | BOTTLENECK-1 and Round IV collectors; only central bank data are new |
| Shared-shock budget | Round III-IV company limits, *extended* to payer and trigger |
| Broad futures trend | BREADTH-1 and Round IV, there marked closed |

**Truly untested:** token unlocks, a payer-and-trigger table, tenders and SPAC cash, separate small commodity markets.

**5. Against closed findings.** Reopening futures trend is fair on power, but "one look" cannot settle it. Neutral trading on many coins lost 11.5% a year since 2024 at short horizons (GRAND-2).

**6. Tests without power.**
- Unlocks: 300 events, half independent, see 4.6% an event against a hoped-for 2%. Many unlocks fall on the same dates, so the true count may be lower.
- Event reader: 785 questions prove a 10-point advantage. A plausible 5 points needs 3,140.
- Crash orders: five crash episodes test filling, not profit.

**7. Ideas that raise the chance of ruin.**
- Shorting unlocks or new listings: unlimited loss, one contract rose 348%.
- Funding gaps between venues, crash orders and event bids: more money at the places most likely to fail in a panic.
- Any diversifier held at the same broker does not diversify: version 2 already keeps about 75% there on average.

**8. Symptom, not cause.** Cost savings, the floor, the warning and the ledgers are useful housekeeping. None creates an unrelated income, which is what the root cause (one large bet) requires.

## 4. Classifications to change
| As written | Should be |
|---|---|
| Speed: "universal race" | Someone wins it. Losing it is **MINT's** limit |
| Seeing customer orders, private information: "universal for outsiders" | An **access** limit |
| All funding-based incomes crash together: "universal" | **Untested here.** Carry showed no detectable extra loss, with weak power |
| "Shown knowable a week ahead: 0%" | "**Not detected**" |
| 30% at a 1% fall "not reachable with slow incomes" | Right for incomes near 0.5-0.7 with any shared link. A conditional calculation, not a law |

## 5. Corrected ranking
Benefits are my shrunken centres [A]. Scores: profit / drawdown / yearly consistency / prediction / learning.

| # | Solution | Centre, points a year | Cheapest decisive test | Pass and stop | Scores |
|---|---|---|---|---|---|
| 1 | **One-failure table**: loss if any one venue, broker, keeper, stablecoin or payer fails | 0; cuts ruin | Arithmetic on current holdings, 2 weeks | Pass: no single failure costs over the owner's limit (suggest 25%), broker included. Fail: fix before adding any income | 0/3/2/0/1 |
| 2 | **True cost at the owner's own venue** | +.3 (-.3 to +.8) | Fee tier and live quotes first (days); then 196 paired orders, about 3 months, beside FWD-ORDERS | Pass: .02% saved an order, lower bound above zero, misses counted. Stop if fees alone show under .01% | 1/0/1/0/1 |
| 3 | **Fill truth** for crash orders and event bids | +.4 together, already planned; bids 0 until legal clearance | Existing frozen records: 165 fills; crash orders over 5+ episodes | Pass: crash fills 80%+, average above zero after cancellations. Stop bids if half are cancelled | 1/1/1/0/2 |
| 4 | **Unlock and listing kill test** | +.1 | Desk count of *independent dates* in a calendar as published then, 2-4 weeks, before any price is read | Go on only with 150+ dates and affordable shorting. 150 dates can confirm only 4.6%+ an event; otherwise park. One look | 1/0/0/2/1 |
| 5 | **Dated ledger** of decisions, forecasts, market odds | 0 | Process check, 3 months | 99% stamped before outcome; an outside rebuild matches. Reader judged against market price only, at 785+ separate questions | 0/0/1/1/3 |

**Keep running unchanged:** futures reserves (+.1 to .2, 1/1/1/0/0).
**Park until access is known:** catastrophe insurance (+.2, 1/1/1/0/0), tenders and SPAC cash (dollar-capped, 1/0/1/0/1).
**Park until the pass mark is repaired:** broad or small-market trend (+.2, 1/1/1/0/1). Judge the *new* markets alone; expect "cannot tell".
**Park:** neutral families, until someone names one mechanism and its costs (1/0/1/1/2).
**Drop:** better data-release guesses, buying option or liquidation history, money-sharing learner now, dying-edge stop rules (a warning is fine).

**Total.** Adding every centre above, parked ideas included, gives about +1.5. Allowing for overlap, access and failure, plan **+1.0 (-0.5 to +2.5)** at the same typical fall. Only about +0.5 is new. That moves 14-14.5% to roughly 15%.

## 6. What the owner should NOT conclude
- That MINT has eleven independent incomes.
- That more symbols or a smarter model shorten proof.
- That "not found" means impossible, or that "untested" means promising.
- That 30% with a 1% fall is closer. Nothing here moves it.

## Limits
Same suppliers as theirs, so shared errors stay hidden. I did not rebuild the 416-market neutral count, crypto-internal drivers other than funding, or the random-return tables.
