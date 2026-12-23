# NEWS-1: does the news at each buy tell a lasting rise from a fake one? (written 23 Dec 2026, before any headline is joined to a result)
AP's go-ahead 23 Dec 2026 ("hmm sure try this"). Paper only, free data, nothing on or after 2025-07-01. MINT sees only headlines it would really have had in time.
Counts of buys and headlines were looked at first; no result of any buy was joined to a headline or a label.
## Buys and results
The FILTER-1 buy signals (research/ideal/filter/filter1.py) on daily, 8h and 4h charts; 2h charts are left out because their holds are too short for late news. Bitcoin Nov 2019 - Dec 2024, gold from 2000 to 2019/21.
FADED = price at the end not above the price at the start. Result = the volatility-scaled gain of FILTER-1. The same outcomes were already used by FILTER-1 (other clues).
## Headlines and delays
- Bitcoin: CoinDesk Data archive on Hugging Face (77 sources, time to the second). Cut-off 2 hours before the buy (MINT's Bitcoin news delay: median 9 minutes, three quarters within 97 minutes). Window: the 24 hours before the cut-off.
- Gold: Sinha-Khandait commodity headlines (day only, no clock time). To be sure MINT had them, only headlines dated at least 1 day before the buy's calendar day; window 3 days; at least 2 headlines.
## Cards, built by fixed code
Per buy time (buys in the same 12 hours share one card, built at the earliest): titles about Bitcoin or the whole crypto market (gold: all), near-identical titles merged, ranked by number of outlets then most recent, top 6.
Digits, months and weekdays are masked, cards are shuffled, and no price, date or result is shown.
## Two readers, one yes/no each: REAL CAUSE or not
- Reader A, Claude (this session), one label a card: R = a concrete new development that gives buyers a lasting reason (approval, large purchase, adoption, helpful policy or economic news; for gold also fear, war, rate cuts, weak dollar, strong demand);
  B = bad news dominates; P = only price talk, opinion or nothing relevant. K is added when Claude recognises the event and so may know what came next.
- Reader B, fixed word lists in news1.py. It cannot know the future.
REAL CAUSE = R. Everything else = no.
## Pass marks (4 tests: 2 readers x 2 assets)
- N1 buys with a real cause fade at least 10 points less often; one-sided p < 0.05 after Holm over 4, month-clustered.
- N2 skipping every buy without a real cause lowers the total result by at most 10%.
- N3 right direction in most periods (Bitcoin: at least 4 of the 5 years 2020-24; gold: at least 3 of 4: up to 2007, 2008-11, 2012-15, 2016 on).
- N4 for Reader A: N1's difference is still at least 10 points without the K cards.
YES = all marks for a reader and asset. NO = the upper 95% bound of the difference is below 10 points. Otherwise the answer is NOT ENOUGH DATA, and is reported as that.
A yes makes it a candidate that must still be proven on news published after Claude's training ended.
## How much late news costs (shown, not a test)
Reader B again with cut-offs 0, 6 and 12 hours before the buy (Bitcoin), 24-hour windows limited to the pages fetched.
## Amendment 1 (23 Dec 2026, before any label or result)
Gold gives far more cards than Claude can read carefully in one sitting. Reader A reads every Bitcoin card and the first 400 gold cards of the shuffled list; Reader B covers all. Each reader is judged on the cards it covered.
## Amendment 2 (23 Dec 2026, before any Bitcoin result)
From Bitcoin card 66 on, Reader A sees the first 380 characters of each card (the top stories, which are ordered by number of outlets). All 670 Bitcoin cards are still read. 128 Bitcoin moments had fewer than 3 stories and have no card. Null titles in the archive are skipped.
## Outcome (23 Dec 2026, scored once): 0 of 4 pass
| Asset, reader | Buys | Real cause | Fade: real / other | Gap (95% range) | Verdict |
|---|---|---|---|---|---|
| Bitcoin, Claude | 768 | 16% | 59.7 / 59.2 | -0.5 (-10.1 to 9.0) | NO |
| Bitcoin, word list | 768 | 44% | 58.4 / 59.9 | 1.5 (-5.2 to 8.3) | NO |
| Gold, Claude (400 cards) | 464 | 21% | 63.5 / 63.6 | 0.0 (-12.7 to 12.8) | NOT ENOUGH DATA |
| Gold, word list | 1,273 | 22% | 68.0 / 65.5 | -2.4 (-10.3 to 5.4) | NO |
Skipping buys without a real cause would keep only 8-31% of the total result. Lateness, Bitcoin word list: gap 1.7 / 1.5 / 4.6 / -2.1 points at 0 / 2 / 6 / 12 hours: headlines with no delay did not help either. MINT's own daily rule: 58 Bitcoin buys, gap -18.8 (-47.9 to 10.2); gold 2 buys only.
Limits: titles only, one human-style reader (Claude), whose recognition of famous events is flagged by itself; gold headlines are day-stamped and end in February 2019.
