# Faults found in the 23 December studies
"Changes" means it changes how the old failure should be read. Rows are in inventory_23dec.jsonl.

**Verdicts that should change**
1. "Refuted" for news bursts (intel1/REPORT_INTEL1.md, C6): 40 coins gave -0.05% a move, error 0.58, so +0.9% is still possible. **Changes: inconclusive.**
2. "Fundamentally flawed" for part R3 (recovery/REPORT_RECOVERY1.md): -1.28, error 0.87, with only a 31% chance of seeing +1. **Changes: inconclusive.**
3. "Moves with a cause carry on" (missing_intel/why_moved): 58 of 78 Bitcoin labels rest on a euro-dollar price that also carries the stablecoin premium. **Changes: data deficiency.**
4. "Combined clone fails" (clones5): the design accepted a true clue in only 12 to 20% of made-up worlds. **Changes: strategy mismatch.**
5. "News warning" (clones_v2, E12): it fired in 10 of 8,755 hours. **Changes: implementation failure.**
6. Rule picking, Q1 (tech1/quant): 97% of the profit is the Turkish lira without its interest. **Changes: data deficiency.** The report says so itself.
7. Fresh news, A4 (confidence): p .009 came from days with no such news; only 105 real cases. **Changes: data deficiency.**

**Errors in numbers or code (no verdict changes)**
8. clones5/real.py line 33 prints the error of the yearly Sharpe beside a gain in points. Its "se" must not be used for ranges; I worked errors out from p.
9. three/out/w4_money.json: the error for "other coins" (2.14) doesn't fit its own range (-0.50 to +0.18).
10. Two result files in the e8 working copy differ from the committed ones: edge1/inv2/out/exam_own.json (gold +0.155, p .205, now +0.135, p .227) and three/out/w0_pool.json. I didn't change them, and I used the committed values for gold.
11. confidence: the report gives D1b as Sharpe .53, p .0042; d1b_other_funds.json gives .549, .0038. The preregistration says 24 tests, the list has 23.
12. eight, H2: registered as ridge, coded as plain least squares. D2 passes only because skipped trades pay no fees. A constant beats U2.
13. three: two filters in O5 weren't registered; O2 booked profit a day late.
14. missing_intel/pipeline: the live learner used facts stored after the forecast (gates.py line 208), and 125 of 471 forecasts were deleted. That live record can't be used as evidence.

**Claims that go too far**
15. Corrections for many tests were made inside each study only. More than 200 p-values that day used the same price history. Orders: .063 in inv4's own report, .32 over all of EDGE-1. The next-day gold tone link (p .0008) was never counted.
16. The 4-hour jump follow-through earns +0.115% before costs in THREE-1 and about +0.017% in CLONE-5's rebuild. Nobody explained the gap. Treat it as unproven.
17. tech1: "combined" was run after the exam and not reviewed. The false-breakout pass and the rectangle pass measure volatility, not direction.
18. FILTER-1, NEWS-1 and MARKETS-1 ask for 10 points fewer fades. That mark was never tied to money, so they reject only large effects.
19. "Fails" in confidence: planted links of .05 and .10 were never found, though .05 would pay on Bitcoin. Most of its fails mean "not seen".
20. Gold big-winner sizing (edge1/inv2) reports an error from 12 trades. **Changes: data deficiency**, not a fail.
