# News team: 29 ideas, 16 answered "does not pay", 13 still open, none promising
**The reserve (the share set's "test" pages) was not opened. No rule earned it.**

## What was resolved and how
- **MINT's missing votes (LIVE-A, B, D, FOLLOW-0, R2, R3, R5, NEWS-DIR: loss).** MINT's code shows that the AI vote sets the direction, unless MINT's veto overrules it. The order-book vote never sets it. I therefore read 2,665 of MINT's own replayed headlines blind, froze the answers and ran the same rules again. Every one of these rules loses 2.7 to 6.0 points a year, and every 90% range ends below zero. Example: FOLLOW-0 is right 50.9% of the time (error 1.1) and needs 61%.
- **Overdone moves, high confidence, calls against the first move (LIVE-C, C65, NEWS-FADE71: loss).** Bitcoin alone was too thin. With company headlines the pooled link ends at .034 to .044. Single 24-hour trades in Bitcoin need .060.
- **Word rules, event library, news added to a market model (NEWS-RULES, NEWS-LIB, S2-NEWSMKT: loss).** Tested on up to 28,599 dated headlines of 1,291 companies. Pooled links end at .019 to .028; costs need .029 to .034.
- **Release surprises (S6-H1: loss).** 545 release days from 1977 to 2000 and 95 unused markets gave links of +.021 (error .021) and +.008 (.009). The true inflation surprise did not drift either: -.101 (.040).
- **War risk (DIR-H7: loss).** Five related markets: -.010 (error .007).

## Best leads (none pays yet)
1. **The AI's raw vote.** Link with Bitcoin's next 24 hours +.076 (error .025). Machine-read company news shows the same sign: +.023 (.007), in both halves. As a Bitcoin book: +1.8 points before costs, -0.7 (1.4) after. My reading may include memory of history.
2. **MINT's veto seems to hurt.** It cuts the link from .076 to .037 (difference .037, error .023). The veto rests on the event library, which has no link of its own.
3. **Calls against the last day's move (FOLLOW-R4).** Link +.086 (error .037) on Bitcoin and +.031 (.012) on shares. The money still lost 2.3 to 4.4 points.
4. **Exits.** Holding to the end beat stop and target by .12% a trade (error .08).

**Cheapest useful step:** store the AI's raw side, before the veto, for every live event. No price outcome is needed to start.

## Conclusions that changed
Sixteen ideas move from "inconclusive" to "does not pay". Five of the nine that waited for the AI vote now have a plain loss (LIVE-A, B, D, FOLLOW-0, R2, with R3 as a sixth), NEWS-FADE71 fails by equivalence, and FOLLOW-R4 and GATES stay open. NEWS-AI and READER-R2 stay open for a better reason than before: a weak link probably exists, but it is smaller than the costs.

## Faults and limits
- My reading stands in for MINT's stored AI votes. Memory can only flatter it, so it supports a "no" better than a "yes". Ordinary events were sampled (1,000 of 6,908).
- The share labels come from an undocumented machine reader. Companies without a price today are missing.
- S6-H1 rests partly on a check added after looking (the true surprise). Without it, the pooled range still touches Bitcoin's need. The auditor should repeat it.
- NEWS-RULES (.028 against .031) and S2-NEWSMKT (.024 against .029) pass narrowly.
- For 14 ideas the money figure is Project 226's, not a new one. The assignment file holds an old S5-KALSHI figure (-4.85) beside the corrected one (-2.22); I used the corrected one and rescaled its saved account.
- No fault was found in res.py. Its needed_link describes a book that always trades; rare single trades need about 1.8 times more, and I used that higher need where it applies.

## Failures and abandoned attempts
Bulk files of the share set sit on a blocked host, so I read them page by page and stopped at 721 pages. I first cut my own reading short, then finished it after seeing the first result; that part was scored apart and agreed (+.077, error .040). The first price download ran out of time and was restarted.

## What each method showed
- **Observation Haki** (better information): the only one that found anything, a weak link from reading.
- **Byakugan** (mechanism): the first hour after news holds nothing (link +.004); what there is comes 6 to 24 hours later.
- **Shikamaru** (exits, size, confidence): changes how much is lost, not the sign.
- **Shadow Clones** (rival learners): word models, learned trust and the split Fed model did not beat simple versions.
- **Pokemon** (fixed states): "against the last day" is the one state worth logging.
- **Return by Death**: only one targeted fix, removing the veto. It helped the link, not the result after costs.
- **First principles**: a headline says what happened, not what was expected.
