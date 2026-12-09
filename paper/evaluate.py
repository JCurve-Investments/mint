"""
Evaluation: the locked methodology from paper/SPEC.md, computed from the ledger, the state and MINT's own
forecast outcomes. Nothing here changes any portfolio.

The four questions:
  Q1 Does MINT's signal add value?        strategy portfolios vs the random-entry runs (same timing and exits)
  Q2 Does strategy selection add value?    adaptive vs the random-selector runs, and vs an equal mix of A, B, C
  Q3 Does confidence mean anything?        calibration over ALL eligible forecasts (traded or not) + trade
                                           results by probability band
  Q4 What works in which conditions?       exploratory only (needs confirming on new data)

Statistics account for correlated trades: trades are grouped into CLUSTERS (same asset, overlapping forecast
windows = one market episode) and the bootstrap resamples whole clusters, never single trades.
"""

import math
import random
import statistics
from collections import defaultdict
from datetime import timedelta

from .util import parse_time


# ---------------------------------------------------------------------------------------------------- basics
def trade_return(t, start_capital):
    return t["net_pnl"] / start_capital


def portfolio_metrics(pf, trades):
    n = len(trades)
    wins = [t for t in trades if t["net_pnl"] > 0]
    losses = [t for t in trades if t["net_pnl"] <= 0]
    gp, gl = sum(t["net_pnl"] for t in wins), -sum(t["net_pnl"] for t in losses)
    eq = pf["equity"]
    hist = [e for _, e in pf["equity_history"]]
    daily = [b / a - 1 for a, b in zip(hist, hist[1:]) if a > 0]
    sharpe = (statistics.mean(daily) / statistics.pstdev(daily) * math.sqrt(365)) \
        if len(daily) >= 10 and statistics.pstdev(daily) > 0 else None
    slip = sum(t.get("entry_slip_cost", 0) + t.get("exit_slip_cost", 0) for t in trades)
    fees = sum(t["fees"] for t in trades)
    funding = sum(t["funding"] for t in trades)
    gross = sum(t["gross_pnl"] for t in trades)
    return {
        "id": pf["id"], "name": pf.get("name"), "kind": pf["kind"], "equity": round(eq, 2),
        "return_pct": round((eq / pf["start_capital"] - 1) * 100, 3), "max_drawdown_pct": round(pf["max_dd"] * 100, 3),
        "closed_trades": n, "open_positions": len(pf["positions"]),
        "win_rate": round(len(wins) / n, 3) if n else None,
        "avg_win": round(gp / len(wins), 2) if wins else None,
        "avg_loss": round(-gl / len(losses), 2) if losses else None,
        "profit_factor": round(gp / gl, 3) if gl > 0 else None,
        "sharpe_daily_annualised": round(sharpe, 3) if sharpe is not None else None,
        "gross_pnl": round(gross, 2), "fees": round(fees + sum(p["entry_fee"] for p in pf["positions"].values()), 2),
        "funding": round(funding + sum(p["funding"] for p in pf["positions"].values()), 2),
        "slippage_cost": round(slip + sum(p["entry_slip_cost"] for p in pf["positions"].values()), 2),
        "costs_share_of_gross": round((fees + slip - funding) / abs(gross), 3) if gross else None,
        "net_pnl_closed": round(sum(t["net_pnl"] for t in trades), 2),
    }


# ---------------------------------------------------------------------------------------------------- clusters
def clusters_from_signals(sig_records, cluster_hours=12):
    """event_id -> cluster id (one market episode). Signals on the same asset made within cluster_hours of the
    episode's first signal share one episode, whatever their direction: they trade the same price path, so their
    results are not independent. (MINT's own fair-accuracy rule uses the same 12-hour grouping.)"""
    by_asset = defaultdict(list)
    for s in sig_records:
        by_asset[s["asset"]].append((parse_time(s["made"]), s["event_id"]))
    out = {}
    for asset, items in by_asset.items():
        items.sort()
        cid, start = None, None
        for t0, ev in items:
            if start is None or (t0 - start) > timedelta(hours=cluster_hours):
                start, cid = t0, f"{asset}:{t0:%Y%m%d%H%M}"
            out[ev] = cid
    return out


def cluster_pnl(trades, clusters):
    agg = defaultdict(float)
    for t in trades:
        agg[clusters.get(t.get("event_id"), f"solo:{t['id']}")] += t["net_pnl"]
    return agg


def bootstrap_ci(values_by_cluster, samples, seed=7, stat=sum):
    keys = list(values_by_cluster)
    if len(keys) < 5:
        return None
    rng = random.Random(seed)
    vals = [values_by_cluster[k] for k in keys]
    res = sorted(stat(rng.choice(vals) for _ in vals) for _ in range(samples))
    return [round(res[int(0.025 * samples)], 2), round(res[int(0.975 * samples) - 1], 2)]


def paired_diff(a_by_cluster, b_by_cluster_list, samples, seed=11):
    """Total P&L of A minus the AVERAGE of the controls, per cluster, with a cluster bootstrap CI."""
    keys = set(a_by_cluster)
    for b in b_by_cluster_list:
        keys |= set(b)
    diff = {k: a_by_cluster.get(k, 0.0) - statistics.mean(b.get(k, 0.0) for b in b_by_cluster_list)
            for k in keys} if b_by_cluster_list else {}
    return {"diff_total": round(sum(diff.values()), 2), "ci95": bootstrap_ci(diff, samples, seed),
            "clusters": len(keys)}


def percentile_rank(x, others):
    if not others:
        return None
    return round(sum(1 for o in others if o < x) / len(others) * 100 + 0.5 * sum(1 for o in others if o == x)
                 / len(others) * 100, 1)


# ---------------------------------------------------------------------------------------------------- calibration
def calibration(events, start, cfg, signals_mod):
    """Over every MINT forecast that WOULD have been eligible on probability/state grounds since the paper
    trading start (traded or not). Result: HIT = 1; MISS = 0; PARTIAL counted separately; no clear move excluded."""
    bins = cfg["evaluation"]["probability_bins"]
    rows = defaultdict(lambda: {"n": 0, "hit": 0, "partial": 0, "miss": 0, "p_sum": 0.0})
    brier, nb = 0.0, 0
    for ev in events:
        s = signals_mod.to_signal(ev, parse_time("2100-01-01"))
        if not s or s["made"] < start or s["state"] not in cfg["eligibility"]["states"]:
            continue
        v = s["outcome"]
        if v not in ("hit", "miss", "partial"):
            continue
        p = s["probability"]
        b = next(f"{lo:.0%}-{hi:.0%}" if hi <= 1 else f"{lo:.0%}+" for lo, hi in zip(bins, bins[1:]) if lo <= p < hi)
        r = rows[b]
        r["n"] += 1
        r["p_sum"] += p
        r[v] += 1
        if v in ("hit", "miss"):
            brier += (p - (1 if v == "hit" else 0)) ** 2
            nb += 1
    table = []
    for b in sorted(rows):
        r = rows[b]
        decided = r["hit"] + r["miss"]
        table.append({"band": b, "forecasts": r["n"], "avg_probability": round(r["p_sum"] / r["n"], 3),
                      "hit": r["hit"], "partial": r["partial"], "miss": r["miss"],
                      "hit_rate_of_decided": round(r["hit"] / decided, 3) if decided else None})
    return {"bands": table, "brier_hit_vs_miss": round(brier / nb, 4) if nb else None, "decided": nb}


# ---------------------------------------------------------------------------------------------------- thresholds
def threshold_rejections(ledger_records, events, signals_mod):
    """What happened (MINT's own HIT / PARTIAL / MISS verdict) to forecasts that a threshold kept out:
    below the probability floor, selector "no trade", and "not strong enough to ride" (sent to confirm).
    Lets us judge the thresholds themselves, since MINT's probabilities are not calibrated yet."""
    verdict = {}
    for ev in events:
        s = signals_mod.to_signal(ev, parse_time("2100-01-01"))
        if s:
            verdict[s["event_id"]] = s["outcome"] or "unknown"
    groups = defaultdict(lambda: defaultdict(int))
    for r in ledger_records:
        if r.get("type") == "signal" and r.get("eligible") is False and "probability" in (r.get("reason") or ""):
            groups["below probability floor"][verdict.get(r["event_id"], "unknown")] += 1
        elif r.get("type") == "signal" and r.get("eligible"):
            groups["eligible (for comparison)"][verdict.get(r["event_id"], "unknown")] += 1
        elif r.get("type") == "decision" and r.get("portfolio") == "D" and r.get("stage") == "signal":
            if r.get("action") == "none" and (r.get("reason") or "").startswith("selector:"):
                key = "selector: " + (r.get("selector_reason") or "").split(" (")[0].split(" only")[0][:40]
                groups[key][verdict.get(r["event_id"], "unknown")] += 1
            elif r.get("chosen") == "confirm" and (r.get("selector_reason") or "").startswith("not strong enough"):
                groups["ride threshold not met (sent to confirm)"][verdict.get(r["event_id"], "unknown")] += 1
    out = []
    for k, c in groups.items():
        decided = c.get("hit", 0) + c.get("miss", 0)
        out.append({"group": k, "forecasts": sum(c.values()), "hit": c.get("hit", 0), "partial": c.get("partial", 0),
                    "miss": c.get("miss", 0), "no_clear_move": c.get("no_clear_move", 0),
                    "still_open": sum(v for kk, v in c.items() if kk not in ("hit", "partial", "miss", "no_clear_move")),
                    "hit_rate_of_decided": round(c.get("hit", 0) / decided, 3) if decided else None})
    return sorted(out, key=lambda x: x["group"])


# ---------------------------------------------------------------------------------------------------- costs
def cost_sensitivity(trades, scenarios):
    out = []
    for sc in scenarios:
        total = 0.0
        for t in trades:
            extra_slip = sc["slip_bps"] / 1e4 * (t["notional"] + t["qty"] * t["exit_price"])
            total += t["gross_pnl"] - t["fees"] * sc["fee_x"] - extra_slip + t["funding"] * (
                sc["funding_x"] if t["funding"] < 0 else 1.0)
        out.append({"scenario": sc["name"], "net_pnl": round(total, 2)})
    return out


# ---------------------------------------------------------------------------------------------------- report
def evaluate(state, ledger_records, events, cfg, signals_mod):
    trades = [r for r in ledger_records if r.get("type") == "trade"]
    decisions = [r for r in ledger_records if r.get("type") == "decision"]
    sig_recs = [r for r in ledger_records if r.get("type") == "signal" and r.get("eligible")]
    clusters = clusters_from_signals(sig_recs, cfg["evaluation"].get("cluster_hours", 12))
    by_pf = defaultdict(list)
    for t in trades:
        by_pf[t["portfolio"]].append(t)
    pfs = state["portfolios"]
    metrics = {pid: portfolio_metrics(pf, by_pf[pid]) for pid, pf in pfs.items()}
    samples = cfg["evaluation"]["bootstrap_samples"]
    cl = {pid: cluster_pnl(by_pf[pid], clusters) for pid in pfs}

    def eq(pid):
        return pfs[pid]["equity"]

    E = [p for p in pfs if p.startswith("E")]
    F = [p for p in pfs if p.startswith("F")]
    dist = lambda ids: {"median": round(statistics.median(eq(i) for i in ids), 2),
                        "p5": round(sorted(eq(i) for i in ids)[max(0, int(0.05 * len(ids)))], 2),
                        "p95": round(sorted(eq(i) for i in ids)[min(len(ids) - 1, int(0.95 * len(ids)))], 2),
                        "runs": len(ids)} if ids else None
    mix = {k: statistics.mean(cl[p].get(k, 0.0) for p in ("A", "B", "C")) for k in
           set(cl["A"]) | set(cl["B"]) | set(cl["C"])}
    q1 = {pid: {"equity": eq(pid), "closed_trades": len(by_pf[pid]), "rank_vs_random_entry_pct": percentile_rank(eq(pid), [eq(f) for f in F]),
                "vs_random_entry": paired_diff(cl[pid], [cl[f] for f in F], samples)} for pid in ("A", "B", "C", "D")}
    q2 = {"adaptive_equity": eq("D"), "rank_vs_random_selectors_pct": percentile_rank(eq("D"), [eq(e) for e in E]),
          "vs_random_selectors": paired_diff(cl["D"], [cl[e] for e in E], samples),
          "vs_equal_mix_ABC": paired_diff(cl["D"], [mix], samples)}
    # Q3: trades by probability band (main portfolios only)
    bands = cfg["evaluation"]["probability_bins"]
    q3_trades = []
    main_trades = [t for t in trades if not t.get("control") and t.get("probability") is not None]
    for lo, hi in zip(bands, bands[1:]):
        ts = [t for t in main_trades if lo <= t["probability"] < hi]
        if ts:
            q3_trades.append({"band": f"{lo:.0%}-{min(hi, 1):.0%}", "trades": len(ts),
                              "avg_net_pnl": round(statistics.mean(t["net_pnl"] for t in ts), 2),
                              "win_rate": round(sum(t["net_pnl"] > 0 for t in ts) / len(ts), 3)})
    # Q4 (exploratory): adaptive selector choices and their results
    by_choice = defaultdict(list)
    for d in decisions:
        if d["portfolio"] == "D" and d["stage"] == "signal":
            by_choice[d.get("chosen") or "none"].append(d)
    d_trades = {t["event_id"]: t for t in by_pf["D"]}          # one D trade per event at most
    q4 = []
    for ch, ds in sorted(by_choice.items()):
        ts = [d_trades[d["event_id"]] for d in ds if d["event_id"] in d_trades]
        q4.append({"choice": ch, "decisions": len(ds), "closed_trades": len(ts),
                   "net_pnl": round(sum(t["net_pnl"] for t in ts), 2)})
    start = parse_time(state["start"])
    now = parse_time(state["last_run"]) if state.get("last_run") else start
    weeks = (now - start).days / 7
    main_closed = {p: metrics[p]["closed_trades"] for p in ("A", "B", "C", "D")}
    reached = weeks >= cfg["evaluation"]["checkpoint_weeks"] and \
        min(main_closed.values()) >= cfg["evaluation"]["checkpoint_closed_trades"]
    return {
        "metrics": metrics,
        "controls": {"random_selector": dist(E), "random_entry": dist(F)},
        "q1_signal_value": q1, "q2_selection_value": q2,
        "q3_confidence": {"calibration_all_eligible_forecasts": calibration(events, start, cfg, signals_mod),
                          "trades_by_probability": q3_trades},
        "q4_conditions_exploratory": q4,
        "threshold_rejections": threshold_rejections(ledger_records, events, signals_mod),
        "cost_sensitivity": {pid: cost_sensitivity(by_pf[pid], cfg["evaluation"]["cost_scenarios"])
                             for pid in ("A", "B", "C", "D")},
        "checkpoint": {"weeks_elapsed": round(weeks, 2), "closed_trades": main_closed,
                       "independent_episodes": len(set(clusters.values())),
                       "target_weeks": cfg["evaluation"]["checkpoint_weeks"],
                       "target_trades": cfg["evaluation"]["checkpoint_closed_trades"],
                       "reached": reached,
                       "note": "An initial checkpoint, not proof of an edge. A result only counts if its 95% range "
                               "excludes zero AND it holds in more than one market regime."},
    }
