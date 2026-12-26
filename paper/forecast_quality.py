"""Forecast-quality tracker: a read-only report on how good MINT's own forecasts are, judged on FRESH data.

It reads MINT's forecast log (data/seen_events.json) and writes one file of its own, <page folder>/forecast_quality.json.
It never changes the forecasting engine, the paper-trading state, the ledger or any portfolio.

WHAT COUNTS. A forecast is 'decisive' once MINT's own judge has called it a HIT or a MISS (judged from the moment the
forecast was made, so a move that happened before MINT saw the news never counts). Forecasts that MINT re-judged after the
event are left out. 'fresh' forecasts are those first seen AFTER this tracker's inception time (set once, never moved);
'history' is everything before it, shown only as an in-sample reference.

THE ONE QUESTION. Does MINT beat what it would score by luck, given how often it says 'down' and what the market did?
So the hit rate is always shown next to (a) 'always down' / 'always up' and (b) the chance level from shuffling MINT's
directions among events of the same asset (this keeps its down-bias and the market's drift). It never writes a verdict
such as 'passed': with a few weeks of data, only the numbers and their chance level are shown.
"""

import collections
import json
import random
import statistics
from pathlib import Path

from .util import iso, parse_time, utcnow, write_json_atomic

MIN_FOR_TEST = 15
SIGN = {"up": 1, "down": -1}


def _rows(events):
    out = []
    for e in events:
        p = e.get("prediction") or {}
        f = p.get("forecast") or {}
        o = e.get("outcome") or {}
        r = o.get("result") or {}
        if not f or "made after the event" in (f.get("note") or "") or "recovered" in r:
            continue
        d = p.get("direction")
        if d not in SIGN or r.get("verdict") not in ("hit", "miss") or not r.get("final"):
            continue
        side = SIGN[d]
        votes = p.get("votes") or {}
        vv = (1 if votes.get("up", 0) > votes.get("down", 0) else -1 if votes.get("down", 0) > votes.get("up", 0) else None)
        out.append({"id": e["id"], "asset": e["asset"], "first_seen": e["first_seen"], "side": side,
                    "dec": side if r["verdict"] == "hit" else -side,          # the direction the price actually decided
                    "prob": f.get("probability"), "delay": o.get("delay_hours"), "state": e.get("state"),
                    "conf": (e.get("analysis") or {}).get("confidence"), "ai": SIGN.get((e.get("analysis") or {}).get("direction")),
                    "votes": vv})
    return out


def _chance(rows, n=1500, seed=3):
    """Hit rate expected by luck: shuffle the directions among events of the same asset."""
    if len(rows) < MIN_FOR_TEST:
        return None
    rng = random.Random(seed)
    by_asset = collections.defaultdict(list)
    for i, r in enumerate(rows):
        by_asset[r["asset"]].append(i)
    sides = [r["side"] for r in rows]
    obs = sum(r["side"] == r["dec"] for r in rows) / len(rows)
    null = []
    for _ in range(n):
        sd = sides[:]
        for idx in by_asset.values():
            pool = [sides[i] for i in idx]
            rng.shuffle(pool)
            for i, s in zip(idx, pool):
                sd[i] = s
        null.append(sum(sd[i] == rows[i]["dec"] for i in range(len(rows))) / len(rows))
    return {"chance": round(statistics.mean(null), 3), "p_beat_chance": round(sum(x >= obs for x in null) / n, 3)}


def _block(rows):
    if not rows:
        return {"n": 0}
    n = len(rows)
    b = {"n": n, "hit_rate": round(sum(r["side"] == r["dec"] for r in rows) / n, 3),
         "always_down_hit_rate": round(sum(r["dec"] < 0 for r in rows) / n, 3),
         "always_up_hit_rate": round(sum(r["dec"] > 0 for r in rows) / n, 3),
         "says_down_share": round(sum(r["side"] < 0 for r in rows) / n, 3)}
    t = _chance(rows)
    if t:
        b.update(t)
    return b


def _split(rows, key, bins):
    out = {}
    for name, fn in bins:
        out[name] = _block([r for r in rows if r[key] is not None and fn(r[key])])
    return out


def _components(rows):
    """Does each part of the pipeline beat the simplest guesses? (hit rate where the part gives an answer)"""
    out = {}
    for name, key in (("final forecast", "side"), ("past-event votes", "votes"), ("AI direction", "ai")):
        got = [r for r in rows if r[key] in (1, -1)]
        out[name] = {"n": len(got), "hit_rate": round(sum(r[key] == r["dec"] for r in got) / len(got), 3) if got else None}
    out["always down"] = {"n": len(rows), "hit_rate": round(sum(r["dec"] < 0 for r in rows) / len(rows), 3) if rows else None}
    return out


def summarise(events):
    rows = _rows(events)
    return {"overall": _block(rows),
            "by_asset": {a: _block([r for r in rows if r["asset"] == a]) for a in ("Bitcoin", "Gold")},
            "by_state": {s: _block([r for r in rows if r["state"] == s]) for s in ("alerted", "context", "rejected")},
            "by_stated_probability": _split(rows, "prob", [("under 50%", lambda x: x < .5), ("50-55%", lambda x: .5 <= x < .55),
                                                           ("55-60%", lambda x: .55 <= x < .6), ("60-70%", lambda x: .6 <= x < .7),
                                                           ("70%+", lambda x: x >= .7)]),
            "by_ai_confidence": {c: _block([r for r in rows if r["conf"] == c]) for c in ("high", "medium", "low")},
            "by_news_delay": _split(rows, "delay", [("under 30 min", lambda x: x < .5), ("30 min - 2 h", lambda x: .5 <= x < 2),
                                                    ("over 2 h", lambda x: x >= 2)]),
            "components": _components(rows)}


def run(events_path, docs_dir, state_dir, now=None):
    now = now or utcnow()
    docs_dir = Path(docs_dir)
    docs_dir.mkdir(parents=True, exist_ok=True)
    events = json.loads(Path(events_path).read_text(encoding="utf-8"))["events"]
    inc_path = Path(state_dir) / "forecast_inception.json"
    inc_path.parent.mkdir(parents=True, exist_ok=True)
    if inc_path.exists():
        inception = json.loads(inc_path.read_text(encoding="utf-8"))["inception"]
    else:
        inception = iso(now)                              # forward-only: forecasts first seen before this are 'history'
        write_json_atomic(inc_path, {"inception": inception, "note": "Set once, never moved."})
    cut = parse_time(inception)
    fresh = [e for e in events if parse_time(e["first_seen"]) >= cut]
    hist = [e for e in events if parse_time(e["first_seen"]) < cut]
    doc = {"inception": inception, "fresh_forecasts_seen": len(fresh), "fresh": summarise(fresh),
           "history_in_sample_reference": summarise(hist),
           "note": "Read-only report. 'chance' = hit rate from shuffling MINT's directions within each asset (keeps its "
                   "down-bias and the market's drift). No pass/fail verdict is written: judge on 50+ independent events."}
    out = docs_dir / "forecast_quality.json"
    try:                                                  # rewrite only when the numbers changed (no 5-minute commit noise)
        old = json.loads(out.read_text(encoding="utf-8"))
        if {k: v for k, v in old.items() if k != "updated"} == doc:
            return old
    except (OSError, ValueError):
        pass
    doc = {"updated": iso(now), **doc}
    write_json_atomic(out, doc)
    return doc


if __name__ == "__main__":
    import sys
    from .run import paths
    from .util import REPO
    p = paths(sys.argv[1] if len(sys.argv) > 1 else "validation")
    print(json.dumps(run(REPO / "data" / "seen_events.json", p["docs"], p["ledger"].parent / "challengers"), indent=1)[:3000])
