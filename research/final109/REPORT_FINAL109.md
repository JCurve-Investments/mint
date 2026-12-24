# FINAL-109: final status of every idea still open (24 December 2026)
Full report: https://claude.ai/artifact/7zJpGJ9BuNPnEu94vA41MB. Workbook: project Library, `final109/MINT_final109.xlsx` (built by `final/sheet.py`).

| Status | Ideas |
|---|---:|
| Supported (ORDERS-PATIENT, a fee saving of about +0.1 points a year on Kraken futures) | 1 |
| Awaiting specific evidence | 20 |
| Research exhausted | 61 |
| Rejected | 27 |

No idea gives MINT a better forecast that makes money. MINT is unchanged.

**Combined at equal risk, July 2020 to June 2025:** share strength and resting orders +0.36 (0.90) at entry-level Kraken fees, +0.54 (0.89) at the fees MINT assumes. Honest yearly choice since 2019: -2.44 (0.97); copies without skill -1.6 (2.4).

**Clock fault:** the CoinDesk headline stamps used by all earlier studies are 3.5 hours late. LIVE-A, LIVE-B, LIVE-D, C65 and FOLLOW-R3 go back from "unprofitable" to "unresolved" in RESOLVE-153. Corrected numbers: `devil/a/rulings.json`.

**Where things are:** rules `PREREG.md`; status tools `status.py`; teams in `teams/` (plan, code, entries, report); two independent reviews in `devil/`; final statuses `out/statuses.json` from `final/settle.py`; combined comparison `out/combined.json` from `final/combine.py`. Daily accounts: `/mnt/project-files/final109/accounts/`.

**Traps:** `status.settle` is too hopeful, because it lets the spread between markets shrink with time (devil/b). A worthless separate book at a fixed 20% size shows about -0.5 points. `team` files keep the teams' own statuses; only `out/statuses.json` is final.
