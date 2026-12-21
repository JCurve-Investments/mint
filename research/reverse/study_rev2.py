#!/usr/bin/env python3
"""REV-2 breadth test (PREREG_REV2.md). Run: python3 -I research/reverse/study_rev2.py [fetch]"""
import json, os, sys, time, urllib.request
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, rankdata

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rev  # noqa: E402

RD2 = os.path.join(rev.RDATA, "breadth")
OUT = os.path.join(HERE, "out")
CUT = pd.Timestamp("2020-01-01")
DIS = (pd.Timestamp("2000-01-01"), pd.Timestamp("2009-12-31"))
CON = (pd.Timestamp("2010-01-01"), pd.Timestamp("2019-12-31"))
SYMS = ["^GSPC", "^IXIC", "^RUT", "^N225", "^FTSE", "^GDAXI", "^HSI", "^STOXX50E", "CL=F", "NG=F", "SI=F", "HG=F",
        "PL=F", "GC=F", "ZC=F", "ZW=F", "ZS=F", "KC=F", "SB=F", "CT=F", "LE=F", "ZN=F", "ZB=F", "EURUSD=X", "JPY=X",
        "GBPUSD=X", "AUDUSD=X"]
G = ["g1_absmom", "g2_ma200", "g3_extreme", "g4_ret252", "g5_vol_regime", "g6_vol_compress", "g7_volume", "g8_vix_z"]
K, REPS, BLOCK = 5, 5000, 60


def fetch():
    os.makedirs(RD2, exist_ok=True)
    for s in SYMS + ["^VIX"]:
        u = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(s)}?period1=915148800"
             f"&period2=1577836800&interval=1d")
        for k in range(5):
            try:
                j = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read())
                break
            except Exception as e:  # noqa: BLE001
                print("retry", s, e); time.sleep(3 * 2 ** k)
        j = j["chart"]["result"][0]
        q = j["indicators"]["quote"][0]
        df = pd.DataFrame({"date": pd.to_datetime(j["timestamp"], unit="s").normalize(), "c": q["close"], "v": q.get("volume")})
        df = df.dropna(subset=["c"])
        df = df[(df.date < CUT) & (df.c > 0)].drop_duplicates("date", keep="last")
        df.to_parquet(f"{RD2}/{s.replace('^', 'I_').replace('=', '_')}.parquet", index=False)
        print(s, len(df), df.date.min().date(), df.date.max().date())
        time.sleep(1)


def load(s, vix):
    df = pd.read_parquet(f"{RD2}/{s.replace('^', 'I_').replace('=', '_')}.parquet").set_index("date")
    assert df.index.max() < CUT
    r = np.log(df.c).diff()
    bad = r.abs() > 0.5  # data spikes (e.g. contract roll errors): drop the day
    df = df[~bad]
    lp = np.log(df.c)
    df["r"] = lp.diff()
    df["sigma"] = np.sqrt((df.r ** 2).ewm(span=20, min_periods=20).mean())
    df.loc[df.sigma <= 1e-6, "sigma"] = np.nan  # stale-price stretches (numerical guard, added before any result)
    df["cost_unit"] = 0.0010 + 0.02 * df.sigma.fillna(0.02)
    s_ = np.sign(lp - lp.shift(30))
    df["side"] = s_
    df["g1_absmom"] = (lp - lp.shift(30)).abs() / (df.sigma * np.sqrt(30))
    df["g2_ma200"] = s_ * (lp - np.log(df.c.rolling(200).mean()))
    hi, lo = np.log(df.c.rolling(252).max()), np.log(df.c.rolling(252).min())
    df["g3_extreme"] = np.where(s_ > 0, lp - hi, -(lp - lo))
    df["g4_ret252"] = s_ * (lp - lp.shift(252))
    s20 = df.r.rolling(20).std()
    df["g5_vol_regime"] = np.log(s20 / s20.rolling(252).median())
    df["g6_vol_compress"] = np.log(df.r.rolling(10).std() / df.r.rolling(60).std())
    v = df.v.where(df.v > 0) if "v" in df else None
    df["g7_volume"] = np.log(v.rolling(5).mean() / v.rolling(60).mean()) if v is not None else np.nan
    vx = vix.reindex(vix.index.union(df.index)).ffill().shift(1).reindex(df.index)
    df["g8_vix_z"] = (vx - vx.rolling(252).mean()) / vx.rolling(252).std()
    df["vsize"] = np.minimum(1.0, 0.10 / (df.sigma * np.sqrt(252)))
    return df


def side_labels(df, sidecol):
    """Trailing-stop label in the side given per row (lag 1)."""
    lp = np.log(df.c.values); th = K * df.sigma.values; cu = df.cost_unit.values; sd = sidecol
    n = len(lp); L = np.full(n, np.nan); H = np.full(n, np.nan)
    for t in range(n):
        e = t + 1
        if not np.isfinite(th[t]) or e >= n - 1 or not np.isfinite(sd[t]) or sd[t] == 0:
            continue
        s = sd[t]; best = lp[e]
        for j in range(e + 1, min(n, e + 251)):
            if s * lp[j] > s * best:
                best = lp[j]
            if s * lp[j] <= s * best - th[t] or j == e + 250:
                L[t] = (s * (lp[j] - lp[e]) - cu[e] - cu[j]) / th[t]; H[t] = j - e
                break
    return L, H


def build():
    vix = pd.read_parquet(f"{RD2}/I_VIX.parquet").set_index("date").c
    rows = []
    for s in SYMS:
        df = load(s, vix)
        df["L"], df["H"] = side_labels(df, df.side.values)
        df["Lc"], _ = side_labels(df, -df.side.values)
        exit_ix = np.arange(len(df)) + 1 + df.H.fillna(1e9).values
        df["exit_date"] = [df.index[int(e)] if e < len(df) else pd.Timestamp("2100-01-01") for e in exit_ix]
        df["sym"] = s
        df[G] = df[G].replace([np.inf, -np.inf], np.nan)
        df = df.iloc[300:]
        rows.append(df)
    return pd.concat(rows)


def in_seg(p, a, b):
    return p[(p.index >= a) & (p.index <= b) & (p.exit_date <= b)]


def time_boot(p, stat, reps=REPS, seed=5):
    """Calendar block bootstrap: resample 60-session blocks of dates; rows of a date move together."""
    dates = np.array(sorted(p.index.unique()))
    nd = len(dates)
    pos = {d: i for i, d in enumerate(dates)}
    di = np.array([pos[d] for d in p.index])
    order = np.argsort(di, kind="stable")
    di_s = di[order]
    starts = np.searchsorted(di_s, np.arange(nd)); ends = np.searchsorted(di_s, np.arange(nd), side="right")
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(nd / BLOCK))
    out = np.empty(reps)
    for k in range(reps):
        st = rng.integers(0, nd, nb)
        dsel = ((st[:, None] + np.arange(BLOCK)[None, :]).ravel()[:nd]) % nd
        ix = np.concatenate([order[starts[d]:ends[d]] for d in dsel])
        out[k] = stat(ix)
    return out


def ic_test(p, f, reps=REPS):
    m = p[f].notna() & p.L.notna()
    q = p[m]
    x, y = q[f].values, q.L.values
    ic = spearmanr(x, y).correlation
    bs = time_boot(q, lambda ix: np.corrcoef(rankdata(x[ix]), rankdata(y[ix]))[0, 1], reps=reps)
    c = bs - bs.mean()
    return dict(ic=round(float(ic), 4), n=int(m.sum()), p_two=float((np.abs(c) >= abs(ic)).mean()),
                p_pos=float((c >= ic).mean()), p_neg=float((c <= ic).mean()))


def portfolio(p, mult=None):
    """Equal-weight across markets of daily net returns for the base side x vsize (x mult), lag 1, costs."""
    nets = []
    p = p.assign(mult=1.0 if mult is None else mult)
    for s, df in p.groupby("sym"):
        w = (df.side * df.vsize * df.mult).fillna(0).values
        held = np.r_[0, w[:-1]]  # executed next close
        r = df.r.fillna(0).values
        gross = np.r_[0, held[:-1] * (np.exp(r[1:]) - 1)]
        cost = np.abs(np.diff(np.r_[0, held])) * df.cost_unit.values
        nets.append(pd.Series(gross - cost, index=df.index))
    return pd.concat(nets, axis=1).mean(axis=1)


def main():
    if "fetch" in sys.argv:
        fetch(); return
    P = build()
    R = dict(prereg="PREREG_REV2.md", n_markets=len(SYMS))
    d, c = in_seg(P, *DIS), in_seg(P, *CON)
    R["n_rows"] = dict(discovery=int(d.L.notna().sum()), confirmation=int(c.L.notna().sum()),
                       median_hold=float(P.H.median()),
                       n_eff_dis=round(d.L.notna().sum() / P.H.median(), 0), n_eff_con=round(c.L.notna().sum() / P.H.median(), 0))
    # screen on discovery
    screen = [dict(feat=f, **ic_test(d, f, reps=2000)) for f in G]
    cand = sorted([s for s in screen if abs(s["ic"]) >= 0.03 and s["p_two"] < 0.05], key=lambda s: -abs(s["ic"]))[:3]
    fr = dict(screen=screen, selected=[dict(feat=s["feat"], sign=int(np.sign(s["ic"]))) for s in cand])
    if cand:
        feats = [s["feat"] for s in cand]
        q = d[d[feats].notna().all(axis=1) & d.L.notna()]
        X = np.c_[np.ones(len(q)), q[feats].values]
        beta = np.linalg.lstsq(X, q.L.values, rcond=None)[0]
        e = X @ beta
        fr["u"] = dict(feats=feats, beta=beta.tolist(), mu=float(e.mean()), sd=float(e.std()))
    json.dump(fr, open(os.path.join(OUT, "rev2_frozen_dis.json"), "w"), indent=1)
    fr = json.load(open(os.path.join(OUT, "rev2_frozen_dis.json")))
    tests = []
    # T
    for nm, q in (("dis", d), ("con", c)):
        q2 = q[q.L.notna() & q.Lc.notna()]
        z = (q2.L - q2.Lc).values
        bs = time_boot(q2, lambda ix: z[ix].mean())
        res = dict(mean_trend=round(float(q2.L.mean()), 3), mean_counter=round(float(q2.Lc.mean()), 3),
                   diff=round(float(z.mean()), 3), p=float(((bs - bs.mean()) >= z.mean()).mean()),
                   win_trend=round(float((q2.L > 0).mean()), 3), win_counter=round(float((q2.Lc > 0).mean()), 3), n=int(len(q2)))
        if nm == "dis":
            tdis = res
    tests.append(dict(id="T_breadth", D=tdis, C=res, p=res["p"], same_sign=tdis["diff"] > 0))
    for s in fr["selected"]:
        t = ic_test(c, s["feat"])
        tests.append(dict(id=f"F_{s['feat']}", D_ic=[z for z in fr["screen"] if z["feat"] == s["feat"]][0]["ic"], C_ic=t["ic"], n=t["n"],
                          p=t["p_pos"] if s["sign"] > 0 else t["p_neg"], same_sign=bool(np.sign(t["ic"]) == s["sign"])))
    if "u" in fr:
        u = fr["u"]
        X = np.c_[np.ones(len(P)), P[u["feats"]].values]
        z = ((X @ np.array(u["beta"])) - u["mu"]) / u["sd"]
        mult = np.clip(1 + 0.5 * np.nan_to_num(z), 0.25, 1.5)
        b0, b1 = portfolio(P), portfolio(P, mult)
        dd = (b1 - b0)
        res = {}
        for nm, (a, b) in (("D", DIS), ("C", CON)):
            x = dd[(dd.index >= a) & (dd.index <= b)].values
            bt = rev.block_boot_mean(x, block=BLOCK, reps=REPS)
            res[nm] = dict(diff_pct_yr=round(bt["mean"] * 252 * 100, 2), ci90=[round(v * 252 * 100, 2) for v in bt["ci90"]], p=bt["p"],
                           base=rev.perf(b0[(b0.index >= a) & (b0.index <= b)].values, 252), new=rev.perf(b1[(b1.index >= a) & (b1.index <= b)].values, 252))
        tests.append(dict(id="U_breadth", D=res["D"], C=res["C"], p=res["C"]["p"], same_sign=res["D"]["diff_pct_yr"] > 0))
    ps = np.array([t["p"] for t in tests]); m = len(ps); order = np.argsort(ps); run = 0; adj = np.empty(m)
    for rank, i in enumerate(order):
        run = max(run, min(1, (m - rank) * ps[i])); adj[i] = run
    for t, a in zip(tests, adj):
        t["p_holm"] = round(float(a), 4); t["pass"] = bool(a < 0.05 and t["same_sign"])
    R["discovery"] = fr; R["tests"] = tests
    # per-market trend edge (descriptive)
    R["per_market"] = {}
    for s, q in P.groupby("sym"):
        row = {}
        for nm, (a, b) in (("dis", DIS), ("con", CON)):
            qq = in_seg(q, a, b); qq = qq[qq.L.notna() & qq.Lc.notna()]
            row[nm] = round(float((qq.L - qq.Lc).mean()), 3) if len(qq) else None
        R["per_market"][s] = row
    # transfer check on BTC / gold 2020-2025H1 (descriptive, historical)
    tr = {}
    for asset in ("btc", "gold"):
        df = rev.panel(asset)
        lp = np.log(df.c)
        s_ = np.sign(lp - lp.shift(30))
        g = pd.DataFrame(index=df.index)
        g["g1_absmom"] = (lp - lp.shift(30)).abs() / (df.sigma * np.sqrt(30))
        g["g2_ma200"] = s_ * df.f2_ma200
        ann = rev.CFG[asset]["ann"]
        hi, lo = np.log(df.c.rolling(ann).max()), np.log(df.c.rolling(ann).min())
        g["g3_extreme"] = np.where(s_ > 0, lp - hi, -(lp - lo))
        g["g4_ret252"] = s_ * df.f12_ret_365
        g["g5_vol_regime"] = df.f4_vol_regime; g["g6_vol_compress"] = df.f5_vol_compress
        g["g7_volume"] = df.f6_volume; g["g8_vix_z"] = df.f7_vix_z
        df["sidecol"] = s_
        L = rev.labels(df, asset, K)[0]
        S = rev.labels(df, asset, K, side=-1)[0]
        Lt = np.where(s_ > 0, L, S)
        g["L"] = Lt
        g = g[(g.index >= rev.D_SEG[0]) & (g.index <= rev.C_SEG[1])]
        tr[asset] = {s["feat"]: round(float(spearmanr(g[s["feat"]], g.L, nan_policy="omit").correlation), 3) for s in fr["selected"]}
        tr[asset]["trend_minus_counter_note"] = "see REV-1 T tests"
    R["transfer_btc_gold_2020_2025"] = tr
    json.dump(R, open(os.path.join(OUT, "rev2_results.json"), "w"), indent=1, default=str)
    print(json.dumps(dict(n=R["n_rows"], screen=[(s["feat"], s["ic"], round(s["p_two"], 3)) for s in fr["screen"]],
                          tests=[(t["id"], t.get("D_ic", t.get("D", {}).get("diff", t.get("D", {}).get("diff_pct_yr"))),
                                  t.get("C_ic", t.get("C", {}).get("diff", t.get("C", {}).get("diff_pct_yr"))), round(t["p"], 4), t["p_holm"], t["pass"]) for t in tests],
                          transfer=tr), indent=1, default=str))


if __name__ == "__main__":
    main()
