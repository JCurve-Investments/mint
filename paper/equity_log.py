"""Equity history for the dashboard's line graph.

The engine's page data keeps one equity point per day, which is too coarse for a live chart. This keeps one small
point per run (about every 5 minutes) in <page folder>/equity.json. It only READS the finished state and writes its own
file: it can never change a portfolio, a position or the state file. A failure here must never stop a trading cycle,
so the caller wraps it.
"""

import json
import os
import statistics
from pathlib import Path

COLUMNS = ["t", "A", "B", "C", "D", "G", "E_median", "F_median"]


def _median(pfs, prefix):
    vals = [p["equity"] for k, p in pfs.items() if k.startswith(prefix)]
    return round(statistics.median(vals), 2) if vals else None


def append(state, folder):
    """Add this run's equity point. Returns True if a point was added. Safe to call twice for the same run."""
    t = state.get("last_run")
    if not t:
        return False
    path = Path(folder) / "equity.json"
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
        points = doc["points"] if doc.get("columns") == COLUMNS else []
    except (FileNotFoundError, ValueError, KeyError, TypeError):
        points = []                                    # missing or damaged: start a fresh history, never crash
    if points and points[-1][0] >= t:
        return False                                   # this run (or a later one) is already recorded
    pfs = state["portfolios"]
    points.append([t] + [round(pfs[k]["equity"], 2) for k in "ABCDG"] + [_median(pfs, "E"), _median(pfs, "F")])
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".json.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"mode": state.get("mode"), "columns": COLUMNS, "points": points}, f, separators=(",", ":"))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    return True
