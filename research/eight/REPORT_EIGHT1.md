# EIGHT-1 results (23 Dec 2026)
Rules: PREREG_EIGHT1.md with three dated amendments. Numbers: `out/*.json`, `out/holm.json`. Paper only; no result uses a price on or after 2025-07-01 (see the correction at the end). 21 p-values (the prereg's "17" was a miscount of its own list of 18; amendments 2 and 3 added 3).
| Idea | Main results | Verdict |
|---|---|---|
| Haki | H2 5-day size forecast +0.0175 QLIKE (7.4%), Holm 0.006, +0.0160 over a stronger base. H4 sudden falls AUC 0.58 -> 0.66, raw p 0.042, does not predict rises. H1, H3 fail. Money: C1 -0.1, C2 -2.9 %/yr | Forecast PROMISING, probably real (was PROVEN until the review), no profit shown |
| Pokemon | K1 +1.5 %/yr p 0.104, 5/6 years; fresh older period K2 -0.3 | FAILED, lead only |
| L | From SCALE-1/2/3: best +4.6 (se 4.7), 3 of 6 years | FAILED, closed |
| Subaru | U3 finds 96.5%, false 4.3%, dead clue dropped within a year 63% (mark 80), live dropped 6.6%/yr. U1 fails. U2 beats its frozen twin (Holm 0.02) but a constant is better still and AUC is 0.49 | FAILED on real data |
| Poker | P1 rho -0.023, P2 +0.2, P3 rho +0.005 | FAILED |
| Dark Souls | D1 0.0 %/yr: skips 145 of 519 trades, 108 of them losers, no big winner, and buys the rest later. D2 passes (Holm < 0.001) only because skipped trades pay no fees: -0.008 before costs, and -0.4 %/yr on MINT's own gold rule | FAILED |
| Byakugan | B1 rho -0.025, B2 -0.8, B3 slope +0.26 (wrong sign), B4 0.0 | FAILED |
| Shikamaru | S1 -4.2, S2 -0.3 (always fully invested); fixed exits -11.2 | FAILED |

- D2 and U2 meet the letter of the pass rule and are marked down by checks written after the results. Checks were only allowed to lower a verdict.
- H2 is the same kind of information as MI-1's one-day result on mostly the same years, at a longer horizon; it is not independent confirmation.
- H4's direction and the liquidation sign (more liquidations, more continuation: B3 and the B1 clue agree) are unregistered leads.
- Money tests could reliably see gains of about 3-3.5 points a year for the filters and waits, 11.6 for the Bitcoin planner. Smaller gains are not ruled out.
- Weak data: Coin Metrics flows are revised later; Kraken liquidations cover one venue (rank correlation 0.75 with Binance coin-margined on 472 days) and only from 2022; depth only from 2023; fund flows have no free history.
- D1 keeps the brake and size of the original trade while waiting. S2's first run used a too short history and was rerun as registered.
## Combined system
No EIGHT-1 part improved profit, so the combined system is version 1 + SPLIT-1, both built earlier today. 2020-01 to 2025-06, in-sample: 25.6%/yr, worst fall -10.6%, Sharpe 1.73; existing hybrid as published 24.2%, -13.3%, 1.49; the same rules on the same cheap venue 23.9%, -13.1%, 1.54. At 10% volatility 18.2 / 15.5 / 16.0%.
About 2.2 of the 2.8 points over the same-venue rules come from the four-part split, of which SPLIT-1 expects only about 0.5 to last. Expected lasting edge: about 1 point a year plus smaller falls. Version 1 has not passed its own marks.
Reproduce: `fetch.py <raw> <part>`, then `run.py <part>` with ENGINE_ROOT, TRY=3, E8_RAW; `verdicts.py`.
## Corrections, 23 Dec 2026 (after RECOVERY-1's independent review)
- The first version said nothing on or after 2025-07-01 was requested. Shared loaders read whole files, some running past that date, into memory and then cut them. No locked price was found in any result; no number changes.
- H2: "proven" was too strong. Without March 2020 in training the gain is +0.0118, p 0.024. It was registered as ridge but coded as least squares; ridge gives the same gain.
- More: `../recovery/REPORT_RECOVERY1.md`.
