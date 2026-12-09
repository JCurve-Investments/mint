"""Writes docs/paper/data.json for the Paper Trading page (docs/paper/index.html, a static page)."""

from . import broker, evaluate, signals as sigmod
from .util import DOCS_DIR, iso, utcnow, write_json_atomic
from .venue import describe_assumptions

RECENT_TRADES = 300
RECENT_DECISIONS = 400


def _round(x, n=4):
    return round(x, n) if isinstance(x, float) else x


def build(state, ledger_records, events, cfg, reliability=None):
    ev = evaluate.evaluate(state, ledger_records, events, cfg, sigmod)
    pfs = state["portfolios"]
    open_pos = []
    for pf in pfs.values():
        if pf.get("control"):
            continue
        for p in pf["positions"].values():
            open_pos.append({k: _round(p.get(k)) for k in (
                "portfolio", "asset", "side", "strategy", "event_id", "qty", "entry_time", "entry_price", "stop",
                "target", "expiry", "entry_fee", "funding", "reason")})
    trades = [r for r in ledger_records if r.get("type") == "trade" and not r.get("control")]
    trades.sort(key=lambda t: t["exit_time"], reverse=True)
    decisions = [r for r in ledger_records if r.get("type") == "decision" and not r.get("control")]
    decisions.sort(key=lambda d: d["time"], reverse=True)
    signals = [r for r in ledger_records if r.get("type") == "signal"]
    signals.sort(key=lambda s: s["time"], reverse=True)
    curves = {pid: pf["equity_history"] for pid, pf in pfs.items() if not pf.get("control")}
    band = {}
    for prefix in ("E", "F"):
        ids = [p for p in pfs if p.startswith(prefix)]
        days = sorted({d for p in ids for d, _ in pfs[p]["equity_history"]})
        rows = []
        for day in days:
            vals = sorted(dict(pfs[p]["equity_history"]).get(day) for p in ids if day in dict(pfs[p]["equity_history"]))
            if vals:
                rows.append([day, vals[int(0.05 * (len(vals) - 1))], vals[len(vals) // 2], vals[int(0.95 * (len(vals) - 1))]])
        band[prefix] = rows
    return {
        "generated": iso(utcnow()), "paper_only": True, "mode": state.get("mode", "official"),
        "reliability": reliability,
        "fees": cfg.get("fees"), "start": state["start"], "last_run": state["last_run"],
        "health": state.get("health"), "reference": state.get("reference"),
        "portfolios": [{"id": pid, "name": pf.get("name"), "kind": pf["kind"]} for pid, pf in pfs.items()
                       if not pf.get("control")],
        "evaluation": ev, "equity_curves": curves, "control_bands": band,
        "open_positions": open_pos,
        "trades": [{k: _round(t.get(k)) for k in (
            "portfolio", "asset", "side", "strategy", "event_id", "entry_time", "entry_price", "exit_time",
            "exit_price", "exit_reason", "qty", "notional", "gross_pnl", "fees", "funding", "entry_slip_cost",
            "exit_slip_cost", "net_pnl", "probability", "reason")} for t in trades[:RECENT_TRADES]],
        "decisions": [{k: d.get(k) for k in ("time", "portfolio", "event_id", "stage", "action", "chosen", "strategy",
                                              "selector_reason", "reason", "asset", "probability")}
                      for d in decisions[:RECENT_DECISIONS]],
        "signals": [{k: s.get(k) for k in ("time", "event_id", "asset", "direction", "probability", "mid_pct",
                                            "window_hours", "sources", "eligible", "reason", "title")}
                    for s in signals[:200]],
        "assumptions": broker.ASSUMPTIONS, "data_source": describe_assumptions(),
        "config": {k: cfg[k] for k in ("start_capital", "instruments", "eligibility", "risk", "execution", "exits",
                                        "strategies", "selector", "controls")},
    }


def write(state, ledger_records, events, cfg, folder=DOCS_DIR, reliability=None):
    data = build(state, ledger_records, events, cfg, reliability)
    write_json_atomic(folder / "data.json", data)
    return data
