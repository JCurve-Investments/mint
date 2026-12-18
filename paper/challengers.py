"""Challenger variants: a read-only, forward-only side experiment next to the original paper strategies.

WHAT IT DOES. After each run it looks at the original strategies' (A, B, C, D) CLOSED trades that were opened after the
challengers' inception time. For each trade it re-simulates what the same trade would have done under a challenger rule,
using Kraken's real 1-minute trade candles and the engine's own exit logic (stop checked before target, a gap fills at the
open, the same slippage allowance, same fee rate, funding pro rata to the hold). Each challenger keeps its own
$10,000 virtual balance per strategy, sized like the original (risk scales with the challenger's own equity).

CHALLENGERS (each is applied to every strategy A-D; nothing is tuned):
  C65    only trades whose MINT confidence is at least 65%
  BE     move the stop to the entry price once price is half-way to the target
  C65BE  both together
  SAME   control: NO change. It must reproduce the original trades, otherwise the simulation is not trustworthy.

WHAT IT NEVER DOES. It never writes the engine state, the ledger, the config or any portfolio, never places an order and
never touches the original strategies or random controls. It only writes two files of its own:
  <ledger folder>/../challengers/results.jsonl  (one line per challenger trade; appended once, never rewritten)
  <page folder>/challengers.json                (summary for the dashboard)
A failure here must never stop a trading cycle, so the caller wraps it.

HONEST LIMITS. A challenger is a replay of the original trades, not an independent live account: it cannot take a trade
the original did not take, and a trade the original skipped for lack of room is not considered. Results from the first
weeks are far too small to decide anything (see TRIAL_PLAN: 50 independent events and a confidence range above zero).
"""

import json
import random
import statistics
from datetime import timedelta
from pathlib import Path

from .util import iso, parse_time, utcnow, write_json_atomic

START_CAPITAL = 10_000.0
STRATEGIES = ("A", "B", "C", "D")
VARIANTS = {
    "SAME": {"min_p": None, "be": False, "control": True},
    "C65": {"min_p": 0.65, "be": False, "control": False},
    "BE": {"min_p": None, "be": True, "control": False},
    "C65BE": {"min_p": 0.65, "be": True, "control": False},
}
EXTRA_SLIP = 0.0003          # same slippage allowance as the engine (config extra_slippage_bps = 3)
HALF_SPREAD = 0.0001         # typical half-spread paid on a time exit
FIDELITY_TOLERANCE = 0.02    # SAME must match the original within 2% of the original exit move, or it is flagged


def _read_trades_and_opens(ledger_dir):
    trades, opens = [], {}
    for f in sorted(Path(ledger_dir).glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            if r.get("control") or r.get("portfolio") not in STRATEGIES:
                continue
            if r.get("type") == "trade":
                trades.append(r)
            elif r.get("type") == "open":
                opens[(r["portfolio"], r["event_id"], r["entry_time"])] = r
    trades.sort(key=lambda t: t["entry_time"])
    return trades, opens


def simulate(trade, candles, be, qty):
    """Re-run one recorded trade over real 1-minute candles. Returns None if the candles do not cover it.

    candles: list of (time, open, high, low, close), oldest first, covering entry minute through expiry + 2 minutes.
    """
    side, entry = trade["side"], trade["entry_price"]
    stop, target = trade["stop"], trade["target"]
    t0, expiry = parse_time(trade["entry_time"]), parse_time(trade["expiry"])
    entry_minute = t0.replace(second=0, microsecond=0)
    half_way = entry + side * abs(target - entry) * 0.5
    cur_stop, reason, px, when = stop, None, None, None
    seen_entry = False
    for ct, o, h, l, cl in candles:
        if ct < entry_minute:
            continue
        if ct == entry_minute:
            seen_entry = True
            continue                                    # the entry candle is skipped, as in the engine
        if not seen_entry:
            return None                                 # candles do not start at the entry minute
        if ct >= expiry:
            break
        hit_stop = (l <= cur_stop) if side > 0 else (h >= cur_stop)
        hit_tgt = (h >= target) if side > 0 else (l <= target)
        if hit_stop:                                    # stop first when one candle hits both
            gap = (o < cur_stop) if side > 0 else (o > cur_stop)
            base = o if gap else cur_stop
            px, reason, when = base * (1 - side * EXTRA_SLIP), ("stop" if cur_stop != entry else "breakeven stop"), ct
            break
        if hit_tgt:
            px, reason, when = target * (1 - side * EXTRA_SLIP), "target", ct
            break
        if be and cur_stop != entry and ((h >= half_way) if side > 0 else (l <= half_way)):
            cur_stop = entry                            # only takes effect from the NEXT candle (no look-ahead)
    if reason is None:                                  # time exit: first candle at least 2 minutes after expiry
        later = [c for c in candles if c[0] >= expiry + timedelta(minutes=2)]
        if not later:
            return None                                 # not enough data yet: wait, never invent a price
        c = later[0]
        px, reason, when = c[4] * (1 - side * (EXTRA_SLIP + HALF_SPREAD)), "time", c[0]
    taker = trade["entry_fee"] / (trade["qty"] * entry)
    fees = qty * entry * taker + qty * px * taker
    gross = side * (px - entry) * qty
    hold_orig = max(1e-9, (parse_time(trade["exit_time"]) - t0).total_seconds())
    hold_new = max(0.0, (when - t0).total_seconds())
    funding = trade["funding"] * (qty / trade["qty"]) * (hold_new / hold_orig)
    return {"net": gross - fees + funding, "gross": gross, "fees": fees, "funding": funding,
            "reason": reason, "exit_price": px, "exit_time": iso(when)}


def _fetch_candles(venue, trade, cache):
    sym, t0, expiry = trade["symbol"], parse_time(trade["entry_time"]), parse_time(trade["expiry"])
    key = trade["id"]
    if key not in cache:
        start = t0.replace(second=0, microsecond=0)
        end = expiry + timedelta(minutes=6)
        cache[key] = venue.candles(sym, "1m", start, end)
    return cache[key]


def run(ledger_dir, docs_dir, venue, now=None):
    """Process every original closed trade not yet processed. Idempotent: safe to call every run."""
    now = now or utcnow()
    ledger_dir, docs_dir = Path(ledger_dir), Path(docs_dir)
    folder = ledger_dir.parent / "challengers"
    folder.mkdir(parents=True, exist_ok=True)
    inception_path = folder / "inception.json"
    if inception_path.exists():
        inception = parse_time(json.loads(inception_path.read_text(encoding="utf-8"))["inception"])
    else:
        inception = now                                  # forward-only: nothing before this moment is ever counted
        write_json_atomic(inception_path, {"inception": iso(now), "note": "Only original trades opened after this "
                                           "time are replayed. Set once, never moved."})
    results_path = folder / "results.jsonl"
    done = set()
    if results_path.exists():
        for line in results_path.read_text(encoding="utf-8").splitlines():
            try:
                r = json.loads(line)
                done.add((r["variant"], r["trade_id"]))
            except (json.JSONDecodeError, KeyError):
                continue
    trades, opens = _read_trades_and_opens(ledger_dir)
    trades = [t for t in trades if parse_time(t["entry_time"]) >= inception]
    new_lines, cache = [], {}
    # balances replayed in time order from the stored results, so sizing is reproducible
    stored = _load_results(results_path)
    for t in trades:
        todo = [v for v in VARIANTS if (v, t["id"]) not in done]
        if not todo:
            continue
        op = opens.get((t["portfolio"], t["event_id"], t["entry_time"]))
        eq_open_orig = (op or {}).get("equity_at_open")
        if not eq_open_orig or t.get("probability") is None:
            continue                                     # cannot size or filter honestly: skip, never guess
        try:
            candles = _fetch_candles(venue, t, cache)
        except Exception:
            continue                                     # data unavailable now: try again next run
        for v in todo:
            spec = VARIANTS[v]
            if spec["min_p"] is not None and t["probability"] < spec["min_p"] - 1e-9:
                new_lines.append({"variant": v, "strategy": t["portfolio"], "trade_id": t["id"], "event_id": t["event_id"],
                                  "taken": False, "why": f"confidence {t['probability']:.0%} below {spec['min_p']:.0%}",
                                  "entry_time": t["entry_time"]})
                continue
            bal = START_CAPITAL + sum(r["net"] for r in stored + new_lines if r.get("taken") and r["variant"] == v and
                                      r["strategy"] == t["portfolio"] and parse_time(r["exit_time"]) <= parse_time(t["entry_time"]))
            qty = t["qty"] * (bal / eq_open_orig)
            sim = simulate(t, candles, spec["be"], qty)
            if sim is None:
                continue                                 # candles not complete yet; retried next run
            new_lines.append({"variant": v, "strategy": t["portfolio"], "trade_id": t["id"], "event_id": t["event_id"],
                              "taken": True, "side": t["side"], "symbol": t["symbol"], "probability": t["probability"],
                              "entry_time": t["entry_time"], "entry_price": t["entry_price"], "qty": qty,
                              "orig_net": t["net_pnl"], "orig_exit_reason": t["exit_reason"], **sim})
    if new_lines:
        with open(results_path, "a", encoding="utf-8") as f:
            for r in new_lines:
                f.write(json.dumps(r, sort_keys=True) + "\n")
    out = summarise(stored + new_lines, inception, now)
    write_json_atomic(docs_dir / "challengers.json", out)
    return out


def _load_results(path):
    out = []
    if Path(path).exists():
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return out


def _bootstrap(by_event, n=2000, seed=7):
    """95% range for the total, resampling independent events (several strategies trade the same news)."""
    ev = list(by_event.values())
    if len(ev) < 2:
        return None
    rng = random.Random(seed)
    tot = sorted(sum(rng.choice(ev) for _ in ev) for _ in range(n))
    return [round(tot[int(0.025 * n)], 2), round(tot[int(0.975 * n)], 2)]


def summarise(rows, inception, now):
    taken = [r for r in rows if r.get("taken")]
    originals = {}
    for r in taken:                                      # original result of every trade replayed (same for any variant)
        originals.setdefault(r["trade_id"], (r["event_id"], r["orig_net"]))
    events_seen = {e for e, _ in originals.values()}
    variants = {}
    for v, spec in VARIANTS.items():
        vt = [r for r in taken if r["variant"] == v]
        per = {}
        for s in STRATEGIES:
            st = sorted([r for r in vt if r["strategy"] == s], key=lambda r: r["exit_time"])
            bal = START_CAPITAL + sum(r["net"] for r in st)
            per[s] = {"trades": len(st), "wins": sum(r["net"] > 0 for r in st), "net": round(sum(r["net"] for r in st), 2),
                      "balance": round(bal, 2)}
        by_event, diff_event = {}, {}
        for r in vt:
            by_event[r["event_id"]] = by_event.get(r["event_id"], 0.0) + r["net"]
            diff_event[r["event_id"]] = diff_event.get(r["event_id"], 0.0) + (r["net"] - r["orig_net"])
        # what the ORIGINAL strategies did on every event this variant could have traded (skipped trades count as 0 gain)
        orig_by_event = {}
        for tid, (e, n) in originals.items():
            orig_by_event[e] = orig_by_event.get(e, 0.0) + n
        full_diff = {e: by_event.get(e, 0.0) - orig_by_event[e] for e in orig_by_event}
        variants[v] = {"control": spec["control"], "rule": {"min_confidence": spec["min_p"], "breakeven_stop": spec["be"]},
                       "per_strategy": per, "trades": len(vt), "net": round(sum(r["net"] for r in vt), 2),
                       "vs_original_net": round(sum(full_diff.values()), 2),
                       "vs_original_range_95": _bootstrap(full_diff), "events": len(orig_by_event)}
    same = [r for r in taken if r["variant"] == "SAME"]
    fid = None
    if same:
        diffs = [abs(r["net"] - r["orig_net"]) for r in same]
        same_reason = sum(1 for r in same if r["reason"].split()[0] == r["orig_exit_reason"].split()[0])
        fid = {"trades": len(same), "mean_abs_net_diff": round(statistics.mean(diffs), 3),
               "max_abs_net_diff": round(max(diffs), 3), "same_exit_reason": same_reason,
               "total_net_diff": round(sum(r["net"] - r["orig_net"] for r in same), 2)}
    return {"updated": iso(now), "inception": iso(inception), "events_seen": len(events_seen), "events_needed": 50,
            "fidelity_control": fid, "variants": variants,
            "note": "Replay of the original strategies' own trades. Not an independent live account."}


if __name__ == "__main__":                              # manual run: python -m paper.challengers [mode]
    import sys

    from .run import paths
    from .venue import KrakenFutures
    p = paths(sys.argv[1] if len(sys.argv) > 1 else "validation")
    print(json.dumps(run(p["ledger"], p["docs"], KrakenFutures()), indent=1))
