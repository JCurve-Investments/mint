# How real-world events move Bitcoin and Gold: literature review for MINT

Prepared 2026-12-21. Paper research only; nothing was purchased. Every reference in the list at the end was checked by web search (authors, year, title, venue) on 2026-12-21. Where only a working paper exists, it is labelled as one. Where a detail could not be confirmed, the text says "unverified". Findings marked *industry* come from asset managers, exchanges or data vendors and are not peer reviewed.

Column key for the tables: **OOS?** = did the source test genuine out-of-sample *forecasting*? "Yes": a forecast made before the outcome was evaluated on held-out data. "No": in-sample or same-moment (contemporaneous) correlation only. "n/a": a measurement or method paper.

---

## Plain-English summary (≈300 words)

Professionals do not ask "is this news good or bad?". They ask **"how different is this from what was already expected, and how much of that difference is already in the price?"** For scheduled macro data, the price impact comes almost entirely from the *surprise* (actual minus consensus). It is absorbed within seconds to about a minute, and liquid markets have sometimes moved for up to 30 minutes *before* the official release. A large share of a typical day's move, and many big jumps, have no clear news cause at all. Even when news does explain a move, it explains well under half of return variance.

Three things change the sign or size of a reaction to the same headline:
1. **The surprise relative to expectations.** A smaller-than-expected rate cut behaves like a tightening.
2. **The state of the economy and the market.** Bad labour news is good for stocks in expansions and bad in contractions.
3. **Staleness.** Recycled news moves prices less, and what it does move tends to reverse.

**Bitcoin.** The early evidence found almost no response to macro news. Newer intraday work finds a response that has grown since about 2021, mostly in *volatility* rather than in a predictable direction. ETF flows mostly *follow* price. Funding, carry and leverage describe crowding and crash risk more than next-day direction.

**Gold.** The old real-yield anchor (a TIPS correlation of about 0.8) broke down after 2022. Central-bank buying and geopolitics took over, and both are slow and heavily revised.

**LLMs.** They can read news, but back-tests run inside a model's training window are contaminated by memorisation. Masking names and dates does not fix this. Only post-cutoff tests or chronologically trained models are clean.

**Bottom line.** Volatility and magnitude are highly forecastable. Direction is barely forecastable, and the little that exists sits at horizons and speeds MINT cannot reach. This matches MINT's own Stage 2–5 results. Realistic targets for MINT:
- event-risk and volatility forecasts;
- slow positioning and macro regime states;
- multi-day drift after *continuous* or under-attended news (equity evidence only so far);
- disciplined abstention.

---

## A. How professionals measure news impact

| # | Finding | Source (year) | OOS? | Relevance to MINT |
|---|---|---|---|---|
| A1 | The event-study framework: abnormal return = actual minus a model of normal return, over a pre-specified window. The results depend heavily on choosing the window and the benchmark. | MacKinlay (1997) | n/a | MINT's "did it move?" checks need a drift-adjusted benchmark and a fixed window chosen before looking. Stage 2 already did this. |
| A2 | 17 US macro releases, measured as *surprises* versus survey consensus, move Treasury prices. Adjustment is complete within about **1 minute**. Spreads widen and normalise in 5–15 minutes. | Balduzzi, Elton & Green (2001) | No | The surprise, not the headline level, is the signal. A system that detects news minutes late is past the adjustment. |
| A3 | FX conditional means jump on announcement surprises. Bad news has a larger effect than good news (sign asymmetry). | Andersen, Bollerslev, Diebold & Vega (2003) | No | Asymmetry: negative surprises carry more weight. This supports asymmetric priors, not a symmetric up/down mapping. |
| A4 | Stocks, bonds and FX all jump on US news surprises. **The equity reaction to the same news depends on the state of the economy.** There are strong cross-market spillovers beyond the direct news effect. | Andersen, Bollerslev, Diebold & Vega (2007) | No | State dependence is a documented feature: an identical CPI surprise can push BTC in opposite directions in different regimes. |
| A5 | Rising unemployment is *good* for stocks in expansions (the interest-rate channel dominates) and *bad* in contractions (the earnings channel dominates). | Boyd, Hu & Jagannathan (2005) | No | A canonical example of the user's "rate cut can be negative" intuition. The regime decides the sign. |
| A6 | Monetary-policy surprises can be measured from fed-funds futures. Market rates respond far more to the *unanticipated* part of a target change than to the total change. | Kuttner (2001) | No | Use futures- or prediction-market-implied expectations to split anticipated from surprise. |
| A7 | FOMC news has **two dimensions**: the current rate ("target") and the future path, driven by the statement. Statements move long yields more than the rate decision does. | Gürkaynak, Sack & Swanson (2005) | No | A "cut" headline is not enough. Guidance and path surprises can dominate, so a one-number sentiment score loses information. |
| A8 | Fed announcements also change beliefs about the economy (the "information effect"). A hike can raise growth expectations. | Nakamura & Steinsson (2018) | No | The same action can be read as good or bad news about fundamentals. |
| A9 | Counterpoint to A8: the apparent information effect mostly reflects the Fed and forecasters *both responding to prior news* ("Fed response to news"). | Bauer & Swanson (2023) | No | Surprises are partly predictable from earlier public news, so "surprise" must be measured against an up-to-date expectation, not a stale survey. |
| A10 | US stocks rose about 49 bp on average in the 24 h *before* scheduled FOMC meetings (1994–2011), regardless of the decision. | Lucca & Moench (2015) | No | Some pricing happens before the event and is unrelated to its content. |
| A11 | The pre-FOMC drift **disappeared** for meetings without press conferences and weakened sharply after 2016. | Kurov, Wolfe & Gilbert (2021) | Partly: post-publication decay | Published calendar anomalies decay. Do not hard-code them. |
| A12 | For 9 of 20 market-moving US releases, prices move in the right direction about **30 minutes before** the release, about 40 % of the total adjustment. | Kurov, Sancetta, Strasser & Wolfe (2019) | No | Even "scheduled" news is partly priced in before the timestamp MINT sees. |
| A13 | Fast-trading profits on macro releases are small (≈$19k per event in SPY). Prices respond within milliseconds to a fraction of a second, and buying 2-second early access earned no excess profit. | Chordia, Green & Kottimukkalur (2018) | No | Speed-based news trading is a solved, competed-away game. MINT confirmed this (Stage 5: surprise priced within the first minute). |
| A14 | Prices react within **seconds** to CNBC analyst reports. Positive news is fully priced within about 1 minute. Only traders acting within 15 s profit. | Busse & Green (2002) | No | Directly relevant to late detection: by MINT's median detection delay, a broadcast headline is stale. |
| A15 | An announcement's price impact is related to its "intrinsic value": its ability to nowcast GDP, inflation and policy, plus its timeliness. | Gilbert, Scotti, Strasser & Vega (2017) | No | An evidence-based way to rank events. Weight releases by nowcasting value and timeliness, not by how prominent the headline looks. |
| A16 | Prediction markets aggregate dispersed information and give probabilities, means and distributions that often beat moderately sophisticated benchmarks. | Wolfers & Zitzewitz (2004) | Partly | Justifies using Kalshi or Polymarket prices as the "what was expected" input. |
| A17 | Event-study results hinge on the window, the prior probability at the window start, and other events inside the window. Prediction markets can fix all three by measuring how probabilities change. | Snowberg, Wolfers & Zitzewitz (2011, NBER WP) | n/a | Use change in implied probability × asset move to estimate the impact of a *fully surprising* event. |
| A18 | Kalshi macro markets give real-time, distribution-rich expectations for CPI, payrolls, GDP, unemployment and the fed funds rate. The authors report accuracy competitive with surveys and fed-funds futures. | Diercks, Katz & Wright (2026, FEDS 2026-010 / NBER WP 34702) | Yes (forecast accuracy vs realised) | Strong support for MINT's Stage 5 choice of Kalshi as the consensus source. The headline accuracy numbers in press coverage are unverified against the paper text. |
| A19 | Kalshi daily contracts show how FOMC announcements shift market-implied macro expectations. The results do not need a "Fed information effect". | Swanson, Wang & Wu (2026, NBER WP 35968) | No | Prediction markets can measure how an event changes *expectations*, which is a richer label than the price move. |
| A20 | Textual staleness (similarity to the previous 10 stories) reduces the price response, but stale news still triggers *reversal* the following week, driven by retail overreaction. | Tetlock (2011) | No | Novelty must be scored explicitly. Fading stale-news moves is one documented opportunity, so far shown only for single stocks. |
| A21 | Media pessimism predicts short-term market declines that **reverse**, consistent with sentiment rather than new fundamental information. | Tetlock (2007) | No (in-sample predictive regressions) | Sentiment scores forecast temporary pressure, not lasting direction. |
| A22 | Stocks with public news show drift (momentum), especially after bad news. Large moves *without* news reverse. | Chan (2003) | No | The news / no-news split is informative: a big BTC move with no identifiable news is a reversal candidate, a news-driven one a continuation candidate (equity evidence). |
| A23 | Splitting daily returns into news-driven and non-news parts with high-frequency data shows **pervasive underreaction to firm news**. The drift survives costs and is stronger when investors are distracted. | Jiang, Li & Wang (2021) | Partly (trading-strategy test) | The best academic support for a *news-conditioned momentum filter*. It is equity-only and must be re-tested on BTC and gold. |
| A24 | "Frog in the pan": momentum is strong when information arrives *continuously* in small pieces and absent or reversing when it arrives in discrete jumps. | Da, Gurun & Warachka (2014) | Partly | Suggests measuring news *flow continuity*, not single headlines, as a momentum-quality feature. |
| A25 | Time-series momentum (1–12 months) across 58 futures, consistent with initial underreaction and later overreaction. | Moskowitz, Ooi & Pedersen (2012) | Yes (long history, many markets) | The slow, multi-week drift horizon is where underreaction evidence lives, not the 15-minute horizon. |
| A26 | Treasury yields keep drifting for about 50 days after FOMC rate surprises: 1.7 bp on day 0 versus 14 bp after 50 days, per 10 bp surprise. Fund flows are the mechanism. | Brooks, Katz & Lustig (2018, NBER WP) | No | Delayed reactions exist where slow-moving capital must rebalance. They are a candidate for gold via ETF and central-bank flows. |
| A27 | Earnings news released on days with many competing announcements gets weaker immediate reactions and stronger drift. | Hirshleifer, Lim & Teoh (2009) | No | Simultaneous events matter: attention is finite, so busy news days produce more delayed reaction. |
| A28 | Volatility-volume elasticity around macro news is below 1 and falls with disagreement and uncertainty. | Bollerslev, Li & Xue (2018) | No | Disagreement and uncertainty states shape reactions. Measure them before the event (e.g. the spread of the prediction-market distribution). |
| A29 | Scheduled macro announcements explain most intraday and day-of-week volatility patterns in rates and FX. | Ederington & Lee (1993) | No | The event *calendar* is a strong volatility predictor, even without knowing the content. |
| A30 | Equity returns and Sharpe ratios are much higher on scheduled macro announcement days (a risk premium for event risk). | Savor & Wilson (2013) | No | "Being exposed on announcement days" is a priced risk, which matters for any de-risking rule (cost vs forgone premium). |
| A31 | Macro news explains well under half of stock-return variance. Big moves often occur on days without identifiable news. | Cutler, Poterba & Summers (1989) | No | Sets the ceiling: most price variation is not attributable to discrete news. |
| A32 | Next-day newspapers find a clear cause for many of 8,000+ daily jumps in 19 markets since 1900, but not all. Policy news dominates *upward* jumps, especially after crashes. **Clearer attribution predicts lower later volatility.** | Baker, Bloom, Davis & Sammon (2021, rev. 2025, NBER WP 28687) | No | "Clarity of cause" is itself a usable volatility feature. Unexplained jumps are followed by higher volatility. |
| A33 | High-frequency news events explain **up to 35 %** of bond and stock price variation (US and euro area, 2002+, 15-minute windows). | Kerssenfischer & Schmeling (2024) | No | The upper bound on what event intelligence can explain, even with perfect event capture. |

**Synthesis for A.** The professional recipe is:

> impact ≈ sensitivity(state) × (actual − pre-event expectation) / uncertainty

measured in a narrow window around a precise timestamp. MINT currently lacks the expectation term for most events, and lacks precise timestamps. It also lacks the state term: it uses market context, but not as a sensitivity modifier. Underreaction evidence exists, but mainly at horizons of days to months, in less-attended news, and in equities.

---

## B. Bitcoin

| # | Finding | Source (year) | OOS? | Relevance to MINT |
|---|---|---|---|---|
| B1 | Crypto returns have little exposure to stock or macro factors. **Time-series momentum** and **investor attention** (Google, Twitter) forecast 1–2 week returns: +1 SD in searches → +1.84 % next-week BTC return. | Liu & Tsyvinski (2021) | No (in-sample predictive regressions, 2011–2018) | Attention and momentum are the strongest published BTC predictors, but samples are pre-ETF and the effects may have decayed. |
| B2 | Intraday event study: **Bitcoin is orthogonal to monetary and macro news** (unlike all other US asset classes). CPI was the main exception mentioned in summaries. | Benigno & Rosa (2023, NY Fed Staff Report 1052) | No | Pre-2023 BTC macro sensitivity was weak. Do not assume equity-like reactions. |
| B3 | BTC/ETH *volatility* responds significantly to US macro news, especially monetary policy and especially *before* announcements (5-minute data, 2016–2023). ETH is more sensitive than BTC. | Ben Omrane, Dabbou, Saadi, Savaser & Sebai (2025) | No | The macro effect on BTC shows up mainly as volatility, which supports event-risk forecasting over direction. |
| B4 | Volatility, volume and spreads in BTC/ETH rise around FOMC, CPI and NFP, and sensitivity has **increased since 2021** (CoinDesk intraday, 2015–2025). | Kroner, Mohammed & Vega (2026, Fed Board WP; **title/venue unverified**, seen only via summaries) | No | Consistent with MINT Stage 3 (08:30 ET moves 1.5–2.2× larger). Regime change: older studies understate today's sensitivity. |
| B5 | FOMC reactions differ across coin types (currency, protocol, dApp) in GARCH spillover models. | Corbet, Larkin, Lucey, Meegan & Yarovaya (2020) | No | Minor. Shows heterogeneity, not a predictive signal. |
| B6 | Daily-dummy study of FOMC and macro announcement effects on BTC. | Pyo & Lee (2020) | No | Daily data cannot separate the event from other news. Superseded by intraday work. |
| B7 | Monetary-policy shocks move BTC with **opposite signs** by central bank: an ECB tightening lowers BTC; a Fed tightening raised it in the sample, which the author attributes to EM demand for "global digital cash". | Karau (2021, Bundesbank DP 41/2021; journal version not confirmed) | No | A warning against hard-coded "hawkish = BTC down" rules. The sign was unstable in-sample. |
| B8 | Regulatory news about *legal status*, securities treatment, AML/CFT and links to regulated finance moves crypto prices. General warnings do not. | Auer & Claessens (2018, BIS Quarterly Review) | No | Useful category weights for regulatory events. Only "hard" legal-status news matters. |
| B9 | Most regulatory announcements (tax, securities, cyber, fraud) had **null** effects on price and volume. Outright bans were the exception. | Feinstein & Werbach (2021) | No | Most regulatory headlines are noise. A strong case for abstention. |
| B10 | One "common" signed-volume component explains about 80 % of BTC returns. Arbitrage gaps across exchanges and countries are large and recurrent. | Makarov & Schoar (2020) | No | Order flow drives price; news matters only through flow. |
| B11 | Spot-BTC ETP flows are driven *by* price: a 3.4 % price change corresponds to a 0.2 % net flow. | Oefele (2025) | No | **ETF flows follow price.** They are a confirmation or positioning variable, not a leading signal. |
| B12 | Net ETF flows "predict" BTC price **levels** (R² 95 %). Most BTC price changes occur outside ETF trading hours. | Mazur & Polyzos (2025) | No (levels regression; spurious-regression risk) | Do not read a levels R² as return predictability. |
| B13 | ETF flows correlate 0.54 with the *previous* 5-day return and 0.03 with the *next* 5-day return (694 days). *Industry*. | DWF Labs (2026, industry report, not peer reviewed) | Partly | Independent confirmation of B11. |
| B14 | Crypto futures carry (basis) can reach 60 % p.a. It is driven by trend-chasing small investors and scarce arbitrage capital, and predicts crash risk and future returns in the paper's tests. | Schmeling, Schrimpf & Todorov (2023, rev. 2025, BIS WP 1087) | Partly | Funding and basis is a **crowding / leverage-state** variable. Elevated carry flags fragility. |
| B15 | No-arbitrage theory for perpetual futures. Deviations from the funding-implied price are larger in crypto, co-move across coins and shrink as markets mature. A gap-based strategy had a high Sharpe ratio. | He, Manela, Ross & von Wachter (2022, rev. 2024, arXiv) | Partly (backtest) | Explains the funding mechanics. Returns are from basis arbitrage (market-neutral), not directional prediction. |
| B16 | Daily increases in exchange BTC reserves go with lower current and future returns and higher volatility (CryptoQuant data). | Hoang & Baur (2022) | Unclear (in-sample; OOS design not confirmed) | On-chain exchange flows may carry information, but data is proprietary and revised (exchange-address labelling changes). |
| B17 | Intraday on-chain net inflows: no predictive power for BTC returns except at a 4-hour horizon; consistent negative prediction of *volatility*. In- and out-of-sample tests. | arXiv 2411.06327 (2024, preprint; authors not recorded here) | Yes (preprint) | Again: the on-chain signal is stronger for volatility than direction. |
| B18 | Google-search attention is *driven by* past volatility and volume and does **not** predict them. | Urquhart (2018) | No | Attention is largely a consequence of price action. |
| B19 | Tweet volume predicts next-day BTC *volume and realised volatility*, not returns. | Shen, Urquhart & Wang (2019) | No (Granger) | Social attention is a volatility predictor. |
| B20 | Strong price ↔ search co-movement (Google, Wikipedia) with bidirectional causality in the 2011–2013 bubble. | Kristoufek (2013) | No | Historical. Feedback loops, not a forecast. |
| B21 | Tether issuance timed after downturns was followed by BTC price increases in 2017 (supply-side manipulation). | Griffin & Shams (2020) | No | Stablecoin flows can be a liquidity driver, but this was regime-specific. |
| B22 | BTC–S&P 500 daily correlation rose from 0.01 (2017–19) to 0.36 (2020–21). Spillovers rose. | Adrian, Iyer & Qureshi (2022, IMF blog); Iyer (2022, IMF GFS Note) | No | BTC now behaves partly as a risk asset, so equity and risk-appetite state belongs in the BTC model. |
| B23 | The Oct-2025 crash: about $19bn of leverage liquidated in roughly a day after a tariff headline, with OI −22 % in under 12 h and auto-deleveraging. *Industry*. | FTI Consulting (2025); CoinShares (2025) (industry) | No | Liquidation cascades amplify news, and their size depends on prior leverage (OI, funding). A state variable for **magnitude**, not direction. |

**What has out-of-sample evidence for Bitcoin?**
- **Momentum and attention:** the best evidence, but mostly in-sample and pre-2019.
- **Volatility predictors:** scheduled-event calendar, on-chain inflows, tweet volume, implied volatility. Robust.
- **Direction from macro surprises:** at intraday speed only (MINT Stage 5 replicated this, and the edge is gone by minute 1).
- **ETF flows, regulatory headlines and Google Trends:** none for direction. They are contemporaneous or follow price.
- **Funding, carry and open interest:** informative about crowding and tail risk. Published direct return predictability is weak or not out-of-sample tested.

---

## C. Gold

| # | Finding | Source (year) | OOS? | Relevance to MINT |
|---|---|---|---|---|
| C1 | Gold is an unreliable inflation hedge over practical horizons. A high real gold price predicts lower subsequent real returns (mean reversion). The "golden dilemma" is central-bank and EM demand versus valuation. | Erb & Harvey (2013) | No (long-horizon) | Valuation matters over years, not days. Central-bank demand was flagged as the swing factor in 2013, and that proved correct. |
| C2 | After the 1980 and 2011 real-price peaks, gold fell 33–67 % in real terms over 5 years. Correlations of gold with yields are "mixed depending on the period". | Erb, Harvey & Viskanta (2020) | No | Gold's macro links are unstable through time. |
| C3 | A no-arbitrage model: the gold price falls with real rates **mainly when rates are low** (a non-linear relationship, from an embedded "put" via jewellery and industrial demand). Most of gold's value is as an investment asset. | Jermann (2025, RFS; NBER WP 31386 in 2023) | No (calibrated model) | The real-yield sensitivity is state-dependent: weaker when real yields are high, as in 2023–26. That partly explains the "breakdown". |
| C4 | The gold–10y-TIPS correlation was 0.84 in 2005–21, about 0.03 in 2022–23 and about 0.07 from 2024. Central-bank buying above 1,000 t/yr for three years running, geopolitics and sanctions now dominate. *Industry*. | RBC Wealth Management (2025, industry); WGC Gold Demand Trends | No | The real-yield relationship is **regime-dependent and broke after 2022**. A static real-yield model would mis-predict gold since 2022. |
| C5 | Central-bank gold holdings have risen since the GFC. Buyers are exclusively EMs ("active diversifiers"). Drivers are safe-haven motives and **financial sanctions**, with multilateral sanctions having larger effects. | Arslanalp, Eichengreen & Simpson-Bell (2023) | No | Sanctions and geopolitical events affect gold through slow reserve reallocation (months to years), not same-day trading. |
| C6 | WGC central-bank demand is a Metals Focus *estimate* (IMF IFS + trade data + unreported residual). Q1-2026 was **revised from 244 t to 57 t**. | World Gold Council, Gold Demand Trends (2026) | n/a | Not point-in-time. Using today's revised series in a back-test is look-ahead bias. |
| C7 | Gold is a hedge against stocks on average and a safe haven in extreme stock declines, but the haven effect lasts only about **15 trading days**. It is not a haven for bonds. | Baur & Lucey (2010) | No | Safe-haven flows are short-lived and conditional on equity stress. |
| C8 | Gold is a hedge and haven for major European and US stock markets, but not for Australia, Canada, Japan or large EMs (1979–2009). | Baur & McDermott (2010) | No | Haven behaviour is not universal. It is specific to markets and regimes. |
| C9 | A news-based geopolitical risk (GPR) index. Higher GPR foreshadows lower investment and higher disaster probability. | Caldara & Iacoviello (2022) | No | A standard, free, daily (updated weekly) measure of geopolitical risk, usable as a *state* variable. |
| C10 | Precious metals hedge geopolitical **threats** more than geopolitical **acts**. Only gold and silver are consistent havens under extreme GPR. | Baur & Smales (2020) | No | Gold reacts to the *rising probability* of conflict, then often "sells the news" when the act happens. Event timing relative to escalation matters. |
| C11 | Unexpectedly *strong* US macro data lowers gold and silver and raises copper. Reactions are swift, largest at 08:30 releases (NFP, durable goods), and partly asymmetric (2002–2008 intraday). | Elder, Miao & Ramchander (2012) | No | Gold has a clean macro-surprise sign. Like BTC, it is priced in minutes (MINT Stage 5: gold −15 to −22 bp net after minute 1). |
| C12 | CPI, capacity utilisation, unemployment and GDP surprises moved gold futures in 1992–95 (15-minute data). | Christie-David, Chaudhry & Koch (2000) | No | Older confirmation. Later papers cite it inconsistently. |
| C13 | Gold and the dollar are typically negatively related. The relationship is currency-specific. | Pukthuanthong & Roll (2011) | No | The dollar belongs in the gold model as a *contemporaneous* control. It does not predict gold. |
| C14 | "Gibson's paradox" (prices and interest rates moving together) is explained through gold-standard mechanics, linking gold to real rates historically. | Barsky & Summers (1988) | No | The theoretical root of the gold/real-rate link. |
| C15 | The gold ETF flow–price relationship is mostly contemporaneous and reverse-causal (flows respond to price and yields). No peer-reviewed out-of-sample evidence that flows predict returns was found. *Industry / unverified academic*. | WGC monthly ETF commentary (industry); a Baur paper on gold ETFs seen only via secondary coverage (**unverified**) | No | Treat ETF flows as positioning and confirmation, not a lead. |
| C16 | COT speculative positioning in gold: the academic evidence on return prediction is **conflicting**. Positioning partly follows past returns. | White Rose working paper (unverified title); Boos & Grob (2023, J. Financial Markets; seen via summary) | No | COT is weekly, as of Tuesday and released Friday. Use it as a slow crowding gauge only, with correct release lags. |

**Gold model implications.**
- **Same-day event intelligence** (macro surprise sign) is real but priced within minutes.
- **Multi-week to multi-month drivers** (central-bank reallocation, sanctions, GPR regime, real-yield regime, ETF and COT positioning) are where a slow system could add value. They are slow, revised and regime-dependent, so they suit regime and volatility models, not 24-hour direction calls.

---

## D. LLMs for financial prediction

| # | Finding | Source (year) | OOS? | Relevance to MINT |
|---|---|---|---|---|
| D1 | GPT-4 headline scores predict the **initial** (non-tradable) stock reaction with about a 90 % portfolio-day hit rate, and predict the subsequent drift, mainly for small stocks and negative news. Returns decline as LLM adoption rises. The latest version uses post-cutoff headlines. | Lopez-Lira & Tang (2023, rev. Oct 2025, arXiv 2304.07619; journal status unconfirmed) | Yes (post-cutoff version) | LLMs read news well. The tradable part is the slow *drift* in less-attended assets and is shrinking. BTC and gold are heavily attended. |
| D2 | Two biases in GPT sentiment back-tests: look-ahead (memory of outcomes) and **"distraction"** (general knowledge about the firm). Anonymised headlines *outperformed* in-sample; distraction outweighed look-ahead. | Glasserman & Lin (2023, arXiv) | Yes (in-sample vs post-cutoff split) | Masking helps with distraction, but see D4. |
| D3 | Pretrained-model outputs leak future information (e.g. predicting 2020 risks from 2019 calls produced COVID mentions). Remedy: models trained only on pre-period, survivorship-free data. | Sarkar & Vafa (2024, NBER conference paper; ICML 2025 workshop) | n/a (bias tests) | Any MINT back-test that asks a modern LLM about 2019–2025 events is contaminated. |
| D4 | LLMs **memorise** exact pre-cutoff economic values, headlines, returns and call contents. Instructions to "ignore the future" fail, **and masking fails because models reconstruct entities and dates from context**. Post-cutoff: no recall. "Counterfactual skill is non-identified when the model has seen realised values." | Lopez-Lira, Tang & Zhu (2025, rev. Dec 2025, arXiv 2504.14765) | Yes (pre/post-cutoff contrast) | The strongest result for the Time Machine: **no LLM-generated historical forecast inside the training window is valid evidence of skill.** |
| D5 | Lookahead Propensity (LAP): a date-only recall query estimates whether the model "knows" the outcome. LLM forecast accuracy is amplified on high-LAP firm-dates, and the effect vanishes after the cutoff. | Gao, Jiang & Yan (2025, rev. Jun 2026, arXiv 2512.23847) | Yes | A cheap diagnostic MINT could run on its own historical AI calls. |
| D6 | Chronologically consistent models (ChronoBERT, ChronoGPT) trained only on text available at each cutoff (1999–2024) match BERT on NLP benchmarks. In return prediction from news, lookahead bias appears *modest*. | He, Lv, Manela & Wu (2025, arXiv 2502.21206); follow-up "Chronologically Consistent Generative AI" (2025, arXiv 2510.11677) | Yes | The cleanest route to a contamination-free Time Machine: point-in-time models, if usable for extraction. |
| D7 | NoLBERT: a timestamped DeBERTa model trained only on 1976–1995 text, for forecasting research. | Kakhbod & Li (2025, NeurIPS GenAI-in-Finance workshop) | n/a | Another point-in-time option, too old and small for crypto. |
| D8 | Survey of measurement and mitigation of lookahead bias in LLM finance research, including chronologically consistent training. | Engelberg, He, Lv, Manela, Mullins, Vulicevic & Wu (2026, arXiv 2612.05165; content seen only in abstract form) | n/a | Current best-practice reference. |
| D9 | Econometric framework: for **prediction**, require "no training leakage" between LLM training data and the evaluation sample. For **estimation** (LLM as measurement), pair LLM outputs with a small human-labelled validation sample, otherwise model or prompt choice can swing results dramatically. | Ludwig, Mullainathan & Rambachan (2025, NBER WP 33344) | n/a | Directly answers "extraction + statistical model vs direct LLM prediction": use the LLM as a **validated measurement device** feeding a transparent model, and audit a labelled subsample. |
| D10 | An LLM-derived Wall Street Journal good-news ratio predicts aggregate stock returns and macro variables. DeepSeek, BERT and dictionaries do not. Negative-news ratio has no power. | Chen, Tang, Zhou & Zhu (2025, arXiv 2502.10008) | Partly (much of the sample is pre-cutoff) | Aggregate-market text signals exist, but contamination risk is high (D4). |
| D11 | An LLM-enhanced momentum strategy (news-based filter on stock momentum) has higher Sharpe and Sortino than plain momentum, including a post-cutoff period, robust to 2 bp costs. | Anic, Barbon, Seiz & Zarattini (2025, arXiv 2510.26228 / SFI WP 25-94) | Yes (short post-cutoff window) | **The closest published analogue to the planned "news-filtered Momentum".** Cross-sectional equities with 2 bp costs, not single-asset BTC or gold with about 18 bp round-trip. |
| D12 | GPT-4 on anonymised financial statements beats median analysts at predicting earnings direction and matches a trained neural network. *Versions withdrawn/revised on arXiv.* | Kim, Muhn & Nikolaev (2024, arXiv 2407.17866) | Contested | LLM reasoning over structured numbers can work, but treat as unsettled. |
| D13 | LLM-scored conference-call capex expectations predict firm investment. Used as measurement, then standard regressions. | Jha, Qian, Weber & Yang (2024, NBER WP 32161) | Partly | A template for the "LLM extracts, econometrics predicts" design. |
| D14 | PaLM retrospective inflation forecasts beat the SPF in 2019–23. | Faria-e-Castro & Leibovici (2024, St Louis Fed Review) | **No: in-sample/contaminated by construction** | An example of a result D4 says cannot be read as skill. |
| D15 | A retrieval-augmented LLM forecasting system nears the human crowd (Brier) on questions published **after** model cutoff. Base LLMs alone were near chance. | Halawi, Zhang, Yueh-Han & Steinhardt (2024, NeurIPS) | Yes | Structure (retrieval + aggregation + calibration) is what makes LLM forecasts competitive, not the raw model. |
| D16 | A 12-LLM ensemble matched a 925-person human crowd on 31 questions. Averaging human and LLM forecasts beat either. | Schoenegger, Tuminauskaite, Park & Tetlock (2024, Science Advances) | Yes | Ensembling and combining with market or consensus priors improves calibration. |
| D17 | ForecastBench: questions with unknown answers at submission. Expert humans beat the best LLM (p < 0.01) in the reported version. | Karger et al. (2025, ICLR) | Yes | LLMs are not yet superhuman forecasters, even on clean data. |

**Does "LLM extraction → statistical model" beat "LLM predicts direction"?** No study found runs this exact horse race on BTC or gold. The evidence points to extraction as the better design:
- D9: valid inference needs measurement validated against labels.
- D13 and D11: the successful designs use the LLM as a feature generator inside a conventional model.
- D15 and D16: structure and aggregation, not the raw LLM opinion, deliver calibrated probabilities.
- MINT's own audit: the AI component was 53 % against a 53 % always-down baseline, and stated probability was non-monotonic.

**Mitigation menu for back-testing with LLMs, strongest first:**
1. **Evaluate only on events after the model's training cutoff.** For MINT this means accumulating forward data or using an older-cutoff model on newer data.
2. **Use chronologically consistent / point-in-time models** (D6, D7) for historical extraction.
3. **Extraction-only use with low-recall tasks:** for example "what category, which entity, scheduled or not, novel vs repeated?". Never ask "what happened next?". Run a LAP-style recall diagnostic (D5) on a sample.
4. **Entity and date masking.** Useful against distraction (D2) but insufficient against memorisation (D4).
5. **Freeze model snapshots** (pinned model ID and prompt hash) so live forward tests are reproducible.

---

## E. Methods

| # | Finding | Source (year) | OOS? | Relevance to MINT |
|---|---|---|---|---|
| E1 | **Volatility dependence creates sign (direction) predictability only when expected returns are non-zero.** It is hard to detect, and strongest at intermediate horizons, not daily or annual. | Christoffersen & Diebold (2006) | n/a (theory + evidence) | The formal reason direction is barely predictable while volatility is highly predictable. Direction skill at short horizons should be close to zero. |
| E2 | Standard volatility models forecast accurately once evaluated against a good realised-volatility proxy. | Andersen & Bollerslev (1998) | Yes | Magnitude forecasting is a mature, winnable problem. |
| E3 | HAR-RV: a simple daily/weekly/monthly realised-volatility regression reproduces long memory and forecasts well. | Corsi (2009) | Yes | The baseline any MINT magnitude model must beat. Add event-calendar dummies and event-risk features on top. |
| E4 | Volatility-managed portfolios have large in-sample alphas. | Moreira & Muir (2017) | Partly | Basis of MINT Stage 4. |
| E5 | Across 103 strategies, real-time volatility management does **not** systematically beat unmanaged portfolios out-of-sample (parameter instability). | Cederburg, O'Doherty, Wang & Yan (2020) | Yes | Why Stage 4 found mixed results. Keep expectations modest and test against exposure-matched benchmarks. |
| E6 | Proper scoring rules (Brier, log score, CRPS) characterised. They reward honest probabilities. | Gneiting & Raftery (2007) | n/a | Judge MINT probabilities with Brier or log score and CRPS for magnitudes, not hit rate. |
| E7 | Paradigm: maximise *sharpness subject to calibration*, assessed with probability integral transform (PIT) histograms and reliability diagrams. | Gneiting, Balabdaoui & Raftery (2007) | n/a | The target for MINT's probability engine. |
| E8 | The Brier score was introduced as a verification measure for probabilistic forecasts. | Brier (1950) | n/a | — |
| E9 | Diebold–Mariano test for equal predictive accuracy under general loss. | Diebold & Mariano (1995) | n/a | For comparing MINT against climatology or price-only baselines. |
| E10 | Pesaran–Timmermann non-parametric test of directional accuracy. | Pesaran & Timmermann (1992) | n/a | Correct test for "beats chance at direction" given base-rate imbalance (e.g. always-down). |
| E11 | White's Reality Check: a bootstrap test of whether the *best of many* models beats a benchmark after data snooping. | White (2000) | n/a | Required when MINT tests many configurations (Stage 3 tested 216 + 144). |
| E12 | Hansen's SPA test: a more powerful refinement of the Reality Check. | Hansen (2005) | n/a | As above. |
| E13 | Multiple testing in finance: new factors should clear t > 3.0. Most published findings are likely false. | Harvey, Liu & Zhu (2016) | n/a | Use t ≈ 3 or a false-discovery-rate correction for any new MINT signal. |
| E14 | Deflated Sharpe ratio: corrects for number of trials, skewness and kurtosis. | Bailey & López de Prado (2014) | n/a | Apply to any paper-trading Sharpe ratio. |
| E15 | Equity-premium predictors mostly fail out-of-sample and are unstable. | Welch & Goyal (2008) | Yes | Prior: published predictors usually fail out-of-sample. |
| E16 | Simple equal-weight forecast combinations often beat "optimal" weights and the ex-ante best single model. | Timmermann (2006) | Yes (survey) | Ensemble MINT's components with simple weights. Don't let a learned weighting overfit. |
| E17 | ML (trees, neural nets) improves cross-sectional return prediction through non-linear interactions. Dominant signals: momentum, liquidity, volatility. | Gu, Kelly & Xiu (2020) | Yes | Gains come from thousands of assets. For two assets with a few hundred events, ML overfits. Prefer parsimonious models. |
| E18 | Markov regime-switching models. | Hamilton (1989) | n/a | Formal tool for state-dependent sensitivities (A4, A5, C3, C4). |
| E19 | Local "analogue" (nearest-neighbour in state space) forecasting works for low-dimensional deterministic chaos. | Farmer & Sidorowich (1987) | Yes (in physics) | MINT's historical-event matching is an analogue method. It works only when the state is low-dimensional and the dynamics stationary, neither of which holds for markets. Analogue matching must be tested against climatology. MINT's library was self-reinforcing and down-biased. |
| E20 | Scheduled announcements generate most predictable intraday volatility (A29). Event-calendar volatility is forecastable even when direction is not (MINT Stage 3: an oracle earns 42 bp per 60 min; all direction sources were negative). | Ederington & Lee (1993); MINT Stage 3 | — | Recommend volatility and event-risk forecasting as MINT's primary quantitative target. |

**Method recommendations, in order of evidential support:**
1. **Probabilistic volatility and magnitude forecasting** around events. Use HAR-RV plus event and state features, scored with CRPS or log score. Best supported.
2. **Event studies with a measured expectation term** (Kalshi, Polymarket, fed-funds futures), surprise-scaled, with state-dependent sensitivities (regime interactions, Hamilton-style switching). Use these for *explanation*, labelling and risk, not for latency trading.
3. **Simple Bayesian updating** of base rates per event category (e.g. beta-binomial for "large move within 4 h"), so probabilities start at climatology and move only with evidence. This makes abstention natural (posterior close to prior → abstain).
4. **Ensembles** with simple weights (E16), including the market-implied forecast as one member (D16).
5. **Supervised ML and kNN analogues:** last. Sample sizes (hundreds of events, two assets) are too small. Use only with strict walk-forward validation, the Reality Check or SPA, and t > 3.

---

## F. Honest bottom line: what is achievable for a non-HFT system that detects news minutes to hours late

**Not realistically achievable**
- **Directional trading on scheduled macro surprises.**
  - Literature: prices adjust in under a minute (A2, A13, A14); about 40 % happens before release (A12).
  - MINT: Stage 5 found negative net returns even with 1-minute entry.
- **Directional trading on broadcast headlines detected minutes to hours late.**
  - Literature: priced within seconds to a minute (A14).
  - MINT: Stage 2 found 13 % of the 24 h move already done at detection, and abnormal movement of 0.81× after detection.
- **A general "good news → up" mapping.** The sign depends on surprise versus expectation (A6, A7), regime (A4, A5) and staleness (A20). For BTC, sign instability is documented (B7).
- **LLM back-tests inside the model's training window as evidence of skill** (D4, D5).
- **High hit rates.** E1 implies short-horizon direction skill should be near zero. Any MINT claim above about 55 % on a balanced, drift-adjusted benchmark should be presumed to be leakage or noise until it is replicated forward.

**Realistically achievable, ranked by evidence strength**
1. **Event-risk and volatility forecasting** (E1–E3, A29, B3, B4, B17, B19, MINT Stage 3).
   - Predict *when* and *how big*: realised-volatility distribution and probability of a move greater than X % in the next N hours.
   - Inputs: the scheduled calendar, prediction-market uncertainty, leverage state (OI, funding, basis) and news intensity and clarity (A32).
   - Uses: sizing, stop placement, no-entry windows, and the "is the remaining move worth the cost?" test.
2. **Slow regime and state models** that set the *sensitivity and sign* of reactions (A4, A5, C3, C4, B22).
   - Examples: real-yield level and regime, dollar trend, GPR regime, equity-risk regime and BTC–equity correlation, crowding (funding, basis, COT).
   - These change on a horizon of weeks, which a slow system can track.
3. **Expectation-aware event labelling** using Kalshi and Polymarket (A16–A19).
   - Turns MINT's event library from "headline → move" into "surprise → move | state".
   - Even if not tradable, this fixes the self-reinforcing, down-biased library and makes historical matching meaningful.
4. **Multi-day drift after under-attended or continuous news** (A22–A25, A27, D11).
   - Plausible but unproven for BTC and gold, which are the *most*-attended assets.
   - This is the right home for a news-filtered Momentum experiment: a filter on an existing trend strategy, judged against exposure-matched momentum with realistic (about 18 bp) costs, pre-registered.
5. **Stale-news and no-news reversal** (A20, A22): fading large moves that lack a novel cause. Equity evidence only, so it needs a clean BTC test.
6. **Abstention.** Calibrated "no forecast" when the posterior is close to the base rate, when the event is stale or already moved, or when the remaining expected move is below cost. This is the most reliably valuable behaviour change, because MINT's current errors are confident forecasts with no skill.

**Challenge to the brief.** "Intelligence as the competitive advantage" is achievable only if intelligence is redefined:
- **From:** predicting direction from headlines.
- **To:** measuring surprise, state and risk better than a price-only model, and knowing when not to act.

The literature gives no example of a slow, two-asset system earning net directional returns from public news. It gives many examples of better risk forecasts from the same information.

---

## Full verified references

All checked by web search on 2026-12-21. "WP" = working paper (not peer reviewed). Items flagged *unverified* had a detail (title, venue or content) that could not be confirmed.

**A. News impact and event studies**
- Andersen, T.G., Bollerslev, T., Diebold, F.X., Vega, C. (2003). Micro effects of macro announcements: Real-time price discovery in foreign exchange. *American Economic Review* 93(1), 38–62.
- Andersen, T.G., Bollerslev, T., Diebold, F.X., Vega, C. (2007). Real-time price discovery in global stock, bond and foreign exchange markets. *Journal of International Economics* 73(2), 251–277.
- Baker, S.R., Bloom, N., Davis, S.J., Sammon, M. (2021, rev. 2025). What triggers stock market jumps? NBER WP 28687.
- Balduzzi, P., Elton, E.J., Green, T.C. (2001). Economic news and bond prices: Evidence from the U.S. Treasury market. *Journal of Financial and Quantitative Analysis* 36(4), 523–543.
- Bauer, M.D., Swanson, E.T. (2023). An alternative explanation for the "Fed information effect". *American Economic Review* 113(3), 664–700.
- Bernard, V.L., Thomas, J.K. (1989). Post-earnings-announcement drift: Delayed price response or risk premium? *Journal of Accounting Research* 27 (Supplement), 1–36. (Background on drift; not used in tables.)
- Bollerslev, T., Li, J., Xue, Y. (2018). Volume, volatility, and public news announcements. *Review of Economic Studies* 85(4), 2005–2041.
- Boyd, J.H., Hu, J., Jagannathan, R. (2005). The stock market's reaction to unemployment news: Why bad news is usually good for stocks. *Journal of Finance* 60(2), 649–672.
- Brooks, J., Katz, M., Lustig, H. (2018). Post-FOMC announcement drift in U.S. bond markets. NBER WP 25127.
- Busse, J.A., Green, T.C. (2002). Market efficiency in real time. *Journal of Financial Economics* 65(3), 415–437.
- Chan, W.S. (2003). Stock price reaction to news and no-news: Drift and reversal after headlines. *Journal of Financial Economics* 70(2), 223–260.
- Chordia, T., Green, T.C., Kottimukkalur, B. (2018). Rent seeking by low-latency traders: Evidence from trading on macroeconomic announcements. *Review of Financial Studies* 31(12), 4650–4687.
- Cutler, D.M., Poterba, J.M., Summers, L.H. (1989). What moves stock prices? *Journal of Portfolio Management* 15(3), 4–12.
- Da, Z., Gurun, U.G., Warachka, M. (2014). Frog in the pan: Continuous information and momentum. *Review of Financial Studies* 27(7), 2171–2218.
- Diercks, A.M., Katz, J.D., Wright, J.H. (2026). Kalshi and the rise of macro markets. Federal Reserve FEDS 2026-010; NBER WP 34702.
- Ederington, L.H., Lee, J.H. (1993). How markets process information: News releases and volatility. *Journal of Finance* 48(4), 1161–1191.
- Gilbert, T., Scotti, C., Strasser, G., Vega, C. (2017). Is the intrinsic value of a macroeconomic news announcement related to its asset price impact? *Journal of Monetary Economics* 92, 78–95.
- Gürkaynak, R.S., Sack, B., Swanson, E.T. (2005). Do actions speak louder than words? The response of asset prices to monetary policy actions and statements. *International Journal of Central Banking* 1(1), 55–93.
- Hirshleifer, D., Lim, S.S., Teoh, S.H. (2009). Driven to distraction: Extraneous events and underreaction to earnings news. *Journal of Finance* 64(5), 2289–2325.
- Jiang, H., Li, S.Z., Wang, H. (2021). Pervasive underreaction: Evidence from high-frequency data. *Journal of Financial Economics* 141(2), 573–599.
- Kerssenfischer, M., Schmeling, M. (2024). What moves markets? *Journal of Monetary Economics* 145, 103560.
- Kurov, A., Sancetta, A., Strasser, G., Wolfe, M.H. (2019). Price drift before U.S. macroeconomic news: Private information about public announcements? *Journal of Financial and Quantitative Analysis* 54(1), 449–479.
- Kurov, A., Wolfe, M.H., Gilbert, T. (2021). The disappearing pre-FOMC announcement drift. *Finance Research Letters* 40, 101781.
- Kuttner, K.N. (2001). Monetary policy surprises and interest rates: Evidence from the Fed funds futures market. *Journal of Monetary Economics* 47(3), 523–544.
- Lucca, D.O., Moench, E. (2015). The pre-FOMC announcement drift. *Journal of Finance* 70(1), 329–371.
- MacKinlay, A.C. (1997). Event studies in economics and finance. *Journal of Economic Literature* 35(1), 13–39.
- Moskowitz, T.J., Ooi, Y.H., Pedersen, L.H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250.
- Nakamura, E., Steinsson, J. (2018). High-frequency identification of monetary non-neutrality: The information effect. *Quarterly Journal of Economics* 133(3), 1283–1330.
- Savor, P., Wilson, M. (2013). How much do investors care about macroeconomic risk? Evidence from scheduled economic announcements. *Journal of Financial and Quantitative Analysis* 48(2), 343–375.
- Snowberg, E., Wolfers, J., Zitzewitz, E. (2011). How prediction markets can save event studies. NBER WP 16949.
- Swanson, E.T., Wang, R., Wu, Y. (2026). The effects of monetary policy on macroeconomic expectations: High-frequency evidence from prediction markets. NBER WP 35968.
- Tetlock, P.C. (2007). Giving content to investor sentiment: The role of media in the stock market. *Journal of Finance* 62(3), 1139–1168.
- Tetlock, P.C. (2011). All the news that's fit to reprint: Do investors react to stale information? *Review of Financial Studies* 24(5), 1481–1512.
- Wolfers, J., Zitzewitz, E. (2004). Prediction markets. *Journal of Economic Perspectives* 18(2), 107–126.

**B. Bitcoin**
- Adrian, T., Iyer, T., Qureshi, M.S. (2022). Crypto prices move more in sync with stocks, posing new risks. IMF Blog, 11 Jan 2022.
- Auer, R., Claessens, S. (2018). Regulating cryptocurrencies: Assessing market reactions. *BIS Quarterly Review*, September, 51–65.
- Ben Omrane, W., Dabbou, H., Saadi, S., Savaser, T., Sebai, S. (2025). Exploring volatility reactions in cryptocurrency markets using intraday macroeconomic news analysis. *International Review of Economics & Finance* 103.
- Benigno, G., Rosa, C. (2023). The Bitcoin–macro disconnect. Federal Reserve Bank of New York Staff Report 1052.
- Corbet, S., Larkin, C., Lucey, B., Meegan, A., Yarovaya, L. (2020). Cryptocurrency reaction to FOMC announcements: Evidence of heterogeneity based on blockchain stack position. *Journal of Financial Stability* 46, 100706.
- Feinstein, B.D., Werbach, K. (2021). The impact of cryptocurrency regulation on trading markets. *Journal of Financial Regulation* 7(1), 48–99.
- Griffin, J.M., Shams, A. (2020). Is Bitcoin really untethered? *Journal of Finance* 75(4), 1913–1964.
- He, S., Manela, A., Ross, O., von Wachter, V. (2022, rev. 2024). Fundamentals of perpetual futures. arXiv 2212.06888.
- Hoang, L.T., Baur, D.G. (2022). Loaded for bear: Bitcoin private wallets, exchange reserves and prices. *Journal of Banking & Finance* 144, 106622.
- Iyer, T. (2022). Cryptic connections: Spillovers between crypto and equity markets. IMF Global Financial Stability Note 2022/01.
- Karau, S. (2021). Monetary policy and Bitcoin. Deutsche Bundesbank Discussion Paper 41/2021. (A *Journal of International Money and Finance* 2023 listing exists, but authorship could not be confirmed: *unverified*.)
- Kristoufek, L. (2013). BitCoin meets Google Trends and Wikipedia: Quantifying the relationship between phenomena of the Internet era. *Scientific Reports* 3, 3415.
- Kroner, T.N., Mohammed, I.S., Vega, C. (2026). Federal Reserve Board working paper on crypto pricing of economic news. *Title and venue unverified*: seen only via a secondary summary.
- Liu, Y., Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *Review of Financial Studies* 34(6), 2689–2727.
- Makarov, I., Schoar, A. (2020). Trading and arbitrage in cryptocurrency markets. *Journal of Financial Economics* 135(2), 293–319.
- Mazur, M., Polyzos, E. (2025). Spot Bitcoin ETFs: The effect of fund flows on Bitcoin price formation. *Journal of Alternative Investments* 27(4), 110–123.
- Oefele, N. (2025). One year of bitcoin spot ETPs: A brief market and fund flow analysis. *Economics Letters* 250, 112304.
- Pyo, S., Lee, J. (2020). Do FOMC and macroeconomic announcements affect Bitcoin prices? *Finance Research Letters* 37, 101386.
- Schmeling, M., Schrimpf, A., Todorov, K. (2023, rev. 2025). Crypto carry. BIS Working Paper 1087.
- Shen, D., Urquhart, A., Wang, P. (2019). Does Twitter predict Bitcoin? *Economics Letters* 174, 118–122.
- Urquhart, A. (2018). What causes the attention of Bitcoin? *Economics Letters* 166, 40–44.
- *Industry, not peer reviewed:* DWF Labs (2026) ETF flow study (reported by Cointelegraph); FTI Consulting (2025) "The crypto crash of October 2025: When leverage met liquidity"; CoinShares (2025) "Billions in liquidations: what happened?".
- *Preprint, authors not recorded:* "Return and volatility forecasting using on-chain flows in cryptocurrency markets", arXiv 2411.06327 (2024).

**C. Gold**
- Arslanalp, S., Eichengreen, B., Simpson-Bell, C. (2023). Gold as international reserves: A barbarous relic no more? *Journal of International Economics* 145, 103822 (IMF WP 23/14).
- Barsky, R.B., Summers, L.H. (1988). Gibson's paradox and the gold standard. *Journal of Political Economy* 96(3), 528–550.
- Baur, D.G., Lucey, B.M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *Financial Review* 45(2), 217–229.
- Baur, D.G., McDermott, T.K. (2010). Is gold a safe haven? International evidence. *Journal of Banking & Finance* 34(8), 1886–1898.
- Baur, D.G., Smales, L.A. (2020). Hedging geopolitical risk with precious metals. *Journal of Banking & Finance* 117, 105823.
- Caldara, D., Iacoviello, M. (2022). Measuring geopolitical risk. *American Economic Review* 112(4), 1194–1225.
- Christie-David, R., Chaudhry, M., Koch, T.W. (2000). Do macroeconomics news releases affect gold and silver prices? *Journal of Economics and Business* 52(5), 405–421.
- Elder, J., Miao, H., Ramchander, S. (2012). Impact of macroeconomic news on metal futures. *Journal of Banking & Finance* 36(1), 51–65.
- Erb, C.B., Harvey, C.R. (2013). The golden dilemma. *Financial Analysts Journal* 69(4), 10–42.
- Erb, C.B., Harvey, C.R., Viskanta, T.E. (2020). Gold, the golden constant, and déjà vu. *Financial Analysts Journal* 76(4), 134–142.
- Jermann, U. (2025). Gold's value as an investment. *Review of Financial Studies* 38(2), 422–456 (NBER WP 31386, 2023).
- Pukthuanthong, K., Roll, R. (2011). Gold and the dollar (and the euro, pound, and yen). *Journal of Banking & Finance* 35(8), 2070–2083.
- *Industry / data documentation:* World Gold Council, Gold Demand Trends (quarterly; Q1–Q3 2026 central-bank chapters); RBC Wealth Management (2025) "Gold's regime change?".
- *Unverified:* Boos, D., Grob, L. (2023), *Journal of Financial Markets*, COT positioning and past returns (seen via summary only); White Rose Research Online working paper on COT speculation in gold (title not confirmed).

**D. LLMs**
- Anic, N., Barbon, A., Seiz, R., Zarattini, C. (2025). ChatGPT in systematic investing: Enhancing risk-adjusted returns with LLMs. arXiv 2510.26228; Swiss Finance Institute RP 25-94.
- Chen, J., Tang, G., Zhou, G., Zhu, W. (2025). ChatGPT and DeepSeek: Can they predict the stock market and macroeconomy? arXiv 2502.10008.
- Engelberg, J., He, S., Lv, L., Manela, A., Mullins, W., Vulicevic, L., Wu, J. (2026). Lookahead bias in large language models: Measurement and mitigation. arXiv 2612.05165.
- Faria-e-Castro, M., Leibovici, F. (2024). Artificial intelligence and inflation forecasts. *Federal Reserve Bank of St. Louis Review* 106(12).
- Gao, Z., Jiang, W., Yan, Y. (2025, rev. 2026). Detecting lookahead bias in LLM forecasts (first circulated as "A test of lookahead bias in LLM forecasts"). arXiv 2512.23847.
- Glasserman, P., Lin, C. (2023). Assessing look-ahead bias in stock return predictions generated by GPT sentiment analysis. arXiv 2309.17322.
- Halawi, D., Zhang, F., Yueh-Han, C., Steinhardt, J. (2024). Approaching human-level forecasting with language models. NeurIPS 2024 (arXiv 2402.18563).
- He, S., Lv, L., Manela, A., Wu, J. (2025). Chronologically consistent large language models. arXiv 2502.21206. Follow-up: Chronologically consistent generative AI, arXiv 2510.11677.
- Jha, M., Qian, J., Weber, M., Yang, B. (2024). ChatGPT and corporate policies. NBER WP 32161.
- Kakhbod, A., Li, P. (2025). NoLBERT: A no lookahead(back) foundational language model. arXiv 2509.01110; NeurIPS 2025 workshop.
- Karger, E., et al. (2025). ForecastBench: A dynamic benchmark of AI forecasting capabilities. ICLR 2025 (arXiv 2409.19839).
- Kim, A.G., Muhn, M., Nikolaev, V.V. (2024). Financial statement analysis with large language models. arXiv 2407.17866 (version history includes a withdrawal: treat as contested).
- Lopez-Lira, A., Tang, Y. (2023, rev. 2025). Can ChatGPT forecast stock price movements? Return predictability and large language models. arXiv 2304.07619.
- Lopez-Lira, A., Tang, Y., Zhu, M. (2025). The memorization problem: Can we trust LLMs' economic forecasts? arXiv 2504.14765.
- Ludwig, J., Mullainathan, S., Rambachan, A. (2025). Large language models: An applied econometric framework. NBER WP 33344 (arXiv 2412.07031).
- Sarkar, S.K., Vafa, K. (2024). Lookahead bias in pretrained language models. NBER conference paper / ICML 2025 workshop.
- Schoenegger, P., Tuminauskaite, I., Park, P.S., Tetlock, P.E. (2024). Wisdom of the silicon crowd: LLM ensemble prediction capabilities rival human crowd accuracy. *Science Advances* (doi 10.1126/sciadv.adp1528).

**E. Methods**
- Andersen, T.G., Bollerslev, T. (1998). Answering the skeptics: Yes, standard volatility models do provide accurate forecasts. *International Economic Review* 39(4), 885–905.
- Bailey, D.H., López de Prado, M. (2014). The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality. *Journal of Portfolio Management* 40(5), 94–107.
- Brier, G.W. (1950). Verification of forecasts expressed in terms of probability. *Monthly Weather Review* 78, 1–3.
- Cederburg, S., O'Doherty, M.S., Wang, F., Yan, X. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics* 138(1), 95–117.
- Christoffersen, P.F., Diebold, F.X. (2006). Financial asset returns, direction-of-change forecasting, and volatility dynamics. *Management Science* 52(8), 1273–1287.
- Corsi, F. (2009). A simple approximate long-memory model of realized volatility. *Journal of Financial Econometrics* 7(2), 174–196.
- Diebold, F.X., Mariano, R.S. (1995). Comparing predictive accuracy. *Journal of Business & Economic Statistics* 13(3), 253–263.
- Farmer, J.D., Sidorowich, J.J. (1987). Predicting chaotic time series. *Physical Review Letters* 59(8), 845–848.
- Gneiting, T., Balabdaoui, F., Raftery, A.E. (2007). Probabilistic forecasts, calibration and sharpness. *Journal of the Royal Statistical Society Series B* 69(2), 243–268.
- Gneiting, T., Raftery, A.E. (2007). Strictly proper scoring rules, prediction, and estimation. *Journal of the American Statistical Association* 102(477), 359–378.
- Gu, S., Kelly, B., Xiu, D. (2020). Empirical asset pricing via machine learning. *Review of Financial Studies* 33(5), 2223–2273.
- Hamilton, J.D. (1989). A new approach to the economic analysis of nonstationary time series and the business cycle. *Econometrica* 57(2), 357–384.
- Hansen, P.R. (2005). A test for superior predictive ability. *Journal of Business & Economic Statistics* 23(4), 365–380.
- Harvey, C.R., Liu, Y., Zhu, H. (2016). …and the cross-section of expected returns. *Review of Financial Studies* 29(1), 5–68.
- Moreira, A., Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644.
- Pesaran, M.H., Timmermann, A. (1992). A simple nonparametric test of predictive performance. *Journal of Business & Economic Statistics* 10(4), 561–565.
- Timmermann, A. (2006). Forecast combinations. In *Handbook of Economic Forecasting* Vol. 1, ch. 4, 135–196. Elsevier.
- Welch, I., Goyal, A. (2008). A comprehensive look at the empirical performance of equity premium prediction. *Review of Financial Studies* 21(4), 1455–1508.
- White, H. (2000). A reality check for data snooping. *Econometrica* 68(5), 1097–1126.

**Data documentation cited:** Dong, Z., Fan, X., Peng, Z. (2024). FNSPID: A comprehensive financial news dataset in time series. arXiv 2402.06698 (KDD venue unconfirmed).
