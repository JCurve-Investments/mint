# MINT: critical review and V2 proposal (research only, 20 Dec 2026)

No code, configuration or portfolio was changed for this review. UB/UG, the archived combined portfolio, the four
original strategies, A–G/E/F benchmarks and the frozen what-if trial keep running as they are.

---

## 0. Verdict in one paragraph

MINT's problem is not its architecture, its weights or its exit rules. It is the **signal**. Across five research
stages, 300+ live forecasts and ~3 years of 1-minute Kraken data, **public news read at retail speed has shown no
reliable ability to predict direction**. Magnitude (that something will move) is predictable; direction is not.
Where a genuine news edge exists (economic surprises) it is priced within the first minute, faster than MINT can
act. On top of that, MINT trades on **intraday horizons where costs (0.18% round trip) are as large as the typical
move**, especially for gold. No combination of weights, gates or stops can turn a zero-edge input into a profitable
strategy; the Unified Model correctly concluded "intercept −0.18, don't trade" for exactly this reason.
**Recommendation: stop directional news research, demote news to a risk input, and rebuild each asset's engine on
documented, slower market factors (trend, carry/funding, volatility), tested on years of history first, with paper
trading used to confirm implementation rather than to discover the edge.**

---

## 1. Assessment

### 1.1 What the evidence says (our own results)

| Finding | Source | Number |
|---|---|---|
| MINT direction accuracy ≈ "always predict down" | Forecast audit, 309 forecasts | 54% vs 53%, p = 0.60 |
| Stated probability is not calibrated (non-monotonic) | Forecast audit | alerted forecasts 48% |
| Hit rate decays as the market regime changed | Forecast audit | 74% → 55% → 43% by fortnight |
| No abnormal price movement around news overall | Stage 2, 370 events | ratio ≈ 1.0 |
| Opportunity gone by MINT's detection time | Stage 2 | 1.38× in the first hour after publication, 0.81× after detection |
| Speed-first: every direction source negative at every latency, incl. zero delay | Stage 3 | −18 to −21 bp per trade |
| Market-reaction rules: 0 of 144 survive train + validation | Stage 3 | sign flips |
| Genuine surprise (Kalshi consensus) is real but priced in ~1 minute | Stage 5 | −15 to −19 bp net even at 1-min entry |
| Market-state models do not beat climatology | Stage 1 | Brier skill BTC −0.005, gold +0.001 |
| Volatility targeting improves risk, not return | Stage 4 | gold BH Sharpe .97 vs .82, DD 23% vs 28% |
| Gold trend (TSMOM) + vol targeting helped out of sample | Stage 4 | Sharpe .54 vs .29 |
| Live: following MINT's BTC calls was +1.01% then −0.27% per trade; gold −0.11% | Profit analysis | gold gross move +0.07% vs 0.18% cost |
| Stop 5.07% vs target 2.98% needs 57–63% hit rate; actual 56–59% | Profit analysis | structurally negative |

### 1.2 Root causes, ranked

1. **No directional information in the input (fundamental for this approach).** Public headlines are seen by
   everyone; for liquid assets they are priced in seconds to minutes. MINT sees them 5 minutes to 5 hours later
   (25% of detections > 4.9 h). This cannot be fixed by better prompts or better weights.
2. **Wrong horizon for the cost structure (solvable).** Following MINT on gold earned +0.07% gross per forecast
   against a 0.18% round-trip cost, and Stage 1 found intraday break-even needs a 62–72% hit rate at 6 h. BTC is better but still marginal. At daily/weekly
   horizons, the same cost is 5–20× smaller relative to the move.
3. **Statistical power (partly fundamental).** 307 forecasts in one month, one regime (BTC −27%, 88% of forecasts
   "down"). The positive BTC result in the first half was the bear market, not MINT. To confirm a Sharpe-1 strategy
   at t = 2 needs ≈ 4 years of daily returns; **8 weeks of paper trading cannot prove or disprove a realistic edge.**
   Paper trading must verify implementation; historical out-of-sample tests must provide the evidence.
4. **Exit geometry (solvable, but secondary).** Stops wider than targets require a hit rate we don't have. Fixing it
   (R2/R5) only re-distributes a zero edge.
5. **Self-referential learning (solved by design change).** The old library matched MINT's own past events,
   including pre-news moves, which reinforced the down-bias.
6. **Venue for gold (practical).** PAXG perp on Kraken is thin (92% of 1-minute bars flat). Fine for daily
   positions; poor for intraday.

### 1.3 Challenging our assumptions

| Assumption | Verdict |
|---|---|
| "News is the core of MINT's edge" | **Not supported.** Keep news as a *risk* input (it predicts that volatility rises, not which way). |
| "A smarter combiner will find the edge" | **False.** Combiners amplify signal; with ≈0 signal they amplify noise. Adding 20 variables to the Unified ridge without testing each first would overfit. |
| "Live paper results will tell us within weeks" | **False** for realistic edges (see power). Use years of history; paper to check fills, costs, timing. |
| "Both assets must each beat buy-and-hold" | **Reframe.** Success = better risk-adjusted net return than an exposure-matched benchmark, out of sample, across regimes. In a bull market a good trend model can still lag buy-and-hold. |
| "Intraday is where opportunities are" | For a 5-minute GitHub Actions bot with taker costs, **no**. Daily is our natural horizon. |
| "More data sources = more intelligence" | Only if each adds incremental, out-of-sample value. Most proposed macro variables *explain* gold same-day; few *predict* it. |

### 1.4 What a professional quant team would do differently

1. Start from **documented risk premia / anomalies** (trend, carry, volatility management) and a pre-registered
   hypothesis list, not from a narrative source.
2. Use **long histories** (BTC 2014+, gold 2000+) and **daily or slower horizons**, with costs, funding and
   slippage modelled from day one.
3. Test **one factor at a time for incremental value** over a baseline, with purged walk-forward validation,
   multiple-testing correction (deflated Sharpe, Holm) and an untouched final holdout used once.
4. **Combine weak signals simply** (z-score, equal-risk or heavily shrunk weights), then size by volatility.
5. Accept that single-asset signals typically deliver **Sharpe 0.3–1.0**; pros get higher Sharpe from **breadth**
   (many assets). With two assets, our realistic ceiling is modest, so drawdown control matters as much as return.
6. Treat **market-neutral carry** (spot vs perpetual funding) as a separate, low-risk return stream.
7. Separate **research, paper verification and live** by evidence gates. Never let individual outcomes change rules.

---

## 2. Candidate variables (none assumed useful until tested)

Legend: **Prior** = my honest expectation of incremental net value at a daily horizon (Low / Med / High).
"Allowed" = reachable from this environment today.

### 2.1 Bitcoin

| Variable | Why it might predict | Research support | Data (history / live / cost) | Fits MINT? | How to test incremental value | Prior |
|---|---|---|---|---|---|---|
| **Momentum / trend** (1–12 week returns) | Slow information diffusion, flows chase returns | Strong: Liu & Tsyvinski (2021) crypto TS momentum; Moskowitz-Ooi-Pedersen (2012) general | Yahoo BTC-USD 2014+, Kraken candles; free, allowed, daily | Yes | Baseline factor itself; vs buy-and-hold & vol-targeted BH | **High** |
| **Volatility (for sizing)** | Vol clusters; scaling by vol raises Sharpe | Strong: Moreira & Muir (2017); our Stage 4 | Same as above | Yes | Sharpe/drawdown vs unscaled, same exposure | **High (risk), not alpha** |
| **Funding rate** (perp) | Crowded leverage → mean reversion; also a carry yield | Moderate: He et al. (2022) perpetuals; Christin et al. (2022) crypto carry | Kraken: hourly, **only ~1 year** via API (8,832 rows); live free, allowed. Longer history needs Binance/Bybit (not allowed) | Yes | (a) directional: extreme funding → next 1–7 d return, beyond momentum; (b) carry P&L net of costs | **Med** (carry), Low–Med (direction) |
| **Spot-futures basis** | Same as funding; cash-and-carry yield | Moderate (same papers) | Kraken perp vs spot index, free, allowed | Yes | Carry strategy net P&L; basis as directional factor | **Med** (carry) |
| **Open interest** | Rising OI + price = new leverage; OI flush = capitulation | Weak / mostly practitioner | Kraken daily since 2023-03 (1,385 pts), free, allowed | Yes | Interaction with momentum (OI change × return sign) | Low–Med |
| **Liquidations** | Forced selling cascades overshoot → short-term reversal | Weak, practitioner; effects are minutes–hours | Kraken hourly, **only ~30 days** retained; must be collected going forward; Coinglass (paid, ~$29+/mo) for cross-exchange history | Partly | Event study of large liquidation hours → next 1–24 h | Low |
| **Order-book imbalance** | Order-flow imbalance predicts next price ticks | Strong but **seconds horizon**: Cont, Kukanov & Stoikov (2014) | Kraken live, free; no history | **No** (5-min cadence, taker costs) | Not worth testing at our latency | **Very low** |
| **Exchange inflows/outflows** | Coins moving to exchanges → selling | Mostly vendor/blog research; mixed academic evidence | Coin Metrics community CSV on GitHub, daily 2011 → **stops 2026-05-23** (no live feed); live needs Glassnode/CryptoQuant (paid, ~$30–$800/mo) | History only | Historical test first; pay only if it passes | Low–Med |
| **On-chain activity** (active addresses, MVRV, tx count) | Network adoption ↔ value; MVRV extremes ↔ cycle tops/bottoms | Liu & Tsyvinski (2021): network factors relate to returns at weekly+ horizons; MVRV mostly cycle-scale | Coin Metrics CSV (same limits) | History only; weekly/monthly use | Weekly-horizon regression beyond momentum | Low–Med (slow, few independent cycles) |
| **ETF flows** (IBIT etc.) | Institutional demand | Flows tend to *follow* returns (performance chasing) | Yahoo IBIT volume 2024+ (proxy); true flows from issuer sites/Farside (scraping, no API) | Weak | Do flows lead returns after controlling for past returns? Only 2 years of data | Low |
| **Macro** (dollar, rates, equities, VIX) | BTC trades as a risk asset | BTC–Nasdaq correlation documented; predictive evidence weak | Yahoo DX-Y.NYB, ^TNX, SPY, ^VIX daily; free, allowed | Yes | Risk-off regime filter (VIX/equity trend) vs baseline | Low–Med (as regime filter) |

### 2.2 Gold

| Variable | Why it might predict | Research support | Data (history / live / cost) | Fits MINT? | How to test | Prior |
|---|---|---|---|---|---|---|
| **Momentum / trend** | Trend-following works across commodities | Strong: Moskowitz-Ooi-Pedersen (2012); our Stage 4 (Sharpe .54 vs .29) | Yahoo GC=F 2000+, GLD 2004+; free, allowed | Yes | Baseline factor | **High** |
| **Volatility (sizing)** | Same as BTC | Strong; Stage 4 | Same | Yes | Same | **High (risk)** |
| **US dollar (DXY)** | Gold priced in USD | Strong *contemporaneous* link, weak *predictive* | Yahoo DX-Y.NYB daily, allowed | Yes | Does dollar momentum lead gold beyond gold's own trend? | Low–Med |
| **Real yields** (10y TIPS) | Opportunity cost of holding gold | Erb & Harvey (2013); **relationship broke in 2022–24** with central-bank buying | FRED DFII10 daily, free, **host not allowed yet**; Yahoo TIP ETF as proxy (allowed) | Yes | Change in real yield → next 1–4 week gold return; regime stability check | Med (unstable) |
| **Nominal yields** | Same as above | Weaker than real yields | Yahoo ^TNX, ^IRX, allowed | Yes | Same | Low |
| **Inflation expectations** (breakevens) | Gold as inflation hedge | Weak at short horizons (Erb & Harvey) | FRED T10YIE (not allowed yet); Yahoo RINF proxy | Yes | Same framework | Low |
| **Central-bank purchases** | Structural demand since 2022 | Real driver of the recent bull market, but **quarterly** and lagged | World Gold Council (free summaries, quarterly) | Only as a regime tag | Cannot be tested at daily horizon (too few observations) | Low (for timing) |
| **ETF flows** (GLD/IAU holdings) | Investor demand | Flows mostly follow price | Yahoo volume; holdings from SPDR site (no API) | Weak | Same as BTC ETF test | Low |
| **Futures positioning (CFTC COT)** | Extreme speculator positioning → reversal | Mixed: hedging-pressure literature (de Roon et al. 2000) modest; weekly, 3-day lag | CFTC public API free, weekly since 1986; **host not allowed yet** | Yes (weekly) | Extreme net-spec percentile → next 1–4 week return, beyond trend | Low–Med |
| **Geopolitical risk** | Safe-haven demand | Caldara & Iacoviello (2022) GPR index; effects mostly contemporaneous | GPR index (free monthly/daily CSV, host not allowed); GDELT (allowed, rate-limited); MINT's own news | Yes, via MINT | As **volatility/risk** input, not direction | Low (direction), Med (risk) |
| **Economic surprises** | New information on rates | **Our Stage 5: real but priced within 1 minute** | Kalshi (allowed) | No | Already rejected for direction | **Very low** |
| **Carry (PAXG perp funding)** | Shorts pay longs or vice versa | Same as BTC carry | Kraken: **≈ +9.4% annualised average over the last year** (vs BTC ≈ +3.6%) | Yes | Cash-and-carry backtest net of costs and basis risk | **Med** (worth checking first) |

### 2.3 How each variable's incremental contribution will be measured

For every variable, before it can enter V2:
1. **Hypothesis written down first**: sign, horizon (1 d / 1 w / 4 w), transformation. No searching over variants
   beyond a small, pre-registered set (≤ 3 variants per variable).
2. **Baseline** = the asset's trend + vol-targeting model (or buy-and-hold for carry).
3. **Test** = net Sharpe and drawdown of baseline + variable vs baseline alone, chronological walk-forward
   (train → validation → untouched test), costs and funding included, purge gap equal to the horizon.
4. **Corrections** for the number of variables tested (deflated Sharpe ratio, Holm adjustment).
5. **Stability**: same sign in each regime (bull / bear / sideways / high-vol) and in both time halves.
6. **Placebo**: shuffled or time-shifted variable must fail.

---

## 3. Methodology comparison

| Approach | Strengths | Weaknesses for us | Verdict |
|---|---|---|---|
| **Trend / time-series momentum** | Decades of evidence across assets; few parameters; daily horizon; low turnover | Whipsaws in sideways markets; lags at turning points | **Core of V2** |
| **Volatility targeting** | Proven drawdown reduction; our Stage 4 confirmed | Not a source of return | **Core sizing layer** |
| **Carry / market-neutral (spot vs perp)** | Documented in crypto; independent of direction; works in bear markets | Yields compress (BTC ≈ 3.6%/yr recently); funding can flip; needs two legs; exchange risk in real life | **Separate sleeve, test first (cheap)** |
| **Mean reversion** | Works at very short horizons and in ranges | Short-horizon = cost-dominated; conflicts with trend | Only as a filter (e.g. extreme funding) |
| **Multi-factor weighted model** | Combines weak, independent signals | Overfits if factors are not pre-screened | **Yes, after factor admission**, with shrunk/equal weights |
| **Statistical forecasting** (ARIMA/GARCH) | Good for *volatility* | Poor for direction of liquid assets | Use GARCH-type vol for sizing only |
| **Machine learning** (GBM, neural nets) | Captures non-linearity, interactions | Two assets, ~3,000–6,000 daily observations, low signal-to-noise → overfitting; hard to audit | **Not now.** Revisit only if ≥ 3 admitted factors and a clear interaction hypothesis |
| **Regime detection** (Markov switching, vol/trend states) | Useful for risk and for switching trend vs carry | Regimes are identified late; many parameters | As a **conditioning variable**, tested like any factor |
| **News + quant** | News predicts *volatility* (Stage 3) | Direction not predictable at our speed | **News as risk input**: smaller size or no new entries around major events |
| **Longer horizons** (daily–weekly) | Costs become small; matches our infrastructure (5-min Actions) | Fewer trades → slower evidence | **Yes** |
| **Dynamic adaptation** | Responds to regime change | Main source of overfitting if driven by recent outcomes | Only **scheduled** re-estimation with champion/challenger gates |

---

## 4. MINT V2 design (per asset, independent)

```
 Data layer (point-in-time)          Factor library               Decision engine (per asset)
 ─────────────────────────          ──────────────               ───────────────────────────
 Kraken candles, funding, OI  ──►   trend (fixed lookbacks)  ─┐
 Yahoo macro (DXY, yields, VIX)     carry / funding           ├─► combined forecast (z-score,
 CFTC COT, FRED (if allowed)        [each admitted only after │    equal-risk or shrunk weights)
 Coin Metrics history               passing section 2.3]     ─┘           │
 MINT news ──► event-risk score ───────────────────────────────────►  risk overlay
                                                                          │
                       expected net = forecast × calibrated payoff − costs − funding
                       uncertainty  = bootstrap / walk-forward error band
                       trade only if lower bound of expected net > 0, else ABSTAIN
                                                                          │
                       size = vol target ÷ forecast vol × conviction (capped, fractional)
                       entry = once daily at a fixed time; no new entries 30 min before scheduled releases
                       exit  = next rebalance signal; catastrophic stop at k × σ; no tight target/stop pairs
                       no-trade band (hysteresis) to cut turnover
```

**Learning without overfitting**
- Re-estimate on a fixed schedule (monthly), expanding window, never after individual trades.
- Every change is a **challenger** run in shadow; promoted only if it beats the champion on unseen data with a
  pre-registered test, and only with your approval (same rule as the Unified Model today).
- Every decision is logged with its inputs, expected net, uncertainty and result, so decision quality is judged
  separately from outcomes (good decision ≠ profitable trade).

**What is reused**: the paper engine, Kraken data access, the Unified Model's cost-aware abstain logic,
bootstrap uncertainty, champion/challenger and approval gates, dashboards. **What changes**: the inputs (market
factors instead of news direction), the horizon (daily instead of hours), and exits (signal-driven instead of
target/stop).

**Separate carry sleeve** (BTC and PAXG): long spot index exposure + short perpetual, sized to a fixed notional,
collecting funding; exit when expected funding over the holding period < costs. Market-neutral, tracked as its own
portfolio.

---

## 5. Evaluation protocol

| Item | Rule |
|---|---|
| Data split | Train ≤ 2022, validation 2023–mid 2025, **untouched test mid 2025 → now, used once**. BTC 2014+, gold 2000+ (daily). |
| Walk-forward | Expanding window, monthly refits, purge gap = holding horizon, no future data (COT lagged to release date, FRED to publication date). |
| Costs | Kraken taker fee + 3 bps slippage per side (≈ 0.18% round trip as now), funding on perps, stress test at 2×. |
| Metrics | Net CAGR, Sharpe, Sortino, max drawdown, Calmar, expected net per trade, turnover, cost share, hit rate × payoff. |
| Benchmarks | Buy-and-hold; vol-targeted buy-and-hold (exposure matched); simple 50/200 MA; TSMOM (1/3/12 month, fixed a priori); cash. |
| Regimes | Bull / bear / sideways (by 6-month trend) and high/low volatility; results reported for each. |
| Overfitting control | Pre-registered parameter grid (small), deflated Sharpe, Holm correction, probability of backtest overfitting, placebo (shuffled signals). |
| Pass criterion | Test-period net Sharpe above the exposure-matched benchmark with bootstrap 90% CI lower bound > 0 for the difference, max drawdown not worse, consistent sign in ≥ 3 of 4 regimes. |
| Paper phase | ≥ 3 months live paper; pass if results sit within the backtest's expected range (tracking check), fills/costs match assumptions, no operational failures. Not used to "prove" alpha. |

---

## 6. Roadmap

| # | Stage | Work | Time / difficulty | Cost | Gate to proceed |
|---|---|---|---|---|---|
| 0 | **Stop & preserve** | Stop directional news research, R-rule expansion and exit-geometry tuning. Keep UB/UG, benchmarks and the trial running untouched as controls. | done in a day | $0 | your approval |
| 1 | **Data foundation** | Daily point-in-time dataset: Kraken candles/funding/OI, Yahoo macro, Coin Metrics history; add FRED + CFTC (free hosts need allowing). Start *collecting* Kraken liquidations/OI hourly going forward (no history exists). | 3–5 days, easy | $0 | data checks pass (gaps, timestamps, lag rules) |
| 2 | **Benchmark suite** | Buy-and-hold, vol-targeted BH, MA, TSMOM for both assets, full protocol. This is the bar every factor must beat. | 3–5 days, easy | $0 | reproducible numbers; Stage 4 results replicated |
| 3a | **Carry sleeve test** | BTC and PAXG cash-and-carry backtest on Kraken funding (1 year available) + regime notes. | 2–3 days, easy | $0 | net annualised > 0 with CI > 0 after costs, drawdown small |
| 3b | **Factor admission** | Pre-registered list (≈ 10–12 variables from section 2, High/Med priors first), each tested for incremental value. | 2–3 weeks, medium | $0 | ≥ 1 factor per asset passes 2.3 incl. corrections; otherwise V2 = trend + vol only |
| 4 | **V2 build (shadow)** | Per-asset engine of section 4 using only admitted factors; untouched test run **once**. | 1–2 weeks, medium | $0 | passes section 5 criterion on the untouched test |
| 5 | **Paper verification** | V2 BTC + V2 Gold (+ carry sleeve) as new $10k paper portfolios next to UB/UG. | ≥ 3 months | $0 | tracking within backtest range; no operational issues |
| 6 | **Paid data (optional)** | Only if a free historical version of a variable passed 3b and needs a live feed (e.g. exchange flows → Glassnode/CryptoQuant ~$30–$800/mo; liquidations → Coinglass ~$29+/mo). | — | **needs your approval** | variable passed 3b on history |
| — | Official mode / real money | Not part of this roadmap. | — | — | your separate approval |

**What to stop now**: news-direction models, LLM prompt tuning for direction, intraday target/stop rules (R1–R5
expansions), seconds-level surprise trading, order-book signals, adding more variables to the Unified ridge
without admission tests, and major dashboard work until V2 has something worth showing.

**Data worth acquiring (all free first)**: Kraken funding/OI/candles (have), Yahoo macro (have), Coin Metrics
community history (have), FRED (real yields, breakevens) and CFTC COT (need hosts allowed). **Not worth paying for
yet**: on-chain flow feeds, ETF flow APIs, liquidation aggregators, economic-surprise indices.

**Honest expectations**: the most likely good outcome is a trend + volatility-targeting engine with net Sharpe
≈ 0.5–1.0 for BTC and ≈ 0.4–0.7 for gold, whose main value is smaller drawdowns, plus a modest carry sleeve
(recently ≈ 3–9% a year before costs). That is realistic, sustainable and testable. A system that makes large
returns from reading news is **not** supported by anything we have measured. If stages 2–4 show no factor beats the
benchmarks, the honest conclusion is to run the vol-targeted benchmark itself as the model.

### Key references
Moskowitz, Ooi & Pedersen (2012) *Time series momentum*; Liu & Tsyvinski (2021) *Risks and returns of
cryptocurrency*; Liu, Tsyvinski & Wu (2022) *Common risk factors in cryptocurrency*; Moreira & Muir (2017)
*Volatility-managed portfolios*; Christin, Routledge, Soska & Zetlin-Jones (2022) *The crypto carry trade*;
He, Manela, Ross & von Wachter (2022) *Fundamentals of perpetual futures*; Erb & Harvey (2013) *The golden dilemma*;
Caldara & Iacoviello (2022) *Measuring geopolitical risk*; de Roon, Nijman & Veld (2000) *Hedging pressure effects
in futures markets*; Cont, Kukanov & Stoikov (2014) *The price impact of order book events*; Bailey & López de Prado
(2014) *The deflated Sharpe ratio*; López de Prado (2018) *Advances in financial machine learning*.

### Data probe (20 Dec 2026, this environment)
Kraken BTC funding history 8,832 hourly rows from 2025-12-17 (≈ +3.6%/yr average, positive 67% of hours); PAXG
funding ≈ +9.4%/yr; Kraken OI daily from 2023-03-07; liquidations/aggressor/long-short only last 30 days; Coin Metrics
GitHub CSV daily 2009/2011 → 2026-05-23 (exchange flows, active addresses, MVRV; no live updates); Yahoo daily for
BTC-USD 2014+, GC=F 2000+, GLD, TIP, DXY, ^TNX, ^IRX, ^VIX, SPY, IBIT, GBTC, RINF; FRED and CFTC blocked by network
policy (free, need allowing); GDELT rate-limited.
