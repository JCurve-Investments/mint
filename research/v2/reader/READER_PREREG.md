# AI news reader, pre-registration (V2-R1), written 21 Dec 2026 before any label or reader output existed

Research only, paper only, free data only. Nothing here touches the live system, the original engine, the frozen trial or
any portfolio. The reader is a **reader, not a forecaster** (ROADMAP_V2 section "Shared foundations" 2): it turns a
headline into a structured record. It is not asked which way the price will go.

Before writing this I looked only at field names and counts in `data/seen_events.json` (events per asset, sources per
event, factor counts). I have not labelled any headline or run any reader.

## 1. Gate (from ROADMAP_V2, unchanged)
The reader passes if, on the 200-headline hand check below, **both**:
- event-type accuracy (exact match, 14 classes) **≥ 90%**, and
- novelty accuracy (binary new / repeat) **≥ 90%**.

Point estimates decide, as the roadmap states. Wilson 95% intervals are reported beside them. Everything else in section 5
is reported but cannot change the verdict.

## 2. Sample (fixed now)
- Source: MINT's live event file `data/seen_events.json` at `origin/main` commit `5c33b9d16c05af0ba420dde3d63a9727da8b7ec6`
  (21 Dec 2026 07:58 UTC), SHA-256 `0e6f7e441564cd72c8a98b336994cbd84ff5eb1bf24e9668203ba63e36401faa`.
- Eligible: events with factor ≠ `market` (those are price triggers, not headlines) and `first_seen` ≥ 2026-11-16 00:00 UTC,
  so every headline has 7 days of corpus before it. 192 gold and 144 Bitcoin events are eligible.
- Draw: 100 gold + 100 Bitcoin, `random.Random(20261221).sample` over the eligible ids sorted alphabetically, per asset
  (`build_sample.py`). The headline is the event `title` (MINT's first report).
- The other 136 eligible events are the **development pool**. Prompt wording may be checked only on that pool.
- **Training window.** All headlines are from 16 Nov to 21 Dec 2026, after the knowledge cut-off of the model that runs the
  reader in this evaluation (Claude, June 2026). No headline inside any model's training window is scored.

## 3. Labels (the record the reader must produce)
### 3.1 Event type (gated), 14 classes, with precedence rules applied in order
| Class | Meaning |
|---|---|
| `monetary_policy` | Central-bank rate decisions, minutes, officials' remarks, balance sheet, rate-expectation news |
| `macro_data` | Release, preview or revision of an economic statistic (CPI, payrolls, GDP, PMI, claims, retail sales) |
| `fiscal_political` | Budgets, shutdowns, tariffs and trade policy, elections, domestic political events |
| `geopolitical` | War, military action, sanctions, peace talks and diplomacy between states, terrorism |
| `regulation_legal` | Laws, regulators' rules and approvals, enforcement, lawsuits, court rulings, tax treatment |
| `security_failure` | Hacks, exploits, thefts, insolvency of an exchange or lender, withdrawal halts, outages |
| `fund_flows` | Reported flows into or out of ETFs and funds, fund holdings |
| `official_gold` | Central-bank or sovereign gold buying, selling, reserves, repatriation |
| `adoption_corporate` | Company or institution buying, launching, listing, partnering, earnings of asset-related firms |
| `physical_supply_demand` | Mining output, jewellery, bar and coin demand, imports, premiums, refining; Bitcoin mining and hash rate |
| `market_structure` | Derivatives positioning, funding, liquidations, options expiry, large on-chain or whale transfers, exchange reserves |
| `price_report` | The main news is a price move or market wrap, with or without a stated cause |
| `opinion_forecast` | Analyst or bank forecasts, outlooks, commentary, interviews, explainers, predictions |
| `other` | Not about the asset or its drivers, promotional, not a news event |

Precedence:
1. Nothing about the asset or a driver of it, or an advert or a site section → `other`.
2. The main clause reports a price or market move → `price_report`, even with a cause attached ("Gold rises as dollar
   weakens"). If the main clause is a newly reported event and the move is secondary ("Fed cuts rates, gold jumps"), the
   event's class wins.
3. A forecast or opinion → `opinion_forecast`, unless a policymaker speaks about their own policy (`monetary_policy`) or a
   statistical agency releases a number (`macro_data`). An outlook built on newly published data (e.g. a WGC quarterly
   demand report with figures) takes the data's class; a pure forecast revision is `opinion_forecast`.
4. Otherwise the subject-matter class. Where two apply, the one the headline leads with.

### 3.2 Novelty (gated), binary
- `new`: the headline reports an event or development not in MINT's corpus during the 7 days before the event's
  `first_seen`. A follow-up with materially new facts (a new number, a new decision, a new stage) is `new`.
- `repeat`: the same event or development was already reported in that window (other outlets, recaps, re-reports).
- Price reports: a move in a new trading session is `new`; the same session's move re-reported is `repeat`.
  Opinions: a new forecast from a new source is `new`; further coverage of the same forecast is `repeat`.
- Corpus = every source title of every event and every removed item in the snapshot, timed by `found_at` (or the removal
  time), strictly before the event's `first_seen`. The labeller sees, per headline, up to 15 prior headlines from that
  window ranked by word overlap; the reader sees up to 8 ranked by TF-IDF (section 4). Novelty is judged against what MINT
  could have known, not against the wider press.

### 3.3 Mechanism (reported, used for the MINT comparison)
- `channel`: `rates_liquidity`, `usd`, `risk_sentiment` (safe haven for gold, risk appetite for Bitcoin), `inflation_hedge`,
  `official_demand`, `investment_flows`, `adoption_access` (regulation and adoption that change who can hold or use the
  asset), `security_trust`, `physical_supply_demand`, `none`.
- `sign`: +1, −1 or 0. The first-order effect on the asset's price that the headline implies through that channel, using the
  fixed priors of PHASE1_PREREG section 1 (gold falls with real yields and the dollar, rises in flight to safety; Bitcoin
  follows liquidity and risk appetite). 0 = ambiguous or no channel. For a price report, the sign of the stated driver.
  This is an interpretation of the text, not a forecast, and is never scored against prices here.

### 3.4 Other fields (reported, not gated)
`scheduled` (a pre-announced release or meeting: yes/no), `surprise` (the headline states a result against expectations:
`above`, `below`, `inline`, `none`).

## 4. The reader (frozen before the test run)
- Deterministic parts (`reader.py`): source tier from the source organisation and kind; numbers in the headline; candidate
  prior headlines for novelty (TF-IDF cosine over the 7-day corpus, top 8); price move since publication in σ units from
  MINT's own hourly price file when available (not hand-checked).
- Language part: one fixed prompt (`prompt.md`, SHA-256 recorded in `FREEZE.md` before the test run) returning JSON with the
  fields of section 3 plus a one-line rationale. Enums are validated; an invalid answer counts as wrong.
- Backends: `groq` (`openai/gpt-oss-120b`, MINT's production provider, needs the existing key; not reachable from this
  research container), `anthropic`, and `replay` (reads saved answers, so every scored answer is reproducible).
- **Evaluation backend:** no free hosted or local model is reachable from this container (Groq is not on the network
  allowlist; Hugging Face model files are refused by the proxy). The evaluation therefore runs the frozen prompt through a
  fresh Claude instance that sees only `prompt.md` and the 200 input records, never the labels. Its answers are saved and
  scored through the `replay` backend. Groq can be scored later against the same frozen labels with one command.

## 5. Blinding, scoring and comparison
- **Order:** (1) this file and `build_sample.py` committed and pushed; (2) the 200 hand labels written without any reader
  output, their SHA-256 committed and pushed, the file itself kept out of the repository until (3) the reader has answered
  all 200; (4) labels committed, hash checked, scored by `score.py`.
- **Labels are never changed after unblinding.** If I think a frozen label was wrong, I record it in `adjudication.csv`
  with a reason. The primary score uses frozen labels; an adjudicated score is reported second and cannot pass the gate
  on its own.
- **Known weakness:** labeller and reader are the same model family, which can inflate agreement. Mitigations: blind order
  above, the reader sees none of my notes, and AP gets a random 25-headline audit sheet (`audit_for_AP.csv`, seed 7) to
  check my labels. A labeller error rate above 10% on that audit would void the hand check.
- **Recurring errors:** every reader miss is tagged with one error type, from a list built after unblinding but applied to
  all misses; types with ≥ 3 cases are reported as recurring.
- **Comparison with current MINT** (same 200 headlines, frozen labels as truth):
  - MINT channel from its factor: B1 → `adoption_access`, B2 → `security_trust`, B4 → `investment_flows`, G1 → `usd`,
    G2 → `rates_liquidity`, G3 → `rates_liquidity` (its own factor text: data move rate expectations), G4 →
    `official_demand`, G5 → `investment_flows`. MINT sign = its stored prediction direction (up +1, down −1, unclear 0).
  - MINT event type from its factor: B1 → `regulation_legal`, B2 → `security_failure`, B4 and G5 → `fund_flows`,
    G2 → `monetary_policy`, G3 → `macro_data`, G4 → `official_gold`; G1 has no event-type equivalent and counts as wrong.
  - MINT novelty: MINT treats every stored event as new, except where its Decision agent set `is_new_event` false.
  - Metrics: (a) channel accuracy, (b) sign accuracy on headlines whose hand sign ≠ 0, (c) **mechanism correct = channel
    and sign both right** (primary comparison), (d) event type, (e) novelty, (f) non-event filter (price report, opinion,
    other) recall.
  - Test: exact two-sided McNemar per metric, α = 0.05, Holm across (a)–(f). "Understands mechanisms better than MINT"
    requires (c) higher for the reader with Holm p < 0.05.
- **What passes onward.** A passing reader is a measurement tool for Phase 3 forward testing. It cannot enter the Phase 2
  historical simulations, because headlines before mid-2026 are inside the evaluation model's training window and MINT
  has no headline archive older than November 2026 (ROADMAP_V2: "tested forward only").
