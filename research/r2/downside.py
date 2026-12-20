"""R2 (hold to the window end, no target or stop) downside study on every MINT forecast in the gate journal.
Read-only, research only. Re-fetches each forecast's 1-minute path from Kraken Futures (same series as paper/gates.py)
to measure what the end-of-window number hides: the worst move against the position while it was held.
    python3 research/r2/downside.py <journal.json> <cache_dir> > research/r2/downside.json"""
import json, math, os, statistics, sys
from datetime import datetime, timedelta, timezone
sys.path.insert(0, ".")
from paper import gates
from paper.venue import KrakenFutures
from paper.util import parse_time

COST = gates.ROUND_TRIP_COST_PCT
j = json.load(open(sys.argv[1])); cache = sys.argv[2]; os.makedirs(cache, exist_ok=True)
rows = sorted([r for r in j["items"].values() if r.get("trade") and r["trade"].get("move_to_window_end_pct") is not None], key=lambda r: r["made"])
v = KrakenFutures()


def path(r):
    f = os.path.join(cache, r["id"] + ".json")
    if os.path.exists(f):
        return json.load(open(f))
    t0 = parse_time(r["made"]).timestamp(); t1 = t0 + float(r["window_hours"]) * 3600
    c = gates._candles(v, r["asset"], "1m", datetime.fromtimestamp(t0 + 60, timezone.utc), datetime.fromtimestamp(t1, timezone.utc))
    json.dump(c, open(f, "w")); return c


q = lambda xs, p: sorted(xs)[min(len(xs) - 1, max(0, int(p * (len(xs) - 1))))]
out, recs = {}, []
for r in rows:
    r["window_hours"] = r.get("window_h") or 4
    try:
        c = path(r)
    except Exception as e:
        print("skip", r["id"], e, file=sys.stderr); continue
    if not c:
        continue
    side = 1 if r["direction"] == "up" else -1
    e0 = c[0][1]
    mae = min(side * 100 * ((l if side > 0 else h) / e0 - 1) for t, o, h, l, cl in c)       # worst move against the position
    end = side * 100 * (c[-1][4] / e0 - 1)
    sw = r["features"]["sigma_window_pct"] or 0
    recs.append({"id": r["id"], "asset": r["asset"], "made": r["made"], "hours": r["window_hours"], "r2_net": end - COST,
                 "std_net": r["trade"]["net_pct"], "mae": mae, "mae_sigma": mae / sw if sw else None, "stop_pct": r["trade"].get("stop_pct")})


def tail(xs):
    s = sorted(xs); k = max(1, len(s) // 20)
    return {"n": len(xs), "mean": round(statistics.mean(xs), 3), "median": round(statistics.median(xs), 3), "share_losing": round(sum(x < 0 for x in xs) / len(xs), 3),
            "p5": round(q(xs, .05), 3), "worst": round(s[0], 3), "cvar5_mean_of_worst_5pct": round(statistics.mean(s[:k]), 3), "best": round(s[-1], 3)}


def sim(rs, key, sizing):
    """One position at a time per asset (forecasts arriving while one is held are skipped); equity compounding.
    sizing 'half': notional = 50% of equity (the trial's max position). sizing 'risk1': notional = 1% of equity / stop%."""
    eq, peak, dd, busy, n, streak, worst_streak = 1.0, 1.0, 0.0, None, 0, 0, 0
    for r in rs:
        t = parse_time(r["made"])
        if busy and t < busy:
            continue
        busy = t + timedelta(hours=float(r["hours"] or 4))
        frac = 0.5 if sizing == "half" else min(0.5, 0.01 / (max(r["stop_pct"] or 1, 0.05) / 100))
        eq *= 1 + frac * r[key] / 100; n += 1
        streak = streak + 1 if r[key] < 0 else 0; worst_streak = max(worst_streak, streak)
        peak = max(peak, eq); dd = max(dd, 1 - eq / peak)
    return {"trades": n, "return_pct": round((eq - 1) * 100, 2), "max_drawdown_pct": round(dd * 100, 2), "longest_losing_streak": worst_streak}


for a in ("Bitcoin", "Gold"):
    rs = [r for r in recs if r["asset"] == a]
    mid = rs[len(rs) // 2]["made"]
    out[a] = {"forecasts": len(rs),
              "r2_net_pct": tail([r["r2_net"] for r in rs]), "standard_net_pct": tail([r["std_net"] for r in rs]),
              "worst_move_against_while_held_pct": tail([r["mae"] for r in rs]),
              "worst_move_against_in_normal_swings": tail([r["mae_sigma"] for r in rs if r["mae_sigma"] is not None]),
              "share_that_went_past_the_standard_stop": round(sum(1 for r in rs if r["stop_pct"] and r["mae"] <= -r["stop_pct"]) / len(rs), 3),
              "of_those_recovered_to_profit_by_end": round(sum(1 for r in rs if r["stop_pct"] and r["mae"] <= -r["stop_pct"] and r["r2_net"] > 0) /
                                                         max(1, sum(1 for r in rs if r["stop_pct"] and r["mae"] <= -r["stop_pct"])), 3),
              "halves": {h: {"r2": tail([r["r2_net"] for r in sub]), "standard": tail([r["std_net"] for r in sub])}
                         for h, sub in (("older", [r for r in rs if r["made"] < mid]), ("newer", [r for r in rs if r["made"] >= mid]))},
              "portfolio_sim": {"R2 at 50% of equity": sim(rs, "r2_net", "half"), "standard trade at 1% risk": sim(rs, "std_net", "risk1"),
                                "R2 at the standard trade's size (1% risk to its stop, but no stop)": sim(rs, "r2_net", "risk1")}}
print(json.dumps(out, indent=1))
