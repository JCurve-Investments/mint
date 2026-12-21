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
    if m.get("schema") not in (1, 2): err.append("meta.schema must be 1 or 2")
    if m.get("schema") == 2: err += check_v2(d)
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


GROUPS = {"economic", "quant", "risk"}
ROLES = {"primary", "frozen", "benchmark"}


def check_v2(d):
    """Schema 2 (hybrid comparison + trade inspector), see SCHEMA.md."""
    err = []; n = len(d["days"])
    models = d.get("models") or []; eq = d.get("equity") or {}
    ids = [x["id"] for x in models]
    if len(ids) < 2 or len(set(ids)) != len(ids): err.append("models: need >= 2 unique ids")
    if any(x.get("role") not in ROLES for x in models): err.append("models: role must be primary, frozen or benchmark")
    if sum(x.get("role") == "primary" for x in models) != 1: err.append("models: exactly one primary")
    for i in ids:
        if len(eq.get(i, [])) != n: err.append(f"equity.{i} must have one value per day")
    prim = next((x["id"] for x in models if x.get("role") == "primary"), None)
    froz = next((x["id"] for x in models if x.get("role") == "frozen"), None)
    for col, mid in ((2, prim), (3, froz)):
        if mid in eq and any(abs(r[col] - v) > 0.5 for r, v in zip(d["days"], eq[mid])):
            err.append(f"days column {col} must equal equity.{mid}")
    if any(f.get("group") not in GROUPS for f in d["factors"]): err.append("factors: group must be economic, quant or risk")
    fids = {f["id"] for f in d["factors"]}; cps = {c["id"]: c for c in d["checkpoints"]}
    for t in d["trades"]:
        ins = t.get("inspect"); tid = t.get("id")
        if ins is None: continue
        for k in ("situation", "expectations", "signals", "components", "decision"):
            if k not in ins: err.append(f"{tid} inspect.{k} missing")
        if set(ins.get("components", {})) - fids: err.append(f"{tid} inspect.components unknown id")
        e = ins.get("expectations", {})
        if not (0 <= e.get("p_up", -1) <= 1): err.append(f"{tid} p_up outside 0-1")
        for a, b in ins.get("decision", {}).get("available_inputs", []):
            if b > t["entry_date"]: err.append(f"{tid} input {a} available after entry ({b})")
        if t.get("open") and ("outcome" in ins or "learned" in ins): err.append(f"{tid} open trade cannot have outcome/learned")
        if not t.get("open") and ("outcome" not in ins or "learned" not in ins): err.append(f"{tid} closed trade needs outcome and learned")
        mv = ins.get("decision", {}).get("model_version")
        if mv and (mv not in cps or cps[mv]["date"] > t["entry_date"]): err.append(f"{tid} model_version must be a checkpoint on or before entry")
    for x in d.get("abstentions", []):
        if not {"date", "reason"} <= set(x): err.append("abstention needs date and reason")
    return err


if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]:
        e = check(p); bad += bool(e)
        print(("OK   " if not e else "FAIL ") + p + ("" if not e else ": " + "; ".join(e[:8])))
    sys.exit(1 if bad else 0)
