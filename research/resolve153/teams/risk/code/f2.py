"""Forecast ideas on new markets. usage: f2.py avg|full|news|learn|flow"""
from common import *
OLD23 = "ZW=F ZC=F ZS=F CT=F SB=F KC=F LE=F CL=F NG=F HO=F HG=F 6E=F 6J=F 6B=F 6A=F ZN=F ZB=F SPY".split()
def many(ks, mn=1500):
    o = {}
    for m in ks:
        d = mkt(m)
        if len(d) >= mn: o[m] = d
    return o
def fin(code, D_, F, cuts, lag=2, h=1, **k):
    L = {m: (ql(target(D_[m], h), a) - ql(target(D_[m], h), c)).dropna() for m, (a, c) in F.items()}; grp = k.pop("groups", None); r = panel_loss(L, cuts); r["base_loss"] = float(np.mean([ql(target(D_[m], h), a).mean() for m, (a, c) in F.items()]))
    if grp: r["groups"] = {g: panel_loss({m: L[m] for m in L if m in s}, cuts) for g, s in grp.items()}
    sv(code, dict(new=r, risk=riskpair(D_, {m: a for m, (a, c) in F.items()}, {m: c for m, (a, c) in F.items()}, lag), **k))
def avg():
    S, C = many(shares()), coins(); D_ = S | C; F = {}
    for m, d in D_.items(): y, be, a, _ = FC.avg_best(d); F[m] = (be, a)
    fin("VV-AVG", D_, F, ("2000-01-01", "2010-01-01", "2020-01-01"), groups=dict(shares=set(S), coins=set(C)))
def learneq(): learn(True)
def learn(eq=False):
    """Half-lives 10, 20, 40, 80; weights exp(-score) with a 126-day memory of QLIKE, against weights learned on the first 750 days and frozen."""
    S, C = many(shares()), coins(); D_ = S | C; F = {}
    for m, d in D_.items():
        y = target(d); X = pd.DataFrame({k: level(d.v.ewm(halflife=k, min_periods=30).mean(), y) for k in (10, 20, 40, 80)}).dropna(); y = y[X.index]
        if len(X) < 1000: continue
        Q = X.apply(lambda f: ql(y, f)).fillna(0); s = Q.shift(1).ewm(halflife=126, min_periods=60).mean(); sm = lambda z: (lambda e: e.div(e.sum(axis=1), axis=0))(np.exp(-(z.sub(z.min(axis=1), axis=0)) * 126 * .5)); wl = sm(s).fillna(.25); wf_ = sm(Q.iloc[:750].mean().to_frame().T) * (0 if eq else 1) + (.25 if eq else 0); a, c = (X * wf_.values[0]).sum(axis=1), (X * wl).sum(axis=1); F[m] = (a.iloc[752:], c.iloc[752:])
    fin("MI1-E-LEARN" + ("_equal" if eq else ""), D_, F, ("2000-01-01", "2010-01-01", "2020-01-01"), groups=dict(shares=set(S), coins=set(C)))
def ctx():
    v = implied("SPY"); s = mkt("^GSPC"); x = mkt("DX-Y.NYB"); return pd.DataFrame(dict(vix=2 * np.log(v), dvix=np.log(v / v.shift(5)), sp=np.log(s.v.rolling(22).mean()).reindex(v.index), dx=np.log(x.v.rolling(22).mean()).reindex(v.index)))
def full(late=0, drop=(), code="VV-FULL"):
    c = ctx().drop(columns=list(drop)); keep_ = [m for m in names(("other",)) if m not in OLD23]; O, S = many(keep_), many(shares(4)); D_ = O | S; F = {}; V = yahoo(); 
    for m, d in D_.items():
        q = V[V.m == m].set_index("date")["v"]; q = q[~q.index.duplicated()].reindex(d.index).astype(float); X = base_x(d); Z = X.join(c.reindex(c.index.union(d.index)).ffill(limit=3).shift(1 if (m[0] == "^" or m.endswith("=X")) else 0).shift(late).reindex(d.index)); Z["ev"] = FC.isev(FC.nxt(d))
        if (q > 0).mean() > .9: lq = np.log(q.where(q > 0)); Z["vol"] = (lq - lq.rolling(22, min_periods=10).mean()).fillna(0)
        k = Z.notna().all(axis=1).values; y = target(d)[k]
        if k.sum() > 1500: F[m] = (wf(X[k], y, step=63), wf(Z[k], y, step=63))
    fin(code, D_, F, ("2005-01-01", "2013-01-01", "2019-01-01"), groups=dict(funds_and_futures=set(O), shares=set(S)))
def fullchk(): full(1, (), "VV-FULL_late"); full(0, ("vix", "dvix"), "VV-FULL_no_fear_index")
def news():
    e = pd.read_csv(f"{R_}/epu.csv", index_col=0, parse_dates=True).iloc[:, 0].astype(float); assert e.index.max() < END; l = np.log(e.clip(lower=1)); N = pd.DataFrame(dict(n1=l, n5=l.rolling(5).mean(), n22=l.rolling(22).mean())).shift(1); O, S = many(names(("other",))), many(shares(4)); D_ = O | S; F = {}
    for m, d in D_.items(): X = base_x(d); Z = X.join(N.reindex(d.index)); k = Z.notna().all(axis=1).values; y = target(d)[k]; F[m] = (wf(X[k], y, step=63), wf(Z[k], y, step=63))
    fin("VV-NEWS", D_, F, ("2000-01-01", "2010-01-01", "2020-01-01"), groups=dict(funds_and_futures=set(O), shares=set(S)))
def flow():
    f = pd.read_parquet(f"{RAW}/mind/funding.parquet"); f["d"] = pd.to_datetime(f.t - 1, unit="s").dt.normalize(); f = f[f.d < END]; f = f.groupby(["s", "d"]).f.sum(); K = coins(900); D_, F = {}, {}
    for g in sorted(glob.glob(f"{RAW}/early/metrics/*.csv")):
        s = os.path.basename(g)[:-4]
        if s == "BTC" or s + "USDT" not in K: continue
        d = K[s + "USDT"]; q = pd.read_csv(g, index_col=1, parse_dates=True); q = q[q.index < END]; X = base_x(d); lo = np.log(q.oi.where(q.oi > 0)).reindex(d.index); lv = np.log(d.qv.where(d.qv > 0)); fu = f[s + "USDT"].reindex(d.index); Z = X.join(pd.DataFrame(dict(f=np.log1p(fu.abs() * 1e4), f7=np.log1p(fu.rolling(7).mean().abs() * 1e4), oi=lo - lo.shift(5), v=lv - lv.rolling(22).mean(), t=np.log(q.taker.where(q.taker > 0)).reindex(d.index)))); k = Z.notna().all(axis=1).values; y = target(d, 5)[k]
        if k.sum() > 600: D_[s] = d; F[s] = (wf(X[k], y, 5, first=300), wf(Z[k], y, 5, first=300))
    fin("VV-FLOW", D_, F, ("2023-11-12",), lag=2, h=5)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
