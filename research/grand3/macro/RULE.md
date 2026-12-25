> **DO NOT USE.** A reviewer found faults (../review/minds/REVIEW.md). Not frozen, not running, not mended.

# Paper rule AGREE-1, frozen 25 December 2026
A lead, not a proven income. Paper only. No part may be changed; a change starts a new record.
1. **Clue, every weekday after 16:00 New York**, from data public by then, per market, between -1 and 1:
   A1 = survey revisions (Survey of Professional Forecasters), A2 = 2-year Treasury yield less its value 260 weekdays before, A3 = home-made surprise index from ALFRED first prints (30-day memory). Signs and scaling exactly as in `code/clues.py` and `code/trades.py`. Clue = mean of the three, a missing one counts as zero.
2. **Trend trade**: close above the close 21 sessions before, out when not, next close, for the 182 market sides of `code/trades.py`; size 10% / own past swing.
3. **Size** 1.5 if the clue on the entry day is above zero, .5 if below, 1 if zero. The size stays until the exit.
4. **Record two books side by side**: this one and the same trades at size 1. Judge only the difference in net R between agreeing and disagreeing trades of the same quarter. Expected at half effect: +.03 R. Error after 3 years about .08, after 10 years about .04, so this record cannot prove the rule on its own; it can only refute a large effect.
5. **Beside it**: MIX3 (`code/final_a.py`), the macro book without trend. Expected near zero in most years, a gain in a turn like 2008 or 2022. Judge it at the next such turn, not by the calendar.
6. Nothing goes into MINT from either record without AP's yes.
