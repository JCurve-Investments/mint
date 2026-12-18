# MINT forward what-if trial: frozen plan (2026-12-18)

Approved by the user on 2026-12-18. Read-only: nothing in the engine, strategies, config, state or validation run is changed.

## Cutoff
Only trades whose entry_time is after 2026-12-18T04:17:30+00:00 count. Everything before it was used to pick the ideas (in-sample) and is excluded.
The ledger on GitHub (origin/main, paper/validation/ledger/*.jsonl) carries commit times, so the cutoff is verifiable.

## Ideas (rules frozen)
1. Min confidence 65%: skip any trade whose recorded probability is below 0.65 (the live floor is 0.55).
2. Breakeven stop: once price has travelled half-way from entry to the target, move the stop to the entry price. Nothing else changes.
Applied to the trades of all four live strategies (A, B, C, D), because both rules are strategy-agnostic. A-only is reported as secondary context.
No variant may be edited, added or re-tuned while the trial runs.

## Method
Replay each new closed trade against Kraken's real 1-minute trade candles with the engine's own exit logic (stop first if both, gap fills at the open, 3 bps slippage, taker fees, time exit at window end). Fidelity check each run: baseline replay must match the recorded exits and net P&L.
Differences vs current rules are summed per news event (all strategies trading the same event form one cluster), then bootstrapped over events.

## Pass test (a variant is adopted for further testing only if ALL hold)
- at least 50 independent events after the cutoff (about 4-5 weeks at ~1.6 events/day),
- the 97.5% bootstrap range of (variant minus current rules) is above zero (two ideas tested, so 97.5% not 95%),
- positive in both the earlier and later half of the events,
- its worst single trade is not worse than the current rules' worst trade.
If neither passes: keep the current rules and work on the quality of MINT's probabilities instead.

## Next step after a pass
Run the variant as a live side-by-side practice portfolio (needs new engine code and the user's explicit approval) before any use in the official experiment.

## Known limits
Only covers trades the current rules took (a lower floor cannot add trades). Ignores capital and position-limit interactions. Official mode stays off; the validation run stays untouched.
