"""Allocation between two trend sleeves on new pairs, and the option-trader clues on new markets. usage: f5.py alloc poker"""
from common import *
G_ = dict(metal="HG=F PL=F", energy="NG=F", grain="ZC=F ZS=F ZW=F", soft="KC=F SB=F CT=F", meat="LE=F HE=F", fx="6J=F 6B=F 6A=F 6C=F", shares="^N225 ^GDAXI ^HSI ^BVSP", coins="ETHUSDT LTCUSDT XRPUSDT BNBUSDT ADAUSDT")
def sleeve(d, c=.0004):
    """Long while the 100-day return is above zero, sized to .7 of the market's usual volatility, cap .85, traded next day."""
    r = np.expm1(d.r); l = d.r.cumsum(); on = (l > l.shift(100)).astype(float); s = np.sqrt((r ** 2).ewm(halflife=20, min_periods=30).mean()); h = (on * (.7 * s.expanding(120).median().shift(1) / s).clip(upper=.85)).shift(2).where(l.shift(102).notna()); return pd.DataFrame(dict(r=h * r - h.diff().abs().fillna(0) * c, on=on.shift(2))).dropna()
def weights(kind, A, B, on):
    """Share of the first sleeve, known two days earlier."""
    n = len(A)
    if kind == "RISK-SPLIT": va, vb = (x.rolling(60, min_periods=40).std() for x in (A, B)); w = (vb / (va + vb)).clip(.2, .8).where((va > 0) | (vb > 0)); k = pd.Series(A.index.to_period("M"), A.index); w = w.shift(2).where(k != k.shift(1)).ffill()
    if kind == "SWITCH": x, y = np.where(on.iloc[:, 0] > 0, 1., .5), np.where(on.iloc[:, 1] > 0, 1., .5); w = pd.Series(x / (x + y), A.index).where(A.index.dayofweek == 0).ffill()
    if kind == "TM-BANDIT": z = 10 * (A.rolling(63).sum() - B.rolling(63).sum()); w = (1 / (1 + np.exp(-z))).shift(2)
    return w
def alloc():
    K = coins(1000); S = {}; g = {m: k for k, v in G_.items() for m in v.split()}
    for m in g: S[m] = sleeve(K[m] if m in K else mkt(m), .0015 if m in K else .0004)
    ks = list(S); P = [(x, y) for i, x in enumerate(ks) for y in ks[i + 1:] if g[x] != g[y]]; print(len(ks), "sleeves", len(P), "pairs")
    for kind in ("RISK-SPLIT", "SWITCH", "TM-BANDIT"):
        N, T, X, Y2_, ratio = {}, {}, {}, {}, {}
        for x, y in P:
            j = S[x].index.intersection(S[y].index); a, c = S[x].reindex(j), S[y].reindex(j)
            if len(j) < 1000: continue
            w = weights(kind, a.r, c.r, pd.concat([a.on, c.on], axis=1)); k = w.notna(); a, c, w = a[k], c[k], w[k]; h = w.diff().abs().fillna(0) * 2; new = w * a.r + (1 - w) * c.r - h * .0005; half = .5 * a.r + .5 * c.r; tw = w.mean() * a.r + (1 - w.mean()) * c.r; base = tw if kind == "TM-BANDIT" else half; nm = f"{x}|{y}"; N[nm], T[nm] = new, base; X[nm] = new / new.std() - base / base.std(); q = new - h * .0005; Y2_[nm] = q / q.std() - base / base.std(); v = sorted([a.r.std(), c.r.std()]); ratio[nm] = v[1] / v[0]
        f = lambda Z: (lambda e: dict(sharpe_gain=e["gain"] * 252 ** .5, se=e["se"] * 252 ** .5, lo=(e["gain"] - 1.645 * e["se"]) * 252 ** .5, hi=(e["gain"] + 1.645 * e["se"]) * 252 ** .5, p=e["p"], points_at_MINT_risk=14 * e["gain"] * 252 ** .5))(mean_se(pd.DataFrame(Z).mean(axis=1).dropna(), 60)); D2 = pd.DataFrame(X); far = [n for n in X if ratio[n] >= 2.]; sv(kind, dict(pairs=len(X), first=str(D2.index[0])[:10], net=f(X), doubled=f(Y2_), better=float((D2.mean() > 0).mean()), to_2012=f(D2[:"2012"].dropna(axis=1, how="all")), from_2013=f(D2["2013":]), volatility_ratio_2_or_more=dict(pairs=len(far)) | f({n: X[n] for n in far}), with_coins=f({n: X[n] for n in X if "USDT" in n}), risk=tails(N, T)))
def poker():
    z_ = lambda s, n=90: ((s - s.shift(1).rolling(n, min_periods=60).mean()) / s.shift(1).rolling(n, min_periods=60).std()).clip(-3, 3); K = coins(900); A, Bk = {}, {}
    def brk(l, z, sd, tag, O, lag=1):
        for d in (5, 10, 20):
            hi = l > l.shift(1).rolling(d).max(); last = -99; h = max(2, d // 2)
            for i in np.flatnonzero(hi.values):
                if i - last >= h and i + h + lag < len(l) and np.isfinite(z.iloc[i]) and np.isfinite(sd.iloc[i]): O.append((l.index[i], tag, float(z.iloc[i]), float(np.clip((l.iloc[i + lag + h - lag] - l.iloc[i]) / (sd.iloc[i] * h ** .5), -5, 5)))); last = i
    Lk = []; E_ = []
    for g in sorted(glob.glob(f"{RAW}/early/metrics/*.csv")):
        s = os.path.basename(g)[:-4]
        if s == "BTC" or s + "USDT" not in K: continue
        d = K[s + "USDT"]; q = pd.read_csv(g, index_col=1, parse_dates=True); q = q[q.index < END]; lo = np.log(q.oi.where(q.oi > 0)); sc = pd.concat([-z_(np.log(q.taker.where(q.taker > 0))), -z_(lo - lo.shift(5))], axis=1).mean(axis=1, skipna=False).reindex(d.index); sd = np.sqrt(ewma(d)); y = d.r.rolling(5).sum().shift(-5) / (sd * 5 ** .5); A[s] = pd.DataFrame(dict(x=sc, y=y)).dropna(); brk(d.r.cumsum(), sc, sd, s, E_)
    def pooled(A, L):
        R = {m: a.rank(pct=True).sub(.5) * 12 ** .5 for m, a in A.items()}; e = mean_se(pd.DataFrame({m: a.x * a.y for m, a in R.items()}).mean(axis=1).dropna(), L); return dict(link=e["gain"], se=e["se"], p=e["p"], n=e["n"], markets=len(A), positive=int(sum(float((a.x * a.y).mean()) > 0 for a in R.values())))
    def pooledb(E_, L=20): e = pd.DataFrame(E_, columns=["t", "m", "x", "y"]); r = e.groupby("m")[["x", "y"]].rank(pct=True).sub(.5) * 12 ** .5; e["q"] = r.x * r.y; s = e.groupby("t").q.agg(["sum", "count"]); k = s.resample("ME").sum(); g = np.random.default_rng(1); v = k["sum"].sum() / k["count"].sum(); bs_ = [(lambda i: k["sum"].values[i].sum() / k["count"].values[i].sum())(g.integers(0, len(k), len(k))) for _ in range(2000)]; return dict(link=float(v), se=float(np.std(bs_)), p=float(st.norm.sf(v / np.std(bs_))), n=len(e), months=len(k))
    sk = yj("/tmp/work/risk/y_%5ESKEW.json").c if False else None; j = json.load(open("/tmp/work/risk/y_%5ESKEW.json"))["chart"]["result"][0]; sk = pd.Series(j["indicators"]["quote"][0]["close"], pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize()).dropna(); sk = sk[~sk.index.duplicated()]; sc = -pd.concat([z_(sk), z_(sk - sk.shift(5))], axis=1).mean(axis=1, skipna=False); O2, E2 = {}, []
    for m in ("^GSPC",): d = mkt(m); s2 = sc.reindex(d.index).shift(1); sd = np.sqrt(ewma(d)); y = d.r.rolling(5).sum().shift(-5) / (sd * 5 ** .5); O2[m] = pd.DataFrame(dict(x=s2, y=y)).dropna(); brk(d.r.cumsum(), s2, sd, m, E2)
    half = lambda A, a, z: {m: v[a:z] for m, v in A.items() if len(v[a:z]) > 200}
    sv("POKER-BTC", dict(coins=pooled(A, 30), coins_halves=[pooled(half(A, "2021", "2023-06"), 30), pooled(half(A, "2023-07", "2025"), 30)], shares_index=pooled(O2, 60), shares_periods=[pooled(half(O2, a, z), 60) for a, z in (("1990", "2004"), ("2005", "2014"), ("2015", "2025"))])); sv("POKER-TRUE", dict(coins=pooledb(E_), shares_index=pooledb(E2)))
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
