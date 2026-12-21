# REV-2: breadth test of what makes trend opportunities profitable (pre-registration, 21 Dec 2026)

Written and pushed before any REV-2 data was loaded. Follows REV-1 (`out/rev1_results.json`, 0/12 pass).

## Why
REV-1 found that one asset over 2.5-3 years holds only about 12-16 independent trend trades (median trade ~35-45
sessions), so the smallest information coefficient it can detect is about 0.6-0.7. The discovery-period ICs of 0.25-0.41
were therefore indistinguishable from noise and flipped sign in confirmation. The named methodological change here is
**breadth**: pool the same opportunity label across ~27 liquid markets so that conditions are learned from hundreds of
independent trend trades, discovered on one decade and confirmed on the next, all before 2020 (the BTC/gold development
period 2020-2025H1 is used only as a labelled-historical transfer check; the holdout stays locked).

## Data (Yahoo daily, cut at 2019-12-31 for the tests)
Equity indices ^GSPC ^IXIC ^RUT ^N225 ^FTSE ^GDAXI ^HSI ^STOXX50E; energy/metals CL=F NG=F SI=F HG=F PL=F GC=F;
agriculture ZC=F ZW=F ZS=F KC=F SB=F CT=F LE=F; rates ZN=F ZB=F; FX EURUSD=X JPY=X GBPUSD=X AUDUSD=X; ^VIX.
A market enters once it has 300 sessions of history. Execution lag 1 session; cost per unit traded 0.0010 + 0.02 sigma.

## Segments
Discovery **2000-01-01 .. 2009-12-31**; confirmation **2010-01-01 .. 2019-12-31**. Labels must exit inside their own
segment. Transfer check (descriptive): BTC and gold 2020-01-01 .. 2025-06-30 with the REV-1 panel.

## Label and trade side
Side s_t = sign(30-session log return). L_t = trailing-stop trade in side s_t, theta = 5 sigma_t (REV-1 definition, lag 1),
net of costs, in theta units. Counter-trend label: the same trade in side -s_t.

## Features (at close t)
Side-adjusted (multiplied by s_t): g1 |30-day momentum z|, g2 s*log(P/SMA200), g3 s*log(P/365-day high if s>0 else 365-day low),
g4 s*log(P/P 252 sessions ago). Unsigned: g5 log(sigma20 / 252-day median sigma20), g6 log(sigma10/sigma60),
g7 log(volume 5d/60d) (missing for FX/indices without volume), g8 VIX z (252 sessions, previous US close).

## Tests (one Holm family)
- **T**: confirmation, mean(L trend side) - mean(L counter-trend side) > 0.
- **F**: discovery screen of g1..g8 by pooled Spearman IC with L; select |IC| >= 0.03 and two-sided p < 0.05, at most 3,
  sign frozen; confirmation one-sided IC test in the frozen sign.
- **U**: pooled sizing rule (REV-1 U1 form) fitted on discovery: size multiplier clip(1 + 0.5 z, 0.25, 1.5) on the base
  (side s_t, risk weight min(1, 0.10 / annualised sigma)), equal-weight across available markets; confirmation daily
  net-return difference vs the base portfolio > 0. Skipped if no feature is selected.
Bootstrap: calendar-time block bootstrap (blocks of 60 sessions; all markets of a resampled date move together),
5000 reps. Pass = Holm p < 0.05 and same sign in discovery.

## Then
A passing condition is checked (descriptive only) on BTC and gold 2020-2025H1 with frozen signs/coefficients, and would
become a forward-shadow candidate for AP's approval. A failure closes "conditions that lengthen trend runs" for
price-and-risk-state features.
