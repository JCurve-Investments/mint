# Volatility and options team: report (24 Dec 2026)
All 33 entries are done. Nothing was data-blocked. Numbers are extra points a year against best MINT at equal risk; errors in brackets. Results on used history are estimates.

## What was learned
1. **Better volatility forecasts are real, but MINT cannot earn from them.** Seven forecasts beat their baseline on more than one market. On made-up markets even a perfect volatility forecast adds only +0.38 (0.15) a year to MINT's rule. In real history the sizing effect was between -1.0 and +0.1.
2. **Their use is risk control.** Option prices improve the loss-limit score for gold (+0.039, error 0.012) and Bitcoin (+0.040, error 0.016). A better forecast cuts the monthly miss against target risk by 0.11 (0.02) for Bitcoin and 0.05 (0.01) for gold.
3. **Option prices know more than price history.** They improve 5-day and next-day forecasts for Bitcoin, Ethereum and gold, and in 16 to 17 of 17 other markets. MINT should read them, not bet against them: buying "cheap" options lost 16% of the premium a trade.
4. **Selling options has a premium, but it has shrunk.** Cost decides the answer. Measured costs were 2 to 5 times lower than the old guesses.
5. **Rules that cut size in storms** lower the worst fall (16.0 to 11.2% at best), but give up return.

## Best leads
| Entry | Result | Weak point |
|---|---|---|
| MI1-D1, sell covered monthly Bitcoin volatility | +1.48 (0.88), range 0.00 to +2.91 | Estimate; almost nothing since 2023; Ethereum loses |
| MI1-D2, forecast as a stop sign, on Ethereum (new data) | +1.08 (0.68); stop sign worth +0.99% a cycle (0.50, p 0.02) | 70 months; hardly trades since 2023 |
| DEAR-OPTIONS, one-day sales | +0.80 (0.79) | -1.26 at double cost |
| WARNING-CUT and SPIKE-CUT | +0.77 (1.03) and +0.49 (0.66) | Other markets show no clear gain |
| DIR-H4, implied minus actual volatility | Link 0.048 (0.019); Ethereum 0.043 (0.022) | -0.30 (0.97) in MINT as registered |
| MAG-GVZ, VV-GVZ, MAG-BTCOPT, VO-1DAY | Loss down 0.021 to 0.037, all p below 0.001 | Loss limits only, no profit |

**Chosen after looking, needs a fresh test:** standing aside from Bitcoin when the POKER-BTC score is far below its past gave +4.5 (2.2). It is the best of 20 looks, is -0.8 one day late, and +1.1 without 2024.

## Errors found
- Old gold studies ended the day before the Fed's 14:00 statement. GLD's 16:00 close fixes this.
- RECOVERY-1 lost 64 of 365 Bitcoin breakouts because 43 hours of prices were missing.
- Old option costs were guessed too high. Example: 0.26% against a measured 0.13% for a protected one-day Bitcoin sale.
- VOLOPT-1 compared a fresh option price with MINT's slow average. A plain model closes most of that gap (rank link 0.55 to 0.71, options 0.72).
- bench.py: `apply_clue` is one gold session short over weekends; `add_stream` sizes mostly idle books on their idle days; `apply_clue` returns no series; MINT's last day (30 June 2025) is 0 although Bitcoin moved.

## Stand-ins and assumptions
- Option books use hourly traded prices, not quotes. Costs measured from Nov 2024 to June 2025 are assumed for all earlier years.
- MI1-D4 is priced from the gold option index. The cost and index discount decide its sign.
- ANT-AFTER uses the two-year yield's move as the size of a surprise.
- VIX-ROLL uses the fund VIXY instead of futures. OPT-DIR guesses who the dealer is.
- POKER-BTC acts on the combined holding once a day.

## Failed or abandoned
- Older signed option trades: the free Deribit history starts on 21 November 2024. OPT-DIR therefore still rests on 193 days.
- CBOE futures files were refused, so there is no fear-index futures data before 2011.
- First runs with my own faults were repaired: hedge volatility, a stop sign built from a different forecast, sizing of idle books, and a misread value for the scaling MINT already has (+7.2, now +3.3). See the amendments in PLAN.md.
- Trading volume, war-risk news, surprise size, release type and five-day aftershocks added nothing to forecasts.
- HAKI-DIR and HAKI-CONT gave the same forecast losses as before.
- A temporary local branch was made and deleted by mistake while reading old code. Nothing was changed by it.

## What the methods showed
- **Made-up markets (Shadow Clone):** put a ceiling on volatility sizing, the most useful single result.
- **L (rival reasons):** separated cost from missing premium in the option entries.
- **Pokemon (many markets):** supported the option-index forecasts, and turned down calm-gold and storm-halving.
- **Poker:** showed option selling wins often but loses bigger. Unhedged sales win 52% and still lose.
- **Return by Death and Shikamaru:** used only as cut-or-skip rules (spike, warning, stop sign), not as full replays.
