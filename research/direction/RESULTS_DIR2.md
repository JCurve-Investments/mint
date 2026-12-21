# DIR-2 results: are the DIR-1 leads real across many markets? (21 Dec 2026)

Pre-registration `PREREG_DIR2.md`, commit 8814e970d, pushed before any DIR-2 data was downloaded. Code `dir2_data.py`
(Yahoo daily, 22 markets, rows ≥ 2025-07-01 dropped), `dir2.py` (~7 s). Scores and abstention are DIR-1's, unchanged.
Holm over 12 tests (DIR-1's 10 + T1 + T2). Window 2004-01 .. 2025-06 (ETH from 2018).

## Verdict
**Both fail. The two DIR-1 leads are not general effects.**
- **Trend (T1):** pooled excess hit rate +0.2 pp over 56,882 calls (p 0.23, Holm 1.00), *negative* since 2020
  (−0.5 pp) and negative at 5- and 21-session horizons. 68% of markets are positive, mostly equity indices and
  metals, but the effect is tiny and has faded. BTC's +1.3 pp is in the upper part of the panel's spread (−2.6 to
  +1.7 pp across markets), which is what chance variation between single markets looks like.
- **Flight to safety (T2):** pooled −0.9 pp; all four havens (10-y and 30-y Treasuries, yen, franc) are *negative*
  in both segments. After stock-market stress, havens are slightly more likely to fall next session than a same-mix
  caller predicts, the opposite of the hypothesis. Gold's +0.9 pp was noise.

**Consequence (fixed in advance):** daily trend and safe-haven direction calls for BTC and gold are closed as a
research line. No forward shadow test is proposed for them.

### Trend panel (22 markets)

Pooled EH +0.22 pp on 56,882 calls; p 0.23; Holm (12 tests) 1.00; before 2020 +0.38 pp, 2020-2025H1 -0.48 pp; markets with EH > 0: 68%; descriptive h=5 -0.40 pp, h=21 -1.26 pp. **Pass: no.**

| Market | Calls | Hit | Always-up | EH | EH before 2020 | EH 2020+ |
|---|---|---|---|---|---|---|
| ^GSPC | 2744 | 53.4% | 54.2% | +0.6 | +0.3 | +1.7 |
| ^IXIC | 2642 | 54.8% | 55.6% | +1.4 | +1.7 | +0.4 |
| ^N225 | 2513 | 51.9% | 54.6% | +0.2 | +1.4 | -3.9 |
| ^FTSE | 2668 | 48.8% | 51.9% | -2.0 | -1.2 | -4.7 |
| ^GDAXI | 2752 | 53.0% | 53.7% | +0.9 | +1.0 | +0.9 |
| ^HSI | 2646 | 51.1% | 51.6% | +0.7 | +0.4 | +0.5 |
| ZN=F | 2690 | 49.9% | 48.6% | -0.2 | -0.5 | +0.2 |
| ZB=F | 2743 | 50.7% | 49.7% | +0.7 | +0.0 | +1.9 |
| EURUSD=X | 2736 | 49.7% | 49.3% | -0.2 | +0.6 | -2.5 |
| GBPUSD=X | 2720 | 50.1% | 48.9% | +0.2 | +0.2 | -0.1 |
| AUDUSD=X | 2356 | 50.3% | 50.1% | +0.3 | +0.6 | -0.6 |
| JPY=X | 2742 | 51.3% | 51.5% | +1.1 | +0.8 | +0.4 |
| CHF=X | 2740 | 49.4% | 49.9% | -0.6 | -0.1 | -2.1 |
| SI=F | 2641 | 51.8% | 52.8% | +1.1 | +1.1 | +1.4 |
| HG=F | 2717 | 51.9% | 51.0% | +1.7 | +1.4 | +1.9 |
| PL=F | 2265 | 50.7% | 52.2% | +0.5 | +2.1 | -3.2 |
| CL=F | 2692 | 50.7% | 51.9% | +0.2 | +1.0 | -1.9 |
| NG=F | 2667 | 50.0% | 49.1% | -0.0 | -0.6 | +1.0 |
| ZC=F | 2739 | 50.7% | 50.1% | +0.7 | +0.1 | +3.1 |
| ZW=F | 2680 | 47.4% | 47.8% | -2.6 | -2.3 | -3.2 |
| ZS=F | 2563 | 49.6% | 53.6% | -0.8 | -0.3 | -2.3 |
| ETH-USD | 1226 | 52.0% | 51.6% | +1.7 | +5.6 | +0.2 |

### Safe-haven panel (4 havens)

Pooled EH -0.94 pp on 10,812 calls; p 0.89; Holm (12 tests) 1.00; before 2020 -0.82 pp, 2020-2025H1 -1.27 pp; markets with EH > 0: 0%; descriptive h=5 -1.11 pp, h=21 -1.95 pp. **Pass: no.**

| Market | Calls | Hit | Always-up | EH | EH before 2020 | EH 2020+ |
|---|---|---|---|---|---|---|
| ZN=F | 2693 | 48.9% | 49.6% | -1.1 | -0.8 | -1.9 |
| ZB=F | 2694 | 49.1% | 50.9% | -0.9 | -1.0 | -0.5 |
| JPY=X | 2784 | 49.4% | 46.6% | -0.8 | -0.9 | -0.6 |
| CHF=X | 2641 | 49.0% | 48.6% | -1.0 | -0.6 | -2.0 |

## What this adds to the diagnosis
- With 57,000 calls the test can see effects of a few tenths of a point, and there is essentially nothing there at
  a daily horizon. The momentum premium works through sizing and sitting out down-trends (risk), not through
  calling tomorrow's direction.
- Breadth was the last cheap lever on free daily price data. A new direction idea now needs a genuinely new
  information source, judged forward: the news reader (already in forward shadow) or data MINT does not yet have
  history for (options skew, on-chain flows).
