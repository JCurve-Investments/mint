# DIR-1 results: direction with abstention, Bitcoin and gold (21 Dec 2026)

Pre-registration: `PREREG.md` (DIR-1), pushed in commit 57f1e8bfe before any return was read. Code `dir1.py`,
leakage tests `test_dir1.py` (2 pass: no holdout rows; scores on a day are unchanged when later data are removed).
Holdout (2025-07-01 onward) not read. 10 tests, one Holm family. Run: `python3 research/direction/dir1.py` (~6 s).

## Verdict
**0 of 10 pass. No model is nominated for either asset.** No slow state variable (trend, attention, crowding,
variance risk premium, cross-asset risk appetite, geopolitical risk, flight to safety, or their fixed-sign
combination) calls next-session direction better than a caller with the same up/down mix on the same days
(best Holm p = 1.00, best raw p = 0.13). Walk-forward probabilities are worse than trailing climatology for every
test (Brier skill −0.0003 to −0.0027). 2020-01..2025-06 is a seen (historical) period; before 2020 is fresher for
these variables. Neither segment shows a passing result.

## Results (next executed session, abstention rule fixed in advance; coverage ≈ 50% by design)
| Test | Asset | Period | Calls (coverage) | Hit rate | Always-up, same days | Excess hit (EH) | p | Holm p | EH by segment | Brier skill | Pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| H1 | btc | 2016-01..2025-06 | 1732 (50%) | 54.0% | 55.2% | +1.3 pp | 0.13 | 1.00 | pre2020 +1.3; 2020 +1.1 | -0.0009 | no |
| H2 | btc | 2016-01..2025-06 | 1666 (48%) | 51.4% | 53.2% | +1.6 pp | 0.15 | 1.00 | pre2020 +3.6; 2020 +0.2 | -0.0018 | no |
| H3 | btc | 2020-09..2025-06 | 779 (45%) | 49.8% | 50.7% | -0.3 pp | 0.59 | 1.00 | 1st half +2.0; 2nd half -1.1 | -0.0003 | no |
| H4 | btc | 2021-11..2025-06 | 632 (48%) | 50.3% | 49.4% | +0.1 pp | 0.47 | 1.00 | 1st half +0.5; 2nd half -1.4 | -0.0006 | no |
| H5 | btc | 2016-01..2025-06 | 1748 (50%) | 48.6% | 52.5% | -1.5 pp | 0.92 | 1.00 | pre2020 +0.8; 2020 -3.1 | -0.0019 | no |
| H6 | btc | 2016-02..2025-06 | 1632 (47%) | 52.3% | 53.1% | +1.4 pp | 0.15 | 1.00 | pre2020 +3.2; 2020 -0.4 | -0.0023 | no |
| H7 | gold | 2004-01..2025-06 | 2712 (50%) | 50.1% | 52.7% | +0.2 pp | 0.43 | 1.00 | pre2020 -0.2; 2020 +1.2 | -0.0012 | no |
| H8 | gold | 2004-01..2025-06 | 2691 (50%) | 50.8% | 51.5% | +0.9 pp | 0.17 | 1.00 | pre2020 +0.8; 2020 +1.1 | -0.0011 | no |
| H9 | gold | 2015-07..2025-06 | 1176 (47%) | 48.1% | 53.3% | -1.9 pp | 0.90 | 1.00 | pre2020 -3.4; 2020 -0.7 | -0.0027 | no |
| H10 | gold | 2004-01..2025-06 | 2706 (50%) | 49.9% | 53.1% | -0.2 pp | 0.59 | 1.00 | pre2020 -0.4; 2020 +0.1 | -0.0013 | no |

| Test | Long-flat CAGR / Sharpe / max DD | Always long, same days | Long-short CAGR / Sharpe |
|---|---|---|---|
| H1 | +67.5% / 1.41 / -44% | +78.9% / 1.20 / -83% | +64.4% / 1.22 |
| H2 | +21.7% / 0.69 / -63% | +78.9% / 1.20 / -83% | +1.6% / 0.28 |
| H3 | +2.5% / 0.24 / -44% | +63.3% / 1.11 / -77% | -17.7% / -0.25 |
| H4 | +3.5% / 0.27 / -36% | +19.1% / 0.59 / -72% | -6.9% / -0.00 |
| H5 | +11.2% / 0.48 / -49% | +78.9% / 1.20 / -83% | -19.0% / -0.17 |
| H6 | +37.3% / 0.96 / -50% | +82.8% / 1.23 / -83% | +31.3% / 0.78 |
| H7 | +0.7% / 0.12 / -28% | +10.0% / 0.63 / -44% | -5.4% / -0.39 |
| H8 | -2.1% / -0.17 / -51% | +10.0% / 0.63 / -44% | -7.5% / -0.53 |
| H9 | +2.2% / 0.29 / -17% | +10.9% / 0.76 / -21% | -3.8% / -0.30 |
| H10 | -1.7% / -0.12 / -49% | +10.0% / 0.63 / -44% | -7.5% / -0.55 |

Trading columns are descriptive (0.18% round trip, no funding, same evaluation days); they are not part of the gate.

## What the numbers say
1. **Excess accuracy is at most 1–2 points and never distinguishable from chance.** The two signals positive in
   both segments, BTC trend (H1, +1.3 pp) and gold flight to safety (H8, +0.9 pp), are the size the literature
   leads one to expect (DIAGNOSIS §2.4), and 1,700–2,700 calls cannot confirm effects that small (about 3,300+ calls
   at 53% would be needed under Holm). They are leads, not findings.
2. **Raw hit rate misleads.** Every model's raw hit rate is *below* always-up on the same days (H1 54.0% vs 55.2%).
   Earlier MINT reports would have scored such models as "54% accurate".
3. **H1's good trading line is the known momentum premium, not direction skill.** Long-flat H1 earns Sharpe 1.41 vs
   1.20 always-long, with max drawdown −44% vs −83%, but its direction edge is not significant: the gain is
   mostly in sitting out large down-trends (risk control). This is the same effect already in forward test as BM.
   On the same called days 1-month momentum has EH +1.1 pp, so H1 adds nothing to BM.
4. **Positioning and VRP (H3, H4) show nothing** on 2020-09..2025-06 (EH −0.3 and +0.1 pp), and the earlier-half
   signs reverse in the later half. The BIS crypto-carry finding is about crash risk, not daily direction; the
   downside-tail version belongs to the magnitude track (untested here).
5. **Gold has no detectable daily direction signal in any free variable tried so far** (this round plus 0/13 gold
   study and 0/9 V2-P1). Gold attention (GLD volume) is negative in both segments.
6. **Abstention did not help.** No-abstention versions have similar or smaller EH (in `out/dir1.json`).

## AI news reader
Not testable historically (training-window hindsight; reader cannot run here; post-cutoff archive is in the
holdout). Forward protocol in `PREREG.md` §6. Until it reports, the reader's direction value is unknown.

Early forward evidence from the reader thread (branch claude/project-thread-gk1a1j, research/v2/reader/r2/R2_REPORT.md,
received 21 Dec): V2-R2 reads far better (event type 98.3%, novelty 97.5%, mechanism 95% on 121 fresh headlines) but
its pre-registered direction test does not beat MINT: 79 calls 9 Nov–21 Dec, 24 h hit 58.2% vs MINT 55.7% on the same
headlines (McNemar p 0.79); at 72 h MINT is ahead (62.8% vs 57.7%); always-down on the same events hit 67%. Better
understanding of the mechanism did not become better direction, matching DIAGNOSIS §2.1–2.2. 79 calls is far below
the 600 needed for a verdict, so this is consistent with, not proof of, no direction value.

## Implications
- Direction remains the one capability MINT cannot demonstrate, after the 15 earlier approaches (DO_NOT_REPEAT D1–D15) and this 10-test round.
- The realistic route to profit stays: momentum (BM), carry (BC) and volatility/risk control, with direction calls
  abstaining by default.
- Further direction rounds on the same free daily data are unlikely to succeed; the honest next tests need either
  more breadth (many assets to test whether the 1-pp trend/safe-haven effects are real) or a new information source
  judged forward (the reader).

## Files
`out/dir1.json` (all statistics), `out/forecasts_btc.csv`, `out/forecasts_gold.csv` (research/v3/INTERFACE.md
format: p_up_1/5/21, abstain_1/5/21, models `dir1_H*` and `_frozen` variants fit once to 2019-12-31 where ≥ 500
decisions existed).
