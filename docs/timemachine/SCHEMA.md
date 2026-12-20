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
