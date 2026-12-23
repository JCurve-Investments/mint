"""INTEL-1 part 3, matched events. usage: matched.py funds | coins"""
from causes import *
import dips as Dp
def pairs(E, mcols, tick):
    """Nearest neighbour of the same kind on standardised matching clues, at least 45 days apart; each event used once, closest pairs first."""
    out = []
    for kd, g in E.groupby("kind"):
        X = g[mcols]; Z = ((X - X.mean()) / X.std()).clip(-4, 4).fillna(0).values; t = g.d.values.astype("datetime64[D]").astype(int); idx = g.index.values; used = np.zeros(len(g), bool); n = len(g); C = []
        for a in range(0, n, 1500): dm = ((Z[a:a + 1500, None] - Z[None]) ** 2).sum(2); dm[np.abs(t[a:a + 1500, None] - t[None]) < 45] = 9e9; k = min(6, n - 1); j = np.argpartition(dm, k, 1)[:, :k]; C += [(dm[i, q], a + i, q) for i in range(len(dm)) for q in j[i]]
        for dd, i, j in sorted(C):
            if dd > .5 * len(mcols): break
            if not used[i] and not used[j]: used[i] = used[j] = True; out.append((kd, idx[i], idx[j], dd))
    return pd.DataFrame(out, columns=["kind", "i", "j", "dist"])
def compare(E, P, clues, a, b):
    """Within pairs that ended more than one usual size apart: does the better one have more of each clue? Sign test on months."""
    d = E.d.reindex(P.i).values; d2 = E.d.reindex(P.j).values; k = (d >= np.datetime64(a)) & (d < np.datetime64(b)) & (d2 >= np.datetime64(a)) & (d2 < np.datetime64(b)); Q = P[k]; yi, yj = E.y.reindex(Q.i).values, E.y.reindex(Q.j).values; w = np.abs(yi - yj) > 1; Q, s = Q[w], np.sign(yi - yj)[w]; O = {}
    for c in clues:
        x = (E[c].reindex(Q.i).values - E[c].reindex(Q.j).values) * s; sd = E[c].std(); ok = np.isfinite(x); m = pd.Series(np.clip(x[ok] / sd, -4, 4), E.d.reindex(Q.i).dt.to_period("M").values[ok]); mm = m.groupby(level=0).mean(); O[c] = [int(ok.sum()), float(m.mean()), float(2 * st.t.sf(abs(mm.mean() / (mm.std() / len(mm) ** .5)), len(mm) - 1)) if len(mm) > 5 else 1., float(mm.mean())]
    return O, len(Q)
def run(nm, E, mcols, clues, a, cut, b):
    P = pairs(E, mcols, None); D0, n0 = compare(E, P, clues, a, cut); D1, n1 = compare(E, P, clues, cut, b); found = {c: v for c, v in D0.items() if v[2] < .1}; ex = {c: [D1[c][0], D1[c][1], D1[c][3], (D1[c][2] / 2 if np.sign(D1[c][3]) == np.sign(v[3]) else 1 - D1[c][2] / 2)] for c, v in found.items()}; O = dict(events=len(E), pairs=len(P), different_ending=[n0, n1], discovery=D0, exam=ex); by = {}
    for kd in E.kind.unique(): q = P[P.kind == kd]; r, m = compare(E, q, list(found), cut, b); by[kd] = {c: [v[0], round(v[3], 3), round(v[2], 3)] for c, v in r.items()}
    yi, yj = E.y.reindex(P.i).values, E.y.reindex(P.j).values; O["do lookalikes end alike"] = float(np.corrcoef(yi, yj)[0, 1]); O["exam_by_kind"] = by; save(f"matched_{nm}", O)
def funds():
    M = Dp.market(); L = []; bk_ = []; pp = [p for p in Dp.USED + Dp.NEWF + Dp.SHARE if os.path.exists(f"{RAW}/{p}.json")]; spy = ybar("v2/y_SPY").adj; dx = np.log(yh("DX-Y.NYB").close); dol = dx.diff(5) / .01
    for p in pp:
        a = ybar(p)["2002-01-01":]; c = a.adj; lr = np.log(c).diff(); s = lr.rolling(60).std(); m5 = np.log(c / c.shift(5)) / (s * 5 ** .5); hi = c >= c.rolling(60).max(); vj = lr.rolling(10).std() / s; lv = np.log(a.volume.where(a.volume > 0)); y = np.log(c.shift(-11) / c.shift(-1)) / (s * 10 ** .5); X = pd.DataFrame(dict(move5=m5, day=lr / s, vol=np.log(s), voljump=np.log(vj), trend=np.log(c / c.rolling(200).mean()) / (s * 200 ** .5), market5=(np.log(spy / spy.shift(5)) / .02).reindex(c.index), volume=lv.rolling(5).mean() - lv.rolling(60).mean(), long_trend=np.log(c / c.shift(250)) / (s * 250 ** .5), closes_near_low=((a.close - a.close.rolling(5).min()) / (a.close.rolling(5).max() - a.close.rolling(5).min() + 1e-9)), overnight=(np.log(a.open * c / a.close / c.shift(1)).rolling(5).sum() / (s * 5 ** .5)), y=y), c.index); K0 = dict(fall=m5 < -1.5, breakout=hi & (lr > s), wild=vj > 1.6)
        for kd, f in K0.items():
            f = f.fillna(False); f = f & ~f.shift(1, fill_value=False); e = X[f].copy(); e["kind"] = kd; e["m"] = p; e["d"] = e.index; L.append(e)
    E = pd.concat(L).reset_index(drop=True); E = E.join(M, on="d"); E["dollar"] = dol.reindex(E.d).values; cnt = E[E.kind == "fall"].groupby("d").size(); E["breadth"] = cnt.reindex(E.d).fillna(0).values; E["monthday"] = E.d.dt.day; E = E[(E.d < END - 20 * D) & E.y.notna() & E.trend.notna()].reset_index(drop=True); E["y"] = E.y.clip(-4, 4); run("funds", E, "move5 day vol voljump trend market5".split(), "volume long_trend closes_near_low overnight vix vixterm credit bonds dollar breadth monthday".split(), "2003-01-01", "2015-01-01", "2025-06-01")
def coins():
    S = "BTC ETH XRP SOL BNB DOGE ADA LTC LINK TRX ETC".split(); L = []; ex = pd.read_csv(f"{RAW}/exflow.csv", index_col=0, parse_dates=True); ex.index = ex.index.tz_localize(None); nf = zz_((ex.FlowInExNtv - ex.FlowOutExNtv) / ex.SplyExNtv); b0 = None
    for s in S:
        d = pd.read_parquet(f"{RAW}/v2/m1_{s}.parquet", columns=["t", "c", "qv", "buy"]); g = d.groupby(pd.to_datetime(d.t.astype("int64") * 60, unit="s").dt.normalize().values); c = g.c.last(); c = c[c.index < END]; a = g[["qv", "buy"]].sum().reindex(c.index); b0 = c if b0 is None else b0; m = met(s); lr = np.log(c).diff(); sd = lr.rolling(60, min_periods=40).std(); m3 = np.log(c / c.shift(3)) / (sd * 3 ** .5); vj = lr.rolling(7).std() / sd; oi = np.log(m.oi).reindex(c.index)
        X = pd.DataFrame(dict(move3=m3, day=lr / sd, vol=np.log(sd), voljump=np.log(vj), trend=np.log(c / c.shift(30)) / (sd * 30 ** .5), market3=(np.log(b0 / b0.shift(3)) / .05).reindex(c.index), open_interest_3d=oi.diff(3), open_interest_30d=oi.diff(30), crowd=zz_(np.log(m.crowd)).reindex(c.index), top_traders=zz_(np.log(m.top)).reindex(c.index), buying=zz_(2 * a.buy / a.qv - 1).rolling(3).mean(), volume=np.log(a.qv.rolling(3).mean() / a.qv.rolling(30).mean()), bitcoin_deposits=nf.rolling(3).mean().reindex(c.index), shares_5d=(np.log(yh("GSPC").close).diff(5) / .02).reindex(pd.date_range("2019-01-01", END)).ffill().reindex(c.index), y=(np.log(c.shift(-7) / c) / (sd * 7 ** .5)).clip(-4, 4)), c.index)
        for kd, f in dict(fall=m3 < -1.2, breakout=(c >= c.rolling(30).max()) & (lr > sd), wild=vj > 1.4).items():
            f = f.fillna(False); f = f & ~f.shift(1, fill_value=False); e = X[f].copy(); e["kind"] = kd; e["m"] = s; e["d"] = e.index; L.append(e)
    E = pd.concat(L).reset_index(drop=True); E = E[(E.d >= "2022-01-01") & (E.d < END - 10 * D) & E.y.notna()].reset_index(drop=True); run("coins", E, "move3 day vol voljump trend market3".split(), "open_interest_3d open_interest_30d crowd top_traders buying volume bitcoin_deposits shares_5d".split(), "2022-01-01", "2023-10-01", "2025-06-20")
def falls():
    """M3: after a 5-day fall, does the past year's trend tell recoveries from further falls?"""
    from volsize import MK
    A_ = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); A_["d"] = pd.to_datetime(A_.date); G = {"futures": {s: yh(s).close for s in MK}, "coins": {s: a.drop_duplicates("d").set_index("d").c.sort_index() for s, a in A_.groupby("s")}, "funds only": {p: ybar(p).adj for p in Dp.USED + Dp.NEWF if os.path.exists(f"{RAW}/{p}.json")}, "shares only": {p: ybar(p).adj for p in Dp.SHARE if os.path.exists(f"{RAW}/{p}.json")}}; O = {}
    for nm, S in G.items():
        L = []
        for s, c in S.items():
            c = c[(c > 0) & (c.index < END)]; yr = 365 if nm == "coins" else 250
            if len(c) < yr + 60: continue
            lr = np.log(c).diff().clip(-.6, .6); sd = lr.rolling(60, min_periods=40).std(); lc = lr.cumsum(); m5 = lc.diff(5) / (sd * 5 ** .5); f = (m5 < -1.5).fillna(False); f = f & ~f.shift(1, fill_value=False); y = ((lc.shift(-11) - lc.shift(-1)) / (sd * 10 ** .5)).clip(-4, 4); L.append(pd.DataFrame(dict(x=lc.diff(yr) / (sd * yr ** .5), y=y, pct=100 * (lc.shift(-11) - lc.shift(-1))), c.index)[f])
        e = pd.concat(L).dropna().sort_index(); e = e if nm in ("futures", "coins") else e["2015":]; mo = e.index.to_period("M"); r = lambda q: q.rank(pct=True) - .5; e["q"] = r(e.x) * (e.y - e.y.mean()); m = e.q.groupby(mo).mean(); up, dn = e[e.x > 0], e[e.x <= 0]; w = lambda q: [float(q.pct.groupby(q.index.to_period("M")).mean().mean()), len(q)]; O[nm] = dict(falls=len(e), months=len(m), link=float(st.spearmanr(e.x, e.y)[0]), t=float(m.mean() / m.std() * len(m) ** .5), p=float(st.t.sf(m.mean() / m.std() * len(m) ** .5, len(m) - 1)), next_10_days_pct=dict(rose_past_year=w(up), fell_past_year=w(dn)))
    save("matched_falls", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
