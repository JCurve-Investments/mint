#!/usr/bin/env python3
"""REV-1 study (PREREG_REV1.md). Run: python3 -I research/reverse/study_rev1.py  -> out/rev1_results.json
Stage 1 uses D (2020-2022) only and writes out/frozen_D.json; stage 2 scores C (2023-2025H1) from that file."""
import json, os, sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev  # noqa: E402

OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
D0, D1 = rev.D_SEG
C0, C1 = rev.C_SEG
K = 5
REPS = 5000


def lp(df):
    return np.log(df.c.values)


# ------------------------------------------------------------------ trades and decomposition (A2)
def trades_from(exe, df, net):
    """Contiguous runs of non-zero exposure (same side). Returns DataFrame of trades."""
    x = exe.values
    side = np.sign(np.round(x, 6))
    L = lp(df)
    rows, i, n = [], 0, len(x)
    while i < n:
        if side[i] == 0:
            i += 1; continue
        s, j = side[i], i
        while j + 1 < n and side[j + 1] == s:
            j += 1
        # exposure held from close i to close j+1 (earns r[i+1..j+1]); exit cost booked at j+1
        hi = min(j + 1, n - 1)
        pnl = float(net.values[i:hi + 1].sum())  # entry cost at i, returns i+1..hi, exit cost at hi
        seg = L[i:hi + 1]
        rows.append(dict(entry=df.index[i], exit=df.index[hi], side=int(s), days=hi - i, avg_size=float(np.abs(x[i:j + 1]).mean()),
                         pnl=pnl, move=float(s * (L[hi] - L[i])), mfe=float(s * (seg.max() - L[i]) if s > 0 else s * (seg.min() - L[i])),
                         i=i, j=hi))
        i = j + 1
    return pd.DataFrame(rows)


def decompose(df, exe_fn, asset, a, b, label, held=False):
    w = exe_fn(df)
    sim = rev.simulate(df, asset, w, band=0.0, lag=0) if held else rev.simulate(df, asset, w)
    s = rev.seg(sim, a, b)
    tr = trades_from(s.exe, rev.seg(df, a, b), s.net)
    tr = tr[tr.side > 0] if len(tr) else tr
    L = np.log(rev.seg(df, a, b).c.values)
    tot = float(np.log1p(s.net).sum())
    out = dict(label=label, n_trades=int(len(tr)), perf=rev.perf(s.net.values, rev.CFG[asset]["ann"]),
               total_log_pnl=round(tot, 4), cost_log=round(float(s.cost.sum()), 4), exposure=round(float(s.exe.abs().mean()), 3))
    if len(tr) == 0:
        return out, tr
    wins = tr[tr.pnl > 0]; loss = tr[tr.pnl <= 0]
    srt = tr.sort_values("pnl", ascending=False)
    # perfect-information levers, in sized log P&L (move x avg size)
    prev_exit = np.r_[0, tr.j.values[:-1]]
    ent_gain = np.array([(L[r.i] - L[pi:r.i + 1].min()) * r.avg_size for r, pi in zip(tr.itertuples(), prev_exit)])
    exit_gain = ((tr.mfe - tr.move) * tr.avg_size).values
    out.update(hit_rate=round(len(wins) / len(tr), 3), avg_win=round(wins.pnl.mean(), 4) if len(wins) else 0,
               avg_loss=round(loss.pnl.mean(), 4) if len(loss) else 0,
               payoff_ratio=round(wins.pnl.mean() / -loss.pnl.mean(), 2) if len(wins) and len(loss) and loss.pnl.mean() < 0 else None,
               sum_wins=round(wins.pnl.sum(), 4), sum_losses=round(loss.pnl.sum(), 4),
               top5_share=round(srt.pnl.head(5).sum() / tr.pnl.sum(), 2) if tr.pnl.sum() > 0 else None,
               pnl_without_top5=round(srt.pnl.iloc[5:].sum(), 4),
               lever_perfect_direction=round(-loss.pnl.sum(), 4),
               lever_perfect_entry=round(float(ent_gain.sum()), 4),
               lever_perfect_exit=round(float(exit_gain.sum()), 4),
               lever_zero_cost=round(float(s.cost.sum()), 4),
               median_days_win=float(wins.days.median()) if len(wins) else None,
               median_days_loss=float(loss.days.median()) if len(loss) else None)
    return out, tr


def base_w(df):
    return df.base_w


def unit_w(df):
    return df.base_sig


def delayed_w(df):
    return df.base_w.shift(1).fillna(0)


def null_hit_rate(df, asset, a, b, reps=300, seed=7, actual=None):
    """Same rule on iid-shuffled returns (kills serial dependence, keeps return distribution)."""
    rng = np.random.default_rng(seed)
    base = df.copy()
    m = (base.index >= a - pd.Timedelta(days=400)) & (base.index <= b)
    sub = base[m].copy()
    r = sub.r.values.copy()
    res = []
    for _ in range(reps):
        rr = r.copy(); rr[1:] = rng.permutation(rr[1:])
        d = sub.copy(); d["r"] = rr; d["c"] = float(sub.c.iloc[0]) * np.exp(np.nan_to_num(np.cumsum(np.r_[0, rr[1:]])))
        d["sigma"] = np.sqrt((d.r ** 2).ewm(span=20, min_periods=20).mean())
        lpp = np.log(d.c)
        sig = ((lpp - lpp.shift(30)) > 0) if asset == "btc" else (d.c.rolling(50).mean() > d.c.rolling(200).mean())
        d["base_w"] = sig.astype(float) * np.minimum(1, rev.CFG[asset]["target"] / (d.sigma * np.sqrt(rev.CFG[asset]["ann"])))
        d["cost_unit"] = rev.CFG[asset]["fee"] + rev.CFG[asset]["slip"] + rev.CFG[asset]["vol_slip"] * d.sigma.fillna(0.03)
        o, _ = decompose(d, base_w, asset, a, b, "null")
        res.append((o.get("hit_rate", np.nan), o["perf"]["cagr_pct"], o.get("payoff_ratio") or np.nan))
    res = np.array(res, float)
    extra = {}
    if actual is not None:
        extra = dict(actual_hit=actual[0], actual_cagr=actual[1], p_cagr_ge_actual=round(float((res[:, 1] >= actual[1]).mean()), 3),
                     p_hit_ge_actual=round(float((res[:, 0] >= actual[0]).mean()), 3))
    return dict(**extra, hit_rate_med=round(float(np.nanmedian(res[:, 0])), 3), cagr_med=round(float(np.nanmedian(res[:, 1])), 1),
                cagr_p90=round(float(np.nanpercentile(res[:, 1], 90)), 1), payoff_med=round(float(np.nanmedian(res[:, 2])), 2))


# ------------------------------------------------------------------ A3 hit rate vs profit
def lookback_grid(df, asset, a, b):
    rows = []
    L = np.log(df.c)
    for lb in [5, 10, 20, 30, 60, 90, 120, 180, 250]:
        f = lambda d, lb=lb: ((L - L.shift(lb)) > 0).astype(float) * d.vsize
        o, _ = decompose(df, f, asset, a, b, f"tsmom_{lb}")
        rows.append(dict(lookback=lb, hit=o.get("hit_rate"), payoff=o.get("payoff_ratio"), n=o["n_trades"], **o["perf"]))
    t = pd.DataFrame(rows)
    rho = spearmanr(t.hit, t.sharpe).correlation
    return dict(rows=rows, spearman_hit_vs_sharpe=round(float(rho), 2))


# ------------------------------------------------------------------ A4 missed opportunities
def classify_swings(df, asset, exe_map):
    sw = rev.swings(df, K)
    L = lp(df)
    r = np.r_[np.diff(L), 0.0]  # r[t] = return from t to t+1
    out = []
    for s in sw:
        if s["start"] < D0:
            continue
        A, th = s["A"], s["theta"]
        rec = dict(dir=s["dir"], start=str(s["start"].date()), conf=str(s["conf"].date()), end=str(s["end"].date()),
                   A_pct=round((np.exp(A) - 1) * 100 if s["dir"] > 0 else (np.exp(-A) - 1) * 100, 1),
                   A_theta=round(A / th, 2), theta_pct=round(th * 100, 1), seg="D" if s["end"] <= D1 else "C")
        ic, i1, i0 = s["ic"], s["i1"], s["i0"]
        ideal = max(A - th, 0.0)
        rec["ideal_log"] = round(ideal, 4)
        for name, exe in exe_map.items():
            x = exe.values
            cap = float((x[i0:i1] * r[i0:i1]).sum()) * s["dir"]  # signed so that + = profit captured in swing direction
            ext = x[ic:i1 + 1]
            frac_in = float((s["dir"] * ext > 0.05).mean()) if len(ext) else 0.0
            wrong = float((s["dir"] * ext < -0.05).mean()) if len(ext) else 0.0
            if s["dir"] < 0:  # long-flat strategies: down swings
                held = float((ext > 0.05).mean()) if len(ext) else 0.0
                loss = float((x[ic:i1] * r[ic:i1]).sum())  # only the part after the decline was identifiable
                reason = "held long into decline" if held > 0.3 else "avoided (flat)"
                if A >= 2 * th:
                    reason += "; short side not used"
                rec[name] = dict(capture_log=round(loss, 4), reason=reason, frac_long=round(held, 2))
                continue
            if A < 2 * th:
                reason = "whipsaw (not identifiable from price)"
            elif cap >= 0.5 * ideal:
                reason = "captured"
            elif wrong > 0.3:
                reason = "wrong side"
            elif frac_in == 0:
                bx = exe_map.get("base")
                reason = ("decision rule: base was long, model stayed out" if name != "base" and bx is not None
                          and (bx.values[ic:i1 + 1] > 0.05).mean() > 0.5 else "signal never triggered")
            else:
                ins = np.flatnonzero(ext > 0.05)
                lag_frac = ins[0] / max(len(ext), 1)
                last_in = ic + ins[-1]
                sz = float(ext[ext > 0.05].mean())
                if lag_frac > 0.4:
                    reason = "late entry"
                elif L[i1] - L[last_in] > th:
                    reason = "early exit"
                elif sz < 0.5:
                    reason = "undersized"
                else:
                    reason = "partial (mixed)"
            rec[name] = dict(capture_log=round(cap, 4), capture_ratio=round(cap / ideal, 2) if ideal > 0 else None,
                             frac_in=round(frac_in, 2), reason=reason, missed_log=round(max(ideal - cap, 0), 4) if A >= 2 * th else 0)
        out.append(rec)
    return out


def rank_missing(sw, name):
    agg = {}
    for s in sw:
        if s["dir"] > 0 and s["A_theta"] >= 2:
            k = s[name]["reason"]
            a = agg.setdefault(k, dict(n=0, missed_log=0.0))
            a["n"] += 1; a["missed_log"] += s[name]["missed_log"]
        elif s["dir"] < 0 and s["A_theta"] >= 2:
            a = agg.setdefault("short side not used (design)", dict(n=0, missed_log=0.0))
            a["n"] += 1; a["missed_log"] += s["ideal_log"]
        if s["dir"] < 0 and "held long" in s[name]["reason"]:
            a = agg.setdefault("held long into decline", dict(n=0, missed_log=0.0))
            a["n"] += 1; a["missed_log"] += -min(s[name]["capture_log"], 0)
        if s["dir"] > 0 and s["A_theta"] < 2:
            a = agg.setdefault("whipsaw (not identifiable)", dict(n=0, missed_log=0.0))
            a["n"] += 1; a["missed_log"] += -min(s[name]["capture_log"], 0)
    return sorted([dict(reason=k, n=v["n"], missed_log=round(v["missed_log"], 3)) for k, v in agg.items()],
                  key=lambda z: -z["missed_log"])


# ------------------------------------------------------------------ tests
def boot_ic(x, y, block=20, reps=REPS, seed=11):
    """Spearman IC and two-sided / one-sided-positive block-bootstrap p (centred)."""
    m = np.isfinite(x) & np.isfinite(y)
    x, y = x[m], y[m]
    n = len(x)
    ic = spearmanr(x, y).correlation
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    bs = np.empty(reps)
    for k in range(reps):
        st = rng.integers(0, n, nb)
        ix = ((st[:, None] + np.arange(block)[None, :]).ravel()[:n]) % n
        bs[k] = np.corrcoef(rankdata(x[ix]), rankdata(y[ix]))[0, 1]
    c = bs - bs.mean()
    return dict(ic=round(float(ic), 4), n=int(n), p_two=float((np.abs(c) >= abs(ic)).mean()),
                p_pos=float((c >= ic).mean()), p_neg=float((c <= ic).mean()))


def labelled(df, asset, a, b):
    """Rows in [a,b] whose label exit is also <= b (no label crosses the segment end)."""
    s = df[(df.index >= a) & (df.index <= b)].copy()
    ends = df.index.get_indexer(s.index) + rev.CFG[asset]["lag"] + s.hold.fillna(1e9).values
    endd = np.array([df.index[int(e)] if e < len(df) else pd.Timestamp("2100-01-01") for e in ends])
    return s[(endd <= b) & s.L.notna()]


def u1_weights(df, fr):
    feats, beta, mu, sd = fr["feats"], np.array(fr["beta"]), fr["mu"], fr["sd"]
    X = np.c_[np.ones(len(df)), df[feats].values]
    e = X @ beta
    z = (e - mu) / sd
    m = np.clip(1 + 0.5 * np.nan_to_num(z), 0.25, 1.5)
    return np.minimum(1.0, df.base_w.values * m)


def u2_weights(df, k):
    """Base entry; trailing-stop exit at k * sigma_entry; re-entry on new base signal or new high above pre-stop max."""
    sig, L, sg, vs = df.base_sig.values, lp(df), df.sigma.values, df.vsize.values
    n = len(sig)
    w = np.zeros(n)
    state, peak, th, stop_hi = 0, 0.0, 0.0, None
    for t in range(n):
        if sig[t] <= 0:
            state, stop_hi = 0, None
            continue
        if state == 0:
            fresh = t > 0 and sig[t - 1] <= 0
            if stop_hi is None or fresh or L[t] > stop_hi:
                state, peak, th, stop_hi = 1, L[t], k * (sg[t] if np.isfinite(sg[t]) else 0.03), None
        if state == 1:
            peak = max(peak, L[t])
            if L[t] <= peak - th:
                state, stop_hi = 0, peak
                continue
            w[t] = vs[t] if np.isfinite(vs[t]) else 0
    return w


def diff_test(df, asset, w_new, a, b):
    s0 = rev.seg(rev.simulate(df, asset, df.base_w), a, b).net
    s1 = rev.seg(rev.simulate(df, asset, w_new), a, b).net
    d = (s1 - s0).values
    bt = rev.block_boot_mean(d, reps=REPS)
    ann = rev.CFG[asset]["ann"]
    se = (bt["ci90"][1] - bt["ci90"][0]) / (2 * 1.645)
    return dict(diff_pct_yr=round(bt["mean"] * ann * 100, 2), ci90_pct_yr=[round(c * ann * 100, 2) for c in bt["ci90"]],
                p=bt["p"], mde_pct_yr=round(2.486 * se * ann * 100, 1),
                new=rev.perf(s1.values, ann), base=rev.perf(s0.values, ann))


def main():
    R = dict(prereg="PREREG_REV1.md", k=K, segments=dict(D=[str(D0.date()), str(D1.date())], C=[str(C0.date()), str(C1.date())]))
    P = {}
    for asset in ["btc", "gold"]:
        df = rev.panel(asset)
        df["L"], df["Lraw"], df["hold"] = rev.labels(df, asset, K)
        df["S"], _, _ = rev.labels(df, asset, K, side=-1)
        for k2 in (3, 8):
            df[f"L{k2}"], _, _ = rev.labels(df, asset, k2)
        df["mint"], df["mint_eq"] = rev.mint_positions(asset, df.index)
        P[asset] = df

    # ---------------- stage 1: discovery only
    frozen = {}
    for asset, df in P.items():
        d = labelled(df, asset, D0, D1)
        dl = d[d.base_sig > 0]
        sel = []
        for f in rev.FEATS:
            t = boot_ic(dl[f].values, dl.L.values)
            sel.append(dict(feat=f, **t))
        cand = [s for s in sel if abs(s["ic"]) >= 0.05 and s["p_two"] < 0.10]
        cand = sorted(cand, key=lambda s: -abs(s["ic"]))[:3]
        fr = dict(screen=sel, selected=[dict(feat=s["feat"], sign=int(np.sign(s["ic"]))) for s in cand])
        if cand:
            feats = [s["feat"] for s in cand]
            m = dl[feats].notna().all(1)
            X = np.c_[np.ones(m.sum()), dl.loc[m, feats].values]
            beta = np.linalg.lstsq(X, dl.loc[m, "L"].values, rcond=None)[0]
            e = X @ beta
            fr["u1"] = dict(feats=feats, beta=beta.tolist(), mu=float(e.mean()), sd=float(e.std()))
        # U2 k* on D by net Sharpe
        sh = {}
        for k in (3, 5, 8):
            s = rev.seg(rev.simulate(df, asset, u2_weights(df, k)), D0, D1).net
            sh[k] = rev.perf(s.values, rev.CFG[asset]["ann"])["sharpe"]
        fr["u2"] = dict(k=int(max(sh, key=sh.get)), sharpe_D=sh)
        frozen[asset] = fr
    json.dump(frozen, open(os.path.join(OUT, "frozen_D.json"), "w"), indent=1)
    R["discovery"] = frozen

    # ---------------- stage 2: confirmation (reads only the frozen file)
    frozen = json.load(open(os.path.join(OUT, "frozen_D.json")))
    tests = []
    for asset, df in P.items():
        fr = frozen[asset]
        c = labelled(df, asset, C0, C1)
        dd = labelled(df, asset, D0, D1)
        # T: trend state edge
        for nm, seg_df in (("D", dd), ("C", c)):
            s = seg_df.base_sig.values; y = seg_df.L.values
            p1, p0 = s.mean(), 1 - s.mean()
            z = y * (s / p1 - (1 - s) / p0)
            bt = rev.block_boot_mean(z, reps=REPS, seed=3)
            res = dict(mean_L_long=round(float(y[s > 0].mean()), 3), mean_L_flat=round(float(y[s == 0].mean()), 3),
                       diff=round(bt["mean"], 3), ci90=[round(v, 3) for v in bt["ci90"]], p=bt["p"], n=bt["n"],
                       win_long=round(float((y[s > 0] > 0).mean()), 3), win_flat=round(float((y[s == 0] > 0).mean()), 3))
            if nm == "D":
                tD = res
            else:
                tests.append(dict(id=f"T_{asset}", family="T", D=tD, C=res, p=res["p"], same_sign=tD["diff"] > 0))
        # F: selected features
        cl = c[c.base_sig > 0]
        for s in fr["selected"]:
            t = boot_ic(cl[s["feat"]].values, cl.L.values, seed=13)
            p = t["p_pos"] if s["sign"] > 0 else t["p_neg"]
            dic = [z for z in fr["screen"] if z["feat"] == s["feat"]][0]["ic"]
            tests.append(dict(id=f"F_{asset}_{s['feat']}", family="F", D_ic=dic, C_ic=t["ic"], n=t["n"], p=p,
                              same_sign=bool(np.sign(t["ic"]) == s["sign"])))
        # U1, U2
        if "u1" in fr:
            r = diff_test(df, asset, u1_weights(df, fr["u1"]), C0, C1)
            rD = diff_test(df, asset, u1_weights(df, fr["u1"]), D0, D1)
            tests.append(dict(id=f"U1_{asset}", family="U", C=r, D=rD, p=r["p"], same_sign=rD["diff_pct_yr"] > 0))
        w2 = u2_weights(df, fr["u2"]["k"])
        r = diff_test(df, asset, w2, C0, C1)
        rD = diff_test(df, asset, w2, D0, D1)
        tests.append(dict(id=f"U2_{asset}", family="U", k=fr["u2"]["k"], C=r, D=rD, p=r["p"], same_sign=rD["diff_pct_yr"] > 0))
    # Holm
    ps = np.array([t["p"] for t in tests])
    order = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m); run = 0
    for rank, i in enumerate(order):
        run = max(run, min(1, (m - rank) * ps[i])); adj[i] = run
    for t, a in zip(tests, adj):
        t["p_holm"] = round(float(a), 4)
        t["pass"] = bool(a < 0.05 and t["same_sign"])
    R["tests"] = tests
    R["n_tests"] = m

    # ---------------- descriptive A1-A5
    desc = {}
    for asset, df in P.items():
        ann = rev.CFG[asset]["ann"]
        A = {}
        for nm, (a, b) in (("D", (D0, D1)), ("C", (C0, C1)), ("ALL", (D0, C1))):
            base, btr = decompose(df, base_w, asset, a, b, "quant base")
            unit, _ = decompose(df, unit_w, asset, a, b, "unit size")
            dl, _ = decompose(df, delayed_w, asset, a, b, "one extra day delay")
            mint, mtr = decompose(df, lambda d: d.mint, asset, a, b, "current MINT (TM learner positions)", held=True)
            bh = rev.perf(rev.seg(df.r, a, b).fillna(0).pipe(np.expm1).values, ann)
            meq = rev.seg(df.mint_eq, a, b)
            mint_replay = rev.perf(meq.pct_change().fillna(0).values, ann)
            lab = df[(df.index >= a) & (df.index <= b)]
            bh_log = float(rev.seg(df.r, a, b).fillna(0).sum())
            for o in (base, mint):
                o["beta_part_log"] = round(o["exposure"] * bh_log, 4)
                o["timing_part_log"] = round(o["total_log_pnl"] - o["exposure"] * bh_log, 4)
            A[nm] = dict(base=base, unit=unit, delayed=dl, mint=mint, mint_replay_equity=mint_replay, buyhold=bh,
                         label_mean_all=round(float(lab.L.mean()), 3), label_win_all=round(float((lab.L > 0).mean()), 3),
                         short_label_mean=round(float(lab.S.mean()), 3),
                         label_mean_k3=round(float(lab.L3.mean()), 3), label_mean_k8=round(float(lab.L8.mean()), 3),
                         oracle_top10pct_days_L=round(float(lab.L.quantile(0.9)), 2))
            if nm == "ALL":
                A[nm]["base_trades"] = btr.assign(entry=btr.entry.astype(str), exit=btr.exit.astype(str)).drop(columns=["i", "j"]).round(4).to_dict("records")
                byyear = rev.simulate(df, asset, df.base_w).net
                A[nm]["base_by_year_pct"] = {str(y): round(float(np.prod(1 + g.values) - 1) * 100, 1) for y, g in rev.seg(byyear, a, b).groupby(rev.seg(byyear, a, b).index.year)}
                # P&L by volatility regime at entry
                f4 = df.f4_vol_regime
                btr["volreg"] = pd.qcut(f4.iloc[btr.i.values].values, 3, labels=["calm", "normal", "turbulent"])
                A[nm]["base_pnl_by_vol_regime"] = {str(k): dict(n=int(len(g)), pnl=round(float(g.pnl.sum()), 3), hit=round(float((g.pnl > 0).mean()), 2)) for k, g in btr.groupby("volreg", observed=True)}
        A["null_random_walk_ALL"] = null_hit_rate(df, asset, D0, C1, actual=(A["ALL"]["base"]["hit_rate"], A["ALL"]["base"]["perf"]["cagr_pct"]))
        # power: effective independent labels and smallest detectable IC (80% power, one-sided 5%)
        pw = {}
        for nm, (a, b) in (("D", (D0, D1)), ("C", (C0, C1))):
            lab = labelled(df, asset, a, b); lab = lab[lab.base_sig > 0]
            neff = len(lab) / max(float(lab.hold.median()), 1)
            pw[nm] = dict(n_days=int(len(lab)), median_hold=float(lab.hold.median()), n_eff=round(neff, 1), mde_ic=round(2.486 / np.sqrt(max(neff, 1)), 2))
        A["power"] = pw
        A["lookback_grid_ALL"] = lookback_grid(df, asset, D0, C1)
        sw = classify_swings(df, asset, dict(base=rev.simulate(df, asset, df.base_w).exe, mint=df.mint))
        A["swings"] = sw
        A["missing_rank_mint"] = rank_missing(sw, "mint")
        A["missing_rank_base"] = rank_missing(sw, "base")
        # A5 conditions at confirmation: big up swings vs failed up confirmations
        ups = [s for s in sw if s["dir"] > 0]
        big = sorted([s for s in ups if s["A_theta"] >= 2], key=lambda s: -s["A_theta"])[:10]
        fail = [s for s in ups if s["A_theta"] < 2]
        def feat_at(lst):
            ix = [pd.Timestamp(s["conf"]) for s in lst]
            return df.loc[ix, rev.FEATS].mean().round(3).to_dict() if ix else {}
        A["conditions_big_vs_failed"] = dict(n_big=len(big), n_failed=len(fail), big=feat_at(big), failed=feat_at(fail))
        # published hybrid replays (HYB-1): equity per model, same segments
        hj = json.load(open(os.path.join(rev.RDATA, f"replay_hybrid_{asset}.json")))
        hd = pd.to_datetime([d[0] for d in hj["days"]])
        A["hybrid_replay"] = {}
        for mid, eq in hj["equity"].items():
            e = pd.Series(eq, index=hd, dtype=float)
            A["hybrid_replay"][mid] = {nm: rev.perf(rev.seg(e, a, b).pct_change().fillna(0).values, rev.CFG[asset]["ann"])
                                       for nm, (a, b) in (("D", (D0, D1)), ("C", (C0, C1)), ("ALL", (D0, C1)))}
        desc[asset] = A
    R["descriptive"] = desc
    json.dump(R, open(os.path.join(OUT, "rev1_results.json"), "w"), indent=1, default=str)
    for t in tests:
        print(t["id"], "p", round(t["p"], 4), "holm", t["p_holm"], "pass", t["pass"],
              {k: t[k] for k in ("D_ic", "C_ic") if k in t}, t.get("C", {}).get("diff", t.get("C", {}).get("diff_pct_yr")))


if __name__ == "__main__":
    main()
