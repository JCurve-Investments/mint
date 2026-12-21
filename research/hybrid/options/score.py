"""HYB-2 options: tests T1-T4 exactly as PREREG_HYB2_OPT.md section 3, plus the forecasts file (section 5).
Run after prices.py and features.py.  python score.py [window]   (28 = gated; 14, 56 = sensitivity only)
"""
import os, sys, json, math
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SEED, NB, BLOCK = 42, 5000, 5
COST = 0.0018  # round trip
FROZEN_END = "2025-02-28"


def block_boot_idx(n, rng):
    k = int(math.ceil(n / BLOCK))
    st = rng.integers(0, n, k)
    return (st[:, None] + np.arange(BLOCK)[None, :]).ravel()[:n] % n


def nw_var(d, lag=5):
    d = d - d.mean(); n = len(d)
    v = d @ d / n
    for l in range(1, lag + 1):
        v += 2 * (1 - l / (lag + 1)) * (d[l:] @ d[:-l]) / n
    return v / n


def norm_sf(z):
    return 0.5 * math.erfc(z / math.sqrt(2))


def qlike(rv, h):
    x = rv / h
    return x - np.log(x) - 1


def har_forecasts(P, start):
    """Walk-forward log range-HAR forecast of log rv5 for each day >= start, using days < t only."""
    lpk = np.log(P.pk.clip(lower=1e-10))
    X = pd.DataFrame({"d": lpk.shift(1), "w": lpk.shift(1).rolling(5).mean(), "m": lpk.shift(1).rolling(22).mean()})
    y = np.log(P.rv5.clip(lower=1e-10))
    ok = X.notna().all(1) & y.notna() & (P.index >= "2019-11-01")
    fc, s2 = pd.Series(np.nan, P.index), pd.Series(np.nan, P.index)
    idx = list(P.index)
    for t in [d for d in idx if d >= start]:
        tr = ok & (P.index < t)
        A = np.c_[np.ones(tr.sum()), X[tr].values]
        b, *_ = np.linalg.lstsq(A, y[tr].values, rcond=None)
        e = y[tr].values - A @ b
        fc[t] = np.r_[1, X.loc[t].values] @ b
        s2[t] = e.var()
    return fc, s2, y


def t1(P, G, rng):
    days = G.index
    fc, s2, y = har_forecasts(P, days[0])
    neg = (G.gex < 0).astype(float)
    res = (y - fc).reindex(days)
    hA, hB, betas, pbars = [], [], [], []
    for i, t in enumerate(days):
        if i < 40:
            hA.append(np.nan); hB.append(np.nan); betas.append(np.nan); pbars.append(np.nan); continue
        e, z = res.iloc[:i].values, neg.iloc[:i].values
        b = e[z == 1].mean() - e[z == 0].mean() if 0 < z.sum() < len(z) else 0.0
        adj = b * (neg.iloc[i] - z.mean())
        hA.append(math.exp(fc[t] + 0.5 * s2[t])); hB.append(math.exp(fc[t] + adj + 0.5 * s2[t])); betas.append(b); pbars.append(z.mean())
    df = pd.DataFrame({"rv": P.rv5.reindex(days).values, "hA": hA, "hB": hB, "beta": betas, "pbar": pbars, "neg": neg.values,
                       "fc": fc.reindex(days).values, "s2": s2.reindex(days).values}, index=days).dropna()
    d = (qlike(df.rv, df.hA) - qlike(df.rv, df.hB)).values
    stat = d.mean() / math.sqrt(nw_var(d))
    # placebo: circularly shifted GEX sign
    pl = []
    for k in range(5, 55):
        n2 = pd.Series(np.roll(neg.values, k), days)
        hb = []
        for i, t in enumerate(days):
            if i < 40: hb.append(np.nan); continue
            e, z = res.iloc[:i].values, n2.iloc[:i].values
            b = e[z == 1].mean() - e[z == 0].mean() if 0 < z.sum() < len(z) else 0.0
            hb.append(math.exp(fc[t] + b * (n2.iloc[i] - z.mean()) + 0.5 * s2[t]))
        hb = pd.Series(hb, days).reindex(df.index)
        dd = (qlike(df.rv, df.hA) - qlike(df.rv, hb)).values
        pl.append(dd.mean() / math.sqrt(nw_var(dd)))
    raw_gap = res[neg == 1].mean() - res[neg == 0].mean()
    return dict(n=len(df), qlike_A=float(qlike(df.rv, df.hA).mean()), qlike_B=float(qlike(df.rv, df.hB).mean()),
                gain=float(d.mean()), dm_z=float(stat), p=float(norm_sf(stat)),
                placebo_rank=float((np.array(pl) >= stat).mean()), final_beta=float(df.beta.iloc[-1]),
                logrv_resid_gap_neg_minus_pos=float(raw_gap), share_neg=float(neg.mean())), df


def t2(P, G, rng):
    o = P.o00
    r = (o.shift(-1) / o - 1).reindex(G.index)
    rp = (o / o.shift(1) - 1).reindex(G.index)
    pred = -np.sign(G.gex) * np.sign(rp)
    ok = r.notna() & rp.notna() & pred.ne(0) & G.gex.notna()
    r, rp, pred = r[ok], rp[ok], pred[ok]
    up = (r > 0).astype(float)
    hit = (np.sign(r) == pred).astype(float)
    def excess(ix):
        h, u, pu = hit.values[ix], up.values[ix], (pred.values[ix] > 0).astype(float)
        return h.mean() - (pu.mean() * u.mean() + (1 - pu.mean()) * (1 - u.mean()))
    n = len(hit); est = excess(np.arange(n))
    bs = np.array([excess(block_boot_idx(n, rng)) for _ in range(NB)])
    mom = (np.sign(r) == np.sign(rp)).mean()
    pos = pred.values
    gross = pos * r.values
    turn = np.abs(np.diff(np.r_[0, pos]))
    lf = np.clip(pos, 0, 1); turn_lf = np.abs(np.diff(np.r_[0, lf]))
    return dict(n=n, hit=float(hit.mean()), up_share=float(up.mean()), excess=float(est), p=float((bs <= 0).mean()),
                ci90=[float(np.quantile(bs, .05)), float(np.quantile(bs, .95))],
                momentum_hit=float(mom), reversal_hit=float(1 - mom),
                ls_gross_bp_day=float(gross.mean() * 1e4),
                ls_net18_bp_day=float((gross - turn * COST / 2).mean() * 1e4),
                ls_net36_bp_day=float((gross - turn * COST).mean() * 1e4),
                lf_net18_bp_day=float((lf * r.values - turn_lf * COST / 2).mean() * 1e4),
                buyhold_bp_day=float(r.mean() * 1e4), switches=int(turn.sum() / 2))


def fade(P, tag):
    m = P[f"o0800{tag}"] / P[f"o0730{tag}"] - 1
    return -np.sign(m) * (P[f"o0900{tag}"] / P[f"o0805{tag}"] - 1)


def grpdiff(x, neg, rng):
    ok = x.notna() & neg.notna()
    x, z = x[ok].values, neg[ok].values.astype(bool)
    f = lambda ix: x[ix][z[ix]].mean() - x[ix][~z[ix]].mean()
    n = len(x); est = f(np.arange(n))
    bs = np.array([f(block_boot_idx(n, rng)) for _ in range(NB)])
    return est, float((bs <= 0).mean()), [float(np.quantile(bs, .05)), float(np.quantile(bs, .95))], x, z


def t3(P, G, rng):
    neg = (G.gex_exp < 0).where(G.gex_exp.notna())
    out = {}
    for tag, lab in (("", "event"), ("_m3", "placebo_-3h"), ("_p3", "placebo_+3h")):
        f = fade(P, tag).reindex(G.index)
        est, p, ci, x, z = grpdiff(f, neg, rng)
        out[lab] = dict(n_neg=int(z.sum()), n_pos=int((~z).sum()), gross_neg_bp=float(x[z].mean() * 1e4),
                        gross_pos_bp=float(x[~z].mean() * 1e4), gross_all_bp=float(x.mean() * 1e4),
                        diff_bp=float(est * 1e4), p=p, ci90_bp=[c * 1e4 for c in ci],
                        net18_neg_bp=float(x[z].mean() * 1e4 - 18), hit_neg=float((x[z] > 0).mean()))
    out["p"] = out["event"]["p"]
    return out


def t4(P, G, rng):
    neg = (G.gex_exp < 0).where(G.gex_exp.notna())
    out = {}
    for h, lab in ((8, "event_08h"), (5, "placebo_05h"), (11, "placebo_11h")):
        v = P[f"rvh{h:02d}"].clip(lower=1e-12)
        ratio = np.log(v / v.shift(1).rolling(7).median()).reindex(G.index)
        est, p, ci, x, z = grpdiff(ratio, neg, rng)
        out[lab] = dict(diff_logratio=float(est), p=p, ci90=ci, mean_neg=float(x[z].mean()), mean_pos=float(x[~z].mean()))
    out["p"] = out["event_08h"]["p"]
    return out


def holm(ps):
    k = sorted(range(len(ps)), key=lambda i: ps[i]); m = len(ps); adj = [0] * m; run = 0
    for j, i in enumerate(k):
        run = max(run, min(1, (m - j) * ps[i])); adj[i] = run
    return adj


def forecasts(P, G, t1df):
    """forecasts_btc.csv for the hybrid: opt_gex (walk-forward) and opt_gex_frozen (fit to FROZEN_END)."""
    o = P.o00
    rp = (o / o.shift(1) - 1).reindex(G.index)
    r = (o.shift(-1) / o - 1).reindex(G.index)
    x = (-np.sign(G.gex) * np.sign(rp)).fillna(0)
    up = (r > 0).astype(float)
    def logit_fit(xx, yy):
        a, b = 0.0, 0.0
        for _ in range(50):  # Newton, tiny ridge
            p = 1 / (1 + np.exp(-(a + b * xx)))
            g = np.array([(yy - p).sum(), ((yy - p) * xx).sum()]) - 1e-3 * np.array([0, b])
            w = p * (1 - p)
            H = np.array([[w.sum(), (w * xx).sum()], [(w * xx).sum(), (w * xx * xx).sum() + 1e-3]])
            a, b = np.array([a, b]) + np.linalg.solve(H, g)
        return a, b
    rows = []
    days = list(G.index)
    fz = None
    for i, t in enumerate(days):
        known = [d for d in days[:i] if d < t and pd.notna(r.get(d)) and True]  # label of d (< t) known at d+1 00:00 <= t
        vol = math.sqrt(t1df.hB[t] * 365) if t in t1df.index else np.nan
        pw = np.nan
        if len(known) >= 40:
            a, b = logit_fit(x[known].values, up[known].values)
            pw = 1 / (1 + math.exp(-(a + b * x[t])))
        if fz is None and t > FROZEN_END:
            kn = [d for d in days if d <= FROZEN_END]
            fz = logit_fit(x[kn].values, up[kn].values)
            fr = t1df[t1df.index <= FROZEN_END]
            fbeta, fpbar = (fr.beta.iloc[-1], fr.pbar.iloc[-1]) if len(fr) else (0.0, 0.0)
        base = dict(date=t, gex_btc=G.gex[t], gex_neg=int(G.gex[t] < 0), gex_exp=G.gex_exp[t])
        rows.append(dict(base, model="opt_gex", p_up_1=pw, vol_1d=vol, insample=0))
        if t <= FROZEN_END:
            rows.append(dict(base, model="opt_gex_frozen", p_up_1=np.nan, vol_1d=np.nan, insample=1))
        else:
            pf = 1 / (1 + math.exp(-(fz[0] + fz[1] * x[t])))
            vf = math.sqrt(math.exp(t1df.fc[t] + fbeta * (G.gex[t] < 0) - fbeta * fpbar + 0.5 * t1df.s2[t]) * 365) if t in t1df.index else np.nan
            rows.append(dict(base, model="opt_gex_frozen", p_up_1=pf, vol_1d=vf, insample=0))
    return pd.DataFrame(rows)


def main(w=28):
    rng = np.random.default_rng(SEED)
    P = pd.read_csv(os.path.join(OUT, "prices_daily.csv"), index_col=0)
    G = pd.read_csv(os.path.join(OUT, f"gex_daily_w{w}.csv"), index_col=0)
    G = G[(G.index <= "2025-06-30")]
    r1, t1df = t1(P, G, rng)
    R = dict(window=w, n_days=len(G), first=G.index[0], last=G.index[-1], T1=r1, T2=t2(P, G, rng), T3=t3(P, G, rng), T4=t4(P, G, rng))
    ps = [R[k]["p"] for k in ("T1", "T2", "T3", "T4")]
    for k, a in zip(("T1", "T2", "T3", "T4"), holm(ps)):
        R[k]["holm"] = a
    json.dump(R, open(os.path.join(OUT, f"results_w{w}.json"), "w"), indent=1, default=float)
    if w == 28:
        forecasts(P, G, t1df).to_csv(os.path.join(OUT, "forecasts_btc.csv"), index=False)
    print(json.dumps(R, indent=1, default=float))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 28)
