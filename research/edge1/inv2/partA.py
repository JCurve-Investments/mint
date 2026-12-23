"""EDGE-1 inv2 part A: why did the matched events fail? usage: partA.py events | match"""
from clues import *
import matched as Mt
HZ = (5, 10, 21, 63); BASE = "move5 day vol voljump trend market5".split(); MORE = BASE + "long_trend volume vix credit bonds dollar liquidity easing".split()
CLF_ = {**{k: "fut goods" for k in "CLF HGF HOF KCF LEF NGF SBF SIF ZCF ZSF ZWF CTF".split()}, **{k: "fut bonds" for k in "ZBF ZNF".split()}, **{k: "fut fx" for k in "6AF 6BF 6EF 6JF".split()}, **{k: "fut shares" for k in "ESF NQF".split()}}
def endings(c, s): l = np.log(c); return pd.DataFrame({f"y{h}": ((l.shift(-1 - h) - l.shift(-1)) / (s * h ** .5)).clip(-4, 4) for h in HZ})
def ev(c, vol, mk, name, grp, yr):
    lr = np.log(c).diff(); s = lr.rolling(60, min_periods=50).std(); m5 = np.log(c / c.shift(5)) / (s * 5 ** .5); hi = c >= c.rolling(60).max(); vj = lr.rolling(10).std() / s; lv = np.log(vol.where(vol > 0)) if vol is not None else pd.Series(np.nan, c.index); X = pd.DataFrame(dict(move5=m5, day=lr / s, vol=np.log(s), voljump=np.log(vj), trend=np.log(c / c.rolling(200, min_periods=150).mean()) / (s * 200 ** .5), market5=mk.reindex(c.index).ffill(), volume=lv.rolling(5).mean() - lv.rolling(60).mean(), long_trend=np.log(c / c.shift(yr)) / (s * yr ** .5)), c.index).join(endings(c, s)); L = []
    for kd, f in dict(fall=m5 < -1.5, breakout=hi & (lr > s), wild=vj > 1.6).items():
        f = f.fillna(False); f = f & ~f.shift(1, fill_value=False); e = X[f].copy(); e["kind"] = kd; e["m"] = name; e["d"] = e.index; e["g"] = grp; L.append(e)
    return pd.concat(L)
def events():
    H = {}; Mt.run = lambda nm, E, mcols, clues, a, cut, b: H.update({nm: (E, mcols, a, b)}); Mt.funds(); E, mc, a, b = H["funds"]; L = []
    for m, g in E.groupby("m"):
        c = ybar(m).adj["2002-01-01":]; s = np.log(c).diff().rolling(60).std(); L.append(g.join(endings(c, s), on="d"))
    E = pd.concat(L); chk = float(np.corrcoef(E.y, E.y10)[0, 1]); country = set("EFA EWA EWG EWH EWJ EWU EWC EWD EWI EWK EWL EWM EWN EWO EWP EWQ EWS EWT EWW EWY EWZ EEM EZA TUR THD EIDO EPI EPU ECH EIS EPHE VGK VPL IEV ILF AAXJ GXC FXI".split()); sh_ = set(Dp.SHARE); E["g"] = ["shares" if m in sh_ else "country funds" if m.split("_")[-1] in country else "US funds" for m in E.m]; M = macro2(); spx = yh("GSPC").close; mk5 = np.log(spx / spx.shift(5)) / .02; F_ = [ev(yh(m).close.pipe(lambda c: c[c > 0]), yh(m).volume, mk5, m, CLF_[m], 250) for m in CLF_]; A_ = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); A_["d"] = pd.to_datetime(A_.date); b_ = btc_day(); b_.index = b_.index - D; bm = np.log(b_ / b_.shift(5)) / .08; co = []
    for s, q in A_[A_.d < END].groupby("s"):
        q = q.drop_duplicates("d").set_index("d").sort_index(); q = q[q.c > 0]
        if len(q) > 300 and q.c.pct_change().abs().median() > .003: co.append(ev(q.c, q.qv, bm, s, "coins", 365))
    N = pd.concat(F_ + co); dx = np.log(yh("DX-Y.NYB").close).diff(5) / .01; N = N.join(Dp.market(), on="d"); N["dollar"] = dx.reindex(N.d).values; E = pd.concat([E, N]); E[["easing", "liquidity"]] = M.reindex(E.d).values; E = E[E.trend.notna() & E.vol.notna() & (E.d < END)].reset_index(drop=True); E.to_parquet(f"{I2}/events.parquet"); print("same ending as before", chk, len(E)); print(E.groupby(["g", "kind"]).size().unstack().to_string())
def pairs(E, cols, gap, inside, same_day=False):
    """Greedy nearest neighbours as in INTEL-1, optionally only inside a group; same_day pairs events of one date instead."""
    P = []
    for _, g in E.groupby(["kind", "g"] if inside else ["kind"]):
        if len(g) < 60: continue
        X = g[cols]; Z = ((X - X.mean()) / X.std()).clip(-4, 4).fillna(0).values.astype("float32"); t = g.d.values.astype("datetime64[D]").astype(int); ix = g.index.values; n = len(g); used = np.zeros(n, bool); C = []; q2 = (Z ** 2).sum(1)
        for a in range(0, n, 1500):
            dm = q2[a:a + 1500, None] + q2[None] - 2 * Z[a:a + 1500] @ Z.T; dt = np.abs(t[a:a + 1500, None] - t[None]); r = np.arange(len(dm)); bad = (dt != 0) if same_day else (dt < gap); dm[bad] = 9e9; dm[r, a + r] = 9e9; k = min(6, n - 1); j = np.argpartition(dm, k, 1)[:, :k]; v = np.take_along_axis(dm, j, 1); i = np.repeat(a + r, k); C.append(np.c_[v.ravel(), i, j.ravel()])
        C = np.concatenate(C); C = C[C[:, 0] <= .5 * len(cols)]; C = C[np.argsort(C[:, 0])]
        for dd, i, j in C:
            i, j = int(i), int(j)
            if not used[i] and not used[j]: used[i] = used[j] = True; P.append((ix[i], ix[j], dd))
    return pd.DataFrame(P, columns=["i", "j", "d"])
def alike(E, P, y, seed=0, B=300, size=False):
    a, b = E[y].reindex(P.i).values, E[y].reindex(P.j).values; k = np.isfinite(a) & np.isfinite(b); a, b = a[k], b[k]; Q = P[k]; g_ = (E.g + E.kind).reindex(Q.i).values
    f = lambda v: v - pd.Series(v).groupby(g_).transform("mean").values                                          # group averages out, so groups do not create likeness
    if size: a, b = np.abs(a), np.abs(b)
    a, b = f(a), f(b); r = float(np.mean(a * b) / (a.std() * b.std())); g = np.random.default_rng(seed); m = pd.factorize(E.d.reindex(Q.i).dt.to_period("M"))[0]; n = m.max() + 1; S = np.c_[np.bincount(m, a * b, n), np.bincount(m, a * a, n), np.bincount(m, b * b, n)]; w = g.multinomial(n, np.ones(n) / n, B) @ S; se = float((w[:, 0] / np.sqrt(w[:, 1] * w[:, 2])).std()); G = [np.flatnonzero(g_ == u) for u in np.unique(g_)]; H = []
    for _ in range(B):
        c = b.copy()
        for q in G: c[q] = b[g.permutation(q)]
        H.append(np.mean(a * c) / (a.std() * b.std()))
    hi = r + 1.645 * se; return dict(pairs=len(a), alike=r, se_months=se, shuffled_sd=float(np.std(H)), highest_link=max(r, 0) ** .5, highest_link_95=max(hi, 0) ** .5)
def match():
    E = pd.read_parquet(f"{I2}/events.parquet"); O = {}; old = E[E.g.isin(["shares", "country funds", "US funds"])].reset_index(drop=True)
    def run(nm, X, cols, inside, same=False):
        R = {}; P0 = pairs(X, cols, 45, inside, same); P1 = P0 if same else pairs(X, cols, 100, inside)
        if not inside: gg = X.g; R["pairs from different groups"] = float((gg.reindex(P0.i).values != gg.reindex(P0.j).values).mean())
        for h in HZ: P = P1 if h == 63 else P0; R[h] = alike(X, P, f"y{h}"); R[f"{h} size"] = {k: v for k, v in alike(X, P, f"y{h}", size=True).items() if k in ("alike", "se_months")}
        if not same: R["closest tenth, 10 days"] = alike(X, P0.nsmallest(len(P0) // 10, "d"), "y10"); R["closest tenth, 63 days"] = alike(X, P1.nsmallest(len(P1) // 10, "d"), "y63")
        O[nm] = R; print(nm, {k: (round(v["alike"], 3), round(v["se_months"], 3)) if isinstance(v, dict) else round(v, 2) for k, v in R.items()}, flush=True)
    run("1 as before", old, BASE, False); run("2 same group", old, BASE, True); run("3 same group, more clues", old, MORE, True); run("5 same day, same group", old, BASE, True, True); f = E[E.g.str.startswith("fut")].reset_index(drop=True); c = E[(E.g == "coins")].reset_index(drop=True); run("futures, same class", f, BASE, True); run("futures, more clues", f, MORE, True); run("coins", c, BASE, True); run("coins, more clues", c, MORE, True); run("coins, same day", c, BASE, True, True)
    for kd in ("fall", "breakout", "wild"): X = old[old.kind == kd].reset_index(drop=True); run(f"2 same group, {kd}", X, BASE, True)
    out("partA_matching", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
