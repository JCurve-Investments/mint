"""Forced moves, falls and thin 5-sigma moves on coins or years not used before (hourly); liquidations of new coins; the lead FALL15. usage: mi.py early n39 liq fall15"""
from mc import *
def grid(d, col): d = d.drop_duplicates(["s", "h"]); h = np.arange(d.h.min(), d.h.max() + 1); return {c: d.pivot(index="h", columns="s", values=c).reindex(h) for c in col}
def prep(d, oi=None):
    d["h"] = d.t // 60; G = grid(d, ["o", "h_", "l", "c", "v", "b"]); o, c, v, tb = G["o"], G["c"], G["v"], G["b"]; ret = np.log(c).diff(); rb = ret.BTCUSDT; m = lambda x: x.rolling(720, min_periods=500); beta = (m(ret.mul(rb, axis=0)).mean() - m(ret).mean().mul(m(rb).mean(), axis=0)).div(m(rb).var(), axis=0).shift(1).clip(0, 3); x = ret - beta.mul(rb, axis=0); sg = np.sqrt((x ** 2).rolling(720, min_periods=500).mean()).shift(1); z = x / sg; relv = np.log(v / v.groupby(o.index % 24).transform(lambda q: q.rolling(30, min_periods=20).median().shift(1))); im = 2 * tb / v - 1; imz = (im - m(im).mean().shift(1)) / m(im).std().shift(1); dq = None
    if oi is not None: oi["h"] = (pd.to_datetime(oi.t) - pd.Timestamp(0)) // pd.Timedelta(hours=1); oi = oi.drop_duplicates(["s", "h"]).pivot(index="h", columns="s", values="oi").reindex(index=o.index, columns=o.columns); oi = oi.where(oi > 0); dq = (np.log(oi.shift(-1)) - np.log(oi)).rolling(720, min_periods=400).rank(pct=True)
    use = pd.DataFrame(True, o.index, o.columns); use["BTCUSDT"] = False; return dict(G=G, beta=beta, sg=sg, z=z, relv=relv, imz=imz, dq=dq, use=use)
def ev(X, kind, zt=3., hold=24, late=0, cm=1., hedge=True, maker=False, only=0):
    G, z = X["G"], X["z"]; o, c = G["o"], G["c"]; s = np.sign(z); k = X["use"] & (z.abs() >= zt); k = k & (X["dq"] <= .05) & (X["imz"] * s > 0) if kind == "forced" else k & (X["relv"] < 0) if kind == "thin" else k; k = k & (s == only) if only else k; L = []; last = {}; O_ = o.values; Cc = c.ffill(limit=48).values; hi, lo = G["h_"].values, G["l"].values; B = o.columns.get_loc("BTCUSDT"); h0 = o.index[0]; be_, sg_, z_ = X["beta"].values, X["sg"].values, z.values
    for i, j in zip(*np.nonzero(k.values)):
        if i - last.get(j, -999) < max(hold, 24) + 2: continue
        last[j] = i; e = i + 1 + late; y = e + hold
        if y >= len(O_): continue
        p0, p1 = O_[e, j], O_[y, j]; side = -np.sign(z_[i, j]); be = be_[i, j] if hedge else 0.
        if not np.isfinite(p0): continue
        p1 = p1 if np.isfinite(p1) else Cc[y, j]; cost = .003 + 2 * be * .001
        if not np.isfinite(p1): continue
        if maker:
            p0 = Cc[i, j]; ok = lo[e, j] < p0 * .9998 if side > 0 else hi[e, j] > p0 * 1.0002
            if not ok: continue
            cost = .0007
        g = side * (p1 / p0 - 1) - side * be * (O_[y, B] / O_[e, B] - 1); L.append((h0 + e, o.columns[j], side, g - cost * cm, g, g / (sg_[i, j] * hold ** .5)))
    return pd.DataFrame(L, columns="h0 s side r g u".split())
wk = lambda E: (E.h0 // 168).values
def bk(E, hold, cap=.1): E = E.sort_values("h0"); n = np.searchsorted(E.h0.values, E.h0.values, "right") - np.searchsorted(E.h0.values, E.h0.values - hold, "right"); w = np.minimum(cap, 1 / np.maximum(n, 1)); d = pd.to_datetime((E.h0 + hold).values * 3600, unit="s").normalize(); f = lambda x: pd.Series(x * w, d).groupby(level=0).sum().reindex(pd.date_range(d.min(), min(d.max(), END - D))).fillna(0); return f(E.g.values), f(E.r.values), f(E.r.values * 2 - E.g.values)
def rec(X, kw, code, nb):
    E = ev(X, **kw); a = lambda E: dict(gross_pct=tstat(100 * E.g, wk(E)), net_pct=tstat(100 * E.r, wk(E)), x2_pct=float(100 * (2 * E.r - E.g).mean()), usual_moves=tstat(E.u.clip(-6, 6), wk(E))) if len(E) > 40 else dict(n=len(E)); o = a(E)
    if len(E) <= 40: o["versions"] = {n: a(ev(X, **{**kw, **k})) for n, k in nb.items()}; save(code, o); return E
    o["cost_pct"] = float(100 * (E.g - E.r).mean()); o["coins"] = int(E.s.nunique()); o["poker"] = b.expected_value(E.r); o["equivalence"] = res.equivalence(o["gross_pct"]["value"], o["gross_pct"]["se"], o["cost_pct"]); o["versions"] = {n: a(ev(X, **{**kw, **k})) for n, k in nb.items()}; y = pd.to_datetime(E.h0 * 3600, unit="s").dt.year; o["years"] = {int(q): tstat(100 * E.g[y == q], wk(E[y == q])) for q in y.unique() if (y == q).sum() > 40}
    if "forced" in kw["kind"]: o["same_size_any_kind"] = a(ev(X, **{**kw, "kind": "any"}))
    try: o["book"] = J(*bk(E, kw["hold"] if "hold" in kw else 24), "x_" + code)
    except Exception as e: o["book"] = str(e)
    save(code, o); return E
N5 = {"4 usual": dict(zt=4.), "6 usual": dict(zt=6.), "4 h": dict(hold=4), "not hedged": dict(hedge=False), "resting, not hedged": dict(hedge=False, maker=True), "after falls": dict(only=-1), "after rises": dict(only=1)}
def early(): d = pd.read_parquet(f"{N_}/h1_early.parquet").rename(columns={"h": "h_"}); X = prep(d); rec(X, dict(kind="thin", zt=5.), "MI1-LEAD-5SIGMA_2020-21", N5); X["relv"] = -X["relv"]; E = ev(X, "thin", zt=5.); save("5sigma_on_heavy_volume_2020-21", dict(gross=tstat(100 * E.g, wk(E))))
def n39():
    d = pd.read_parquet(f"{N_}/h1_new.parquet").rename(columns={"h": "h_"}); X = prep(d, pd.read_parquet(f"{N_}/oi_new.parquet") if os.path.exists(f"{N_}/oi_new.parquet") else None); rec(X, dict(kind="thin", zt=5.), "MI1-LEAD-5SIGMA_N39", N5)
    if X["dq"] is not None: rec(X, dict(kind="forced"), "MI1-CAUSE-FORCED", {"4 h": dict(hold=4), "72 h": dict(hold=72), "4 usual": dict(zt=4.), "not hedged": dict(hedge=False), "resting, not hedged": dict(hedge=False, maker=True), "after rises": dict(only=1), "after falls": dict(only=-1)}); rec(X, dict(kind="forced", only=-1, hold=4, hedge=False), "MI1-LEAD-FALLS", {"1 h": dict(hold=1), "8 h": dict(hold=8), "24 h": dict(hold=24), "4 usual": dict(zt=4.), "hedged": dict(hedge=True), "resting": dict(maker=True)})
def liq():
    q = pd.read_parquet(f"{N_}/liq_new.parquet"); print(q.columns.tolist(), q.head(2).to_string()); c = {x.lower(): x for x in q.columns}; t = pd.to_numeric(q[c["time"]]); q["h"] = t // 3600000; q["n"] = pd.to_numeric(q[c.get("accumulated_fill_quantity", c.get("original_quantity"))]); sc = c["side"]; q[sc] = q[sc].str.upper(); H = pd.concat([pd.read_parquet(f"{RAW}/income/h1.parquet", columns=["s", "h", "o", "c"]), pd.read_parquet(f"{N_}/h1_new.parquet", columns=["s", "t", "o", "c"]).assign(h=lambda d: d.t // 60)[["s", "h", "o", "c"]]]); want = {x + "USDT": x for x in q.s.unique()} | {"1000" + x + "USDT": x for x in q.s.unique()}; H = H[H.s.isin(want)]; H["s"] = H.s.map(want); H = H[(H.h >= q.h.min() - 800) & (H.h <= q.h.max() + 100)].drop_duplicates(["s", "h"]); ix = np.arange(int(q.h.min()), int(q.h.max()) + 1); o, cl = (H.pivot(index="h", columns="s", values=k).reindex(np.arange(ix[0] - 1, ix[-1] + 80)) for k in "oc"); r = np.log(cl).diff(); L = []; col = list(o.columns); print("coins with prices", len(col))
    for hold in (24, 4, 72):
        for side, sgn in (("SELL", 1), ("BUY", -1)):
            x = q[q[sc] == side].pivot_table(index="h", columns="s", values="n", aggfunc="sum").reindex(index=ix, columns=col).fillna(0); rk = x.rolling(720, min_periods=480).quantile(.99).shift(1); hit = (x > rk) & (x > 0) & (np.sign(r.reindex(ix)) == -sgn); last = {}
            for i, s in hit.stack()[lambda v: v].index:
                if i - last.get(s, -999) < hold: continue
                last[s] = i; e, u = i + 1, i + 1 + hold
                if u in o.index: L.append((e, s, sgn, sgn * (o.at[u, s] / o.at[e, s] - 1), hold))
    E = pd.DataFrame(L, columns="h0 s side g hold".split()).dropna(); f = lambda k: tstat(100 * E.g[k], wk(E[k])); p = E.hold == 24; T = pd.to_datetime(E.h0 * 3600, unit="s"); O_ = dict(coins=len(col), primary_gross=f(p), after_forced_selling=f(p & (E.side > 0)), after_forced_buying=f(p & (E.side < 0)), h4=f(E.hold == 4), h72=f(E.hold == 72), first_half=f(p & (T < "2024-03")), second_half=f(p & (T >= "2024-03")), first_half_selling=f(p & (E.side > 0) & (T < "2024-03"))); a = O_["primary_gross"]; O_["equivalence"] = res.equivalence(a["value"], a["se"], .30); O_["equivalence_resting"] = res.equivalence(a["value"], a["se"], .07); Q = E[p].assign(r=lambda d: d.g - .003); O_["book"] = J(*bk(Q, 24), "x_liq"); save("LIQUIDATION", O_)
def fall15():
    import fast; T0 = pd.Timestamp("2020-01-01"); O_ = {}; A = {}
    def ser(name, t0):
        d = pd.read_parquet(f"{N_}/{name}.parquet"); out = {}
        for s, g in d.groupby("s"): g = g.drop_duplicates("t").sort_values("t"); i = g.t.values // 15; i0 = i[0]; n = i[-1] - i0 + 1; x = np.full(n, np.nan); x[i - i0] = g.c.values; out[s] = (i0, x)
        return out
    def run(P, th=5., hold=96, lag=1, side=-1):
        L = []
        for s, (i0, c) in P.items():
            r = np.full(len(c), np.nan); r[1:] = np.log(c[1:] / c[:-1]); r2 = pd.Series(r * r); sd = np.sqrt(r2.rolling(672, min_periods=538).mean().shift(1)).values; z = np.nan_to_num(r / sd); J_ = np.flatnonzero(side * z > th); f = np.full(len(c), np.nan); f[:-hold] = c[hold:] / c[:-hold] - 1; free = 0; tot = pd.Series(f).groupby((i0 + np.arange(len(c))) // 8736).mean(); cf = pd.Series(c).ffill(limit=192).values
            for j in J_:
                if j < free or j + lag + hold >= len(c) + 0: continue
                free = j + hold; p, e = c[j + lag], cf[j + lag + hold]
                if np.isfinite(p) and np.isfinite(e): L.append((s, i0 + j, 100 * (e / p - 1), 100 * tot.get((i0 + j) // 8736, 0.)))
        return pd.DataFrame(L, columns="s i g d".split())
    w = lambda E: (E.i // 672).values; f = lambda E: dict(gross=tstat(E.g, w(E)), net=tstat(E.g - .3, w(E)), x2=tstat(E.g - .6, w(E)), net_beyond_ordinary=tstat(E.g - E.d - .3, w(E)), coins=int(E.s.nunique()), best_ten_weeks_share=float((lambda k: k.nlargest(10).sum() / k.sum())((E.g - .3).groupby(w(E)).sum())), poker=b.expected_value(E.g / 100 - .003))
    PA, PB = ser("f15_spot", 0), ser("f15_perp", 0); PA = {k: v for k, v in PA.items()}; A, B_ = run(PA), run(PB); O_["A spot 2017-19"] = f(A); O_["B 60 further perpetuals"] = f(B_); O_["A and B"] = f(pd.concat([A, B_])); O_["neighbours_net_A_B"] = {n: tstat(E.g - .3, w(E)) for n, E in {"4 usual": pd.concat([run(PA, 4.), run(PB, 4.)]), "6 usual": pd.concat([run(PA, 6.), run(PB, 6.)]), "6 h": pd.concat([run(PA, hold=24), run(PB, hold=24)]), "3 days": pd.concat([run(PA, hold=288), run(PB, hold=288)]), "1 h late": pd.concat([run(PA, lag=4), run(PB, lag=4)])}.items()}; O_["after rises instead (gross)"] = tstat((lambda E: E.g)(q := pd.concat([run(PA, side=1), run(PB, side=1)])), w(q)); E = pd.concat([A, B_]); yr = pd.to_datetime(E.i * 900, unit="s").dt.year; O_["years_net"] = {int(y): tstat(E.g[yr == y] - .3, w(E[yr == y])) for y in sorted(yr.unique())}
    Q = E.assign(h0=E.i // 4 + 1, g=E.g / 100); Q["r"] = Q.g - .003; Q = Q[Q.h0 > 0]; O_["book"] = J(*bk(Q, 24), "x_fall15"); Q.to_parquet(f"{OUT}/fall15_trades.parquet"); save("FALL15", O_)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
