"""Puts back the forecast results that were lost before 26 December 2026.

Until then a finished result was overwritten with "no price" 30 days after the event, because the price file only
reaches back 30 days. data/recovered_results.json holds each lost result exactly as an earlier saved version of
data/seen_events.json had it, with the commit it came from. Nothing is calculated here.

A result is written only if the event, its first-seen time, its direction and its forecast time are the same as in the
saved version. It is written once, and it is marked, so that it is never mixed with results that were never lost.
"""
import json
from pathlib import Path

FILE = Path(__file__).parent / "data" / "recovered_results.json"


def load(path=FILE):
    return json.loads(path.read_text(encoding="utf-8"))["results"] if path.exists() else []


def restore(memory, entries, now):
    """Returns the ids written in this run (empty once everything is back)."""
    by_id, done = {e["id"]: e for e in memory.get("events", [])}, []
    for x in entries:
        ev = by_id.get(x["id"]) or {}
        p, o = ev.get("prediction") or {}, ev.get("outcome") or {}
        if (ev.get("first_seen"), p.get("direction"), (p.get("forecast") or {}).get("made")) != \
                (x["first_seen"], x["direction"], x["forecast_made"]):
            continue
        r = o.get("result") or {}
        if x["kind"] in r:
            continue                                       # already back
        spoiled = x["kind"] == "repaired" and r.get("final")
        if r.get("verdict") != "no_price" and not spoiled:
            continue
        o["result"] = {**x["result"], x["kind"]: {"from_commit": x["source"]["commit"], "saved": x["source"]["saved"],
                                                   "written": now.isoformat(), "made_after_event": x["made_after_event"]}}
        done.append(x["id"])
    return done
