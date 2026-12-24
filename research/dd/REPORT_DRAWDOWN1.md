# DRAWDOWN-1: can MINT fall less without earning less? (24 Dec 2026)

Plain-language report: https://claude.ai/artifact/UMJm55D5SUitkaYGtq12At. Rules written first: `PREREG.md`. Research only; MINT, its paper tests and the locked months (from 1 July 2025) were not touched.

**Result: 29 primary tests, 0 supported, 1 promising (LONGSTATE), all Holm p = 1.00.** Combined-S (supported only) is MINT itself. The honest lever is size.

| Oct 2015 to Jun 2025, all identified costs, before tax | Return a year | Worst fall | Typical 10-year fall | Return above T-bills per point of fall |
|---|---:|---:|---:|---:|
| MINT | 29.1% | 16.3% | 15.4% | 1.47 |
| MINT at 60%, rest T-bills | 17.7% | 9.5% | 9.0% | |
| + LONGSTATE (Bitcoin halved below its 200-day average) | 29.6% | 11.1% | 13.0% | +.24 (p .13) |
| LONGSTATE without 2018 and 2022 | | | | +.03 (p .46) |

- Causes, points lost in 21 falls of 4% or more (160 in all): Bitcoin winners giving back 82.7, false starts 41.9, later failures 21.4, gold 12.9, trading costs 8.0, funding and interest +2.9. In the five worst falls losing trades lead.
- Target A (25%, fall under 10%) over ten years: 6% chance at the 25% size, about 9% at the best size. B at most 1.5%, C about 0. D: about 18% a year at 60% size.
- Honest yearly choice from 2019: 25.0% / 10.5% against MINT 26.7% / 11.1%. The average of six best leads (28.0% / 13.0%) was picked with hindsight; 3 to 19% of skill-free sets look as good. Never quote its p value alone.

Deviations from the plan: gold was booked one day late in `dd.py` at first scoring (found by the Devil's Advocate), corrected, everything rescored, no class changed; "harmful in the laboratory" was never coded (no class depends on it); the luck test was repaired to follow the plan; the six-lead average and the test without 2018 and 2022 were added after looking; `late_6h` delays Bitcoin only.

Files: `dd.py` bench, `phase1/` falls and causes, `teams/*/REPORT.md` five teams, `teams/devil/REVIEW.md`, `teams/quant/LITERATURE.md`, `final/` combination and frontier, `out/` all numbers.

**Added after the report (`final/forward.py`).** Everything above assumes past returns repeat. FUNDAMENTAL-1 plans on about 14% a year at full size (9 to 22, partly judgement). With a constant taken off every day to reach 14%: 60% size gives 9.2% a year with a typical ten-year fall of 15.9%; a typical fall of 10% needs about 40% size (6.8% a year); targets A, B and C are about 0. At 22%: 60% gives 13.8% and 11.5%, A under 1%.
