"""
Turns MINT's events into standard Signals. Read-only: MINT's file is opened, read and closed; never written.

A Signal is one forecast MINT made: asset, direction, predicted move (low/mid/high %), time window, probability,
event factor, how many independent organisations had reported it when MINT made the forecast, and the news time.
"""

import json

from .util import MINT_EVENTS, hours_between, parse_time


def load_events(path=MINT_EVENTS):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    return d.get("events") or []


def to_signal(ev, now):
    """A Signal for one MINT event, or None if the event has no usable forecast."""
    p = ev.get("prediction") or {}
    f = p.get("forecast") or {}
    if p.get("direction") not in ("up", "down") or not f or ev.get("asset") not in ("Bitcoin", "Gold"):
        return None
    made = parse_time(f.get("made"))
    if not made or made > now:
        return None
    if f.get("note"):                                   # forecast re-made after the event: not a live forecast
        return None
    mid = f.get("mid")
    if mid is None or (mid > 0) != (p["direction"] == "up"):
        return None
    orgs = {s.get("organisation") for s in ev.get("sources") or []
            if s.get("organisation") and (parse_time(s.get("found_at")) or now) <= made}
    news = parse_time(ev.get("earliest_report")) or parse_time(ev.get("first_seen"))
    result = (ev.get("outcome") or {}).get("result") or {}
    return {
        "event_id": ev["id"], "asset": ev["asset"], "direction": p["direction"], "state": ev.get("state"),
        "factor": ev.get("factor"), "title": (ev.get("title") or "")[:160],
        "made": made, "first_seen": parse_time(ev.get("first_seen")), "news_time": news,
        "low_pct": f.get("low"), "mid_pct": mid, "high_pct": f.get("high"),
        "window_hours": float(f.get("window_hours") or 4), "probability": float(f.get("probability") or 0.5),
        "sources": max(len(orgs), 1), "market_triggered": bool(ev.get("market_triggered")),
        "age_min": round(hours_between(now, made) * 60, 1),
        "outcome": "no_price" if "recovered" in result else result.get("verdict"),   # recovered results stay out of the paper reports
    }


def signals(events, now):
    out = []
    for ev in events:
        s = to_signal(ev, now)
        if s:
            out.append(s)
    out.sort(key=lambda s: s["made"])
    return out


def eligibility(sig, cfg):
    """(eligible, reason). Only MINT ALERTS (not context items) with a fresh forecast and probability at or
    above the floor are traded. Probability is a pass/fail filter only, never a size multiplier."""
    e = cfg["eligibility"]
    if sig["state"] not in e["states"]:
        return False, f"MINT state is '{sig['state']}', not an alert"
    if sig["age_min"] > e["max_signal_age_minutes"]:
        return False, f"forecast is {sig['age_min']:.0f} min old (limit {e['max_signal_age_minutes']})"
    if sig["probability"] < e["min_probability"]:
        return False, f"probability {sig['probability']:.0%} below {e['min_probability']:.0%}"
    return True, "eligible"
