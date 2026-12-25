# PLAN: a substantial income that has nothing to do with Bitcoin's trend (ROUND4, income_trad, 25 December 2026)
Written before any return was computed or displayed. All data are cut at 30 June 2025 on load. I know the published literature (so the broad outcome of most of these series is not unknown to me); "first look" below means first look by the MINT project.

## Mechanisms weighed (who pays / why / why it stays / when it fails)
See MECHANISMS.csv (written with this plan, ranking revised at the end). Four go to data:

| Id | Income | Series | Main number |
|---|---|---|---|
| T1 | Insurance on share indexes with a DEFINED loss: sell a 21-session put .5 normal moves below the price, buy one 2 moves below; 21 staggered tranches, held to the end | S&P 500 with VIX since 1990 (seen by the world, design part) ; **confirm on never-used options: Nasdaq, Russell, Dow, EEM, EWZ, FXI, XLE, USO, SLV, GDX, AAPL, AMZN, GOOG, GS, IBM (FRED volatility indexes), pooled at equal risk**; and S&P 1986-89 with VXO (Oct 1987) | Yearly income left after the part explained by the market (own asset today and yesterday), as a Sharpe ratio, on the confirm pool |
| T2 | Value, momentum, carry and defensive across index, bond, currency and commodity futures (no single shares) | AQR "Century", All Macro Multi-style, 1926 to June 2025 | Sharpe ratio after 2.0 points of cost a year at 10% swing, **2013 to June 2025** (after publication); 1926-2012 shown |
| T3 | Trend on 58 futures | AQR TSMOM 1985 to June 2025 | the same with 2.0 points of cost, **2012 to June 2025**; checked against real funds after fees (PivotalPath Managed Futures) |
| T4 | Professional managers, chosen by description only: relative value, equity quant, macro, managed futures, multi-strategy; equal risk (past 36 months) | PivotalPath indices, after fees, 2000 to June 2025 | Sharpe ratio above T-bills after removing shares (betas on this and last month, past 36 months only) and after a further 2.0 points a year for index flattery, 2003 on |

Not tested for want of data: SPACs, tender offers, index changes, Treasury basis, dividend futures. They are reasoned from published records found by search and labelled so.

## T1 details
Black-Scholes with a straight smile: volatility at strike K = A x (1 + b x z), z = moves below the price (-ln(K/S)/(A sqrt T)), b = .22, limited to z between -2 and 3; A is solved so that the smile reproduces the published index (VIX formula). Cost: .4 volatility points x vega a leg at entry plus .3 basis points of the notional a leg. T-bill rate in the forward. Marked daily with that day's index. Return = profit over the summed largest loss of the open spreads, above T-bills. Single shares and funds: cost 1.0 volatility point. Neighbours: b .15 and .30; short strike 0 and 1; long strike 1.5 and 3; cost doubled; price lowered by 1 volatility point. Validation: an at-the-money put sold monthly on S&P must resemble the published PUT index.
## Other rules
Errors: 91-day blocks (daily) or 3-month blocks (monthly). Holm over T1 to T4, one-sided. Pass: Holm p < .05, positive in the second half of the confirm years, and the worst month on record under 4 yearly... corrected: under 1.5 times the yearly swing. A pass here = "supported by independent historical evidence" only if the series was after publication or unused; otherwise "promising".
**Power.** 12.5 years give an error of .28 in a Sharpe ratio: T2 and T3 find .7 in 80% of cases, no less. T1's pool (14 to 24 years) about .25. T4 (22 years) .21, finds .53. A failure for T2 or T3 therefore cannot exclude a Sharpe ratio of .4.
**Comparator without skill:** plain S&P 500 of the same risk. An income that does not beat adding shares is no discovery.
**Decomposition for all:** beta to shares today and lagged, returns in Oct 1987, Aug-Oct 1998, Aug 2007, 2008, Feb 2018, Mar 2020, 2022; link with MINT (Oct 2015 or 2020 to June 2025), and in MINT's worst fifth of months.
**Value to MINT (arithmetic).** Forward Sharpe of a survivor = half of its measured net figure (publication loss), S&P .35. Refined MINT, CORE and full trend + crash orders are shifted to the planning level (MINT 12 and 14; CORE 9 and 10.5; full trend 12.7 and 14.7). Joint 91-day blocks of real days since 2020, 10 years, typical worst fall; income financed as an overlay on collateral; everything rescaled to the base's own typical fall. Then a table: which Sharpe and link would be needed for +2, +4 points, and for 30% / 1%.
**Checks first:** made-up prices with fairly priced options must give T1 an income near minus its cost; with options 3 points dear, a positive one. Changing later prices must not move earlier results.
