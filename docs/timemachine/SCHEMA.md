# Time Machine replay files — format (schema 1)

The viewer (`docs/timemachine/index.html`) reads `manifest.json`. While `real.btc` / `real.gold` are `null`, it shows
`sample_btc.json` / `sample_gold.json` with a "Sample data" badge. The historical simulation (threads T2/T7) writes
`replay_btc.json` / `replay_gold.json` in this format with `meta.kind = "simulation"` and sets the manifest entries;
the viewer then switches automatically and shows a "Simulation result" badge. No viewer change is needed.

Generator of the sample files: `research/timemachine/make_sample.py`. Check: `python3 research/timemachine/check_replay.py <file>`.

## Top level
| key | type | meaning |
|---|---|---|
| `meta` | object | `kind` ("sample" \| "simulation"), `schema` (1), `asset`, `instrument`, `generated`, `start`, `end`, `capital`, `notice` (shown in the banner), `run_id` (simulation), `horizon_days` (for missed-chance text), `learning` (one line) |
| `factors` | array | `{id, name, plain}`, the evidence the model weighs |
| `regimes` | array | names for regime codes 0–3 (default Rising, Falling, Sideways, Very volatile) |
| `days` | array | one row per trading day: `[date, price, equity_learning, equity_frozen, equity_buyhold, regime_code, position]`. `position` = signed share of portfolio (+ long, − short, 0 out). Regime must be computed from past data only |
| `weights` | array | `{date, w:{factor_id: weight}}`. Weights in use from `date` on; first entry = starting rules (frozen twin) |
| `checkpoints` | array | `{id, date, kind ("start"\|"checkpoint"), before, proposed, adopted, evidence:{n, test_gain_pct?, threshold_pct?, frozen_vs_learn?, ci?, note}, summary}` |
| `trades` | array | see below |
| `decisions` | array | optional `{date, action, trade?}` log |
| `missed` | array | `{date, reveal_date, move_pct, score, reason}`. Shown only once `reveal_date` is reached |

## Trade
`{id, side ("long"|"short"), entry_date, entry_price, size, score, regime, contributions:{factor_id: value},
expected_net_pct, expected_range:[lo,hi], evidence_n, cost_pct, vol_pct, exit_date, exit_price, net_pct, gross_pct,
days_held, grade, evidence:{label, n, won, avg_net_pct}, next_checkpoint, open?}`

- Everything known at entry (contributions, expected values, size, costs) must use only data up to `entry_date`.
- `grade` ∈ `sound_good`, `sound_unlucky`, `weak_lucky`, `weak_poor`, `wrong`. Decision quality must come only from information at entry (sample rule: sound = expected net > costs AND ≥10 similar past trades AND |signal| ≥ 0.2); the outcome only picks good/unlucky or lucky/poor; `wrong` = net result below `expected_range[0]`.
- `evidence` uses only trades closed on or before `exit_date`.
- `next_checkpoint` = id of the first checkpoint after `exit_date` (the viewer shows its changes only once reached).

## No-future rules enforced by the viewer
Price line, y-axis range, markers, stats, weights, checkpoints and the decision feed use only rows/events dated on
or before the replay date. A trade's result and lesson unlock only when the replay reaches `exit_date`; missed
chances appear on `reveal_date`.

# Schema 2: model comparison and hybrid trade inspector (`?model=<key>` views)

`manifest.json` may hold extra views, e.g. `"hybrid": {"btc": "...", "gold": "..."}`. Opening the viewer with
`?model=hybrid` loads them; the default view is unchanged. A view file may be `kind: "sample"` (badge "Sample data")
or `"simulation"`. Mock files: `research/timemachine/make_hybrid_mock.py` → `sample_hybrid_<asset>.json`.

Everything in schema 1 still applies (`days` columns 2/3/4 = primary model, frozen model, buy-and-hold). Additions:

| key | type | meaning |
|---|---|---|
| `meta.schema` | 2 | |
| `models` | array | `{id, name, role ("primary"\|"frozen"\|"benchmark"), plain}`; exactly one primary. Ids with fixed line styles: `original`, `quant`, `buyhold`; others get spare styles |
| `equity` | object | `{model_id: [value per day]}`, aligned with `days`; `equity[primary]` = days col 2, `equity[frozen]` = col 3 |
| `factors[].group` | string | `economic` \| `quant` \| `risk` (the hybrid's components; weights as in schema 1) |
| `abstentions` | array | optional `{date, reason, p_up?, e_net_pct?, cost_pct?}`: days the trend wanted a position but the model chose to wait |

Trade field `inspect` (hybrid trades; maps to the decision journal in research/hybrid/ARCHITECTURE.md §5):
```
situation:    {headline, items: [[label, value], ...]}                      known at entry
expectations: {p_up, e_net_pct, range: [lo, hi], horizon_days, scenarios: [{name, prob, move_pct}], note}
signals:      [{name, value, reading}]                                      quantitative signals at entry
components:   {component_id: {logit, size}}                                 contrib_<component> to the direction logit and to size
decision:     {action, reason, size, cost_expected_pct, evidence_ok, model_version (checkpoint id), inputs_hash,
               available_inputs: [[series, latest available date], ...]}   every date <= entry_date
outcome:      {ret_pct, cost_actual_pct, counterfactual_best, note}         closed trades only; shown from exit_date
learned:      text                                                          closed trades only; shown from exit_date
```
"Did its rules change" comes from `next_checkpoint` and is shown only once the replay reaches that checkpoint.
The comparison table (value, return, per year, worst drop, Sharpe, return by market type) is computed in the viewer
from `equity` rows up to the replay date only. `check_replay.py` validates schema 2.
