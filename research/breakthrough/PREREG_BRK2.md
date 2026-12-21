# BRK-2 pre-registration: slow demand-flow information for BTC (21 Dec 2026)

Written and pushed before any of the data below was downloaded for analysis (only a 3-row connectivity check was
made). Hosts approved by AP on 21 Dec: stablecoins.llama.fi, api.exchange.coinbase.com, community-api.coinmetrics.io.

## 0. First-principles reason
All failed direction work used *fast public information* (news, releases, prices), which is priced within about a
minute. Prices move when net buying demand changes. Slow, aggregate measures of demand (new dollars minted into
crypto, US-venue buying pressure, coins moving onto exchanges to be sold) are public too, but they are noisy,
scattered and not headline news, so the market may digest them over days rather than minutes. None of these is on
DO_NOT_REPEAT (D1-D15 are news/price/positioning/funding/OI/options). Closest failure: crowding (funding + OI) in
DIR-1/HYB-D H1 failed because positioning is visible to everyone and mean-reverts unpredictably. Change: these are
*flow* (cash and coins moving), not positioning, and we test whether they add to the trend rule, not replace it.

## 1. Data (free; nothing dated >= 2025-07-01 is kept: hard cut in code)
- F1 DefiLlama total stablecoin circulating supply (USD), daily. Caveat: chains added later are back-filled; stated.
- F2 Coinbase BTC-USD daily close (00:00 UTC) vs Binance BTCUSDT daily close (Binance Vision, BRK-1 file).
- F3 CoinMetrics community: FlowInExNtv, FlowOutExNtv (BTC), SplyCur. If outflow is not served free, F3 is dropped and
  reported as not run (Holm then over 2).
Signals are lagged one full day (value for day d used from the close of day d+1) to allow for publication delay.

## 2. Signals, targets, tests (3, Holm)
| id | signal | predicted sign | target |
|---|---|---|---|
| F1 | 28-day log change of total stablecoin supply | + | next 14-day BTC log return |
| F2 | 7-day mean of Coinbase premium (CB close / Binance close - 1) | + | next 7-day BTC log return |
| F3 | 7-day sum of (exchange inflow - outflow) / supply | - | next 7-day BTC log return |
Sample 2019-01-01 .. 2025-06-30 (signal warm-up before). Statistic: Spearman correlation of the signal with the
target **after removing the trend** (both regressed on the trailing 30-day BTC return; the alive BTC 1m TSMOM rule),
sampled daily; circular block bootstrap with block = 2 x horizon, 5,000 draws, one-sided in the predicted sign.

Pass: Holm p < 0.05 **and** economic gate: overlay on the BTC 1m TSMOM long-flat rule (full position when the signal
is on the favourable side of its trailing 365-day median, half position otherwise), net of 0.175 % round-trip cost,
beats plain TSMOM by >= +2 %/yr in both 2019-2021 and 2022-2025H1.

Reported, not gated: raw (not trend-adjusted) correlation; halves; F2 with the USDT-USD peg removed where Coinbase
serves USDT-USD.

## 3. What a pass would mean
A historical lead for a forward shadow only (DO_NOT_REPEAT G5). Live shadows are not changed.
