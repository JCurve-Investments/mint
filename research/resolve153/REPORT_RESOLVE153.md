# RESOLVE-153: the 153 inconclusive ideas of Project 226 (24 December 2026)
Full report: https://claude.ai/artifact/A4apYCe4md56MhLL5Bfacc. Spreadsheet: project Library, `resolve153/MINT_resolve153.xlsx` (built by `final/sheet.py`).

Points = percentage points a year at the risk of the best MINT, after costs; error in brackets.

| Class | Ideas |
|---|---:|
| 1 Confirmed profitable | 0 |
| 2 Promising, needs independent validation: FUND-MOMENTUM, CARRY-K1K4; already in MINT: TM-BTC1M, REV1-STATE | 4 |
| 3 Risk management only: VV-FULL, S6-H5 | 2 |
| 4 Unprofitable under realistic conditions | 38 |
| 5 Genuinely unresolved | 109 |

**Combined:** honest yearly choice from past data, 2019 to June 2025: -2.76 (0.92); skill-free copies average -1.13 (2.29). FUND-MOMENTUM and CARRY-K1K4 together, since July 2020: +0.32 (1.12), chosen after looking. All 52 past winners in hindsight: +5.8, skill-free copies +5.9. Verified extra profit: 0. MINT is unchanged.

**Where things are:** rules `PREREG.md`; tools `res.py`; one folder per team with plan, code, entries and report in `teams/`; two independent audits in `devil/`; audit rulings `final/overrides.json`; classes `out/verdicts.json` from `final/verdict.py`; combined test `out/combined.json` from `final/combine.py`.

**Do not quote** `as_first_written` in `out/combined.json` (-4.3): it has a sizing fault that the audit found.

**Known limits:** Bitcoin and gold history to June 2025 was used before; share lists hold survivors only; MINT's stored AI votes were not available, so Claude read 2,665 headlines blind; calls triggered by price moves were not replayed; `res.book(hold=5)` resets daily and overstates costs (no class 4 verdict rests on it); one Kraken request returned a few rows from December 2025, seen on screen, never saved or used.
