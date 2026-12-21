# MINT intelligence audit: how news becomes a forecast, and whether the forecasts carry information

21 Dec 2026. Research only. No existing file was changed; nothing here trades. Reproduce with
`python research/intel/audit.py` (about 20 s). It reads the newest live data from `origin/main` and writes `audit_scores.json`.

## Plain-English summary

- **Sample.** 319 live forecasts, 17 Nov to 21 Dec 2026 (137 Bitcoin, 182 gold): only 92 independent price episodes, 77% saying "down" (89% for Bitcoin).
- **Direction.** Right 54.6% of the time at 24 hours.
  - Always saying "down" scored 54.3% on the same forecasts.
  - MINT's own calls applied at random nearby times scored 53.0%.
  - A permutation test that keeps MINT's up/down mix gives p = 0.29.
  - No horizon or asset survives correction for multiple tests.
  - This is indistinguishable from riding the bear-market drift.
- **Probability.** Uninformative, and slightly the wrong way: Brier skill −0.066 against climatology, AUC 0.456. Forecasts stated at 70% or more were right 58% of the time, the same as forecasts below 50%.
- **Size and timing.** The size is one standard deviation of the window by construction, no better than naive volatility. The window does not predict the peak (Spearman −0.004).
- **Why.** The pipeline never sees what was expected, how surprising the news was, what was already priced in, or whether the news was new. In their place it uses:
  1. headline keyword rules that lean "down" by design;
  2. a "library" whose votes are 73% MINT's own events from the past two weeks, so it acts as a disguised recent-trend signal;
  3. an AI (Groq gpt-oss-120b in production) that is forced to choose up or down.
- **Two more problems.** A third of "events" are price-move reports or opinion; half repeat a theme from that week. The strongest news moves markets in the first hour after publication (1.64× normal), before MINT detects it (0.90× afterwards).
- **Fixes.** Eleven specific, testable defects are ranked in section 6.
- **Realistic targets.** Prior studies show direction after public detection is near-unforecastable intraday. Achievable: magnitude and volatility, abstention, slower daily or weekly context.

---

## 1. Data, definitions and limits

| Item | Definition used |
|---|---|
| Events | `data/seen_events.json` at `origin/main` 3ade9d6f9 (MINT run 21 Dec 03:46 UTC). 416 events in total. |
| Live forecast | A news event (not market-triggered) with an up or down prediction and a version-2 forecast made live. Excluded: 80 forecasts re-made after the event ("re-judged"), 10 abstentions, 7 market-triggered events. Result: **319**. |
| Prices | MINT's own hourly CoinGecko series (gold = PAX Gold), the same series MINT judges itself with. The saved file holds only 30 days, so the full series (10 Oct to 21 Dec, 1,803 hourly points per asset) was **rebuilt from 83 git snapshots** of `data/price_history_*.json`. |
| Forecast time t0 | `first_seen`, MINT's detection time. MINT's own judge uses the same start. The forecast was frozen a median 0.25 minutes later (max 2.7 minutes), so there is no hindsight. |
| Outcome | Log return from t0 to t0 + h, interpolated between hourly points. "Correct" = the sign matches the prediction; exact zeros are dropped. |
| MINT verdict | MINT's own `forecast.judge` (threshold, 2-hour hold, window), re-run on the rebuilt history. This repairs **38 verdicts that the live file had overwritten with `no_price`** (see defect 9). |
| Episodes | Forecasts for the same asset less than 6 hours apart count as one price move. Confidence intervals come from an episode-block bootstrap (4,000 resamples). |
| Tests | Exact binomial test; a circular-shift permutation within each asset (5,000 shifts, which keeps MINT's up/down mix and its clustering); a matched random-time baseline (MINT's call applied at 60 random times within ±3.5 days, excluding ±2 h); Holm correction across families. |

**Limits.**
- Hourly resolution cannot resolve minute-level reactions; those are covered by Stages 2, 3 and 5 using Kraken 1-minute data.
- The whole sample is 5 weeks in one regime: Bitcoin fell about 30% from mid-November, and the 7-day trend before Dec 5 was −32%.
- 92 episodes can rule out large edges only. Detecting a 5-point edge over 50% with 80% power needs about **780 independent episodes**, roughly 8–9 months of MINT's current output.
- PAXG is a gold proxy.

---

## 2. Pipeline map: where information is lost, misread or wrongly translated

| # | Stage | What the code actually does | Loss (L), misread (M) or wrong translation (T) |
|---|---|---|---|
| 1 | Collection (`btc_scout.py`, `gold_scout.py`, `social_watcher.py`, `common.py`) | Google News RSS, restricted to 22 approved sites (`common.py:129-147`, `when:1d` at `:113-115`). Plus SEC feeds, Fed/BLS calendars and 9 social accounts. Gold news was searched once a day until 17 Nov, then every run. | **M:** Bitcoin queries are negative by construction: B1 `ban OR crackdown OR lawsuit OR "SEC sues" OR illegal` (`factors.json:10`), B2 `hack OR collapse OR "halts withdrawals" OR bankruptcy` (`factors.json:59`). No query looks for approvals, adoption or treasury buying. **L:** calendar events carry dates only, with no actual value and no consensus (`gold_scout.py:61-74`). **L:** the gold weekly search accepts stories up to 7 days old (`gold_scout.py:24`). |
| 2 | Timestamps (`common.py:193-200`, `prices.py:200-210`) | `published` = the RSS `published_parsed` (unverifiable; it can be an update time). `first_seen` = MINT's run time. | **T:** library outcomes (`d1`) are measured from **publication** (`prices.py:200, 214-221`), not from detection. So what the library "learns" includes moves MINT could never have traded. Detection delay: median 0.67 h, p75 3.6 h, p90 12.2 h. Gold median 1.2 h, p90 16 h. |
| 3 | Relevance and classification (`supervisor.py:200-216`, `factors.json` keywords) | Keyword match on the headline (and the post text for social posts). Grouping by headline-word similarity (`supervisor.py:219-229`, threshold 0.5). | **M:** B1 keywords include `regulator`, `sec`, `court`, `restrict`, so any regulatory news goes into a factor whose default is "down". B2 includes `withdrawal`, `freeze`, `outage`. Examples from the cases: a Binance token-merge notice was filed as an exchange hack; a Binance Earn marketing post was filed as ETF flows; "South Korea ... potential **easing** of ICO ban" became a ban. **L:** no novelty test. 49% of forecasts repeat a theme from the past 7 days, and November ETF outflow totals became 5 separate events. **M:** 31% of forecast headlines are price-move reports ("Gold falls as firm dollar…") and 13% are opinion or forecasts. |
| 4 | Source reliability (`supervisor.py:383-400, 470-478`) | Binary: one approved source is enough, social posts included. | **L:** no weighting by source quality, by whether the source is the primary one, or by corroboration. **Inconsistency:** `social_watcher.py:18-20` says a social post "can only start a WATCH", but the Supervisor counts social as proven. **59 of 205 alerts are social-only.** |
| 5 | Historical matching (`library.py:184-210`) | Similarity = shared headline words + same factor (+0.25) + same rule polarity (+0.2). Top 6 matches. | **L:** no market context (trend, volatility, positioning), no event size (amounts are extracted at `supervisor.py:158` but never used), no surprise. **T:** 73% of similar-event votes (1,072 of 1,473) are **MINT's own events**, median **13 days** old. The library is therefore a memory of the recent price tape. The other 401 come from a 36-event starter library chosen with hindsight (Bitcoin mean d1 −5.4%, 69% down), measured from the prior close to the event-day close (`library.py:109-120`), so they include the reaction itself. |
| 6 | Rules (`predict.py`) | Headline regex to up/down per factor. | **M:** B1 falls back to "down" when nothing matches (`predict.py:63`). B2 is always "down" (`:70-71`). G4 falls back to "up" (`:106`). G3 reads "hot/strong/beats" from headline words with no consensus (`:97-102`), so a "rate cut" is "up" even when markets expected a bigger cut. Rule accuracy at 24 h: **49.4%** (n=178). |
| 7 | AI reasoning (`decision.py`) | Production provider = **Groq `openai/gpt-oss-120b`** (`decision.py:97-99`), not Claude. Three prompts (quoted below). | **L:** the analysis prompt (`:352-366`) gives the headline, sources, factor background and similar events with their 1-day moves. It gives **no** publication time, no price move since publication, no trend, volatility, consensus or positioning. **T:** both prediction prompts **force a choice**: "You MUST choose 'up' or 'down'" (`:267`), "Choose 'up' or 'down'" (`:306`). The AI sets the final direction in 311 of 315 forecasts (`:395-399`). |
| 8 | Direction (`library.py:213-247`, `decision.py:382-405`) | Votes: similar events weighted by score (d1 ≥ ±0.1%), plus the rule at weight 1.5. The AI may override unless at least 3 similar events, with no more than a third agreeing, point the other way (`decision.py:342-350`). | **T:** in a trending market every recent own event has the same sign, so library and AI both extrapolate the last fortnight ("In five recent cases … fell the next day"). Calls follow the prior 72 h trend 61% of the time. |
| 9 | Magnitude and duration (`forecast.py:99-123`) | Size = interquartile range of agreeing similar moves, capped at 1.5σ. Window = 24 h × (mid/σ)², or the median peak hour of the similar events. | **T:** the window formula makes mid ≈ **1.0 σ of the window by construction** (median measured: 0.999). The "size" is therefore a volatility restatement. Timing skill is about zero (section 3.5). |
| 10 | Probability (`forecast.py:131-140`) | Mean of the news score (agreeing + 1)/(all + 2) and ±0.25 per market lens, clipped to 0.2–0.9. | **T:** this is agreement, not calibration. Agreement is highest late in a trend, which is when reversals hurt, so the probability is **inversely** related to outcomes (AUC 0.456). |
| 11 | Market context (`market.py:162-184, 293-344`) | Volume lens = the sign of the 24 h price change when volume ≥ 1.25× normal. Buy/sell lens = taker share, order book and (for gold) COT. | **T:** context only nudges the probability. It never sets direction except for market-triggered events. The lens is a 24 h momentum vote (it matches the prior 24 h move 79% of the time). Lens agreement had no value: forecasts where the lenses agreed were right **48%** of the time. **L:** no funding, open interest, real yields, dollar trend, implied volatility, ETF flow numbers or expectations. |
| 12 | Decision and alerts (`decision.py:425-470`, `supervisor.py:470-517`) | Alerts only for "strong" factors: B1, B2, G1, G2. | **T:** Bitcoin's alertable factors (B1, B2) are both down-by-default, so Bitcoin alerts are structurally bearish (Bitcoin up calls: 15 of 137, of which 4 were right at 24 h). |
| 13 | Feedback and learning (`library.py:76-88`, `forecast.py:262-289`) | Every event with a known d1 is appended to the library. Nothing records whether MINT's prediction was right, and no weights change. | **T:** this "learning" adds price memory, not error correction, which produces a self-reinforcing trend bias (accuracy by ISO week: W47 67%, W48 54%, W49 61%, W50 47%, W51 48%). **L:** every run re-judges every event against a 30-day price file. Older verdicts become `no_price`: **38 of 319 already lost**, so the site's accuracy sample silently shrinks. |

### The prompts (key parts, verbatim)

- **Prediction for 'unclear' events** (`decision.py:263-268`): *"predict which way a news event is likely to move the price … over the next day, using what is generally known about how this kind of event has affected the price in the past … Use only the headline given. You MUST choose 'up' or 'down' - pick the more likely one even if it is close."*
- **Analysis, which sets the final direction in 92% of forecasts** (`decision.py:300-314`): *"Base your prediction mainly on the similar past events and the factor knowledge … Choose 'up' or 'down' for the likely 1-day direction."*
- **Alert decision** (`decision.py:57-84`): *"Never predict a price or a percentage"*, but it asks for `expected_direction` *"based on how this kind of event has affected it in the past"*.
  - It does get "price change between the first report and when MINT noticed it" (`:154-156`).
  - This is the only prompt that sees any prior price move, and its direction is used only when the prediction was "unclear".

What no prompt asks or provides:
- what was expected (consensus, market-implied probabilities);
- how surprising the news was;
- whether the information was already public;
- how far the price had already moved in the event's direction;
- the market regime;
- a probability, a magnitude, or a "no view" option.

`factor_knowledge.json` does say *"What matters most is the SURPRISE compared with what markets expected"* (G2), but no data about the surprise is ever supplied.

---

## 3. Empirical scoring of all 319 live forecasts

### 3.1 Direction vs drift-adjusted benchmarks

Accuracy, with 95% episode-bootstrap ranges where shown.

| Scope / horizon | n (episodes) | MINT | Always down | Always up | MINT's mix vs realised base rate | Matched random time | 24 h momentum | 7 d momentum | Permutation p | Binomial p vs 50% |
|---|---|---|---|---|---|---|---|---|---|---|
| All, 1 h | 318 (91) | 57.2% | 59.4% | 40.6% | 55.1% | 50.9% | 52.8% | 55.0% | 0.20 | 0.012 (Holm 0.17) |
| All, 4 h | 318 (91) | 51.9% | 54.7% | 45.3% | 52.6% | 51.2% | 48.7% | 49.1% | 0.68 | 0.54 |
| **All, 24 h** | 315 (89) | **54.6%** | **54.3%** | 45.7% | 52.3% | **53.0%** | 47.0% | 51.8% | **0.29** | 0.11 |
| All, 72 h | 298 (84) | 56.4% | 57.1% | 42.9% | 53.7% | 57.1% | 42.0% | 50.3% | 0.28 | 0.032 (Holm 0.41) |
| All, own window | 306 (88) | 55.2% | 57.5% | 42.5% | 53.9% | 53.2% | 44.4% | 50.7% | 0.42 | 0.076 |
| Bitcoin, 24 h | 135 (48) | 54.1% | 59.3% | 40.7% | 57.2% | 54.5% | 51.1% | 50.4% | 0.92 | 0.39 |
| Bitcoin, own window | 131 (47) | 55.0% | 60.3% | 39.7% | 58.0% | 54.9% | 45.0% | 48.1% | 0.91 | 0.29 |
| Gold, 1 h | 181 (42) | 58.6% | 59.7% | 40.3% | 53.5% | 50.9% | 53.0% | 55.2% | 0.076 | 0.026 (Holm 0.36) |
| Gold, 24 h | 180 (41) | 55.0% | 50.6% | 49.4% | 50.2% | 50.7% | 43.9% | 52.8% | 0.071 | 0.21 |
| Gold, own window | 175 (41) | 55.4% | 55.4% | 44.6% | 51.8% | 51.8% | 44.0% | 52.6% | 0.19 | 0.17 |

- **MINT minus always-down** (24 h, all): range [−7.0, +7.3] points.
- **MINT minus matched random time** (24 h, all): range [−5.6, +8.7] points.
- **Gold.** At 1 h MINT beats the matched random-time baseline [+1.7, +14.0], but it does not beat always-down (59.7%). That gold result is one of 15 horizon tests (Holm 0.36), and its circular-shift p is 0.08. It is a lead, not a finding (see 3.9).
- **Days when MINT said "up".** This is the only place MINT differs from always-down. It was right on 37 of 73 at 24 h (p = 1.0). Bitcoin: 4 of 15. Gold: 33 of 58 (p = 0.36).

### 3.2 MINT's own verdicts, re-judged on the full price history

| | Hit | Miss | Partial | No clear move | Site-style score (hit + partial)/decided | Strict hit/(hit + miss) | Opposite call, strict |
|---|---|---|---|---|---|---|---|
| All | 109 | 98 | 20 | 87 | 56.8% | **52.7%** (p = 0.49) | 47.3% |
| Bitcoin | 55 | 47 | 6 | 28 | — | 53.9% | 46.1% |
| Gold | 54 | 51 | 14 | 59 | — | 51.4% | 48.6% |

The touch-and-hold verdict can call a forecast a MISS even when the price ends the window the predicted way. Example: the IBIT outflow case, BTC-20261119-01, was down −2.9% at the window end but judged MISS.

### 3.3 Probability: Brier score and calibration

| Outcome definition | n | Brier | Brier, in-sample climatology | Brier skill vs climatology | Brier skill vs 0.5 | AUC (stated p vs outcome) |
|---|---|---|---|---|---|---|
| Direction right at own window | 306 | 0.264 | 0.247 | **−0.066** | −0.054 | **0.456** |
| Direction right at 24 h | 315 | 0.264 | 0.248 | −0.065 | −0.056 | 0.455 |
| MINT strict HIT | 314 | 0.278 | 0.227 | −0.225 | −0.111 | 0.498 |
| Bitcoin, own window | 131 | 0.263 | 0.248 | −0.063 | −0.052 | 0.476 |
| Gold, own window | 175 | 0.264 | 0.247 | −0.068 | −0.056 | 0.438 |

**Reliability** (direction right at the forecast's own window):

| Stated probability | n | Mean stated | Observed |
|---|---|---|---|
| under 50% ("lenses disagree") | 88 | 44% | **58%** |
| 50–55% | 62 | 52% | 66% |
| 55–60% | 56 | 57% | 46% |
| 60–65% | 48 | 62% | 44% |
| 65–70% | 19 | 67% | 58% |
| 70% and above | 33 | 73% | 58% |

The table is non-monotonic, and the lowest bucket outperforms the "confident" ones.

### 3.4 Magnitude

| | n | MINT mean abs. error | Naive vol forecast (σ·√(w/24)·√(2/π)) error | Ratio | Spearman, predicted vs realised \|move\| | Spearman, naive | Inside predicted range and right way |
|---|---|---|---|---|---|---|---|
| All | 306 | 2.02% | 2.02% | 0.997 | 0.46 | **0.50** | 17% |
| Bitcoin | 131 | 3.40% | 3.39% | 1.004 | 0.26 | 0.35 | 19% |
| Gold | 175 | 0.98% | 1.00% | 0.981 | 0.34 | 0.37 | 16% |

- Median predicted |mid| / σ of the window = 0.999: the size is a volatility restatement (`forecast.py:121`).
- Median predicted 1.71% vs median realised 1.15% at the window end: sizes are inflated.

### 3.5 Horizon and timing

| | Median window | Median hour of the most favourable move (≤120 h) | Spearman, window vs peak time | Mean abs. error: MINT window | Mean abs. error: constant median window | Share with peak after the window |
|---|---|---|---|---|---|---|
| All | 25.9 h | 45.4 h | −0.004 | 42.8 h | **35.6 h** | 63% |
| Bitcoin | 49.4 h | 50.5 h | −0.034 | 43.0 h | 33.4 h | 57% |
| Gold | 18.0 h | 42.2 h | −0.011 | 42.7 h | 37.0 h | 67% |

A constant window would be more accurate than MINT's event-specific windows.

### 3.6 Detection delay (publication → detection → forecast)

| | n | p25 | Median | p75 | p90 | Max |
|---|---|---|---|---|---|---|
| Publication → detection, all | 319 | 0.08 h | 0.67 h | 3.58 h | 12.2 h | 158 h |
| Bitcoin | 137 | 0.06 | 0.16 | 1.78 | 6.8 | 22 |
| Gold | 182 | 0.11 | 1.21 | 4.51 | 16.1 | 158 |
| News sources | 213 | 0.43 | 1.68 | 6.09 | 14.3 | 158 |
| Official sources | 17 | 0.10 | 0.18 | 2.03 | 64.6 | 140 |
| Social posts | 89 | 0.03 | 0.06 | 0.07 | 0.09 | 0.9 |
| Detection → frozen forecast | 319 | 0.23 min | 0.25 min | 0.27 min | 0.31 min | 2.7 min |

- **Accuracy by delay at 24 h:**

  | Delay | Accuracy | n | Always-down |
  |---|---|---|---|
  | under 1 h | 58.0% | 174 | 59.8% |
  | 1–4 h | 52.9% | 70 | 47.1% |
  | 4–12 h | 46.2% | 39 | 43.6% |
  | over 12 h | 50.0% | 32 | 53.1% |

- **Move before detection.** A median 8% of the |publication → detection + 24 h| move had happened before detection.
- **Pre-detection moves.** 74 forecasts came after a pre-detection move larger than 0.25σ:
  - MINT predicted **continuation** in 33 of them and was right 42%;
  - it predicted **reversal** in 41 of them and was right **71%** (Holm 0.035 within that table; post hoc, see 3.9).

### 3.7 Abstention and directional bias

- **Abstention.** 10 of 409 news events (2.4%), all gold. The AI cannot abstain.
- **Down calls vs what happened (24 h):**

  | | Down calls | Market actually rose |
  |---|---|---|
  | Bitcoin | 89% | 41% |
  | Gold | 68% | 49% |

- **Components at 24 h:**

  | Component | Accuracy | n | Down calls | Drift-matched | Always-down, same forecasts | p vs 50% |
  |---|---|---|---|---|---|---|
  | Factor rule | 49.4% | 178 | 78% | 52.5% | 54.5% | 0.94 |
  | Library vote alone | 57.6% | 283 | 72% | 52.1% | 54.8% | 0.012, not Holm-significant across the audit |
  | AI analysis | 55.2% | 315 | 77% | 52.3% | 54.3% | 0.071 |

  The AI agrees with the rule in 146 of 180 cases and sets the final direction in 311 of 315.

### 3.8 By category, source, method and other cuts

24 h accuracy; every Holm-adjusted p is 1.0 unless noted.

| Factor | n (episodes) | MINT | Best lazy guess | Drift-matched | Down calls |
|---|---|---|---|---|---|
| Gold G2 rates/Fed | 69 (30) | 58.0% | 55.1% | 53.3% | 83% |
| Bitcoin B2 hacks/collapses | 47 (29) | 57.4% | 59.6% | 58.4% | 94% |
| Gold G1 dollar | 46 (25) | 52.2% | 52.2% | 49.3% | 65% |
| Bitcoin B4 ETF flows | 44 (33) | 52.3% | **65.9%** | 60.1% | 82% |
| Bitcoin B1 bans/lawsuits | 44 (29) | 52.3% | 52.3% | 51.9% | 91% |
| Gold G3 US data | 27 (19) | **44.4%** | 51.9% | 49.4% | 67% |
| Gold G5 ETF flows | 22 (14) | 63.6% | 59.1% | 50.0% | 50% |
| Gold G4 central banks | 16 (12) | 56.2% | 56.2% | 48.4% | 38% |

- **Sources** (n ≥ 14), all Holm p = 1.0:
  - highest: CNBC 71% (n=14), Bloomberg 68% (25);
  - lowest: Reuters 36% (22), WGC 36% (14), Binance announcements 36% (14);
  - Kitco 55% (60); Whale Alert 59% (29), vs always-down 62%.
  - The sample cannot support source weighting.
- **Proof type:**

  | Proof | Accuracy | n | Always-down | Holm p |
  |---|---|---|---|---|
  | News | 56.9% | 211 | 55.0% | 0.16 |
  | Social | 51.7% | 87 | 50.6% | — |
  | Official | 41.2% | 17 | 64.7% | — |

- **State:**

  | State | Accuracy | n | Always-down |
  |---|---|---|---|
  | Alerted | 55.2% | 165 | 53.9% |
  | Context | 53.3% | 105 | 55.2% |
  | Rejected | 58.3% | 36 | — |

  Alerting adds no selection value.
- **Headline type:**

  | Type | Accuracy | n | Always-down |
  |---|---|---|---|
  | News fact | 54.5% | 178 | 56.2% |
  | Price-move report | 50.0% | 98 | 46.9% |
  | Opinion/forecast | 66.7% | 39 | 64.1% |

- **Novelty:** new themes 56.2% (n=162); repeats 52.9% (n=153).
- **AI confidence:**

  | Confidence | Accuracy | n | Always-down |
  |---|---|---|---|
  | Low | 47.5% | 120 | — |
  | Medium | 60.0% | 110 | 55.5% |
  | High | 57.6% | 85 | 62.4% |

- **Market lenses:**

  | Lenses | MINT accuracy | n | Episodes | Always-down | Drift-matched | Holm p |
  |---|---|---|---|---|---|---|
  | Agree with MINT | 48.3% | 120 | — | — | — | — |
  | Neutral | 46.6% | 116 | — | — | — | — |
  | Disagree with MINT | **74.7%** | 75 | 34 | 62.7% | 52.2% | 0.0001 |

  The lens alone is not better than drift: reversing it scores 61.3% vs always-down 58.3% on the same forecasts, range [−18, +23] points.

### 3.9 What is and is not distinguishable from chance

- **Not distinguishable, and the main result.** MINT's overall direction at every horizon, per asset, per factor, per source, per state, and in its probability, magnitude and timing.
- **Leads that are interesting but post hoc.** They were found among about 100 cuts, inside a single bear-market regime, and need a pre-registered test on new data:
  - **(a) Reversal.** MINT was right when it predicted against the pre-detection move (71%, n=41) or against the momentum lenses (75%, n=75). This is consistent with short-term reversal, which is a *price* effect, not news intelligence. Stage 1 (24 h reversal) and Stage 3 (0 of 144 reaction rules) did not find it over 2022–2026.
  - **(b) Gold.** At 1 h, MINT's calls beat the matched random-time baseline but not always-down.

### 3.10 Event selection quality (abnormal |move| = |move| / median |move| at matched random times)

| | n | First hour after publication | 24 h after detection [95% range] |
|---|---|---|---|
| All forecasts | 315 | 1.34 | 1.25 [0.98, 1.61] |
| AI impact "high" | 74 | **1.64** | **0.90** [0.66, 1.28] |
| AI impact "medium" | 90 | 1.33 | 1.14 [0.84, 1.71] |
| Alerted | 165 | 1.46 | 0.99 [0.83, 1.53] |
| Price-move reports | 98 | 1.39 | 1.09 [0.82, 1.57] |

The AI does recognise market-moving news, but that news has been absorbed by the time MINT acts (this replicates Stage 2).

### 3.11 Profitability vs forecasting

- **Following every call for 24 h:** +0.62% gross per forecast [+0.03, +1.26], or +0.44% after the 0.18% round-trip cost.
- **Always-down on the same forecasts:** +0.78% gross.
  - The positive figure is bear-market drift, not skill.
  - Forecasts overlap (319 forecasts vs 92 episodes), so this is not a tradable return series.
  - The independent trade audit (`research/trade_audit/`) already found that MINT's trades did no better than random entries.

---

## 4. Individual review: the 10 most confident correct and wrong forecasts

"Confident" = highest stated probability, then most agreeing similar events. Correct and wrong = MINT's own HIT/MISS verdict.

Columns:
- r_w = log return at MINT's window end.
- z = r_w / (σ·√(w/24)).
- 7 d = trend before detection.

Attribution rule: noise if |z| < 1; trend if the sign matches the prior 7-day trend; otherwise judged case by case.

### 4.1 Most confident correct

| ID | Headline (source, delay) | Call and evidence | What happened | Explained by |
|---|---|---|---|---|
| BTC-20261120-02 | DOJ helped freeze ~half of $6bn stolen in Binance hack (WSJ, 0.2 h) | Down, 79%. 5 of 5 similar: 2 recent MINT hack events, Bybit 2025 | 24 h −8.5%, r_w −1.2%, z −0.3; 7 d −10.2% | **Trend/noise.** The news is arguably *positive* (funds recovered), misread as a hack |
| BTC-20261124-02 | Bitcoin drops as November ETF outflows reach record $4.71bn (CoinDesk) | Down, 79%. 5 of 5, all MINT events from 12–18 Nov | r_w −3.2%, z −0.5; 7 d −7.4% | **Trend.** Price-move report plus a cumulative monthly statistic |
| BTC-20261124-03 | "Behind Binance Hack, a Reckoning Over Who Controls Crypto" (Bloomberg feature) | Down, 79%. 5 of 5 recent MINT events | HIT by touch, but r_w **+2.3%** | **Noise.** A feature about a 2-week-old hack: no new information |
| BTC-20261119-03 | Binance completes Velodrome→Aerodrome token merge (Binance Telegram) | Down, 74%. "Binance-related … hacks" | r_w −9.2%, z −2.8; 7 d −14.3% | **Trend.** Misclassified as B2 (a routine listing notice) |
| BTC-20261119-04 | North Korean hackers used Sky's stablecoin system (CoinDesk) | Down, 74%. 4 of 5 | r_w −3.2%, z −1.6; 7 d −13.1% | **Trend** |
| BTC-20261120-03 | ETFs shed $582M as BTC drops below $62K (Decrypt) | Down, 72%. 1 of 1 similar | r_w −5.9%, z −3.3; 7 d −11.6% | **Trend.** Price-move report |
| BTC-20261127-04 | Spot ETFs record $5.39bn November outflows (Whale Alert) | Down, 70%. 5 of 5 November outflow stories | r_w −1.6%, z −0.3 | **Noise.** Repeat of a known monthly total |
| BTC-20261129-02 | ETFs shatter monthly outflow record, $5.5bn (Decrypt) | Down, 70%. 5 of 5 | r_w −0.8%, z −0.2 | **Noise.** Repeat |
| GOLD-20261130-02 | Gold headed for monthly decline on dollar, rate bets (Reuters, **6.5 h** late) | Down, 70%. 5 of 5 recent gold-down days | r_w −0.45%, z −0.15 | **Noise.** Price-move report |
| BTC-20261202-01 | ETFs bleed record $6.2bn in November (The Block) | Down, 70%. 5 of 5 | r_w −22.7% over 120 h, z −3.4 | **Broad market crash** (2–5 Dec). The heuristic flags it as "possibly event", but a fourth report of a stale monthly total cannot plausibly have caused it |

### 4.2 Most confident wrong

| ID | Headline (source, delay) | Call and evidence | What happened | Explained by |
|---|---|---|---|---|
| GOLD-20261207-04 | Gold falls as firm dollar shifts focus to Fed meeting (Reuters) | Down, 80%. 5 of 5 recent gold-down days | Rose 0.7% at 24 h first; r_w −0.8%, z −0.25 | **Noise.** Price-move report |
| BTC-20261119-01 | IBIT sees $209.5M outflow (Whale Alert) | Down, 79%. 5 of 5 | Barrier went up first, but r_w −2.9% (right way at window end) | **Noise / judging artefact** |
| BTC-20261120-06 | Binance hack laundering ramps up (The Block, 1.9 h) | Down, 79%. 5 of 5 | r_w +4.6%, z +1.1, after a −16.5% week | **Broad rebound.** Old-story follow-up |
| BTC-20261205-03 | Iran restricts withdrawals at Iranian exchanges (Watcher.Guru) | Down, 79%. "UK ban, NSA, China ban" | +8.1%, z +1.5, after a **−32%** week | **Broad rebound.** A local event treated as global |
| BTC-20261205-05 | Spot ETFs $1.25bn outflows in 48 h (Watcher.Guru) | Down, 79%. 5 of 5 | +5.9%, z +0.9 | **Rebound/noise** |
| BTC-20261205-04 | FinCEN **delays** transfer ban on MEXC (CoinDesk, 2.5 h) | Down, 74%; mid −5.8% (from a −9.8% Brazil story) | +9.6%, z +1.5; it had already risen 1.8% before detection | **Broad rebound.** A delay of a ban was read as a ban |
| GOLD-20261127-02 | Gold pares gains as Fed-hike risks linger (Reuters, **12.1 h** late) | Down, 73%. 4 of 5 | r_w +0.65%, z +0.2 | **Noise.** Stale price-move report |
| BTC-20261208-01 | Binance Earn "Featured ETF" product post (Binance Telegram) | Down, 72%; mid **−6.2%** from 1 similar event (−9%) | r_w +3.2%, z +0.5 | **Noise.** Marketing post misclassified as ETF flows |
| BTC-20261125-02 | Bitcoin holds up better than ether as stocks slide (CoinDesk) | Down, 70%. 5 of 5 | r_w +1.1%, z +0.2 | **Noise.** Price-move report |
| BTC-20261125-03 | South Korea draft stablecoin rules, **potential easing** of ICO ban (Reuters, **11.2 h**) | Down, 70%; rules + China 2021 ban | r_w +1.5%, z +0.3 | **Noise.** Positive news read as a ban |

### 4.3 Collective pattern

1. **None of the 20 outcomes is credibly explained by the event itself.**
   - Correct: 5 noise, 4 broad trend, 1 broad crash.
   - Wrong: 6 noise or artefact, 4 broad rebound.
2. **Confidence came from the same place every time:** "4–5 of 5 similar past events", which were almost all MINT's own headlines from the previous 1–3 weeks. Confidence measured how long the trend had run.
   - The correct cases cluster in the 19–29 Nov sell-off.
   - The wrong cases cluster on 5 Dec, the rebound after a −32% week.
3. **At least 6 of the 20 involve a semantic misread** (positive or neutral news read as negative, or misclassified notices). Another 7 are price-move reports or repeats of known information.
4. **The AI's explanations are fluent but circular.** "In five recent cases … fell the next day" restates the tape.

---

## 5. Ledger of previous experiments (do not repeat without a methodological change)

| # | Experiment | Result | Why it failed / what it taught | A change that would justify a retry |
|---|---|---|---|---|
| 1 | Website accuracy (`research/audit/WEBSITE_ACCURACY_AUDIT.md`) | 59.1% site score = always-down 59.4%; strict 49.8% | Partial credit, no-move exclusion, down bias | Display fixes (not approved yet) |
| 2 | Forecast audit, 309 forecasts (HANDOFF #5) | 54% vs always-down 53%, p = 0.60 | Down-biased rules; self-reinforcing library; agreement-based probability; late detection | Superseded by this audit (319 forecasts, detection-based outcomes, drift-matched tests) |
| 3 | Stage 1: market-state models (logistic, GBM) | Brier skill BTC −0.005, gold +0.001; break-even hit 56–60% | Price-only features carry no 24 h direction | Only with new information sets (positioning, macro), daily/weekly horizon |
| 4 | Stage 2: news event study, 370 events | No abnormal movement overall; high impact 1.38× in the first hour after publication, 0.81× after detection; abstention filter failed on test | Opportunity gone at detection | Faster detection for scheduled releases only |
| 5 | Stage 3: speed-first, surprise proxy, reaction rules (2024–26, 1 min) | All rejected; oracle 42 bp/60 min shows moves exist; every direction source negative even at L = 0 | Direction not predictable; surprise proxy weak; reaction signs flip | Do not retry intraday direction |
| 6 | Stage 4: volatility targeting, event de-risking | Vol targeting improved gold risk-adjusted return (Sharpe 0.97 vs 0.82); event de-risking cost 24–45%/yr | Magnitude is predictable; direction is not | Build on this: magnitude/risk is MINT's realistic news product |
| 7 | Stage 5: genuine surprise from Kalshi consensus (184 events) | Correlation surprise vs first-5-min BTC move up to −0.78; trades after minute 1–5 net −15 to −22 bp | Priced within about 1 minute | Do not retry without seconds-level execution |
| 8 | What-if C65 / BE (frozen trial) | In-sample +$439 / +$414; probability later shown uninformative | C65 relies on probability, which has AUC 0.456 | Wait for the frozen trial; expect C65 to fail |
| 9 | Trade audit (29 trades, 15 events) | −0.23%/trade vs random-entry +0.44%; 16 of 23 barrier wins vs 15.5 expected | Stale news, sub-noise targets, costs | — |
| 10 | Gates study (fresh, above-noise, relevance) | Fresh + above-noise +1.33% (n = 14, Holm 0.27); relevance gate no help | Too few events | Pre-registered forward test only |
| 11 | Unified model U, then UB/UG; first-decision review | First trade = regime bias; walk-forward p = 0.33; only sources (+) and gold (−) had weight | Nothing to weight; learner picks up drift | Needs features with demonstrated skill first |
| 12 | R2 downside / R5 challengers | Exit geometry only redistributes a zero edge | — | — |
| 13 | V2 review | Recommends trend + vol-target core; news as risk input | — | Context for the roadmap |
| 14 | Time Machine T6: learner vs frozen (2020–25) | BTC +264% vs +184% (CI includes 0); gain = higher beta / drift tilt; −41 pts in 2022 | Learning = drift tilt, not intelligence | Learner must be compared with drift-matched and frozen twins (already the protocol) |
| 15 | Study round 2: factor admission | No factor admitted; BTC 1-month TSMOM long-flat alpha +20.5%/yr [+2.6, +37.9]; BTC carry Sharpe 4.2 | — | Forward test (BTC-FWD-1 built, awaiting merge) |
| 16 | Gold long history GOLD-PREREG-1 (13 tests) | Nothing passed (Holm 1.00); 1-month momentum significantly negative; MA 50/200 best | — | Portfolio-level gold use, not alpha |
| 17 | MINT's built-in past-event test (`backtest.py`) | 5/5 | 5 famous events; the LLM may remember outcomes; d1 includes the event day | Must not be cited as evidence |
| 18 | This audit's post-hoc leads (reversal after pre-moves or against lenses) | 71% (n = 41), 75% (n = 75) | Found among about 100 cuts in one regime; contradicted by Stages 1 and 3 over 2022–26 | Pre-register and test on 2022–26 Kraken data before any use |

---

## 6. Ranked defects that most damage predictive quality

Each defect has evidence and a concrete, testable fix. Implementing any fix needs your approval, because the original engine is frozen.

1. **No expectations, surprise or priced-in information anywhere in the pipeline.**
   - **Evidence:**
     - The calendar has dates only (`gold_scout.py:61-74`).
     - G3 reads "hot/weak" from headline words (`predict.py:97-102`).
     - No prompt supplies consensus or the prior move.
     - The rule component scores 49.4%.
     - Stage 5 proved that genuine surprise explains the first move (r up to −0.78).
   - **Fix:** a structured event record for scheduled releases:
     - actual vs consensus (Kalshi/Polymarket, already allowed);
     - standardised surprise;
     - price move since publication, as % of σ;
     - a "priced-in" flag.

     Use it to forecast *volatility and abstention*, not post-minute direction, which Stage 5 rejected.
   - **Test:** on 2022–26 releases, does |surprise| predict the 1–24 h abnormal |move| beyond a HAR-volatility baseline (QLIKE, Diebold-Mariano, out of sample)?

2. **A self-referential library and an agreement-based probability turn recent price trend into "intelligence".**
   - **Evidence:**
     - 73% of votes come from MINT's own events, median 13 days old.
     - Calls match the prior 72 h trend 61% of the time.
     - AUC 0.456; Brier skill −0.066.
     - Accuracy decays from W47 67% to W51 48%.
     - Confident wrong calls cluster at the 5 Dec reversal.
   - **Fix:**
     - measure library outcomes from detection, as abnormal (drift-adjusted) returns;
     - exclude events from the last 30 days;
     - replace the probability with a calibrated layer (logistic/isotonic fitted on held-out forecasts, shrunk to climatology).
   - **Test:** frozen calibrator, forward 100+ episodes. Pass = Brier skill > 0 against climatology, with the episode-bootstrap lower bound > 0.

3. **Asymmetric collection and keyword classification, plus semantic misreads, create a structural down bias.**
   - **Evidence:**
     - B1/B2 queries and keywords are negative (`factors.json:10, 59`).
     - Defaults: B1 → down (`predict.py:63`); B2 always down (`:71`).
     - 89% of Bitcoin calls are down; Bitcoin up calls were right 4 of 15.
     - At least 6 of the top 20 cases are misreads.
   - **Fix:**
     - symmetric queries (approvals, adoption, inflows, treasury purchases);
     - LLM structured extraction (actor, action, polarity, scope local/global, novelty, size) instead of regex.
   - **Test:**
     - a blind-labelled set of 300 historical headlines (two raters): extraction accuracy ≥ 90% and polarity κ ≥ 0.7;
     - forward share of down calls within ±10 points of the realised base rate.

4. **Non-events and repeats pollute the input.**
   - **Evidence:**
     - 31% of forecasts are price-move reports and 13% are opinion.
     - 49% repeat a theme from the last 7 days.
     - November ETF totals were counted 5 times.
     - Price-move reports score 50.0%.
   - **Fix:**
     - an "is this new information?" filter: reject price wraps and opinion;
     - deduplicate by the underlying fact (entity + number + date), not by headline similarity.
   - **Test (pre-registered):** kept events show a larger post-detection abnormal |move| than dropped ones (episode bootstrap, lower bound > 1.0).

5. **Detection is too late for the reaction it is trying to predict.**
   - **Evidence:**
     - High-impact events move 1.64× normal in the first hour after publication but 0.90× after detection.
     - Gold detection p90 is 16 h.
     - Accuracy falls to 46–50% beyond a 4 h delay.
   - **Fix:**
     - official release feeds at the exact release time for scheduled events;
     - store publication, detection and forecast timestamps;
     - an automatic "too late / already priced" abstention when delay > 1 h or |pre-move| > 0.5σ.
   - **Test:** abstained vs kept forecasts on forward data, comparing abnormal |move| and accuracy.

6. **Direction is forced; there is no abstention.**
   - **Evidence:**
     - "You MUST choose 'up' or 'down'" (`decision.py:267, 306`).
     - Only 2.4% of events are abstentions.
     - The low-confidence AI group scores 47.5%.
   - **Fix:** allow a "no view" answer with explicit criteria, and report a coverage-vs-accuracy curve.
   - **Test:** selective-prediction curve on held-out forecasts. Pass = accuracy at 30% coverage beats drift-matched by more than 5 points with a lower bound > 0.

7. **Market context never enters the direction, and the context that does enter is miswired.**
   - **Evidence:**
     - The lenses only nudge probability, and they are 24 h momentum votes (79% match the prior 24 h move).
     - Forecasts where the lenses agreed scored 48%.
     - No funding, open interest, real yields, dollar trend or implied volatility.
   - **Fix:** give the forecaster an explicit context vector (trend regime, realised and implied volatility, funding/OI for BTC, real yield/DXY change for gold, pre-move), and estimate news value only as *incremental* to a price-only model.
   - **Test:** nested out-of-sample comparison (price-only vs price + news) on 2022–26 with Time Machine point-in-time data, using Brier skill and a paired bootstrap.

8. **Magnitude and duration are tautological.**
   - **Evidence:**
     - mid = 1.0σ of the window by construction (`forecast.py:121`).
     - Error ratio vs naive 0.997.
     - Window-vs-peak Spearman −0.004; a constant window beats it.
   - **Fix:** an EWMA/HAR volatility forecast × event-type multipliers (Stage 3: 08:30 moves 1.5–2.2×). Express the forecast as an expected |move| and a range, not a direction-tied size.
   - **Test:** QLIKE/MAE vs a HAR baseline out of sample; per event type.

9. **The evaluation record silently degrades and flatters.**
   - **Evidence:**
     - 38 verdicts were already overwritten to `no_price` because `forecast.apply` re-judges every event against a 30-day price file (`forecast.py:262-289`, `prices.py:70-75`).
     - PARTIAL counts as a hit (`forecast.py:298`).
     - Touch-and-hold can mark a right-at-window call as a MISS.
   - **Fix:**
     - freeze final verdicts;
     - keep a permanent price archive;
     - publish strict, drift-matched and matched-random metrics alongside the site score.
   - **Test:** unit test that a final verdict never changes after the price window rolls.

10. **Source reliability is binary, and social-only alerts contradict the stated policy.**
    - **Evidence:**
      - "One approved source is enough" (`supervisor.py:383-400`).
      - 59 of 205 alerts are social-only, despite `social_watcher.py:18-20`.
      - No source differs significantly (Holm 1.0 for all).
    - **Fix:**
      - enforce the stated watch-only rule for social posts, or document the change;
      - log primary vs secondary source;
      - learn reliability only once n ≥ 50 per source.
    - **Test:** later, a source-level Brier contribution on forward data.

11. **The starter library and the built-in backtest are contaminated by hindsight.**
    - **Evidence:**
      - The 36 starter events were chosen because they were famous (Bitcoin mean d1 −5.4%, 69% down).
      - d1 runs from the prior close to the event-day close (`library.py:109-120`).
      - The backtest's 5/5 uses famous events an LLM may remember.
    - **Fix:** a systematically sampled event set with point-in-time timestamps (scheduled calendars, GDELT or official feeds), measured from the publication minute.
    - **Test:** the leakage tests already used in the Time Machine (`research/timemachine/data/test_pit.py` pattern).

**Honest expectation.** Fixes 3, 4, 6 and 9 make MINT *honest and less wrong*: they remove the bias and the false confidence. Fixes 1, 2, 5, 7 and 8 are where any genuine intelligence could come from. Our own evidence (Stages 2–5) says that intelligence is far more likely to be about **how much and when markets will move, and when not to act**, than about which way they will move after a public headline.

## 7. Files

- `research/intel/audit.py`: the full reproducible scoring. It is read-only on repo data and reads git history for prices.
- `research/intel/audit_scores.json`: every number in this report, including the cuts not tabulated here (by state, delay, novelty, lens, weekly, cases).
