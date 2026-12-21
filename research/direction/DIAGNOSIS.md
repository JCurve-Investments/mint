# Why every earlier MINT direction model failed (diagnosis, 21 Dec 2026)

Scope: every direction attempt recorded in `research/project/MINT_ALL_CONTEXT.md`, `research/HANDOFF.md`
(entries 1–26), `research/intel/AUDIT.md`, Stages 1–6, the gold study, V2 Phase 1/2 and the FOMC causal pilot.
Holdout (2025-07-01 onward) not touched. This file is the written diagnosis requested before any new test.

## 1. What was tried

| # | Approach | Horizon | n (decisions / events) | Result |
|---|---|---|---|---|
| 1 | Headline keyword rules | 24 h | 309–319 live | 49.4% |
| 2 | Similar-event library votes | 24 h | 309 | 53–54% vs always-down 53–54%; trend echo |
| 3 | AI forced up/down call (no context) | 24 h | 319 | 54.6% vs always-down 54.3%, p 0.29; AUC 0.456 |
| 4 | Confidence threshold (C65) | 24 h | replay | gain not robust (probability not predictive) |
| 5 | Market-state models (Stage 1) | 6–24 h, 10 y daily gold | thousands | Brier skill BTC −0.005, gold +0.001; gold 53.2% vs always-up 53.7% |
| 6 | News + market (Stage 2) | 1–24 h | 370 events | Brier skill +0.024, n.s. |
| 7 | Speed-first, surprise proxy, reaction continuation (Stage 3) | 1–60 min | 0/144 configs | negative even at zero delay |
| 8 | Genuine surprise via Kalshi consensus (Stage 5) | 1–60 min | 184 releases | priced within ~1 min; −15 to −22 bp net |
| 9 | Gate study (fresh + above noise) | 24 h | 14 | +1.33% in-sample, Holm 0.27, walk-forward p 0.33 |
| 10 | Slow drift, surprise × positioning, run-up reversal, attention, tone (Stage 6) | 1–10 days | 16 tests | 0/16, Holm 1.00 |
| 11 | Unified ridge on forecast features (UB/UG) | 24 h | 307 | intercept says "no edge"; no split profitable |
| 12 | Self-learning vs frozen (Time Machine) | daily | 5.5 y | gain = higher exposure, CI incl. 0 |
| 13 | Gold momentum/MA/real yields/dollar/COT/calm-vol (gold study) | daily, 91-day signals | 2003–2025 | 0/13; 1-month momentum significantly negative |
| 14 | Shock classification, mechanism drivers, cross-market logistic (V2-P1 D1–D4) | 5 sessions | 768 gold / 328 BTC events | 0/9 |
| 15 | FOMC policy vs information shock (causal pilot) | 5 sessions | 36–47 events | gold 61.1% not confirmed; fails 2008–2014 |

The one directional rule that has survived (BTC 1-month momentum long-flat, alpha +19.8%/yr, CI [1.8, 37.1]) is a
documented risk premium, not MINT intelligence, and its *direction accuracy* has never been tested separately.

## 2. Root causes (ranked by how much of the failure they explain)

### 2.1 The inputs carried no direction information at the speed MINT used them (fundamental)
Public news on liquid assets is priced within about a minute (Stage 5: CPI surprise vs first-5-min BTC move
correlation −0.78, nothing after). MINT saw headlines 5 min to 5 h late (25% after 4.9 h). Stage 2: high-impact news
moved 1.38× expected in the first hour after publication but only 0.81× after MINT detected it. Stage 3 found news
direction negative even at zero latency. No model, prompt or threshold can recover information that is not in
the input. This explains attempts 1–4, 6–9 and 11.

### 2.2 Explanation was mistaken for prediction (method)
Shock classification (V2-P1) and the FOMC pilot both *explain* the event-day move well (signs match mechanism
priors) and then predict nothing over the next 5 sessions. That is what efficient pricing implies: once a
mechanism is public and obvious, its effect is in the price on the day. Mechanisms can be predictive only when
the market is slow to act on them (positioning, flows, risk premia), not when they are obvious (attempts 10, 14, 15).

### 2.3 Accuracy was judged against the wrong yardstick, and the base rate moved (evaluation)
Daily up-frequency is 52.9% for BTC (2015–2025-06) and 52.7% for gold (2003–2025-06); week-on-week 53.8% and 57.4%.
A model that leans with the trend of a regime "earns" 55–60% without any skill. The live audit shows exactly this:
hit rate 74% → 55% → 43% by fortnight as the BTC regime turned, and BTC was called "up" 2 of 94 times. Earlier
tests compared accuracy with 50%, or with an always-down rule chosen after the fact. The right comparison is the
hit rate a caller with the **same up/down mix** would get on the **same days** (excess hit rate), plus Brier skill
against trailing climatology.

### 2.4 The tests were too small to detect a realistic edge, and small tests produced false leads (power)
Credible single-asset direction edges in the literature are 51–55% (Goyal–Welch: most predictors fail to beat
the historical mean out of sample; Campbell–Thompson: sign-restricted predictors beat it only modestly).
Sample size needed for 80% power, one-sided:

| True accuracy | n at α = 0.05 | n at α = 0.05/11 (Holm, 11 tests) |
|---|---|---|
| 52% | 3,862 | 7,437 |
| 53% | 1,715 | 3,304 |
| 55% | 616 | 1,188 |
| 58% | 239 | 462 |
| 61% | 126 | 243 |

95% half-width of an accuracy estimate: n 36 → ±16 pp, 94 → ±10, 319 → ±5.5, 768 → ±3.5. So the FOMC pilot (61.1%
on 36 events) could not distinguish 45% from 77%, the 319-forecast live audit could not detect a 53% edge, and
event studies with 5-session horizons (one decision per event) can never reach the n needed. Every small
"success" (gate study +1.33% on 14, C65, pilot 61.1%) was in the range noise produces routinely, and each was
followed by failure out of sample. Conversely, a genuine 53% edge would have been invisible in most of these tests.

### 2.5 Wrong horizon for the cost structure (solvable)
Break-even hit rate: 62–72% at 6 h, 56% BTC / 60% gold at 24 h; gold followers earned +0.07% gross vs 0.18% cost.
At daily decisions with slow signals (few position changes) the same cost is small relative to the move.

### 2.6 The forecaster was forced to call every time (design)
Every MINT forecast was up or down. Weak evidence produced the same call as strong evidence, and the stated
probability was library agreement, not calibration (non-monotonic, AUC 0.456). With no abstention, the few
informative moments (if any) are diluted by many coin flips, and the hit rate converges to the regime base rate.

### 2.7 Self-reference, leakage and forking paths (hygiene)
The event library was 73% MINT's own past events, including pre-news moves: a trend echo that reinforced the down
bias. The pit.py DST bug dated gold one day early (fixed in Phase 0; it flipped the pilot's gold result). Thresholds
and gates were revisited after seeing results (C65, gate study). Each of these inflates in-sample results and is
followed by out-of-sample collapse.

### 2.8 Asset mismatch (gold)
Trend rules assume persistence. Gold 2003–2025 shows **negative** 1-month momentum in both samples and the 91-day
real-yield and dollar signals failed. Gold's large moves are driven by slow, mostly unobservable demand (central
banks, Asian physical demand, ETF flows) that our free data do not capture. BTC behaves differently (momentum
works as a premium), so one shared model design for both assets was never appropriate.

## 3. What this rules out, and what is left

Ruled out (do not repeat without a methodological change): headline direction at any latency; surprise trading
after minute 1; mechanism or shock classes as post-event drift predictors; fitted combiners over unproven inputs;
threshold tuning; small-n event studies as evidence of direction skill; 91-day gold real-yield/dollar/COT/momentum.

What has *not* been tested, and is consistent with the diagnosis:
1. **Slow, non-obvious state variables** where the literature finds out-of-sample predictability because they
   reflect risk premia or limits to arbitrage, not public news: positioning/crowding in perpetual futures
   (Schmeling, Schrimpf & Todorov, BIS WP 1087: high crypto carry predicts crashes), the variance risk premium
   (DVOL vs realised), attention (Liu & Tsyvinski, RFS 2021) and cross-asset risk appetite.
2. **Daily evaluation of slow signals** (thousands of near-independent decisions instead of dozens of events), so
   realistic edges are detectable.
3. **Explicit abstention** with a rule fixed in advance, judged against a same-mix benchmark on the same days so
   abstention cannot "win" by skipping hard periods.
4. **Separate BTC and gold designs.**
5. **The AI news reader as a forward-only test.** Historical LLM back-tests inside the model's training window are
   barred (rule 5; Glasserman & Lin 2023 show look-ahead bias). gpt-oss-120b cannot run in this container, and the
   only post-cutoff headline archive MINT has is the live period, which lies in the locked holdout. So the reader
   can only be judged on fresh forward headlines (protocol in `PREREG.md` §6).

Honest prior: most of these will also fail. The literature effects are small, and 11 tests with Holm correction
need roughly 55%+ accuracy on 1,200+ decisions to pass. A pass here would be the first direction result in MINT's
history that survives a pre-registered, corrected test.
