# AI news reader V2-R2 and prediction test PR-1, pre-registration, written 21 Dec 2026 ~09:00 UTC

Written at AP's request ("Proceed with V2-R2 ... retain the original validation requirements") **before** any V2-R2 label,
reader output or price outcome existed. V2-R1 files stay unchanged; V2-R2 lives in new files (`reader_r2.py`,
`prompt_r2.md`, `guide_r2.md`, `r2/`). Research only, paper only, free data only. Nothing touches the live system, the
original engine, the frozen trial or any portfolio; MINT keeps running unchanged on `main`.

What I have seen: the V2-R1 test (its 200 headlines, labels, reader answers and misses). I have **not** looked at the
labels or reader answers of any headline in the V2-R2 test set, and I have not computed any price outcome for any reader
or MINT call in this project thread.

## 1. The seven fixes (from V2-R1 REPORT, "Recurring interpretation errors")
| # | V2-R1 error | Fix in V2-R2 |
|---|---|---|
| 1 | Novelty candidates missed same-session reports | The reader sees **every same-asset headline MINT saw in the 7 days before detection** (duplicates of identical titles removed), plus the 8 most similar cross-asset headlines (TF-IDF). No more top-8 retrieval. |
| 2 | Publication timing ignored; "new session" assumed | The input states publication time, detection time and the gap in hours, and tags each prior headline `[same session]` when it falls in the same trading session as the headline's publication (Bitcoin: UTC calendar day; gold: the 24 h starting 23:00 UTC). Rule: an event already reported between its publication and MINT's detection is a repeat. |
| 3 | Repeated alerts / running totals with a new number called new | Running totals and repeated alerts are **repeat** unless they mark a new stage: the first total for a new period (new day, week or month), a record first crossed, or a new decision. Repeated transfer alerts from the same hack are repeats. |
| 4 | Stolen-fund transfers classed as market structure | Transfers, laundering or recovery of stolen funds are `security_failure`. `market_structure` excludes hack-related transfers. |
| 5 | Peripheral crypto items classed as other | A headline is Bitcoin-related if it involves crypto platforms, crypto users' funds, crypto regulation or enforcement, or threats to Bitcoin's cryptography. A ransom demanded in crypto from a non-crypto company is `other`. |
| 6 | Channel confusions | Fraud or scam enforcement against criminals → `security_trust`; rules that change who may hold or use the asset → `adoption_access`; yields and dollar both named → the first-named one; dormant-coin moves, exchange inflows/outflows, miner selling → `physical_supply_demand`; ETF and fund flows → `investment_flows`. |
| 7 | Over-committed signs | Sign is 0 unless the stated driver's effect through the fixed mechanisms is unambiguous. Always 0: bargain buying or technical levels, a foreign central bank holding rates, mixed or flat data, settlements, two opposing drivers named, forecasts without a stated driver, year-end reviews. |

These rules are written into both `prompt_r2.md` (the reader) and `guide_r2.md` (the auditors), so both work to the same
definitions. Event types, channels and the sign convention are otherwise unchanged from V2-R1.

## 2. Gate (unchanged from ROADMAP_V2 and V2-R1)
Pass if, on **200 fresh headlines**, event-type accuracy ≥ 90% **and** novelty accuracy ≥ 90% (point estimates; Wilson
95% intervals reported). Nothing else can change the verdict.

**Fresh test set** (no V2-R1 test headline, none used in its error analysis):
1. the V2-R1 development pool (136) minus the 15 headlines whose reader answers I saw in the format check: **121 headlines**
   (16 Nov–21 Dec 2026);
2. then forward headlines: MINT news events (factor ≠ `market`) first seen after 2026-12-21 07:58 UTC (the snapshot), in
   time order, until the total reaches 200.

Until 200 exist, results on the first part are reported as **interim** and cannot pass or fail the gate.

## 3. Independent auditors (the hand check), with full preceding context
- Labels come from **two independent auditor instances** (fresh Claude sessions), not from me: I designed the fixes after
  seeing V2-R1's errors. Each auditor sees `guide_r2.md` and, for each headline, its source, times and **the full list of
  same-asset headlines MINT saw in the 7 days before detection**, plus cross-asset headlines sharing at least two content
  words. They never see reader output, MINT's classification, prices, or each other's labels.
- Truth per field: the auditors' common answer; where they differ, a third independent auditor labels that headline blind,
  and the majority wins. If all three differ on a field, that headline is excluded from that field and the count reported.
- Inter-auditor agreement (raw and Cohen's kappa) is reported: it is the ceiling the reader can reach.
- Auditor labels are hashed and pushed before the reader's answers on the same headlines are scored.
- AP's 25-headline audit sheet from V2-R1 still applies to my V2-R1 labels; a new sheet for V2-R2 auditor labels is added.
- Known limit, unchanged: auditors and reader are the same model family.

## 4. Prediction test PR-1: does better reading give better market calls and paper profit?
The reader is not asked to forecast. This test turns its record into a call with a rule fixed now, and compares it with
MINT's own stored call on the same headline.

- **Population.** Every MINT news event (factor ≠ `market`) first seen 9 Nov–21 Dec 2026 in snapshot 5c33b9d16 (410
  headlines), all after the reader model's training cut-off, plus forward events (section 5). Outcome needs 24 h of
  prices after detection, so events without it are dropped.
- **Reader call (fixed rule).** Qualifying set Q: novelty `new`, event type not in {price_report, opinion_forecast, other},
  sign ≠ 0. Call = sign. Every other headline: no call (abstain).
- **MINT call.** MINT's stored `prediction.direction` (up/down) on the same headline.
- **Prices.** MINT's own hourly CoinGecko series (gold = PAX Gold), rebuilt from git history with
  `research/intel/audit.py::load_prices`. Entry at detection time t0 (`first_seen`), linear interpolation between hourly
  points, as in the intel audit.
- **Primary horizon 24 h**; 4 h and 72 h reported. Cost 0.18% per round trip.
- **Tests (24 h, Holm across the three):**
  - P1: reader hit rate on Q vs 50% (episode-block bootstrap; episodes = same-asset events < 6 h apart).
  - P2: reader vs MINT on Q, paired hit difference (exact McNemar).
  - P3: paper trade on every Q call (long or short at t0, exit t0 + 24 h, cost deducted): mean net return per trade,
    episode-block bootstrap 95% CI; and the paired difference against trading MINT's call on the same events.
- Reported only: always-up and always-down on Q; MINT on all its calls; P4 (does Q pick bigger absolute moves, in units of
  the asset's trailing 30-day hourly volatility, than non-qualifying headlines; Mann–Whitney).
- **Success**, fixed now: "better reading gives better predictions" requires P2 reader > MINT with Holm p < 0.05 **and**
  P3 mean net return > 0 with a CI excluding 0. Anything less is reported as not shown.
- **Status of this retrospective test.** It is one 5-week bearish regime with about 90 independent price episodes, enough
  to detect only large edges (the intel audit estimated ~780 episodes for a 5-point edge). It is therefore not the
  adoption test. The Phase 3 gate stays as written in ROADMAP_V2 (direction Brier skill > 0 on ≥ 100 fresh forecasts);
  the forward shadow run (section 5) supplies those forecasts, with probabilities left to the statistics layer.

## 5. Shadow mode (automatic forward collection)
- A scheduled research session runs once a day. It reads MINT's live `data/seen_events.json` from `origin/main` (read
  only), takes news events first seen since its last run, builds V2-R2 inputs from the corpus as it stood at each
  event's detection, runs the frozen `prompt_r2.md` reader, and has two independent auditors (and a third on
  disagreements) label the same events blind. Every output is committed with its run time to
  `research/v2/reader/r2/shadow/` on this branch, so each answer is frozen before its price outcome exists.
- It never writes to `main`, never sends alerts and never trades. MINT's live pipeline is untouched.
- Scoring is by `r2/score_r2.py` (gate on the fresh 200; PR-1 on all events with 24 h of prices).

## 6. What is fixed and cannot change after this commit
The fixes and wording in `prompt_r2.md` and `guide_r2.md` (SHA-256 recorded in `r2/FREEZE_R2.md` before any test
answer), the test set, the auditor protocol, the call rule, horizons, costs, tests and success criteria above.
