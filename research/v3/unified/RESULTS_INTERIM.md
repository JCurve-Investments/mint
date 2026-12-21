# V3-U interim results (21 Dec 2026, historical development period 2020-01..2025-06; "seen" data)

Pre-registration: research/v3/UNIFIED_PREREG.md (commit af168b1fa, pushed before any run). Code: u3.py. Output: out/u3.json.
Clarifications made while coding (no result seen before them): shock class "unclassified" counts as no shock (f3-f6 = 0);
a shock class is usable from panel day event+2 because FRED DGS2 for day d is published on d+1 (conservative); the
Current-MINT Time Machine learner is run exactly as published (default start) and aligned by date.

## Components received
- Direction (DIR-1, branch claude/project-thread-ft6fta d75a1273e): **FAIL**, 0/10, Holm 1.00. Not traded. U3 uses the base rule.
- Volatility, magnitude: pending. News reader: forward-only by design.
So far U3 = C (conventional base) for both assets: U1 for U3 is "no MINT component qualified".

## U3-ML (meta-label on the conventional base), learning vs frozen
| | BTC | Gold |
|---|---|---|
| C (base: BTC 1m TSMOM / gold MA50-200, EWMA sizing) | +573% · Sharpe 1.33 · maxDD −37% | +48% · 0.72 · −16% |
| U3-ML learning | +617% · 1.43 · −32% | +13% · 0.35 · −16% |
| U3-ML frozen (2019-12-31) | +535% · 1.38 · −32% | +3% · 0.12 · −14% |
| Current MINT (TM learner) / frozen twin | +243% · 0.86 · −34% / +159% · 0.69 | +31% · 0.53 · −21% / +16% · 0.32 |
| Buy and hold | +845% · 0.97 · −78% | +64% · 0.62 · −30% |
| **U1** U3-ML − C alpha (90% CI), Holm p | +2.7%/yr [−5.4, +10.6], 0.53 → **fail** | −2.3%/yr [−5.9, +2.3], 0.78 → **fail** |
| U2 (Sharpe > C and exposure-matched; DD ≤ C) | pass | fail |
| U3g learning − frozen | +1.5%/yr [−5.6, +8.4] → fail | +1.0%/yr [−2.3, +4.6] → fail |
No holdout candidate. The BTC base itself keeps its alpha vs buy-and-hold (+20.5%/yr [+2.2, +38.1]); that is the known
momentum premium, not MINT intelligence. Gold meta-labeling churns (costs 39% of gross).

## Trade diagnostics (C, BTC): exits by signal flip beat a fixed 21-session hold by +24%/yr; vol sizing adds +16%/yr vs
constant size; 1-2 day entry delays change little (−0.9 / +2.5%/yr); captures 44% of a perfect-sign oracle; 80 episodes,
44% winners, avg win +10.4% vs avg loss −3.3% (trend profile). Full table in out/u3.json.
