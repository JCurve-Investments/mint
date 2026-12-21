# AI news reader (V2-R1): results, 21 Dec 2026

Research only, paper only. Pre-registration: `READER_PREREG.md` (pushed in dcaef63dd before any label or reader output).
Freeze: `FREEZE.md` (label and prompt hashes pushed in 8c76e3c04 before the reader saw a test headline).
Reproduce: `python research/v2/reader/score.py` (reads the saved answers; writes `results.json`, `misses.csv`).

## Verdict
**The reader fails its pre-registered gate, narrowly.** Event type passes; novelty misses by 3 headlines.

| Gate (≥ 90% on both) | Correct | Accuracy | Wilson 95% |
|---|---|---|---|
| Event type (14 classes) | 188 / 200 | **94.0%** | 89.8–96.5% |
| Novelty (new / repeat) | 177 / 200 | **88.5%** | 83.3–92.2% |

Per asset: gold event type 98%, novelty 85%; Bitcoin event type 90%, novelty 92%. Scheduled flag 99%, surprise 100%,
0 invalid answers. With my own labels adjudicated (`adjudication.csv`: 2 labeller errors, 10 ambiguous rule cases),
event type is 97% and novelty 91%. By the pre-registration this secondary score cannot pass the gate, and I have not used it.

## Does it understand economic mechanisms better than current MINT? Yes, by a wide margin
Same 200 headlines, frozen hand labels as truth, exact McNemar tests, Holm across six metrics.

| Metric | Reader | Current MINT | Holm p |
|---|---|---|---|
| **Mechanism correct (channel and sign both right), primary** | **84.0%** | **35.0%** | < 10⁻²⁰ |
| Channel (which economic route the news acts through) | 88.0% | 56.0% | < 10⁻¹² |
| Sign, on the 110 headlines with a clear sign | 97.3% | 80.0% | 0.0002 |
| Event type | 94.0% | 32.0% | < 10⁻²⁰ |
| Novelty | 88.5% | 69.0% | < 10⁻⁹ |
| Spots non-events (price reports, opinion, junk) | 100% (114/114) | 0% | < 10⁻²⁰ |

Mechanism on the 143 headlines that have a real channel (fairer to MINT, which has no "none" option): reader 82.5%,
MINT 49.0%.

Where MINT goes wrong, measured on this sample:
- **57% of its "events" are not events**: 52 price reports, 36 opinions or forecasts, 26 junk items (website tag pages,
  ETF quote pages, Binance product notices, Trump posts about unrelated matters, an Nvidia personnel story, a TV review).
  MINT forecasts every one of them.
- **Its keyword factor picks the wrong channel** in 31 headlines that do have one: Indian and Chinese physical demand filed
  under "US dollar" or "ETF flows"; safe-haven buying filed under "ETF flows"; yield-driven moves filed under "US dollar".
- **Its direction leans "down" regardless of content**: 155 of 200 calls were "down". In 19 of its 22 sign errors the news
  was plainly positive for the asset (rate cuts forecast, central-bank buying, record Indian ETF inflows, weak payrolls,
  recession odds rising) and MINT still said "down". This matches the audit's finding that MINT follows the recent trend.
- **It has no novelty test**: it treated 187 of 200 headlines as new, including all 49 repeats (the 13 it flagged as old were all genuinely new).

Caveat on this comparison: MINT's stored direction is a forecast, not only a reading of the text, so part of its sign error
is its trend bias. The channel result (88% vs 56%) does not depend on that.

## Recurring interpretation errors (types with ≥ 3 cases; every miss tagged in `misses.csv`)
1. **Same-session price reports judged "new" because the earlier report was not retrieved (10 of 23 novelty misses).**
   The reader's 8 candidate headlines are picked by word overlap over 7 days, so the most recent report of the same trading
   session often loses to older, wordier headlines. This is an engine design fault, not a reading fault.
2. **Same-session re-reports judged "new session" even when the earlier report was in view (5).** Settlement stories
   ("Gold settles lower as yields, dollar rise"), reports MINT saw days late, and a recap of the Fed's December guidance.
   The reader does not use the gap between publication and detection.
3. **Repeated alerts with a changed number judged "new" (4).** Whale Alert's stolen-ETH transfers and the updated November
   ETF outflow total. The prompt says "a new number is new", so the reader followed the rule as written; the rule needs to
   say that running totals and repeated alerts are repeats unless they mark a new stage.
4. **Stolen-fund transfers classed as market structure instead of security failure (4).** Taxonomy overlap: the prompt lists
   "large on-chain transfers" under market structure.
5. **Peripheral crypto stories classed as "other" (4):** the NSA cryptography request and a lawmaker's comment on it, a
   fraud accusation against a Trump-linked token, a ransomware demand paid in bitcoin. The reader draws relevance more
   narrowly than I did; arguably defensible.
6. **Mechanism detail:** fraud enforcement read as "security and trust" rather than "access" (3); headlines naming both
   yields and the dollar given the dollar channel (2); dormant-coin moves and exchange inflows read as investment flows
   rather than supply (3).
7. **Over-commits to a sign (12 of 17 sign disagreements):** where I judged the effect ambiguous (bargain buying, a BoE hold,
   flat retail sales, an AML settlement), the reader gave a direction.

Errors 1–3 explain 19 of the 23 novelty misses; all three are fixable by design rather than by a better model.

## What this means for Phase 2
- **Nothing from the reader goes into the Phase 2 historical simulations.** It failed its gate, and even a passing reader
  could not be replayed on history: MINT's headline archive starts in November 2026, and older headlines are inside the
  model's training window (ROADMAP_V2: "tested forward only").
- The reader is clearly better than current MINT at reading news, so it is worth fixing and re-testing. Proposed V2-R2,
  to be pre-registered before any new label: (a) add every same-asset headline from the last 24 hours to the novelty
  candidates; (b) tell the reader the publication-to-detection gap; (c) define running totals and repeated alerts as
  repeats unless they mark a new stage; (d) move stolen-fund transfers under security failure. Test on a fresh 200
  headlines that neither this test nor its error analysis has touched: the 136-headline development pool plus forward
  headlines from 21 Dec onward (about 3 weeks to collect).

## Limits
- **Same-model labeller and reader.** I (Claude) wrote the labels and a separate Claude instance ran the reader. Shared
  habits can inflate agreement. Mitigations: labels hashed and pushed before the run; the reader saw only the prompt and
  inputs; AP has a 25-headline audit sheet (`audit_for_AP.csv`). A labeller error rate above 10% there voids the check.
- **Not the production model.** MINT runs Groq `gpt-oss-120b`; Groq and Hugging Face model files are not reachable from this
  container, so it was not tested. `score.py` can score any backend's saved answers against the same frozen labels.
- **No headline is inside the model's training window** (all from 16 Nov to 21 Dec 2026; model cut-off June 2026).
- One labelling deviation is recorded in `FREEZE.md` (shorter prior lists for headlines 19–40 and 163–200).
- 200 headlines from 5 weeks in one bearish regime, dominated by Fed-hike and ETF-outflow news.
