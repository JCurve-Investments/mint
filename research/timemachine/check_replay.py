#!/usr/bin/env python3
"""Validate a Time Machine replay file (sample or simulation) against docs/timemachine/SCHEMA.md.
Usage: python3 research/timemachine/check_replay.py docs/timemachine/sample_btc.json [...]"""
import json, sys

GRADES = {"sound_good", "sound_unlucky", "weak_lucky", "weak_poor", "wrong"}


def check(path):
    d = json.load(open(path)); err = []
    for k in ("meta", "factors", "days", "weights", "checkpoints", "trades"):
        if k not in d: err.append(f"missing {k}")
    if err: return err
    m = d["meta"]
    if m.get("kind") not in ("sample", "simulation"): err.append("meta.kind must be sample or simulation")
    if m.get("schema") != 1: err.append("meta.schema must be 1")
    fids = {f["id"] for f in d["factors"]}
    dates = [r[0] for r in d["days"]]
    if dates != sorted(dates) or len(set(dates)) != len(dates): err.append("days not strictly increasing")
    if any(len(r) != 7 for r in d["days"]): err.append("each day row needs 7 values")
    for w in d["weights"]:
        if set(w["w"]) != fids: err.append(f"weights {w['date']} factor ids differ")
    cps = {c["id"]: c for c in d["checkpoints"]}
    for c in d["checkpoints"]:
        if set(c["proposed"]) != fids: err.append(f"checkpoint {c['id']} proposed ids differ")
    for t in d["trades"]:
        tid = t.get("id")
        if t["side"] not in ("long", "short"): err.append(f"{tid} side")
        if set(t["contributions"]) - fids: err.append(f"{tid} unknown factor")
        if t.get("open"): continue
        if not (t["entry_date"] <= t["exit_date"]): err.append(f"{tid} exit before entry")
        if t["grade"] not in GRADES: err.append(f"{tid} grade")
        if t.get("next_checkpoint") and (t["next_checkpoint"] not in cps or cps[t["next_checkpoint"]]["date"] <= t["exit_date"]):
            err.append(f"{tid} next_checkpoint must be after exit")
    for x in d.get("missed", []):
        if x["reveal_date"] <= x["date"]: err.append(f"missed {x['date']} reveal must be later")
    return err


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        e = check(p); bad += bool(e)
        print(("OK   " if not e else "FAIL ") + p + ("" if not e else ": " + "; ".join(e[:8])))
    sys.exit(1 if bad else 0)
