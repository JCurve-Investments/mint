#!/usr/bin/env python3
"""Hybrid MINT decision layer (HYB-1; research/hybrid/ARCHITECTURE.md, PREREG_HYB1.md, engine/SPEC.md).

Run:  python3 research/hybrid/engine/hybrid.py            -> out/hybrid_<asset>.json, out/journal_<asset>_<variant>.csv,
                                                            out/params_<asset>_<variant>.json
Development period only (sim.Data raises on the holdout). Every feature value at panel day i uses data known at i.
Forward use: features(D) + decide(i, F, params) with params from out/params_*.json (FWD-HYB wrapper, thread F).
"""
import os, sys, json, math, csv, glob
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
for p in ("research/timemachine", "research/v2/p1", "research/v2/p2", "research/v3/unified"):
    sys.path.insert(0, os.path.join(ROOT, p))
import sim, engine, phase2, u3  # noqa: E402
import common as C  # noqa: E402

OUT = os.path.join(HERE, "out")
CTX = {}  # per-asset run context for export_replay.py
H = 5
LAMS = (1.0, 10.0, 100.0, 1000.0)
MIN_ROWS = 500
CLIP = 5.0  # amendment 2: standardised features clipped to [-5, 5]
TARGET = u3.TARGET
_lg = lambda v: np.log(np.clip(v, 1e-6, None))
# amendment 5: WS-D columns admitted as stack features (file stem, model, column, transform)
D_COMPONENTS = [("h1_crash", "H1_crowd", "p_crash_10d", lambda v: _logit(v)),
                ("h2_flow", "H2_flow", "p_up_1", lambda v: _logit(v)),
                ("h2_flow", "H2_flow", "flow_imb_z_24h", lambda v: v),
                ("h3_event", "H3_premium", "event_premium", lambda v: v),
                ("h4_eventvar", "H4_eventvar", "event_mult", _lg),
                ("h6_regime", "H6_regime", "size_mult", lambda v: v)]
START = u3.START


# ---------------------------------------------------------------- features
def _z_roll(x, win):
    out = np.full(len(x), np.nan)
    for i in range(win, len(x)):
        s = x[i - win:i + 1]
        s = s[np.isfinite(s)]
        if len(s) > win // 3 and s.std() > 0:
            out[i] = (x[i] - s.mean()) / s.std()
    return out


def _logit(p):
    p = np.clip(p, 0.01, 0.99)
    return np.log(p / (1 - p))


def features(D, frozen_components=False):
    """{name: (group, array)}; group in {'quant', 'econ', 'inter'}. All known at the 00:00 UTC decision of each day."""
    a, n = D.asset, len(D.days)
    hmap, sess = phase2.v2_session_variance(a, ["V2"])
    hvol = phase2.panel_vol(D, a, hmap, sess) if a == "btc" else u3.ewma_vol(D)
    ids, X = u3.ml_features(D, hvol)
    base = dict(zip(ids, X.T))
    F = {}
    F["q_trend"] = ("quant", 2 * u3.base_signal(D) - 1)
    F["q_mom_z"] = ("quant", base["f7_mom_z"])
    F["q_below_high"] = ("quant", base["f8_below_high"])
    if a == "btc":
        F["q_vol_ratio"] = ("quant", base["f1_range_vs_ewma"])
        fd = D.funding_daily
        F["q_funding7"] = ("quant", np.r_[np.full(6, np.nan), np.convolve(fd, np.ones(7) / 7, "valid")])
        F["e_spx_3m"] = ("econ", base["f9_spx_3m"])
    else:
        F["q_cot_z"] = ("quant", _z_roll(D.macro["cot_mm_net"], 3 * 365))
        F["e_ry_3m"] = ("econ", base["f9_ry_3m"])
        F["e_dxy_3m"] = ("econ", base["f10_dxy_3m"])
    F["e_release7"] = ("econ", base["f2_release_next5"])
    for nm in ("hawkish", "dovish", "riskoff", "growth"):
        F[f"e_shock_{nm}"] = ("econ", base[f"f_shock_{nm}"])
    F["e_vix_z"] = ("econ", _z_roll(D.macro["y_vix"], 365))
    # DIR-1 walk-forward direction components (failed their own gate; the stack decides their weight)
    path = os.path.join(ROOT, f"research/v3/unified/inputs/direction_{a}.csv")
    if os.path.exists(path):
        models = sorted({r["model"] for r in csv.DictReader(open(path)) if not r["model"].endswith("_frozen")})
        for m in models:
            mm = m + "_frozen" if frozen_components else m
            f = u3.read_forecasts(os.path.relpath(path, ROOT), mm, D)  # amendment 2: no frozen twin -> no feature
            if f and f"p_up_{H}" in f:
                F[f"q_{m}"] = ("quant", _logit(f[f"p_up_{H}"]))
    # WS-D components (amendment 5): fixed model/column list, outcome columns never read
    for fname, model, col, tf in D_COMPONENTS:
        path = os.path.join(ROOT, f"research/hybrid/quant/out/{fname}_{a}.csv")
        if not os.path.exists(path):
            continue
        mm = model + "_frozen" if frozen_components else model
        ix = {d.isoformat(): i for i, d in enumerate(D.days)}
        v = np.full(n, np.nan)
        for r in csv.DictReader(open(path)):
            if r["model"] == mm and r["date"] in ix and r.get(col) not in ("", None):
                v[ix[r["date"]]] = float(r[col])
        if np.isfinite(v).any():
            F[f"q_{model}_{col}"] = ("quant", tf(v))
    # delivered hybrid components (WS-B/C/D): any numeric column in research/hybrid/*/out/forecasts_<asset>.csv
    for path in sorted(glob.glob(os.path.join(ROOT, f"research/hybrid/*/out/forecasts_{a}.csv"))):
        comp = path.split(os.sep)[-3]
        if comp in ("quant", "engine"):
            continue
        rows = list(csv.DictReader(open(path)))
        models = sorted({r["model"] for r in rows if not r["model"].endswith("_frozen")})
        for m in models:
            mm = m + "_frozen" if frozen_components and any(r["model"] == m + "_frozen" for r in rows) else m
            f = u3.read_forecasts(os.path.relpath(path, ROOT), mm, D)
            # amendment 8: rows flagged insample=1 were fitted on later data (look-ahead): treat as missing
            ins = (f or {}).get("insample")
            mask = np.nan_to_num(ins) >= 0.5 if ins is not None else None
            for k, v in (f or {}).items():
                if mask is not None:
                    v = np.where(mask, np.nan, v)
                if "realised" in k or "NOT_A_FEATURE" in k or k == "insample":
                    continue
                grp = "econ" if comp in ("anticipation", "latency") or k.startswith(("ant_", "surprise_")) else "quant"
                F[f"{grp[0]}_{comp}_{m}_{k}"] = (grp, v)
    # pre-registered interactions
    pos = F.get("q_funding7", F.get("q_cot_z"))[1]
    F["i_release_x_pos"] = ("inter", F["e_release7"][1] * np.nan_to_num(_z_roll(pos, 365)))
    F["i_trend_x_vix"] = ("inter", F["q_trend"][1] * np.nan_to_num(F["e_vix_z"][1]))
    shock_any = sum(F[f"e_shock_{nm}"][1] for nm in ("hawkish", "dovish", "riskoff", "growth"))
    F["i_shock_x_mom"] = ("inter", shock_any * np.nan_to_num(F["q_mom_z"][1]))
    return F, hvol


# ---------------------------------------------------------------- targets
def targets(D):
    f = u3.fwd_returns(D, H)
    sig = u3.ewma_vol(D) / math.sqrt(D.cfg["ppy"]) * math.sqrt(H)
    z = f / np.where(sig > 0, sig, np.nan)
    idx = np.flatnonzero(D.decide)
    L = D.cfg["lag"]
    known = np.full(len(D.days), 10 ** 9)
    for m in range(len(idx) - H - L):
        known[idx[m]] = idx[m + H + L]
    return z, f, sig, known


# ---------------------------------------------------------------- fitting
def ridge(X, y, lam, wt=None, prior=None):
    """Weighted ridge; shrinks toward `prior` (default 0) instead of zero when given."""
    Z = np.c_[np.ones(len(X)), X]
    wt = np.ones(len(y)) if wt is None else wt
    R = lam * np.eye(Z.shape[1]); R[0, 0] = 0
    pr = np.zeros(Z.shape[1]) if prior is None else prior
    return np.linalg.solve((Z * wt[:, None]).T @ Z + R, (Z * wt[:, None]).T @ y + R @ pr)


def fit_stack(X, z, up, rows, wt=None, prior=None):
    """Standardise on rows; choose lambda on the last 20% (time order); refit on all rows."""
    mu, sd = np.nanmean(X[rows], 0), np.nanstd(X[rows], 0)
    sd[~np.isfinite(sd) | (sd == 0)] = 1.0
    mu[~np.isfinite(mu)] = 0.0
    Xs = np.clip(np.nan_to_num((X - mu) / sd), -CLIP, CLIP)
    k = int(len(rows) * 0.8)
    tr, va = rows[:k], rows[k:]
    W = None if wt is None else wt[rows]
    best = min(LAMS, key=lambda l: float(np.mean((z[va] - np.c_[np.ones(len(va)), Xs[va]] @ ridge(Xs[tr], z[tr], l, None if W is None else W[:k], prior)) ** 2)))
    w = ridge(Xs[rows], z[rows], best, W, prior)
    wl = C.logistic_fit(Xs[rows], up[rows], C=1.0 / best)
    return dict(mu=mu, sd=sd, w=w, wl=wl, lam=best, n=int(len(rows)))


def predict(P, x):
    xs = np.clip(np.nan_to_num((x - P["mu"]) / P["sd"]), -CLIP, CLIP)
    mu_z = float(P["w"][0] + xs @ P["w"][1:])
    p_up = float(C.logistic_predict(P["wl"], xs[None, :])[0])
    return mu_z, p_up, xs * P["w"][1:]


def walk(D, F, names, mode):
    """mode: 'frozen' (fit once at first day >= DEV start) | 'quarterly'. Returns per-day mu_z, p_up, contrib, fits."""
    n = len(D.days)
    X = np.column_stack([F[k][1] for k in names])
    z, f, sig, known = targets(D)
    up = (f > 0).astype(float)
    okrow = D.decide & np.isfinite(z)
    cut = next(i for i, d in enumerate(D.days) if d >= sim.DEV[0])
    ev = u3.ewma_vol(D)
    med = np.array([np.nanmedian(ev[max(0, j - 365):j + 1]) for j in range(n)])
    hi_vol = (ev > med).astype(int)  # known at i
    mu_z, p_up = np.full(n, np.nan), np.full(n, np.nan)
    contrib = np.zeros((n, len(names)))
    P, fits, last = None, [], None
    for i in np.flatnonzero(D.decide):
        if i < cut:
            continue
        key = (D.days[i].year, (D.days[i].month - 1) // 3) if mode != "adaptive" else (D.days[i].year, D.days[i].month)
        if P is None or (mode in ("quarterly", "adaptive", "regime") and key != last):
            last = key
            rows = np.flatnonzero(okrow & (known <= i))
            if len(rows) >= MIN_ROWS:
                if mode == "adaptive":  # amendment 6: time-decayed rows, half-life 730 days, monthly refit
                    age = np.array([(D.days[i] - D.days[r]).days for r in range(n)], float)
                    P = fit_stack(X, z, up, rows, wt=0.5 ** (age / 730.0))
                elif mode == "regime":  # amendment 6: per-volatility-regime stacks shrunk toward the pooled stack
                    P = fit_stack(X, z, up, rows)
                    P["reg"] = {}
                    for g in (0, 1):
                        rr = rows[hi_vol[rows] == g]
                        if len(rr) >= 250:
                            Q = fit_stack(X, z, up, rr, prior=np.r_[P["w"][0], P["w"][1:] * P["sd"] / P["sd"]])
                            P["reg"][g] = Q
                else:
                    P = fit_stack(X, z, up, rows)
                fits.append(dict(date=str(D.days[i]), n=P["n"], lam=P["lam"],
                                 w={k: round(float(v), 4) for k, v in zip(names, P["w"][1:])}))
        if P is None:
            continue
        PP = P.get("reg", {}).get(int(hi_vol[i]), P) if mode == "regime" else P
        mu_z[i], p_up[i], contrib[i] = predict(PP, X[i])
    return dict(mu_z=mu_z, p_up=p_up, contrib=contrib, fits=fits, P=P, names=names, sig=sig)


# ---------------------------------------------------------------- decision
def skill_gate(D, S, win=250):
    """Amendment 4: overlay allowed at day i only if the stack's own past out-of-sample predictions (those whose outcome
    is known at i) show positive skill: rank correlation of mu_z with realised z over the last `win` known predictions,
    one-sided p < 0.05 (normal approximation)."""
    z, f, sig, known = targets(D)
    n = len(D.days)
    ok = np.zeros(n, bool)
    pred = np.flatnonzero(np.isfinite(S["mu_z"]) & np.isfinite(z))
    for i in np.flatnonzero(D.decide):
        past = pred[known[pred] <= i][-win:]
        if len(past) < 100:
            continue
        a = np.argsort(np.argsort(S["mu_z"][past])); b = np.argsort(np.argsort(z[past]))
        rho = np.corrcoef(a, b)[0, 1]
        ok[i] = rho * math.sqrt(len(past) - 1) > 1.645
    return ok


def positions(D, S, hvol, anchored=True, gate=None):
    """anchored (amendment 3, v1): the quant base rule is the default; the stack overrides it only when its expected
    5-session return clears the round-trip cost (veto a base long after 2 days with mu_r < -c; enter when base is flat
    and mu_r > c). anchored=False is the v0 rule (stack decides alone)."""
    n, a = len(D.days), D.asset
    base = u3.base_signal(D)
    c = 2 * (D.cfg["fee"] + D.cfg["slip"])
    mu_r = S["mu_z"] * S["sig"]
    size = np.nan_to_num(np.clip(TARGET[a] / np.where(hvol > 0, hvol, np.nan), 0, 1))
    w, state, bad = np.zeros(n), 0, 0
    eq, peak = 1.0, 1.0
    done = np.flatnonzero(D.decide)  # brake clock: a decision's return counts once its closing price is known (gold: one session later)
    m = -1
    for i in range(n):
        if D.decide[i]:
            m += 1
            j = m - 1 - D.cfg["lag"]
            if j >= 0:
                eq *= 1 + w[done[j]] * np.nan_to_num(D.ret_exec[done[j]])
                peak = max(peak, eq)
        if not D.decide[i] or not np.isfinite(mu_r[i]):
            w[i] = w[i - 1] if i else 0.0
            continue
        if gate is not None and not gate[i]:
            state, bad = int(base[i] > 0), 0
        elif anchored:
            if base[i] > 0:
                bad = bad + 1 if mu_r[i] < -c else 0
                state = 0 if bad >= 2 else 1
            else:
                if state == 0 and mu_r[i] > c:
                    state, bad = 1, 0
                elif state == 1:
                    bad = bad + 1 if mu_r[i] <= 0 else 0
                    if bad >= 2:
                        state, bad = 0, 0
        elif state == 0 and mu_r[i] > c:
            state, bad = 1, 0
        elif state == 1:
            bad = bad + 1 if mu_r[i] <= 0 else 0
            if bad >= 2:
                state, bad = 0, 0
        brake = 0.5 if eq < 0.85 * peak else 1.0
        w[i] = state * size[i] * brake
    return w, mu_r


def champion_challenger(D, w_champ, w_chal, win=250, seed=20261221):
    """Amendment 6: start with the frozen champion; each month switch to the other series if, over the last `win`
    decision days whose returns are known, its net-return advantage has a 90% block-bootstrap lower bound > 0."""
    rc, rh = sim.run(D, w_champ, band=0.1)["net"], sim.run(D, w_chal, band=0.1)["net"]
    n = len(D.days)
    out, cur, last, switches = np.array(w_champ, float), 0, None, []
    rng = np.random.default_rng(seed)
    for i in range(n):
        key = (D.days[i].year, D.days[i].month)
        if D.decide[i] and key != last and i > win + 30:
            last = key
            d = (rh - rc)[i - win:i - 1] * (1 if cur == 0 else -1)
            b = np.array([np.mean(np.concatenate([d[s:s + 20] for s in rng.integers(0, len(d) - 20, len(d) // 20)])) for _ in range(500)])
            if np.quantile(b, 0.05) > 0:
                cur = 1 - cur
                switches.append(str(D.days[i]))
        out[i] = (w_chal if cur else w_champ)[i]
    return out, switches


def journal(D, S, w, mu_r, path):
    names = S["names"]
    with open(path, "w", newline="") as fh:
        wr = csv.writer(fh)
        wr.writerow(["date", "position", "p_up", "mu_r", "abstain", "outcome_5d", "reason"] + [f"contrib_{k}" for k in names])
        f5 = u3.fwd_returns(D, H)
        for i in np.flatnonzero(D.decide):
            if not np.isfinite(S["mu_z"][i]):
                continue
            top = sorted(zip(names, S["contrib"][i]), key=lambda t: -abs(t[1]))[:3]
            reason = "; ".join(f"{k} {v:+.2f}" for k, v in top)
            wr.writerow([D.days[i], round(w[i], 4), round(S["p_up"][i], 4), round(mu_r[i], 5), int(w[i] == 0),
                         "" if not np.isfinite(f5[i]) else round(f5[i], 5), reason] + [round(v, 4) for v in S["contrib"][i]])


def save_params(S, asset, variant):
    P = S["P"]
    if P is None:
        return
    json.dump(dict(asset=asset, variant=variant, h=H, names=S["names"], mu=P["mu"].tolist(), sd=P["sd"].tolist(),
                   w=P["w"].tolist(), wl=P["wl"].tolist(), lam=P["lam"], n=P["n"], fits=S["fits"]),
              open(os.path.join(OUT, f"params_{asset}_{variant}.json"), "w"), indent=1)


# ---------------------------------------------------------------- evaluation
def regimes(D):
    """Evaluation-only labels: trailing 63-session return and vol terciles over the dev period."""
    r63 = sim.mom(D.px, 63)
    v = u3.ewma_vol(D)
    m = u3.dev_mask(D) & np.isfinite(r63) & np.isfinite(v)
    rq = np.nanquantile(r63[m], [1 / 3, 2 / 3])
    vq = np.nanquantile(v[m], 2 / 3)
    lab = np.where(v > vq, "volatile", np.where(r63 > rq[1], "bull", np.where(r63 < rq[0], "bear", "sideways")))
    return np.where(m, lab, "")


def direction_stats(D, p, mask):
    f = u3.fwd_returns(D, H)
    ok = mask & D.decide & np.isfinite(f) & (f != 0) & np.isfinite(p)
    y = (f[ok] > 0).astype(float)
    hit = ((p[ok] > 0.5) == (y > 0.5)).mean()
    clim = np.array([y[:k].mean() if k > 50 else 0.5 for k in range(len(y))])
    brier, bclim = float(np.mean((p[ok] - y) ** 2)), float(np.mean((clim - y) ** 2))
    calls_up = (p[ok] > 0.5).mean()
    same_mix = calls_up * y.mean() + (1 - calls_up) * (1 - y.mean())
    slope = float(np.polyfit(p[ok] - p[ok].mean(), y, 1)[0]) if p[ok].std() > 0 else float("nan")
    return dict(n=int(ok.sum()), hit_pct=round(100 * hit, 2), same_mix_pct=round(100 * same_mix, 2),
                brier=round(brier, 4), brier_skill=round(1 - brier / bclim, 4), calib_slope=round(slope, 2))


def run_asset(asset):
    D = sim.Data(asset, start=START[asset])
    mask = u3.dev_mask(D)
    F, hvol = features(D)
    Ff, _ = features(D, frozen_components=True)
    allk = list(F)
    econ = [k for k in allk if F[k][0] == "econ"]
    out, W = {}, {}
    S = {"HYB": walk(D, F, allk, "quarterly"), "HYBF": walk(D, Ff, list(Ff), "frozen"), "INT": walk(D, F, econ, "quarterly"),
         "ADAPT": walk(D, F, allk, "adaptive"), "REGIME": walk(D, F, allk, "regime")}
    labels = {"HYB": "Hybrid (quarterly learning)", "HYBF": "Hybrid frozen", "INT": "Intelligence only",
              "ADAPT": "Hybrid, adaptive weights", "REGIME": "Hybrid, regime weights"}
    for v, s in list(S.items()):
        w0, _ = positions(D, s, hvol, anchored=False)
        W[v + "_v0"] = (w0, labels[v] + ", v0 stack alone")
        w1, _ = positions(D, s, hvol)
        W[v + "_v1"] = (w1, labels[v] + ", v1 ungated override")
        g = skill_gate(D, s)
        out.setdefault("gate_open_pct", {})[v] = round(100 * float(g[u3.dev_mask(D) & D.decide].mean()), 1)
        w, mu_r = positions(D, s, hvol, gate=g)
        W[v] = (w, labels[v])
        journal(D, s, w, mu_r, os.path.join(OUT, f"journal_{asset}_{v}.csv"))
        save_params(s, asset, v)
        out.setdefault("direction", {})[v] = direction_stats(D, s["p_up"], mask)
        out.setdefault("fits", {})[v] = s["fits"][-1] if s["fits"] else None
    wcc, sw = champion_challenger(D, W["HYBF"][0], W["HYB"][0])
    W["CC"] = (wcc, "Hybrid, champion-challenger")
    out["cc_switches"] = sw
    W["QNT"] = (u3.base_signal(D) * np.nan_to_num(sim.vol_scale(D, TARGET[asset])), "Quant only (conventional base)")
    D0 = D if START[asset] == "2014-09-18" else sim.Data(asset)
    R = engine.simulate(asset, D=D0)
    j = {d: i for i, d in enumerate(D0.days)}
    W["ORIG"] = (np.array([R["w_l"][j[d]] if d in j else 0.0 for d in D.days]), "Original MINT (TM learner)")
    W["BH"] = (np.ones(len(D.days)), "Buy and hold")
    res = {k: sim.run(D, w, lab, band=0.1) for k, (w, lab) in W.items()}
    reg = regimes(D)
    i0, i1 = phase2.window(D)
    for k, r in res.items():
        m = sim.metrics(D, r)
        m["by_regime_ann_pct"] = {g: round(float(r["net"][(reg == g)].mean() * 365 * 100), 1) for g in ("bull", "bear", "sideways", "volatile")}
        m["cost_share_of_gross_pct"] = round(100 * r["cost"][i0:i1].sum() / max(abs(r["gross"][i0:i1]).sum(), 1e-9), 1)
        out.setdefault("metrics", {})[k] = m
    # gates G1 (HYB vs QNT) and G2 (HYB vs HYBF): annualised excess, paired block bootstrap
    for g, (a_, b_) in {"G1_HYB_vs_QNT": ("HYB", "QNT"), "G2_HYB_vs_HYBF": ("HYB", "HYBF"), "INT_vs_QNT": ("INT", "QNT"),
                        "G2_ADAPT_vs_HYBF": ("ADAPT", "HYBF"), "G2_REGIME_vs_HYBF": ("REGIME", "HYBF"), "G2_CC_vs_HYBF": ("CC", "HYBF"),
                        "v0_HYB_vs_QNT": ("HYB_v0", "QNT"), "v1_HYB_vs_QNT": ("HYB_v1", "QNT"), "HYBF_vs_QNT": ("HYBF", "QNT")}.items():
        d = (res[a_]["net"] - res[b_]["net"])[i0:i1] * 365
        out.setdefault("gates", {})[g] = u3.paired_boot(d, 20261221)
    out["features"] = {k: F[k][0] for k in allk}
    CTX[asset] = dict(D=D, F=F, S=S, W=W, res=res, hvol=hvol, reg=reg)
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    res = {}
    for a in sys.argv[1:] or ("btc", "gold"):
        res[a] = run_asset(a)
        json.dump(res[a], open(os.path.join(OUT, f"hybrid_{a}.json"), "w"), indent=1, default=float)
        print(a, json.dumps({k: res[a]["metrics"][k] for k in res[a]["metrics"]}, default=float)[:3000])
        print(a, "gates", json.dumps(res[a]["gates"], default=float))
        print(a, "direction", json.dumps(res[a]["direction"]))


if __name__ == "__main__":
    main()
