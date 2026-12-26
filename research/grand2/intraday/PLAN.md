# PLAN: intraday market-neutral income in Binance USDT perpetuals (part B1)
Written 24 Dec 2026 before any return was computed. At this moment only file names and daily volumes had been fetched. Obeys ../PREREG.md.

## Data
- 5m klines, all USDT perpetuals ever listed (dead and "SETTLED" names included), 2020-01 to 2025-06. Bars: open, high, low, close, dollar volume, taker-buy dollar volume, trade count. Funding rates; 5m premium index; bookTicker (2023 days only) for real spreads; bookDepth (2023) for size.
- Universe for month m: the 100 contracts with the largest dollar volume in month m-1 that traded on at least 20 days of month m-1 (this keeps out listing chaos). Stablecoin pairs, index baskets and gold tokens are left out. Fewer than 100 exist before 2021. A contract that dies in the month stays in, held to its last price.
- Size groups by previous month's volume rank: 1-10, 11-30, 31-60, 61-100.
- Bars with no trades: no new trade; the position is frozen. Exchange-wide gaps: same.

## Split
Design 2020-01..2022-12. Choose 2023. Final single look 2024-01..2025-06 after the rule is frozen and committed in FROZEN.md. The final block is downloaded and built into the panel for the learning team, but the return code refuses to open it unless FROZEN.md is committed.

## Timing
Signal uses bars finished by t. Default entry is at the close of bar t+1 (one full bar of delay). Delay 0 (same print, carries bounce), 2 and 6 bars are shown to measure decay and bounce.

## Signals (all ranked across contracts, dollar neutral and beta neutral, gross exposure 1)
Beta: 30 trailing days of 1h returns against the equal-weight universe, shrunk halfway to 1. Residual return = return minus beta x universe return. L = 1,3,6,12,24,48,96 bars.
1. REV(L): minus the residual return of the last L bars. Splits: high or low abnormal volume; flow agreeing or not (signed taker imbalance); the part of the move explained by flow against the unexplained part.
2. FLOW(L): signed taker imbalance over L, sign left free (map only).
3. LEAD(L): lagged response of each contract to BTC (slope of next-bar return on BTC's last return, trailing 30 days) x BTC's last move; PEER(L): mean residual move of its 10 most correlated contracts minus its own.
4. PREM(L): minus the premium index (average of last L bars) relative to the cross-section; and the same less its own 3-day mean. FUND: sort on the running funding estimate, returns bar by bar from 2 h before to 2 h after the funding stamp, funding cash flow counted.
5. TOD(D): mean residual return in the same coming half hour over the last D = 5, 20, 40 days.
6. MAKER: buy limit d bp under (sell limit d bp above) the last close in the direction of REV or the best signal, d in {0, 5, 10, 20, 50}; filled only when a later bar's low is strictly below (high strictly above) the limit; cancelled after 3 bars; markouts after 1, 6, 12, 48 bars. Unfilled orders are recorded so that the loss from being picked off is visible.
7. Own additions: ILLIQ (volume shock without price move), VOL (residual volatility of the last day, low against high), all map only.

## Map (deliverable 1)
For every signal, L, holding time H = 1,3,6,12,24,48,96 bars and delay: gross bp per unit of position held, standard error from daily blocks, share left after a one-bar delay, break-even cost per side = gross / 2 (full round trip), and the same by year and size group.

## Costs
Taker .05%/side, maker .02%/side, plus half the spread for takers. Half spread per contract-month from a model fitted on 2023 bookTicker days (tick size, volume, volatility). All at double too. Top tier (taker .017%, maker 0) shown, labelled "not available to a small account". Impact for capacity: daily volatility x sqrt(order / daily volume), checked against bookDepth.

## Strategies and remedies
From design years only: signal combination by ridge regression of forward residual returns on the ranked signals, slopes shrunk; bands (trade to the edge of the band only); only the strongest signals; longer holding; maker entry with taker exit. At most three correction rounds, each logged. Variants are ranked on after-cost Sharpe in 2020-22 and picked on 2023.

## Registered test (one)
H-INTRA: the frozen best rule has after-cost mean above zero in 2024-01..2025-06 at entry-level fees and measured spreads. One-sided p from a 5-day block bootstrap. Pass marks: p corrected (Holm, whole round) < .05; Sharpe >= 1; both 2024 and 2025H1 positive; still positive without its best 5 days and its best 3 contracts. If no variant is positive after costs in 2023, the least bad still gets the single look, but the word can then be at most "cannot tell"; a negative result is "no". On the same look, the gross map is repeated for every family as description; nothing is chosen from it.

## Controls
- Planted: add a known 3 bp/bar-hour reversal to real returns; the engine must find it at the right size.
- Shuffled: the frozen signal permuted across contracts at each time (same turnover machinery) must earn zero gross and lose the costs.
- Look-ahead: signals recomputed on data cut at t must be identical.

## Amendment 1 (24 Dec 2026, after seeing 2020-22 only; 2023 returns not seen)
- Changes of method: TOD uses 5 and 20 days (not 40: one month of context is loaded); SETTLED names dropped as exact duplicates of the plain name; half spread = .5 x (.934 tick + .061 x 5m volatility x sqrt($1m / daily volume)), 44 contract-days, median error 4%; tick read from the month before.
- Seen on 2020-22: moves, taker flow, lead-lag and time of day give 1 to 3 bp per round trip at any horizon to 8 h, far below about 12 bp of cost. Only the premium family gives more (10 bp rank, 17 bp top tenth over 8 h), and it is slow enough to hold for days. 210 portfolio variants run on design years.
- Shortlist for the choice on 2023 (hourly decisions, one-bar delay, taker, gross target 1). P96 = premium index averaged over 8 h; ex1 = never long a contract whose premium is more than 20 bp below the median; b = band in units of 1/N:
  A P96 rank ex1 b.5; B P96 rank ex1 b1; C P96+.5 PEER96 rank ex1 b1; D same ex0 b1; E Pmix_all rank ex0 b.5; F Pmix_all rank ex1 b1; G P96 rank/vol ex1 b.5; H Pmix_all top20 ex0 daily.
- Choice rule: highest after-cost Sharpe in 2023; if within .3 of a simpler one (A, B before the others), the simpler.

## Amendment 2 (after the final look; bookkeeping only)
Resting-order engine: a filled order is now carried at the close of the fill bar, not at its limit price. Rule, data and pass marks unchanged. Final figure moved from -11.50% to -11.48% a year. Not done from the plan: impact against bookDepth; bounce against bookTicker (one-bar delay and strict trade-through used instead). Added after the look: clock-phase table.
