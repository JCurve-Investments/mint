# Changes after the rules (all 23 Dec 2026)
1. fut_learned: V2's finalist was "all votes" itself, so the stream first duplicated fut_votes. Replaced by V2's plain yearly fit ("all learned"). Seen after the first C1: +0.93 (1.43) became +0.97 (1.45). First output: out/income_first.json.
2. dips.py: counting of dips (105,851 became 48,220, a wrong "not" on a table) and national indexes with different holidays (2 to 4 markets became 12 to 14). D1 and D2 did not change. First output: out/dips_first.json. 189 new shares had data, not about 240.
3. Execution: the first version found fills from minute closes, which charges the overshoot below the limit as a cost (-0.30 a year). Minute lows and highs are used instead.
4. Added after the results, not tests: funding with THREE-1's later same-coin filters; costs doubled without funding; equal money every day; buying at the next close.
5. The one-day-late mix cannot delay the night before the Fed, currency carry or value+momentum.
