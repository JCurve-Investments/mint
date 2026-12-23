"""EDGE-1 inv2 amendment 1: L1 early ownership on new futures, L2 ceiling for trend trades, L3 price-only model."""
from exam import *
import winners as Wn, partA as PA
NEW = "6M 6N 6S 6L 6Z CC GF HE KE LBS MWE OJ PA PL RB ZF ZL ZM ZO ZR ZT".split(); OLD = [m for m in Wn.FUT if m in COTMAP]
def flipped(c): return 1e4 / c                                                                                   # a short entry is a long entry in the inverse price
def mk(m, c, C):
    q = c[c > 0].dropna(); r = np.log(q).diff(); q = q[~((r.abs() > 8 * r.rolling(60).std().shift(1)) & (r.shift(-1) * r < 0) & (r.abs() > .05))]; spx = Wn.cal(yh("GSPC").close); O = {}
    for side, f in (("long", lambda x: x), ("short", flipped)):
        T = pd.DataFrame(Wn.trades(f(Wn.cal(q)), None, spx, m, "other")); T = T[np.isfinite(T.y)]; x = C[m].reindex(pd.DatetimeIndex(T.t0)); T["oi_growth"], T["traders_growth"] = x.oi_growth.values, x.traders_growth.values; O[side] = net(T)
    return O
def show(T):
    T = T[T.oi_growth.notna() & T.traders_growth.notna()].reset_index(drop=True); T["s"] = -(T.oi_growth / .169 + T.traders_growth / .104).clip(-6, 6) / 2; lo, hi = np.quantile(T.y, [.1, .9]); T["big"], T["bad"] = (T.y >= hi) * 1, (T.y <= lo) * 1; a = aucx(T); m = money(T, SZ(T.s)); k = blocks(T); u = np.unique(k, return_inverse=True)[1]; g = np.random.default_rng(3); I = [np.flatnonzero(u == i) for i in range(u.max() + 1)]; S = [st.spearmanr(*T.iloc[np.concatenate([I[i] for i in g.integers(0, len(I), len(I))])][["s", "y"]].values.T)[0] for _ in range(300)]; q = pd.qcut(T.s, 3, labels=False); return dict(trades=len(T), markets=T.m.nunique(), auc=a["auc"], auc_se=a["se"], visible=a["visible"], link=float(st.spearmanr(T.s, T.y)[0]), link_se=float(np.std(S)), gain=m["gain"], gain_se=m["se"], big_profit_kept=m["big_profit_kept"], net_by_third=[float(T.y[q == i].mean()) for i in range(3)])
def main():
    d = pd.read_parquet(f"{RAW}/e1/inv3/cot3.parquet"); d["d"] = pd.to_datetime(d.report_date_as_yyyy_mm_dd.str[:10]); d = d[d.d < END]; C = cotclues(); names = set(d.m)
    for m in NEW:
        if m not in names: print("no reports", m); continue
        g = d[d.m == m].groupby("d")[["open_interest_all", "traders_tot_all"]].agg(lambda x: pd.to_numeric(x).max()).sort_index(); g = g[g.open_interest_all > 0]; mm = lambda x: x.rolling(52, min_periods=26).mean(); t = g.traders_tot_all.where(g.traders_tot_all > 0); q = pd.DataFrame(dict(oi_growth=np.log(g.open_interest_all / mm(g.open_interest_all)), traders_growth=np.log(t / mm(t)))); a = q.index + pd.Timedelta(days=6)
        for x, y, z in (("2013-10-01", "2013-11-05", "2013-11-08"), ("2018-12-24", "2019-03-05", "2019-03-08"), ("2023-01-31", "2023-03-14", "2023-03-20")): k = (q.index >= x) & (q.index <= y); a = a.where(~k, np.maximum(a, pd.Timestamp(z)))
        q.index = a; C[m] = q[~q.index.duplicated(keep="last")].reindex(DAYS).ffill(limit=21)
    N = {s: [] for s in ("long", "short")}; Q = {s: [] for s in ("long", "short")}
    for m in NEW:
        f = f"{RAW}/e1/inv3/y_{m}F.json"
        if m not in names or not os.path.exists(f) or "timestamp" not in json.load(open(f))["chart"]["result"][0]: print("no prices or reports", m); continue
        for s, T in mk(m, ybar(f"e1/inv3/y_{m}F").close, C).items(): N[s].append(T)
    for m in OLD:
        C[m] = C[COTMAP[m]]
        for s, T in mk(m, yh(m).close, C).items(): Q[s].append(T)
    N, Q = ({s: pd.concat(v).reset_index(drop=True) for s, v in x.items()} for x in (N, Q)); O = {"new futures, long": show(N["long"]), "new futures, long, 2015 on": show(N["long"][N["long"].t0 >= "2015"]), "new futures, short": show(N["short"]), "old futures, short": show(Q["short"]), "old futures, long (seen)": show(Q["long"]), "all new trades": show(pd.concat([N["long"], N["short"], Q["short"]]).reset_index(drop=True))}; print(json.dumps(O, default=lambda v: round(float(v), 3)))
    T = load(); L2 = {}
    for k in CUT:
        g = T[T.kind == k].copy(); g["g"] = g.m.map({m: c for c, fs in CLS.items() for m, f in FAMILY.items() if f in fs}) if k == "other" else "coins"; g["d"] = g.t0; g["y10"] = g.y.clip(-4, 4); g = g[g[COLS[k][:2]].notna().all(axis=1)].reset_index(drop=True)
        for nm, cols in (("new clues", COLS[k]), ("price clues", PRICE), ("both", COLS[k] + PRICE)): P = PA.pairs(g, cols, 200, True); L2[f"{k}, {nm}"] = dict(result=PA.alike(g, P, "y10"), size=PA.alike(g, P, "y10", size=True)["alike"])
    L3 = {}
    for k in CUT: te, _ = cross(T, k, cols=PRICE); L3[k] = dict(W=aucx(te), money=money(te, SZ(te.s.values)), thirds=thirds(te))
    out("lead", dict(L1=O, L2=L2, L3=L3))
main()
