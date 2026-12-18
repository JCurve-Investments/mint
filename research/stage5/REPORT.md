# MINT Stage 5: genuine-surprise test with free market-implied consensus (backtest only, 2026-12-18)

**Question (pre-registered).** Does the sign of a genuine macro surprise (actual minus consensus) predict the Bitcoin or gold move
**after the first 5 minutes**, net of 0.18% costs, on held-out events?
**Answer.** No. The surprise is real and moves markets strongly, but the move is over within about a minute of the release.

## Data (free)
- **Consensus:** Kalshi's last pre-release prices (markets close 1 minute before the release).
  - CPI, core CPI and payrolls: the implied median, interpolated across the strike ladder.
  - FOMC: the implied expected rate change.
- **Actual value:** Kalshi's official settled value.
- **Events:** 195 settled events, 184 usable. Split: train before 2025, test 2025 onward.

  | Release | Train | Test |
  |---|---|---|
  | CPI | 35 | 24 |
  | Core CPI | 30 | 22 |
  | Payrolls | 21 | 22 |
  | FOMC | 14 | 16 |

- **Prices:** Kraken 1-minute data from 2022 (gold spot index only from mid-2023).
- **Release times:** 08:30 New York for CPI and payrolls, consistent with every Kalshi close time. 14:00 New York for FOMC.

## 1. Is the consensus measure genuine? Yes.
Correlation between the standardised surprise and the move in the first 5 minutes after the release:

| | CPI | Core CPI | Payrolls | FOMC |
|---|---|---|---|---|
| BTC | **-0.78** | -0.66 | -0.54 | -0.18 |
| Gold | -0.59 | -0.59 | (similar) | -0.33 |

- Hotter inflation or stronger jobs sends both assets down immediately.
- FOMC decisions are almost fully expected. The surprise there is in the statement and press conference, which this test does not capture.

## 2. Pre-registered trade: enter 6 minutes after the release (test events, net per trade)
| Hold | BTC: surprise sign | BTC: Stage-3 proxy | Gold: surprise sign |
|---|---|---|---|
| 15 min | -19 bp [-27, -11] | -10 bp | -22 bp [-27, -16] |
| 1 h | -25 bp [-40, -11] | -14 bp | -27 bp [-40, -16] |
| 4 h | 0 bp [-24, +27] | -3 bp | -20 bp [-46, +3] |
| 24 h | +25 bp [-65, +128] | +32 bp | -68 bp [-113, -28] |

- Before costs the 15-minute and 1-hour results are about zero: nothing is left after minute 5.
- The 24-hour BTC result is noise. Its sign flips between assets and its range spans zero.

## 3. Speed check: entry 1 to 5 minutes after the release, exit at 15 minutes (test events)
| Entry delay | BTC net/trade | Gold net/trade |
|---|---|---|
| 1 min | -18 bp [-30, -6] | -15 bp [-25, -5] |
| 2 min | -13 bp | -16 bp |
| 5 min | -16 bp | -17 bp |

Even a 1-minute entry finds nothing left. The surprise is priced **within the first minute**. Capturing it needs seconds-level
execution and an official-data feed, which is professional low-latency territory. It is not feasible for MINT, whose 5-minute
GitHub schedule can itself run minutes late.

## Conclusion
The surprise hypothesis is now properly tested with genuine consensus, and it is **rejected** for anything slower than seconds.
Paid consensus data (FMP/EODHD) would not change this: the free Kalshi measure already explains up to 61% of the first-5-minute
variance (r = -0.78), so the measure is not the bottleneck; speed is.

## Limits
- **Sample size:** 16-24 test events per release type. FOMC has only 3 train events with usable gold or BTC data at the time.
- **Kalshi data:** hourly candles mean the "last pre-release price" can be up to an hour old. This makes the consensus slightly stale, which would only weaken the 5-minute correlation, and it is already strong.
- **Price resolution:** 1-minute candles cannot resolve what happens within the first minute.
