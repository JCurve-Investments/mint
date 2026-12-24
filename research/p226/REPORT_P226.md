# Project 226: the 226 unresolved ideas (24 December 2026)
Full report: https://claude.ai/artifact/1KMLuYYH9C59WHMURnbbjN. Spreadsheet: project Library, `project226/MINT_project226.xlsx` (built by `final/sheet.py`).

Points = percentage points a year at the risk of the best MINT, after costs; error in brackets. All on used history to June 2025.

| Group | Entries |
|---|---:|
| 1 Confirmed improvements | 0 |
| 2 Promising historical improvements (SPLIT1, already in MINT) | 1 |
| 3 Small potential improvements (2 already in MINT) | 31 |
| 4 Useful risk or forecasting capabilities | 8 |
| 5 Inconclusive | 153 |
| 6 Data-blocked (READER-R1, ANT-NOWCAST) | 2 |
| 7 Genuinely rejected | 31 |

**Combined:** honest yearly choice from past data, 2019 to June 2025: -0.19 (2.79), worst fall 17.1% against 10.6%. Equally complex system without skill: -1.21 (2.26). The 29 small positives chosen in hindsight: +8.9 (2.3), but the same picking among skill-free copies gives +7.9, so this is not evidence. Verified extra profit: 0.

**Where things are:** rules and three amendments `PREREG.md`; harness `bench.py`; one file per entry `teams/*/entries/`; team reports `teams/*/REPORT.md`; reviews `review/`; verdicts `out/verdicts.json` from `final/verdict.py` and `final/overrides.json`; combined test `final/combine.py`; hindsight contribution of each entry `final/marginal.py`; second laboratory maker `final/lab_blocks.py`; errors and limits `final/content.py`.

**Known limits:** gold clues known on Friday or Saturday act one session early (-0.06 to +0.18 in 17 entries checked); news replays lack the AI and order-book votes; option costs are assumed; the made-up option market pays the seller even at a fair price; `zone2_only` and `all_not_rejected` in `out/combined.json` should not be quoted.
