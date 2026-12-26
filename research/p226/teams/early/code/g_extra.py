"""P226 early: extra checks and the shared method experiments. usage: g_extra.py liquidity stable monthend ceiling clones replay"""
from lib import *
W = list(sys.argv[1:]); sys.argv = sys.argv[:1]
import b_btc as B, d_rules as R
def liquidity():
    """13-week link: is .30 large for a clue and a result this slow? The clue moved in time (all shifts of at least 200 days) says how large a link luck gives."""
    x = std(B.liq(13)); p = btc(); o = {}
    for nm, k in (("whole history of the bench", ""), ("2019 on", "2019")):
        a = pd.concat([x, ahead(p, 91)], axis=1).dropna(); a = a[k:] if k else a; u, v = a.iloc[:, 0].rank().values, a.iloc[:, 1].rank().values; f = lambda q: np.corrcoef(q, v)[0, 1]; s = np.array([f(np.roll(u, i)) for i in range(200, len(u) - 200, 7)]); o[nm] = dict(link=float(f(u)), shifted_sd=float(s.std()), share_as_good=float((s >= f(u)).mean()), n=len(u), independent_blocks=len(u) // 91)
    res("X-LIQUIDITY", o)
def stable():
    s = pd.read_csv(f"{E_}/stable.csv", index_col=0, parse_dates=True).v.asfreq("D").ffill(); x = std((np.log(s) - np.log(s.shift(28))).shift(1).dropna()); C, Q, top = R.coinpanel(); o = {}
    for nm, sub in (("all coins", None), ("coins minus Bitcoin", 1)):
        P = {}
        for c in C:
            if c == "BTCUSDT" or top[c].sum() < 150: continue
            y = ahead(C[c].dropna().reindex(C.index), 14); y = y - ahead(C.BTCUSDT, 14) if sub else y; P[c] = (x.reindex(C.index).where(top[c]), y)
        o[nm] = panel(P, names=False)
    res("X-STABLE", o)
def monthend():
    """Foreign share indexes: side against what the index did against US long bonds up to 4 sessions before month end; the same 4-session trade ending 10 sessions earlier is the control."""
    T_ = Y("TLT").adj; o = {}; X = {}
    for f in "AEX AXJO BFX FCHI FTSE GDAXI GSPTSE HSI N225 SSMI STOXX50E".split():
        c = Y(f); c = c.adj if "adj" in c else c.c; d = pd.concat([c, T_.reindex(c.index, method="ffill", limit=3)], axis=1).dropna().set_axis(["s", "b"], axis=1)["2002-08":]; L = []
        for m, g in d.groupby(d.index.to_period("M")):
            e = d.index.get_loc(g.index[-1]); j = d.index.get_loc(g.index[0]) - 1
            if len(g) < 18 or j < 0: continue
            v = [g.index[-1]]
            for back in (0, 10):
                z = e - 4 - back
                if z <= j + 1: v.append(np.nan); continue
                q = np.sign(d.s.iloc[z] / d.s.iloc[j] - d.b.iloc[z] / d.b.iloc[j]); v.append(-q * (d.s.iloc[z + 4] / d.s.iloc[z] - 1))
            L.append(v)
        X[f] = pd.DataFrame(L, columns=["m", "end", "mid"]).assign(m=lambda q: q.m.dt.to_period("M")).set_index("m")
    t_ = lambda z: dict(months=len(z), mean_pct=100 * float(z.mean()), se=100 * float(z.std() / len(z) ** .5))
    E, Md = (pd.DataFrame({f: X[f][k] for f in X}) for k in ("end", "mid")); a, c = E.mean(axis=1).dropna(), Md.mean(axis=1).dropna(); d = (E - Md).mean(axis=1).dropna(); h = a.index[len(a) // 2]
    res("X-MONTHEND", dict(last_4_sessions=t_(a), halves=[t_(a[:h]), t_(a[h:])], control_mid_month=t_(c), difference=t_(d), markets_right=int((E.mean() > 0).sum()), markets=E.shape[1], by_market={f: 100 * float(E[f].mean()) for f in E}))
def ceiling():
    """L: a made-up clue of known strength on the real history: what it would have earned as a size clue and what this history can show."""
    o = {}
    for a, h in (("btc", 5), ("btc", 21), ("gold", 5), ("gold", 21)):
        p = btc() if a == "btc" else gold(); y = ahead(p, h, b.LAG[a]).dropna()["2015-07-19":]; y = (y.rank(pct=True) - .5) * 12 ** .5; o[f"{a}, next {h} days"] = {}
        for rho in (0., .03, .06, .12, .25, 1.):
            G, S = [], []
            for k in range(1 if rho == 1. else 12):
                g = np.random.default_rng(100 + k); f = .5 ** (1 / h); e = g.standard_normal(len(y)); n = pd.Series(e, y.index).ewm(alpha=1 - f, adjust=False).mean(); z = rho * y + (1 - rho ** 2) ** .5 * n / n.std(); r = b.apply_clue(z, a, "size"); G.append(r["eq_pp"]); S.append(r["se"])
            o[f"{a}, next {h} days"][f"link {rho}"] = dict(gain=float(np.mean(G)), spread=float(np.std(G)), se_of_one_test=float(np.mean(S)), chance_seen=b.power(float(np.mean(G)), float(np.mean(S))))
    res("X-CEILING", o)
def clones():
    o = {}
    for f in b.FORMATS:
        pr = b.lab_clue(f, "btc", 5, 20, exam=False)["results"]; ex = b.lab_clue(f, "btc", 5, 20)["results"]; o[f] = dict(practice={k: pr[k]["gain"] for k in ("none", "weak", "moderate", "strong")}, exam={k: ex[k]["gain"] for k in ("none", "weak", "moderate", "strong", "misleading")}, exam_se=ex["moderate"]["se"], exam_found=ex["moderate"]["found"])
    res("X-CLONES", o)
def replay():
    C = "HASH ADDRESSES MINER-INCOME NETWORK-SUM GBTC-MOOD LIQUIDITY-BTC LIRA-PREMIUM BTC-STOCKS DIR-H3 BRK2-STABLE FG-DISP FG-BTCFLOW BYAKUGAN".split(); Z = pd.DataFrame({c: pd.read_parquet(f"/tmp/work/early/res/{c}_z.parquet").z for c in C}); M = b.mint(); Z = Z.reindex(M.index).ffill(limit=10); mo = (1 + M.best).groupby(M.index.to_period("M")).prod() - 1; bm = (M.btc * M.h_btc).groupby(M.index.to_period("M")).sum() / 2; worst = mo.nsmallest(10).index; first = Z.shift(1).groupby(Z.index.to_period("M")).first(); warn = (first < -1).sum(axis=1); can = first.notna().sum(axis=1); ok = can >= 5; oth = mo.index[ok & ~mo.index.isin(worst)]; w_ = [k for k in worst if ok[k]]
    by = {c: [float((first[c][w_].dropna() < -1).mean()), float((first[c][oth].dropna() < -1).mean())] for c in C}; m = pd.Series(np.where((Z < -1).sum(axis=1) >= 2, .5, 1.), M.index).shift(1).fillna(1.); mm = m.where(~m.index.to_period("M").isin(worst), 1.); n, r = mult(mm); n2, r2 = mult(m); k = M.index.to_period("M").isin(worst); a, n_ = M.best[~k], n[~k]; g = b.gain(a, n_)
    res("X-REPLAY", dict(worst={str(q): dict(mint_pct=100 * float(mo[q]), bitcoin_part_pct=100 * float(bm[q]), clues_warning=int(warn[q]), clues_available=int(can[q])) for q in worst}, warned_two_or_more=[float((warn[w_] >= 2).mean()), float((warn[oth] >= 2).mean())], months=[len(w_), len(oth)], by_clue_worst_against_other=by, other_months=dict(eq_pp=g["gain"], se=g["se"]), over_twin_other_months=r.get("over_twin"), all_months_not_clean={q: r2[q] for q in ("eq_pp", "se")}))
for w in W: globals()[w]()
