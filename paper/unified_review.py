"""Read-only review of portfolio U (the Unified Model). Measures, never decides: it changes no trade, weight or setting.

Answers, on the record so far:
 1 expected vs actual profit           5 all strategies over the identical period since U started
 2 each fact's contribution            6 position reversals and trading costs
 3 weights across market conditions    7 interactions between facts
 4 prediction uncertainty              8 missed opportunities, and 9 frozen challengers scored on unseen forecasts
Every evidence claim needs MIN_N outcomes from MIN_EP independent news episodes; until then the status is 'collecting'.
"""
import json
import math
import random
from datetime import timedelta

from . import unified_learn as L
from .util import iso, parse_time, utcnow, write_json_atomic

MIN_N, MIN_EP, BOOT, EVERY_MIN = 60, 30, 400, 60
PAIRS = [("gold", "short"), ("forecast_vs_noise", "done_fraction"), ("log_news_age", "gold"), ("log_news_age", "done_fraction")]
PAIRS_ASSET = [("forecast_vs_noise", "done_fraction"), ("log_news_age", "done_fraction"), ("short", "trend_with_side")]
FRESH_MIN = 60


def _mean(v):
    return round(sum(v) / len(v), 4) if v else None


def _q(v, p):
    s = sorted(v)
    return round(s[min(len(s) - 1, max(0, int(p * (len(s) - 1))))], 4) if s else None


def _read_json(p, default=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def _ledger(p):
    out = []
    try:
        for line in open(p, encoding="utf-8"):
            out.append(json.loads(line))
    except OSError:
        pass
    return out


def _corr(a, b):
    if len(a) < 3:
        return None
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    va, vb = sum((x - ma) ** 2 for x in a), sum((x - mb) ** 2 for x in b)
    return round(sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(va * vb), 3) if va and vb else None


def _status(n, ep):
    return "collecting" if n < MIN_N or ep < MIN_EP else "enough data"


def _boot_diff(rows, a, b, seed=3):
    """Paired episode bootstrap of mean(a - b) per forecast; rows carry 'ep'."""
    g = {}
    for i, r in enumerate(rows):
        g.setdefault(r["ep"], []).append(i)
    keys, rng, out = list(g), random.Random(seed), []
    for _ in range(BOOT):
        ii = [i for k in rng.choices(keys, k=len(keys)) for i in g[k]]
        out.append(sum(a[i] - b[i] for i in ii) / len(ii))
    return [_q(out, .025), _q(out, .975)]


def confidence(boot, model, x, b0=0.0):
    """Share of bootstrap refits that expect a profit for this forecast (intercept b0: 0 for U, as its live model;
    the per-asset models' own intercept for UB/UG)."""
    x = L._select(model, x)
    z = [(v - m) / s for v, m, s in zip(x, model["mu"], model["sd"])]
    return round(sum(1 for w in boot if b0 + sum(wi * zi for wi, zi in zip(w, z)) > 0) / len(boot), 3) if boot else None


def fresh_rows(journal, since):
    """Gate-journal forecasts made after `since` whose standard trade has finished: the unseen data."""
    rows = [r for r in (journal.get("items") or {}).values()
            if r.get("trade") and r["trade"].get("net_pct") is not None and r["made"] >= since]
    rows.sort(key=lambda r: r["made"])
    ep = L.episodes(rows)
    for r in rows:
        r["ep"], r["x"], r["y"] = ep[r["id"]], L.vector(L.from_journal(r)), r["trade"]["net_pct"]
    return rows


def challengers(rows, model, shadow):
    """Decisions of the live model and each frozen challenger on the same unseen forecasts; value = outcome if traded else 0."""
    ch = (shadow or {}).get("challengers", {})
    frozen = (shadow or {}).get("frozen_at", "")
    rows = [r for r in rows if r["made"] >= frozen]
    pol = {"v1 (live)": [L.decide(model, r["x"])[0] for r in rows]}
    if "P1-confident" in ch:
        c = ch["P1-confident"]
        pol["P1-confident"] = [L.decide(model, r["x"])[0] and confidence(c["boot_weights"], model, r["x"]) >= c["min_confidence"] for r in rows]
    if "P2-recency" in ch:
        pol["P2-recency"] = [L.decide(ch["P2-recency"]["model"], r["x"])[0] for r in rows]
    if "P3-fresh" in ch:
        pol["P3-fresh"] = [L.decide(model, r["x"])[0] and (r["features"]["news_age_min"] or 0) <= ch["P3-fresh"]["max_news_age_min"] for r in rows]
    pol["ALL"] = [True] * len(rows)
    vals = {k: [r["y"] if d else 0.0 for r, d in zip(rows, v)] for k, v in pol.items()}
    n, ep = len(rows), len({r["ep"] for r in rows})
    out = {}
    for k, v in vals.items():
        o = {"what": (ch.get(k) or {}).get("what", "the model in use" if k.startswith("v1") else ""), "forecasts": n,
             "traded": sum(pol[k]), "value_per_forecast_pct": _mean(v), "traded_mean_pct": _mean([r["y"] for r, d in zip(rows, pol[k]) if d])}
        if not k.startswith("v1") and n:
            o["diff_vs_v1_ci95"] = _boot_diff(rows, v, vals["v1 (live)"]) if n >= 5 else None
            ok = _status(n, ep) == "enough data" and o["diff_vs_v1_ci95"] and o["diff_vs_v1_ci95"][0] > 0 and (o["value_per_forecast_pct"] or 0) > 0
            o["status"] = "advantage shown (report only; needs approval)" if ok else _status(n, ep) if _status(n, ep) == "collecting" else "no advantage yet"
        out[k] = o
    return {"since": frozen, "forecasts": n, "episodes": ep, "policies": out}


def hold_to_end(r):
    """Net % of the same forecast held to the end of its window with no target or stop."""
    m = r["trade"].get("move_to_window_end_pct")
    return None if m is None else m - L.COST_PCT


def rule_challengers(rows, model, shadow):
    """Per-asset frozen rules (paper/unified_split_shadow.json), each scored on every unseen forecast of the asset:
    value = the rule's outcome if it trades, else 0; compared with the live model on the same forecasts."""
    frozen = (shadow or {}).get("frozen_at", "")
    rows = [r for r in rows if r["made"] >= frozen and hold_to_end(r) is not None]
    fresh = lambda r: (r["features"]["news_age_min"] or 0) <= FRESH_MIN
    against = lambda r: (r["x"][L.FEATURES.index("trend_with_side")] or 0) < 0
    live = [r["y"] if L.decide(model, r["x"])[0] else 0.0 for r in rows]
    r5 = lambda r: r["trade"].get("stop_no_target_net_pct")
    pol = {"live model": live,
           "R0-every-forecast": [r["y"] for r in rows],
           "R1-reversal": [r["y"] if against(r) else 0.0 for r in rows],
           "R2-hold-to-end": [hold_to_end(r) for r in rows],
           "R3-fresh": [r["y"] if fresh(r) else 0.0 for r in rows],
           "R4-fresh-reversal-hold": [hold_to_end(r) if fresh(r) and against(r) else 0.0 for r in rows]}
    r5rows = [i for i, r in enumerate(rows) if r5(r) is not None]          # recorded from 20 Dec on
    traded_r5 = [i in r5rows for i in range(len(rows))]
    traded = {"live model": [L.decide(model, r["x"])[0] for r in rows], "R0-every-forecast": [True] * len(rows),
              "R1-reversal": [against(r) for r in rows], "R2-hold-to-end": [True] * len(rows),
              "R3-fresh": [fresh(r) for r in rows], "R4-fresh-reversal-hold": [fresh(r) and against(r) for r in rows]}
    if r5rows:                                                              # compared with the live model on the same forecasts only
        pol["R5-stop-no-target"] = [r5(rows[i]) if traded_r5[i] else 0.0 for i in range(len(rows))]
        traded["R5-stop-no-target"] = traded_r5
    n, ep = len(rows), len({r["ep"] for r in rows})
    what = (shadow or {}).get("rules", {})
    out = {}
    for k, v in pol.items():
        o = {"what": what.get(k, "the per-asset model in use" if k == "live model" else ""), "forecasts": n, "traded": sum(traded[k]),
             "value_per_forecast_pct": _mean(v), "traded_mean_pct": _mean([x for x, t in zip(v, traded[k]) if t]),
             "cumulative_pct": round(sum(v), 3) if v else None}
        tv = [x for x, t in zip(v, traded[k]) if t]
        if tv:                                                              # downside of each rule's own trades
            o["downside"] = {"share_losing": round(sum(x < 0 for x in tv) / len(tv), 3), "p5_pct": _q(tv, .05), "worst_pct": round(min(tv), 4)}
        if k in ("R2-hold-to-end", "R4-fresh-reversal-hold"):
            m = [r["trade"].get("worst_against_to_end_pct") for r, t in zip(rows, traded[k]) if t and r["trade"].get("worst_against_to_end_pct") is not None]
            if m:
                o["downside"].update(worst_against_while_held_p5_pct=_q(m, .05), worst_against_while_held_pct=round(min(m), 4))
        if k != "live model" and n:
            o["diff_vs_live_ci95"] = _boot_diff(rows, v, live) if n >= 5 else None
            ok = _status(n, ep) == "enough data" and o["diff_vs_live_ci95"] and o["diff_vs_live_ci95"][0] > 0 and (o["value_per_forecast_pct"] or 0) > 0
            o["status"] = "advantage shown (report only; needs approval)" if ok else _status(n, ep) if _status(n, ep) == "collecting" else "no advantage yet"
        out[k] = o
    return {"since": frozen, "forecasts": n, "episodes": ep, "policies": out}


def review(u_dir, docs_dir, journal_path, model_path, shadow_path, now=None, asset=None, docs_name="unified.json", pid="U"):
    now = now or utcnow()
    st = _read_json(u_dir / "state.json", {}) or {}
    inception = st.get("inception")
    if not inception:
        return None
    led = _ledger(u_dir / "ledger.jsonl")
    trades = [r for r in led if r.get("type") == "trade"]
    decs = {r["id"]: r for r in led if r.get("type") == "decision"}
    dec_list = list(decs.values())
    mf = _read_json(model_path, {})
    model = mf["models"][mf["initial"]]
    for c in (_read_json(u_dir / "learning.json", {}) or {}).get("candidates", []):
        if c.get("status") == "validated" and (mf.get("auto_adopt") or c["id"] in mf.get("approved", [])):
            model = c["model"]
    shadow = _read_json(shadow_path, {})
    journal = _read_json(journal_path, {}) or {}
    rows = fresh_rows(journal, max(inception, journal.get("inception") or inception))
    if asset:
        rows = [r for r in rows if r["asset"] == asset]
        ep_ = L.episodes(rows)
        for r in rows:
            r["ep"] = ep_[r["id"]]
    n, ep = len(rows), len({r["ep"] for r in rows})
    out = {"generated": iso(now), "portfolio": pid, "asset": asset, "inception": inception, "model": model.get("version"),
           "thresholds": {"min_outcomes": MIN_N, "min_episodes": MIN_EP},
           "unseen_forecasts": {"n": n, "episodes": ep, "status": _status(n, ep)}}

    # 1 expected vs actual (real U trades) and on every unseen forecast U would have traded (standard trade)
    ea = []
    for t in trades:
        notional = abs(t.get("qty", 0) * t.get("entry_price", 0)) or None
        if notional and t.get("expected_net_pct") is not None:
            ea.append({"id": t.get("id"), "asset": t.get("asset"), "expected_pct": t["expected_net_pct"],
                       "actual_pct": round(t["net_pnl"] / notional * 100, 4), "net_pnl": t["net_pnl"], "exit": t.get("exit_reason")})
    pred = [(L.predict(model, r["x"])[0], r["y"]) for r in rows]
    tr = [p for p in pred if p[0] > model.get("margin_pct", 0.0)]
    out["expected_vs_actual"] = {
        "real_trades": {"n": len(ea), "mean_expected_pct": _mean([e["expected_pct"] for e in ea]), "mean_actual_pct": _mean([e["actual_pct"] for e in ea]),
                        "win_rate": round(sum(e["actual_pct"] > 0 for e in ea) / len(ea), 3) if ea else None, "last": ea[-20:]},
        "unseen_forecasts": {"n": len(pred), "traded": len(tr), "mean_expected_traded_pct": _mean([p[0] for p in tr]),
                             "mean_actual_traded_pct": _mean([p[1] for p in tr]), "mean_actual_skipped_pct": _mean([p[1] for p in pred if p[0] <= model.get("margin_pct", 0.0)]),
                             "corr_expected_actual": _corr([p[0] for p in pred], [p[1] for p in pred]), "status": _status(n, ep)}}

    # 2 contributions: which facts drive decisions, and do they line up with outcomes (unseen forecasts)
    contrib = {}
    for f in model["features"]:
        cs = [L.predict(model, r["x"])[1].get(f, 0.0) for r in rows]
        acts = [d for d in dec_list if d.get("action") in ("buy", "short")]
        top = sum(1 for d in acts if d.get("contributions") and max(d["contributions"], key=lambda k: abs(d["contributions"][k])) == f)
        contrib[f] = {"weight": model["weights"][model["features"].index(f)], "mean_abs_live_pct": _mean([abs((d.get("contributions") or {}).get(f, 0.0)) for d in acts]),
                      "largest_in_trades": top, "corr_with_outcome_unseen": _corr(cs, [r["y"] for r in rows]) if any(cs) else None}
    out["contributions"] = contrib

    # 3 weight reliability across market conditions (unseen forecasts): does 'traded' beat 'skipped' in every condition?
    sig = sorted(r["features"]["sigma_daily_pct"] or 0 for r in rows)
    med = sig[len(sig) // 2] if sig else 0
    cond = {"Bitcoin": lambda r: r["asset"] == "Bitcoin", "Gold": lambda r: r["asset"] == "Gold",
            "calm market": lambda r: (r["features"]["sigma_daily_pct"] or 0) < med, "volatile market": lambda r: (r["features"]["sigma_daily_pct"] or 0) >= med,
            "price rising (24 h)": lambda r: (r["features"]["trend_24h_pct"] or 0) > 0, "price falling (24 h)": lambda r: (r["features"]["trend_24h_pct"] or 0) <= 0}
    if asset:
        cond.pop("Bitcoin"), cond.pop("Gold")
    cs = {}
    for k, fn in cond.items():
        sub = [r for r in rows if fn(r)]
        d = [L.decide(model, r["x"])[0] for r in sub]
        cs[k] = {"n": len(sub), "traded": sum(d), "traded_mean_pct": _mean([r["y"] for r, x in zip(sub, d) if x]),
                 "skipped_mean_pct": _mean([r["y"] for r, x in zip(sub, d) if not x])}
    refit = None
    if _status(n, ep) == "enough data":
        f = L.fit(rows, "review-refit", features=model["features"])
        refit = {"weights": dict(zip(f["features"], f["fitted_weights"])), "ci95": f["ci95"],
                 "sign_agrees": {k: (w > 0) == (fw > 0) for k, w, fw in zip(f["features"], model["weights"], f["fitted_weights"]) if w}}
    out["conditions"] = {"groups": cs, "refit_on_unseen": refit, "status": _status(n, ep)}

    # 4 uncertainty: how sure is each expected profit? (frozen bootstrap refits of the live weights)
    boot = model.get("boot_weights") if asset else ((shadow or {}).get("challengers", {}).get("P1-confident") or {}).get("boot_weights")
    b0 = model.get("intercept", 0.0) if asset else 0.0
    acts = [d for d in dec_list if d.get("action") in ("buy", "short") and d.get("facts")]
    conf = []
    for d in acts:
        fx = dict(d["facts"])
        fx["sources"] = fx.get("sources")
        try:
            conf.append({"time": d["time"], "asset": d["asset"], "expected_pct": d.get("expected_net_pct"), "confidence": confidence(boot, model, L.vector(fx), b0)})
        except (KeyError, TypeError):
            pass
    conf = [c for c in conf if c["confidence"] is not None]
    hi = [(r["y"]) for r in rows if L.decide(model, r["x"])[0] and confidence(boot, model, r["x"], b0) >= 0.8] if boot else []
    lo = [(r["y"]) for r in rows if L.decide(model, r["x"])[0] and confidence(boot, model, r["x"], b0) < 0.8] if boot else []
    out["uncertainty"] = {"live_decisions": conf[-30:], "share_live_trades_below_80pct": round(sum(c["confidence"] < 0.8 for c in conf) / len(conf), 3) if conf else None,
                          "unseen_confident_mean_pct": _mean(hi), "unseen_confident_n": len(hi), "unseen_unsure_mean_pct": _mean(lo), "unseen_unsure_n": len(lo)}

    # 5 identical period: every strategy from U's start to now
    eq = _read_json(docs_dir / "equity.json", {}) or {}
    uj = _read_json(docs_dir / docs_name, {}) or {}
    cols, pts = eq.get("columns") or [], [p for p in (eq.get("points") or []) if p[0] >= inception]
    same = {}
    if pts:
        for j, c in enumerate(cols[1:], 1):
            v = [p[j] for p in pts if p[j] is not None]
            if v:
                peak, dd = v[0], 0.0
                for x in v:
                    peak = max(peak, x); dd = max(dd, 1 - x / peak)
                same[c] = {"start": v[0], "now": v[-1], "return_pct": round((v[-1] / v[0] - 1) * 100, 3), "max_drawdown_pct": round(dd * 100, 3)}
    ue = [p[1] for p in (uj.get("equity") or []) if p[0] >= inception]
    if ue:
        peak, dd = ue[0], 0.0
        for x in ue:
            peak = max(peak, x); dd = max(dd, 1 - x / peak)
        same[pid] = {"start": 10000.0, "now": ue[-1], "return_pct": round((ue[-1] / 10000.0 - 1) * 100, 3), "max_drawdown_pct": round(dd * 100, 3)}
    out["same_period"] = {"from": inception, "to": pts[-1][0] if pts else None, "strategies": same,
                          "note": "Each strategy's change since U started; the others began on 9 Dec with whatever they held then."}

    # 6 reversals and costs
    flips = [t for t in trades if str(t.get("exit_reason", "")).startswith("exit: new opposite")]
    gross = sum(abs(t.get("gross_pnl", 0)) for t in trades)
    costs = sum(t.get("fees", 0) + t.get("entry_slip_cost", 0) + t.get("exit_slip_cost", 0) for t in trades)
    hold = [(parse_time(t["exit_time"]) - parse_time(t["entry_time"])).total_seconds() / 3600 for t in trades if t.get("exit_time") and t.get("entry_time")]
    out["reversals_costs"] = {"closed_trades": len(trades), "reversals": len(flips), "reversal_net_pnl": round(sum(t["net_pnl"] for t in flips), 2),
                              "reversal_costs": round(sum(t.get("fees", 0) + t.get("entry_slip_cost", 0) + t.get("exit_slip_cost", 0) for t in flips), 2),
                              "fees_slippage_total": round(costs, 2), "funding_total": round(sum(t.get("funding", 0) for t in trades), 2),
                              "costs_vs_gross_moves": round(costs / gross, 3) if gross else None, "mean_hold_hours": _mean(hold),
                              "turnover_x": round(sum(abs(t.get("qty", 0) * t.get("entry_price", 0)) for t in trades) / 10000.0, 2)}

    # 7 interactions (pre-specified pairs; Holm across them), only once there is enough unseen data
    inter = {"status": _status(n, ep), "pairs": {}}
    if inter["status"] == "enough data":
        X, y = [r["x"] for r in rows], [r["y"] for r in rows]
        g = {}
        for i, r in enumerate(rows):
            g.setdefault(r["ep"], []).append(i)
        keys, rng, ps = list(g), random.Random(9), {}
        for a, b in (PAIRS_ASSET if asset else PAIRS):
            ia, ib = L.FEATURES.index(a), L.FEATURES.index(b)
            XX = [x + [x[ia] * x[ib]] for x in X]
            mu, sd = L._stats(XX)
            w = L._ridge(XX, y, 100.0, mu, sd)[1][-1]
            B = [L._ridge([XX[i] for i in ii], [y[i] for i in ii], 100.0, mu, sd)[1][-1]
                 for ii in ([i for k in rng.choices(keys, k=len(keys)) for i in g[k]] for _ in range(200))]
            p = min(1.0, 2 * min(sum(v > 0 for v in B), sum(v < 0 for v in B)) / len(B))
            inter["pairs"][f"{a} x {b}"] = {"weight": round(w, 4), "ci90": [_q(B, .05), _q(B, .95)], "p": round(p, 3)}
            ps[f"{a} x {b}"] = p
        for rank, (k, p) in enumerate(sorted(ps.items(), key=lambda kv: kv[1])):
            inter["pairs"][k]["p_holm"] = round(min(1.0, p * (len(ps) - rank)), 3)
    out["interactions"] = inter

    # 8 missed opportunities: what U did with each unseen forecast vs its hypothetical outcome
    by_event = {}
    for d in dec_list:
        by_event.setdefault(d["event_id"], []).append(d["action"])
    seen = [(r, by_event.get(r["id"])) for r in rows if r["id"] in by_event]
    took = [r["y"] for r, a in seen if {"buy", "short"} & set(a)]
    left = [r["y"] for r, a in seen if not {"buy", "short", "hold"} & set(a)]
    out["missed"] = {"considered": len(seen), "taken_n": len(took), "taken_mean_pct": _mean(took), "passed_n": len(left), "passed_mean_pct": _mean(left),
                     "passed_would_have_won": sum(1 for v in left if v > 0)}

    # 9 frozen challengers on the same unseen forecasts
    out["challengers"] = rule_challengers(rows, model, shadow) if asset else challengers(rows, model, shadow)
    return out


def run(ledger_dir, docs_dir, repo, now=None):
    """Hourly review of the per-asset portfolios UB and UG (the archived combined U keeps its last review)."""
    from .unified import SPLIT
    now, res = now or utcnow(), {}
    for pid, asset, _name, folder, page, model in SPLIT:
        path = docs_dir / page.replace(".json", "_review.json")
        old = _read_json(path, {}) or {}
        if old.get("generated") and now - parse_time(old["generated"]) < timedelta(minutes=EVERY_MIN):
            res[pid] = old
            continue
        out = review(ledger_dir.parent / folder, docs_dir, ledger_dir.parent / "gates" / "opportunities.json",
                     repo / "paper" / model, repo / "paper" / "unified_split_shadow.json", now, asset=asset, docs_name=page, pid=pid)
        if out:
            write_json_atomic(path, out)
        res[pid] = out
    return res
