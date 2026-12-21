# MINT Intelligence V2: final research report and proposed architecture

Prepared 21 Dec 2026. Research only. Nothing in the live system, the frozen trial, the forecasting engine or any portfolio was changed.
Sources:
- `research/intel/AUDIT.md`: 319 live forecasts, read line by line.
- `research/intel/LITERATURE.md`: verified academic evidence.
- `research/intel/DATA_SOURCES.md`: free and paid data, tested for reachability.
- `research/intel/stage6/`: pre-registered slow-reaction event study, 2017 to June 2025.
- Stages 1–5, the Time Machine study and the gold study (`research/HANDOFF.md`).

---

## 1. Bottom line

1. **MINT's current intelligence shows no measurable skill.**
   - At 24 h it is right 54.6% of the time. Always saying "down" scores 54.3%, and the same calls made at random times score 53.0% (p = 0.29).
   - Its probabilities are slightly worse than useless: Brier skill −0.066, AUC 0.456.
   - Its "size" and "timing" outputs are volatility restated (the formula forces size ≈ 1σ).
   - The cause is the design, not bad luck. The AI is forced to pick up or down. It gets no expectations, prices or market state. Its "memory" is 73% MINT's own headlines from the previous two weeks, so it echoes the recent trend.
2. **Across six independent studies, direction after news is not predictable at MINT's speed, from minutes to 10 days.** This has now been tested with:
   - genuine consensus surprises (Stage 5);
   - market-implied surprises (Stage 3);
   - reaction continuation (Stage 3);
   - slow drift, surprise × positioning, pre-event run-ups, news attention and tone (Stage 6, 16 pre-registered tests, all Holm p = 1.00);
   - context-aware historical matching (Stage 6 H8).

   All failed out of sample after costs. This matches the published evidence.
3. **What is predictable is *whether* and *how much* markets will move, not *which way*.**
   - Scheduled releases and big news reliably come with larger moves (1.5–2.2× at 08:30 ET; 1.64× in the first hour after high-impact news; BTC release days carry about 1.7× the variance a volatility model expects).
   - Volatility in general is very forecastable.
4. **Recommendation: redesign, not refinement.**
   - V2 should stop forcing directional calls on news and become an *event-risk and market-state intelligence*: it predicts when and how much, explains why, and knows when to stay out.
   - The AI's job changes from "predict the price" to "read the news into structured facts", which a statistical model then scores.
   - Direction is attempted only where a pre-registered test earns it (Momentum with a news filter is the one candidate worth testing).
   - Profit comes from *using* that intelligence to size, time and protect strategies that have their own edge (carry, trend), not from headlines alone.

This is not the answer you hoped for. "Make MINT predict event direction better" is, on all the evidence, the wrong target for a system that sees news minutes to hours late. Section 8 explains why I think the redefined target is still a real competitive advantage, and how we would know if I'm wrong.

---

## 2. The four questions: what can be predicted

| Question | Evidence | Predictable? | Can it make money? |
|---|---|---|---|
| **1. Will this event move the market?** | Audit: AI "high impact" news = 1.64× normal movement in the first hour after publication. Stage 3: 08:30 ET release minutes 1.5–2.2× larger. Stage 6 H5: BTC release days about 1.7× the variance a HAR volatility model forecasts. Literature: volatility is highly forecastable. | **Yes, partly.** The AI recognises important news. A calendar knows when the big days are. But the release-day term did *not* beat a good volatility model out of sample (p 0.28), so the extra value over a price-only model is still unproven. | **Indirectly.** Sizing, stops and "don't open a trade 30 minutes before CPI" (Stage 4: zero cost). Not a strategy by itself. |
| **2. Which direction?** | Audit p = 0.29. Stage 2: no direction source beats always-down. Stage 3: every source is negative at every latency, including zero delay. Stage 5: genuine surprise explains the *first minute* (corr up to −0.78), then nothing is left. Stage 6: 0 of 16 tests pass at 1–10 days. Literature: direction after public detection is near-unforecastable. | **No**, at MINT's speed and horizons, for both assets. | **No** on its own. The one open lead is *filtering* an existing trend strategy (news-filtered Momentum), which is a different test. |
| **3. How big, and for how long?** | MINT's size = 1σ by construction; its window does not predict the peak (Spearman −0.004). Stage 6 H8: context matching improved BTC magnitude error by 11% (p 0.15, not significant). Literature: magnitude and volatility are predictable from calendar, leverage and news intensity. | **Magnitude: plausibly, with a proper volatility model. Duration: no evidence.** | **Indirectly**, as in question 1. Stop distances and position size scaled to the expected move. |
| **4. How much is left after MINT detects it?** | Median detection delay 0.67 h (p90 12 h). High-impact news: 1.64× in the first hour after publication, then **0.90×** after detection. Stage 2: 13% of the 24 h move is done at detection, and movement afterwards is 0.81× normal. Stage 5: surprise is priced within ~1 minute; even 1-minute entry loses after costs. | **We can predict it: close to nothing in direction after costs.** | **No.** Speed would need seconds and co-located execution. That is not realistic or affordable for MINT. |

**What this means for the design:** questions 1 and 3 are where intelligence can add value. Questions 2 and 4 are where MINT currently spends all its effort, and that is why it shows no skill.

---

## 3. Does richer context beat headline-only analysis?

**Short answer: not yet shown. In every test so far, context did not improve direction, and the data was too limited to rule out a small benefit.**

| Test | Context added | Result |
|---|---|---|
| Audit: MINT's market "lenses" (volume, buy/sell flow, COT) | Live context nudging the probability | When lenses agreed, forecasts were right **48%** of the time, slightly worse than without. The lens is effectively a 24 h momentum vote (it matches the prior 24 h move 79% of the time). |
| Stage 2: combined market + news model | Market state plus news features | Brier skill +0.024 (n 103, not significant). |
| Stage 6 H2: surprise × positioning (funding for BTC, COT for gold) | Expectations + crowding | BTC −0.3%, gold −1.9% vs the surprise-only model. |
| Stage 6 H8: context k-nearest-neighbour matching vs headline-category averages | Trend, volatility, positioning and surprise at the time of each past event | Direction: BTC −4%, gold −13% (worse). Magnitude: BTC **+11%** (p 0.15), gold −2%. |

**Honest reading.**
- Context does not rescue direction. Direction itself is not predictable, so no amount of context can fix it.
- The only hint of value is for **magnitude**, and that is the right place to look.
- Samples were small: 43–80 test events per asset. The test can rule out a large effect, not a small one.
- The context available for free history is thin. There is no options-implied volatility (Deribit is blocked), only one year of Kraken funding, and gold positioning is weekly.

So context is still in V2. Its job is to set **risk and sensitivity**, and it must earn its place by beating a price-only volatility model.

---

## 4. Current intelligence vs Intelligence V2

| Component | Current MINT | Evidence | V2 | Decision |
|---|---|---|---|---|
| News collection | Google News RSS on 22 sites; BTC queries are negative by construction ("ban", "hack", "collapse") | Structural down bias; Bitcoin "up" called 15 of 137 times | Balanced queries (adoption, approvals, flows as well as risks); GDELT volume as an attention measure | **Redesign** |
| Timestamps | RSS publication time (unverifiable) + MINT run time | Library outcomes are measured from publication, so they include moves MINT could never trade | Record publication, first-seen and "price move since publication" in σ units; score only from detection | **Redesign** |
| Relevance / classification | Headline keyword rules | 31% of forecasts are price-move reports, 13% are opinion; at least 6 of the 20 most confident calls were semantic misreads | AI reads the article into a structured record: event type, primary vs second-hand source, novelty, numbers, scheduled vs surprise. Price reports and opinion are dropped. | **Redesign** (AI kept, job changes) |
| Novelty / duplicates | Headline-word similarity 0.5 | 49% repeat a theme from the past week | Novelty score against the last 7–30 days; repeats can't create new signals | **Redesign** |
| Source reliability | One approved source is enough; social counts as proof | 59 of 205 alerts were social-only, against stated policy | Source weight by type (primary > wire > aggregator > social); social can only start a watch | **Redesign** |
| Historical event library | Shared headline words; 73% MINT's own recent events; starter set chosen with hindsight | It is a disguised recent-trend signal | Event-study table: event type × surprise × market state → distribution of *absolute* moves and volatility, measured from detection, point-in-time | **Remove the current library; replace** |
| Rules (headline → up/down) | Regex per factor, with "down" defaults | 49.4% accurate | None | **Remove** |
| AI prediction | Groq gpt-oss-120b, forced "You MUST choose up or down"; no prices, time or context | Sets the direction in 311 of 315 forecasts; no skill; fluent but circular explanations | AI **extracts and explains**. It does not predict price. Explanations quote the measured statistics. | **Redesign** |
| Direction output | Always up or down | p = 0.29 vs drift | "No directional view" by default. Direction only from a pre-registered model that has passed its test (none yet). | **Remove forced direction** |
| Magnitude / window | IQR of similar moves, window = f(σ) | ≈1σ by construction; window no better than chance | Volatility model (HAR / EWMA) + event-day and news-intensity terms, admitted only if they beat it out of sample | **Redesign** |
| Probability | Agreement among votes, clipped 0.2–0.9 | AUC 0.456; 70%+ calls right 58% | Calibrated probabilities of a move larger than X% in N hours (isotonic / Platt on the training window), with reliability shown publicly | **Redesign** |
| Market context | Lenses nudge probability; 24 h momentum in disguise | No value | Explicit state model: trend, volatility regime, funding/basis, COT, real yields, dollar, scheduled calendar. It drives *risk*, not direction. | **Redesign** |
| Abstention | None | Confident calls with no skill are the main damage | Built in: no view when the event is stale, already priced, a duplicate, or when the expected remaining move is below cost | **New** |
| Learning / feedback | Appends price moves to the library; never checks whether MINT was right | Self-reinforcing trend bias; 38 verdicts lost | Error-based learning on a fixed, versioned dataset. Changes proposed, tested out of sample, adopted only by rule (the Time Machine already does this). | **Redesign** |
| Evaluation / website accuracy | Re-judged on a rolling 30-day price file; compared with nothing | Flattering; the sample silently shrinks | Frozen verdicts at forecast time, shown against always-down, always-up and drift benchmarks | **Redesign** (display change needs your approval) |
| Alerts | "Strong" factors B1, B2, G1, G2 | BTC alerts structurally bearish | Alert = "risk event": expected volatility jump, with what it means for open positions | **Redesign** |
| What to keep as is | The detection pipeline's plumbing (scouts, scheduler, Supervisor, GitHub workflow), the AI provider integration, the paper engine, the Time Machine and point-in-time data store, the forward portfolios | Reliable; 0 failures in reliability checks | Reused by V2 | **Retain** |

---

## 5. Proposed Intelligence V2 architecture

```
News, calendar, social          Market data (Kraken, Yahoo, FRED, CFTC, Kalshi)
        |                                     |
 [1] Reader (AI)                      [3] Market-state model
  - event type, source tier,           - trend, volatility regime
    novelty, numbers, scheduled?       - funding / basis (BTC), COT, real yields, dollar (gold)
  - surprise vs consensus (Kalshi)     - calendar: next release, time to it
  - "already moved?" (σ since pub)             |
        |                                      |
        +---------------> [2] Event record <---+
                               |
                  [4] Risk forecaster (statistical)
                   - P(|move| > X% in N h), expected range
                   - volatility model + admitted event / news terms
                               |
                  [5] Decision layer
                   - abstain unless the remaining expected move is
                     worth the cost
                   - risk signals to strategies: size down, widen or
                     tighten stops, no new entries before releases
                   - direction ONLY from strategies with a passed test
                     (carry, trend, future news-filtered momentum)
                               |
                  [6] Explanation (AI): plain-English reason,
                      quoting the numbers from steps 2–4
```

Principles:
1. **The AI measures; statistics forecast.** The LLM turns text into numbers and words; a transparent model turns numbers into probabilities. This avoids the LLM memorisation problem, where back-tests inside its training window are invalid, and makes every component testable on history.
2. **Separate models for Bitcoin and gold.** They share the architecture, not the parameters. Gold state: real yields, dollar, COT, central-bank buying (slow and revised; first-release only), geopolitical risk. Bitcoin state: funding, basis, open interest, ETF flows (lagged at least one day), equity risk, regulation.
3. **Abstention is a feature.** "No clear effect expected" is a valid, scored output.
4. **Everything is point-in-time.** Each input carries the time it became known; the Time Machine store enforces it.
5. **Nothing is adopted without out-of-sample proof.** The same pre-registered gates as the paper experiments.

---

## 6. Ranked improvements

Ranked by demonstrated predictive value first, then contribution to profitability, cost and difficulty. Costs assume free data only. Nothing here buys data.

| Rank | Improvement | Demonstrated value | Profit contribution | Cost / difficulty | Test |
|---|---|---|---|---|---|
| 1 | **Stop forced direction; add abstention** | Strong (negative evidence): removes a confirmed zero-skill output | Avoids losses from confident wrong calls | Low / low | Forward: abstaining V2 vs current on fresh forecasts, scored against drift benchmarks |
| 2 | **Honest evaluation: frozen verdicts and benchmarks on the website** | Strong: current display flatters (59.1% vs always-down 59.4%) | None directly; stops us fooling ourselves | Low / low | Display change, needs your approval |
| 3 | **Volatility / event-risk forecaster** (HAR + calendar + news intensity) | Medium: release-day variance 1.7× is real; the added term not yet significant | Medium: better sizing and stops for carry and trend; no-entry windows (zero cost) | Low / medium | Walk-forward QLIKE vs HAR; then sizing in the Time Machine vs constant size |
| 4 | **AI as reader: structured event records, novelty, source tier, price-report filter** | Medium: fixes 31% non-events, 49% repeats, misreads (all measured) | Indirect: cleaner inputs for 3 and 6 | Medium (LLM cost about the same as now) / medium | Labelling accuracy on a hand-checked sample; then does the clean record improve rank 3? |
| 5 | **Market-state model per asset** (trend, vol regime, funding/basis, COT, real yields, dollar) | Medium for risk, none for direction (Stage 1, 6) | Medium via 3; regime filters already helped gold trend (Stage 4) | Low / medium | Walk-forward, exposure-matched |
| 6 | **News-filtered Momentum** (stay in a trend unless a novel, high-impact counter-event appears) | Untested; literature support only for under-attended assets | Potentially high if it works | Low / low | Pre-registered: filtered vs plain BTC 1m momentum, Time Machine dev, then forward paper |
| 7 | **Replace the event library with a surprise × state event-study table** | Weak so far (H8 magnitude +11%, not significant) | Low to medium | Medium / medium | Larger event calendar (Kalshi 2021+; more GDELT queries), same H8 test |
| 8 | **Expectation data (Kalshi consensus) in live records** | Strong as a measure (corr −0.78 with the first move); no tradable direction | Low directly; feeds 3, 4 and 7 | Low / low (already allowed) | Already validated in Stage 5 |
| 9 | **Faster detection** (direct primary feeds, more frequent polling) | Speed matters, but even 1-minute entry lost (Stage 5) | Low at achievable speeds | Medium / medium | Measure delay reduction; no direction test expected to pass |
| 10 | **Paid data** (options-implied volatility history, on-chain, consensus feeds) | Unknown | Unknown | $29–999/month; needs your approval | Only after free-data versions of 3 and 5 show value |

---

## 7. Roadmap

Every step is paper-only and runs alongside the existing system. Each phase ends with a gate; failing a gate means stop or redesign, not "tune until it passes".

**Phase 0: housekeeping (about 1 day).**
- Fix the point-in-time store date bug (section 9) and re-run the gold study and Time Machine gold. Needs your go-ahead, because it changes published Time Machine gold results.
- Finish the GDELT downloads when the rate limit clears, and run the two untested Stage 6 gold tests. No code changes are needed.

**Phase 1: build V2 offline (1–2 weeks).**
1. Event-record schema and the AI "reader" prompt (no direction question). Hand-check 200 headlines for labelling accuracy (target ≥ 90% on event type and novelty).
2. Risk forecaster per asset: HAR baseline + calendar + news intensity + state terms, each admitted only by walk-forward QLIKE improvement with Holm correction.
3. Abstention rule pre-registered: abstain when the expected remaining move is below the 0.18% round-trip cost × 2.
4. Explanation generator that quotes the measured numbers.

**Phase 2: historical training in the Time Machine (1–2 weeks, development period 2020 to June 2025 only).**
- Point-in-time replay of V2 risk signals applied to the existing trend and carry rules. Compare four versions:
  - plain strategy;
  - strategy + V2 risk sizing;
  - V2 with learning;
  - V2 frozen twin.
- Gate: risk-adjusted return (Sharpe, drawdown) better than the exposure-matched benchmark, with a block-bootstrap CI excluding zero. The learning version must beat its frozen twin.
- Limitation: we cannot replay the LLM reader on history without memorisation risk. History uses rule-based and GDELT features; the LLM's value is tested **forward only**.
- **Holdout (July 2025 onward) stays locked** until Phase 2 is finished, then is used once.

**Phase 3: forward paper testing (8–12 weeks minimum).**
- V2 runs alongside the current intelligence on the same live news. Both are scored on frozen verdicts against drift benchmarks. V2's risk scores are scored with QLIKE and calibration.
- Adds a V2-sized version of the BTC forward portfolios as a separate portfolio. The originals stay untouched.
- Gates set in advance: calibration slope 0.8–1.2; risk forecasts beat HAR on fresh data; sized portfolio's drawdown smaller at equal or better return.

**Phase 4: decision (your approval).** Adopt V2 as MINT's public intelligence only if Phase 3 passes. Otherwise keep it as research and report why.

Already running and unaffected: the frozen trial, challengers, Unified BTC/gold, the BTC forward Carry and Momentum portfolios, and the weekly evaluation (decision deadline 12 Feb).

---

## 8. Challenging assumptions: yours and mine

1. **"Better intelligence about events will produce profitable direction calls."** Six studies and the literature say no, at MINT's speed. The edge in news direction belongs to whoever reads it in milliseconds. *Intelligence* can still be MINT's advantage: knowing which moments are dangerous, how big the swing will be, and when nothing new has happened. That is what institutions pay risk desks for.
2. **"Richer context will fix it."** Not for direction. For magnitude, possibly; that is what we test next.
3. **"An LLM can reason its way to good forecasts."** Its back-tests are contaminated by memorisation, and forward it showed no skill. Use it to read, not to predict.
4. **"Learning from every trade makes it smarter."** Only if it learns from *errors* on a held-out basis. MINT's current learning made it worse, and the Time Machine learner's advantage was mostly higher market exposure.
5. **My own assumptions.**
   - All studies covered limited periods: Stage 6 tested only 43–80 events per asset. Our negative results rule out large effects, not small ones.
   - Free data lacks options-implied volatility, long funding history and genuine historical news timestamps.
   - Gold work had a date bug (section 9). It could only have *flattered* gold results, so the "nothing works" conclusion stands.
   - I may be wrong that slow multi-day drift is absent. Stage 6 had little power there. News-filtered Momentum is the cheapest way to find out.
6. **Profitability will most likely come from carry and trend, protected by V2.** Carry made +4.8% a year with a −1.2% drawdown in development (it is being forward-tested now). BTC 1-month momentum showed alpha of +20.5%/yr [+2.6, +37.9]. Gold has no strategy that passed yet.

---

## 9. Data gaps and decisions for you

1. **Date bug in the research price store (confirmed).**
   - Yahoo gold futures and dollar-index bars are labelled one day early during US daylight-saving time. In summer 2023–24 there are Sunday bars and no Friday bars.
   - A back-test therefore "knows" those prices about a day early: a look-ahead leak.
   - It affects `research/timemachine` (gold/DXY replay) and `research/gold`. The live paper engine (Kraken data) is not affected.
   - Stage 6 corrected it locally. I recommend fixing `pit.py` and re-running gold. That changes the published Time Machine gold results, so it needs your approval.
2. **Free data that is blocked by this environment's network allowlist.** These would materially help ranks 3 and 5:
   - Deribit (BTC implied volatility, DVOL);
   - Binance/Bybit (multi-year funding and open interest);
   - ALFRED (point-in-time macro);
   - GPR geopolitical index;
   - World Gold Council (ETF flows).

   All are free. Allowing them is an environment change I'd ask you to approve.
3. **GDELT.** Rate-limited during Stage 6. Only the "bitcoin" query was obtained, so the gold news-attention tests are pending. A re-run when the limit clears completes them.
4. **No paid data is recommended yet.** Prove the free versions first.

---

## 10. Previous failures (do not repeat without a methodological change)

| Idea | Where tested | Result |
|---|---|---|
| Headline rules → direction | Audit | 49.4% |
| Similar-headline library votes | Audit, forecast audit | 53%, trend echo |
| AI forced direction | Audit, Stage 2, 3 | No skill at any latency |
| Agreement-based probability | Audit | AUC 0.456 |
| Higher confidence threshold (C65) | Challengers | Replay gain likely spurious (probability not predictive) |
| Market-state direction model | Stage 1 | No model beats climatology |
| News + market direction | Stage 2 | Brier skill +0.024, not significant |
| Speed-first trading | Stage 3 | Negative even at zero delay |
| Market-implied surprise | Stage 3 | Test −41 bp |
| Reaction continuation | Stage 3 | 0 of 144 configurations pass |
| Event de-risking by trading | Stage 4 | Costs 24–45%/yr |
| Genuine surprise (Kalshi) after minute 1–5 | Stage 5 | −15 to −22 bp net |
| Slow drift, surprise × positioning, run-up reversal, attention, tone, context matching | Stage 6 | 0 of 16 pass (Holm 1.00) |
| Self-learning vs frozen | Time Machine | Gain = higher market exposure; CI includes 0 |
| Gold trend / momentum / regime variants | Gold study | 0 of 13 pass |

**Recommended next step (needs your go-ahead):** Phase 0, then Phase 1, built on the `chal` branch as research. Nothing goes live and nothing is merged without your approval.
