#!/usr/bin/env python3
"""V2-P2: combine the Phase 1 variables that passed into separate Bitcoin and gold models, run the walk-forward Time
Machine simulation on the development period, score the pre-registered gates (research/v2/PHASE2_PREREG.md).
Run: python3 research/v2/p2/phase2.py [--export]  -> research/v2/p2/out/phase2.json (+ replay_v2_<asset>.json with --export)
Reads research/v2/p1/out/{vol,shock}.json for what passed. Holdout locked (sim.Data raises on it)."""
import os, sys, json, math, datetime as dt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "research", "timemachine"))
sys.path.insert(0, os.path.join(ROOT, "research", "v2", "p1"))
import sim, engine  # noqa: E402
import common as C, vol as V, shock as S  # noqa: E402

OUT = os.path.join(HERE, "out")
P1 = os.path.join(ROOT, "research", "v2", "p1", "out")
TARGET = {"btc": 0.40, "gold": 0.12}
PPY = {"btc": 365, "gold": 252}
RNG_SEED, REPS, BLOCK = 20261222, 2000, 20


def passed():
    vol = json.load(open(os.path.join(P1, "vol.json")))["results"]
    shk = json.load(open(os.path.join(P1, "shock.json")))
    out = {a: dict(V=[], M=None, D=[]) for a in ("btc", "gold")}
    for k, v in vol.items():
        name, a = k.split()
        if v.get("pass"):
            out[a]["V"].append(name)
    if "direction" in shk:
        for k, v in shk["direction"].items():
            if v.get("pass"):
                parts = k.split()
                out[parts[1]]["D"].append((parts[0], parts[2] if len(parts) > 2 else None))
        for k, v in shk["magnitude"].items():
            name, a = k.split()
            if v.get("pass") and (out[a]["M"] is None or name == "M2"):
                out[a]["M"] = name
    return out


def v2_session_variance(asset, terms):
    """{session date: variance forecast for that session, made at the previous close} from HAR + passing terms."""
    days, r, pk = V.prices(asset)
    y = np.abs(r)
    X = V.har_design(pk) if "V2" in terms else V.har_design(y)
    for t in terms:
        if t in ("V1", "V3", "V4", "V5"):
            X = np.c_[X, V.term_series(asset, t, days)]
    ok = np.isfinite(X).all(1)
    f = V.walk_forward(X, y, ok)
    return {d: max(v, 1e-4) ** 2 * math.pi / 2 for d, v in zip(days, f) if np.isfinite(v)}, days


def panel_vol(D, asset, hmap, sess_days):
    """Annualised V2 vol known at each panel day: forecast for the session after the latest known close."""
    ix = {d: i for i, d in enumerate(sess_days)}
    out = np.full(len(D.days), np.nan)
    for i, cd in enumerate(D.close_date):
        if cd is None:
            continue
        k = ix.get(dt.date.fromisoformat(cd))
        if k is None or k + 1 >= len(sess_days):
            continue
        h = hmap.get(sess_days[k + 1])
        if h is not None:
            out[i] = math.sqrt(h * PPY[asset])
    return out


def event_windows(D, asset, rows, hold=5):
    """{panel decision index of entry: event row}; entry mapped as in Phase 1 (gold: first panel day the event-day close is
    known, filled at the next close by the lag-1 simulator; BTC: panel day D+2, filled at the 00:00 price)."""
    idx = np.flatnonzero(D.decide)
    out = {}
    for e in rows:
        if asset == "gold":
            cands = [i for i in idx if D.close_date[i] == e["date"].isoformat()]
        else:
            tgt = e["date"] + dt.timedelta(days=2)
            cands = [i for i in idx if D.days[i] == tgt]
        if cands:
            m = int(np.searchsorted(idx, cands[0]))
            out[cands[0]] = (e, [idx[j] for j in range(m, min(m + hold, len(idx)))])
    return out


def build_positions(D, asset, v2vol, cfg, rows):
    px = D.px
    if asset == "btc":
        base = (np.nan_to_num(sim.mom(px, 30)) > 0).astype(float)
    else:
        base = (np.nan_to_num(sim.sma(px, 50)) > np.nan_to_num(sim.sma(px, 200))).astype(float)
    plain = base * np.nan_to_num(sim.vol_scale(D, TARGET[asset]))
    vsize = np.nan_to_num(np.clip(TARGET[asset] / np.where(v2vol > 0, v2vol, np.nan), 0, 1))
    vsized = base * vsize
    full = vsized.copy()
    win = event_windows(D, asset, rows) if (cfg["D"] or cfg["M"]) else {}
    for rule, typ in cfg["D"]:
        trades, _ = S.sign_rule(rows, asset, rule, [typ] if typ else None)
        sgn = {d: s for d, s, _, _ in trades}
        for i, (e, span) in win.items():
            s = sgn.get(e["date"], 0)
            for j in span:
                full[j] += s * vsize[j]
    full = np.clip(full, -1, 1)
    if cfg["M"]:
        preds = {}
        S.magnitude(rows, asset, cfg["M"], preds)
        for i, (e, span) in win.items():
            if e["date"] in preds:
                mult = float(np.clip(1 / max(preds[e["date"]][0], 1e-9), 0.5, 1.0))
                for j in span:
                    full[j] *= mult
    return dict(plain=plain, vsized=vsized, full=full)


def alpha_boot(y, x, seed):
    X = np.column_stack([np.ones(len(x)), x])
    a = np.linalg.lstsq(X, y, rcond=None)[0][0] * 365
    rng = np.random.default_rng(seed)
    n, nb = len(y), len(y) // BLOCK
    starts = rng.integers(0, n - BLOCK, size=(REPS, nb))
    bs = np.empty(REPS)
    for k in range(REPS):
        ix = (starts[k][:, None] + np.arange(BLOCK)).ravel()
        bs[k] = np.linalg.lstsq(X[ix], y[ix], rcond=None)[0][0] * 365
    return dict(alpha_pct=round(a * 100, 2), ci90=[round(float(np.percentile(bs, 5)) * 100, 2), round(float(np.percentile(bs, 95)) * 100, 2)],
                p_one_sided=round(float(np.mean(bs <= 0)), 4))


def window(D):
    i0 = next(i for i, d in enumerate(D.days) if d >= sim.DEV[0])
    i1 = max(i for i in range(len(D.days)) if D.days[i] <= sim.DEV[1] and not np.isnan(D.ret_exec[i]))
    return i0, i1 + 1


def run_asset(asset, cfg, export=False, stress=1.0):
    D = sim.Data(asset)
    if stress != 1.0:
        D.cfg = dict(D.cfg, fee=D.cfg["fee"] * stress, slip=D.cfg["slip"] * stress, vol_slip=D.cfg["vol_slip"] * stress)
    hmap, sess = v2_session_variance(asset, cfg["V"])
    v2vol = panel_vol(D, asset, hmap, sess)
    rows = S.build_events(asset) if (cfg["D"] or cfg["M"]) else []
    P = build_positions(D, asset, v2vol, cfg, rows)
    res = {k: sim.run(D, w, lab, band=0.1) for k, (w, lab) in
           {"plain": (P["plain"], "Plain (base rule, EWMA vol target)"), "vsized": (P["vsized"], "V-sized"),
            "full": (P["full"], "V2 full")}.items()}
    res["bh"] = sim.run(D, np.ones(len(D.px)), "Buy and hold")
    expo = float(np.abs(res["full"]["held"][window(D)[0]:window(D)[1]]).mean())
    res["exp_hold"] = sim.run(D, np.ones(len(D.px)) * expo, "Exposure-matched hold (V2 full's average exposure)")
    # learner with the V2 vol forecast (vol replaced only in sizing/labels; factors keep their own definitions)
    orig = engine.factor_matrix
    engine.factor_matrix = lambda DD, _o=orig: (*_o(DD)[:3], np.where(np.isfinite(v2vol), v2vol, _o(DD)[3]))
    try:
        R = engine.simulate(asset, D=D)
    finally:
        engine.factor_matrix = orig
    R0 = engine.simulate(asset, D=D)  # existing learner (EWMA vol), for comparison
    res["learn_v2"], res["frozen_v2"] = R["res_l"], R["res_f"]
    res["learn_tm"], res["frozen_tm"] = R0["res_l"], R0["res_f"]
    i0, i1 = window(D)
    bh = res["bh"]["net"][i0:i1]
    M = {k: sim.metrics(D, v) for k, v in res.items()}
    seed = RNG_SEED + (0 if asset == "btc" else 1)
    g = dict(
        G1=alpha_boot(res["full"]["net"][i0:i1] - res["plain"]["net"][i0:i1], bh, seed),
        G2=dict(sharpe_v2=M["full"]["sharpe"], sharpe_exp_hold=M["exp_hold"]["sharpe"], maxdd_v2=M["full"]["maxdd_pct"],
                maxdd_exp_hold=M["exp_hold"]["maxdd_pct"]),
        G3=alpha_boot(res["full"]["net"][i0:i1], bh, seed + 10),
        G4=alpha_boot(res["learn_v2"]["net"][i0:i1] - res["frozen_v2"]["net"][i0:i1], bh, seed + 20),
        attribution=dict(V_sized_minus_plain=alpha_boot(res["vsized"]["net"][i0:i1] - res["plain"]["net"][i0:i1], bh, seed + 30),
                         full_minus_V_sized=alpha_boot(res["full"]["net"][i0:i1] - res["vsized"]["net"][i0:i1], bh, seed + 40)))
    g["G2"]["pass"] = bool(g["G2"]["sharpe_v2"] > g["G2"]["sharpe_exp_hold"] and g["G2"]["maxdd_v2"] > g["G2"]["maxdd_exp_hold"])
    g["G3"]["pass"] = bool(g["G3"]["ci90"][0] > 0)
    g["G4"]["pass"] = bool(g["G4"]["ci90"][0] > 0)
    out = dict(config=dict(V=cfg["V"], M=cfg["M"], D=[f"{r} {t or ''}".strip() for r, t in cfg["D"]]), metrics=M, gates=g)
    if export:
        rep = engine.export(asset, R)
        rep["meta"]["notice"] = ("V2 research model, development period Jan 2020 – Jun 2025 (not live): the Time Machine learner with "
                                 "the Intelligence V2 volatility forecast. Each decision uses only data published before it; fees, "
                                 "slippage and funding included. Jul 2025 onward is locked for the final test.")
        rep["meta"]["run_id"] = rep["meta"]["run_id"].replace("tm-", "v2-")
        rep["meta"]["v2_full_summary"] = dict(model=M["full"], plain=M["plain"], config=out["config"])
        out["replay"] = rep
    return out


def main(export=False):
    cfg = passed()
    res = {a: run_asset(a, cfg[a], export) for a in ("btc", "gold")}
    stress = {a: {k: v for k, v in run_asset(a, cfg[a], False, 2.0)["metrics"].items() if k in ("plain", "vsized", "full")}
              for a in ("btc", "gold")}
    adj = C.holm({a: res[a]["gates"]["G1"]["p_one_sided"] for a in res})
    for a in res:
        g = res[a]["gates"]
        g["G1"]["p_holm"] = adj[a]
        g["G1"]["pass"] = bool(g["G1"]["ci90"][0] > 0 and adj[a] < 0.05)
        res[a]["phase2_pass"] = bool(g["G1"]["pass"] and g["G2"]["pass"] and g["G3"]["pass"])
        res[a]["metrics_cost_x2"] = stress[a]
    os.makedirs(OUT, exist_ok=True)
    for a in res:
        rep = res[a].pop("replay", None)
        if rep:
            json.dump(rep, open(os.path.join(OUT, f"replay_v2_{a}.json"), "w"), separators=(",", ":"),
                      default=lambda o: o.item() if hasattr(o, "item") else str(o))
    json.dump(dict(prereg="research/v2/PHASE2_PREREG.md (V2-P2)", passed_phase1=cfg, results=res),
              open(os.path.join(OUT, "phase2.json"), "w"), indent=1, default=str)
    for a in res:
        print(f"\n{a}: config {res[a]['config']}  PHASE 2 PASS: {res[a]['phase2_pass']}")
        for k in ("plain", "vsized", "full", "learn_v2", "frozen_v2", "learn_tm", "frozen_tm", "bh", "exp_hold"):
            m = res[a]["metrics"][k]
            print(f"  {m['label'][:48]:48s} total {m['total_pct']:8.1f}%  Sharpe {m['sharpe']:5.2f}  maxDD {m['maxdd_pct']:6.1f}%  expo {m['exposure']}  cost {m['cost_pct_yr']}%/y")
        for k, v in res[a]["gates"].items():
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main(export="--export" in sys.argv)
