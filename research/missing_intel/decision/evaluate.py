#!/usr/bin/env python3
"""MI-1 Track E evaluation (PREREG.md). Writes results.json and journal_example.csv. Development period only."""
import csv, contextlib, io, time
from decide import *
import phase2
sys.path.insert(0, os.path.join(ROOT, "research/hybrid/engine"))
CACHE = "/tmp/mi1/decision"; SEED = 20261223
ABL = {"no_cvar": dict(no_cvar=True), "no_cost_term": dict(no_cost=True), "no_tbill": dict(no_rf=True),
       "no_mean_uncertainty": dict(no_mean_unc=True), "normal_shape": dict(normal=True), "no_trend_state": dict(no_state=True),
       "unshrunk_premium": dict(no_shrink=True), "margin_0": dict(margin=0.0), "margin_1": dict(margin=1.0)}


def prior_systems(asset, D):
    """Ridge v0, HYBF, TM learner exposures from the unmodified hybrid engine (its output folder redirected to /tmp)."""
    f = f"{CACHE}/hyb_{asset}.npz"
    if not os.path.exists(f):
        os.makedirs(CACHE, exist_ok=True)
        import hybrid as Hy
        Hy.OUT = CACHE
        Hy.run_asset(asset); X = Hy.CTX[asset]
        assert X["D"].days == D.days
        np.savez(f, RIDGE_v0=X["W"]["HYB_v0"][0], HYBF=X["W"]["HYBF"][0], TM=X["W"]["ORIG"][0], reg=X["reg"])
    z = np.load(f, allow_pickle=False)
    return {k: z[k] for k in ("RIDGE_v0", "HYBF", "TM")}, z["reg"]


def credited(D, r):
    r = dict(r); r["net"] = r["net"] + np.where(r["valid"], D.rf / 365 * (1 - MARGIN * np.abs(r["held"])), 0)
    return r


def episodes(held, lg):
    out, cur = [], None
    for h, x in zip(held, lg):
        if abs(h) > 1e-9: cur = (cur or 0.0) + x
        elif cur is not None: out.append(cur); cur = None
    return np.sort(out + ([cur] if cur is not None else []))[::-1]


def summary(D, r, reg, i0, i1):
    n, h = r["net"][i0:i1], r["held"][i0:i1]
    m = sim.metrics(D, r); m.pop("start"); m.pop("end"); m.pop("label")
    cr = credited(D, r); m2 = sim.metrics(D, cr)
    ep = episodes(h, np.log1p(n)); yrs = (i1 - i0) / 365; tot = np.log1p(n).sum()
    m.update(sortino=u3.sortino(n), cash_time_pct=round(100 * float((np.abs(h) < 1e-9).mean()), 1),
             cagr_with_tbill=m2["cagr_pct"], sharpe_excess_tbill=round(float((cr["net"][i0:i1] - D.rf[i0:i1] / 365).mean() / n.std() * math.sqrt(365)), 2) if n.std() else 0,
             actions=action_counts(D, r["held"], i0, i1), by_year=sim.by_year(D, r),
             by_regime_ann_pct={g: round(float(r["net"][reg == g].mean() * 36500), 1) for g in ("bull", "bear", "sideways", "volatile")},
             trades=len(ep), cagr_without_best5=round(100 * (math.exp((tot - ep[:5].sum()) / yrs) - 1), 1))
    return m


def compare(D, ra, rb, bh, i0, i1, seed):
    d = (credited(D, ra)["net"] - credited(D, rb)["net"])[i0:i1]
    if np.abs(d).max() < 1e-12: return dict(identical=True, alpha_pct=0.0, p_one_sided=1.0)
    a = u3.boot_alpha(d, bh, seed); raw = u3.paired_boot(d * 36500, seed)
    X = np.c_[np.ones(len(bh)), bh]; res = d - X @ np.linalg.lstsq(X, d, rcond=None)[0]
    te, yrs = res.std() * math.sqrt(365) * 100, len(d) / 365
    a.update(raw_diff_pct=round(raw["mean"], 2), raw_ci90=[round(x, 2) for x in raw["ci90"]], raw_p=raw["p_one_sided"],
             tracking_error_pct=round(te, 2), mde80_pct=round(2.486 * te / math.sqrt(yrs), 2), n_days=len(d))
    return a


def dist_points(D, M, P, i):
    s = M["base"][i]; v = M["vol"][i]
    return P[s]["post"] * v * H / D.cfg["ppy"] + v * math.sqrt(H / D.cfg["ppy"]) * M["shape"][i, s]


def crps_series(D, M, P, days):
    t = (np.arange(NQ) + 0.5) / NQ; out = np.full(len(D.days), np.nan); pit_ = out.copy()
    ew = u3.ewma_vol(D) * math.sqrt(H / D.cfg["ppy"])
    for i in days:
        q = dist_points(D, M, P, i); y = M["fwd"][i]
        out[i] = 2 * np.mean(np.maximum(t * (y - q), (t - 1) * (y - q))) / ew[i]; pit_[i] = np.mean(q < y)
    return out, pit_


def run(asset, stress, full):
    D = load(asset, stress); P = premium(asset); i0, i1 = phase2.window(D)
    ML, MF = risk_model(D, True), risk_model(D, False)
    old, reg = prior_systems(asset, D)
    wL, lgL = decide(D, ML, P, asset); wF, lgF = decide(D, MF, P, asset)
    W = {"D_L": wL, "D_F": wF, **alternatives(D, MF, P, asset), **old, "BH": np.ones(len(D.days))}
    R = {k: sim.run(D, w, k, band=0.0 if k.startswith("D_") else 0.1) for k, w in W.items()}
    for k in ("D_L", "C"):
        R["XHOLD_" + k] = sim.run(D, np.ones(len(D.days)) * np.abs(R[k]["held"][i0:i1]).mean(), "x")
    bh = R["BH"]["net"][i0:i1]; sd = SEED + (0 if asset == "btc" else 100)
    out = dict(metrics={k: summary(D, r, reg, i0, i1) for k, r in R.items()},
               D_L_vs_C=compare(D, R["D_L"], R["C"], bh, i0, i1, sd), D_L_vs_D_F=compare(D, R["D_L"], R["D_F"], bh, i0, i1, sd + 1),
               D_F_vs_C=compare(D, R["D_F"], R["C"], bh, i0, i1, sd + 2))
    if not full: return out
    out["alternatives_vs_C"] = {k: compare(D, R[k], R["C"], bh, i0, i1, sd + 3) for k in ("VTH", "PTHRESH", "REGIME", "HEDGE", "CONFORMAL", "RIDGE_v0", "HYBF", "TM")}
    days = [i for i in np.flatnonzero(D.decide) if i0 <= i < i1 and np.isfinite(ML["fwd"][i])]
    cl, pl = crps_series(D, ML, P, days); cf, pf = crps_series(D, MF, P, days)
    d = (cf - cl)[days]; b = u3.paired_boot(d, sd + 4)
    out["score_L_vs_F"] = dict(crps_L=float(np.mean(cl[days])), crps_F=float(np.mean(cf[days])), gain=b["mean"], ci90=b["ci90"], p_one_sided=b["p_one_sided"],
        gain_pct=100 * b["mean"] / float(np.mean(cf[days])), n=len(days), mde80_pct=100 * 2.486 * (b["ci90"][1] - b["ci90"][0]) / 3.29 / float(np.mean(cf[days])),
        cover90_L=float(np.mean((pl[days] > .05) & (pl[days] <= .95))), cover90_F=float(np.mean((pf[days] > .05) & (pf[days] <= .95))))
    abl = {}
    for k, o in ABL.items():
        w, _ = decide(D, ML, P, asset, **o); abl[k] = w
    pm, psd = premium_path(D, ML, P)
    abl["premium_learned_online"], _ = decide(D, ML, P, asset, premium_path=pm, premium_sd=psd)
    abl["ewma20_only"], _ = decide(D, risk_model(D, True, ewma20_only=True), P, asset)
    out["ablation"] = {}
    for k, w in abl.items():
        r = sim.run(D, w, k); s = summary(D, r, reg, i0, i1)
        out["ablation"][k] = dict({q: s[q] for q in ("cagr_pct", "sharpe", "maxdd_pct", "exposure", "turnover_yr")}, vs_D_L=compare(D, r, R["D_L"], bh, i0, i1, sd + 5))
    return out


if __name__ == "__main__":
    res = {}
    for a in ("btc", "gold"):
        t = time.time()
        with contextlib.redirect_stdout(io.StringIO()):
            res[a] = dict(cost_x1=run(a, 1.0, True), cost_x2=run(a, 2.0, False))
        print(a, round(time.time() - t, 1), "s", flush=True)
    raw = {}
    for a, e, f in (("btc", "E1", "E3"), ("gold", "E2", "E4")):
        x, y = res[a]["cost_x1"], res[a]["cost_x2"]
        raw[e] = dict(test=f"D-L vs C, {a}", p_raw_one_sided=x["D_L_vs_C"]["p_one_sided"], alpha_x1=x["D_L_vs_C"]["alpha_pct"], alpha_x2=y["D_L_vs_C"]["alpha_pct"],
                      positive_value=all(z["D_L_vs_C"][k] > 0 for z in (x, y) for k in ("alpha_pct", "raw_diff_pct")))
        raw[f] = dict(test=f"D-L vs D-F, {a}, CRPS", p_raw_one_sided=x["score_L_vs_F"]["p_one_sided"], profit_p=x["D_L_vs_D_F"]["p_one_sided"],
                      alpha_x1=x["D_L_vs_D_F"]["alpha_pct"], alpha_x2=y["D_L_vs_D_F"]["alpha_pct"], positive_value=x["D_L_vs_D_F"]["alpha_pct"] > 0 and y["D_L_vs_D_F"]["alpha_pct"] > 0)
    json.dump(dict(label="HISTORICAL development 2020-01..2025-06", confirmatory=raw, results=res), open(os.path.join(HERE, "results.json"), "w"), indent=1, default=float)
    print(json.dumps(raw, indent=1))
