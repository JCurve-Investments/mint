"""Dip entries. usage: dips.py gold btc index fund coin"""
from core import *
def sig(c, ma=200, k=5, z=1.):
    l = np.log(c); s = l.diff().rolling(60, min_periods=40).std(); f = (l - l.shift(k)) / (s * k ** .5); return (c > c.rolling(ma).mean()) & (f < -z), f
def hold(g, n=5):
    w = np.zeros(len(g)); left = 0
    for i, q in enumerate(np.asarray(g)):
        if q: left = n
        w[i] = 1. if left > 0 else 0.; left -= 1
    return w
def run(o, c, cost, late=0, cm=1., k=5, ma=200, n=5, wait=0, depth=False, tb=True, veto=None):
    """Daily return above T-bills of one market. w[i] is decided at close i, held from open i+1 to open i+2, booked on the day of open i+2."""
    g, f = sig(c, ma, k); g = g if veto is None else g & ~veto.reindex(c.index).fillna(False).astype(bool); w = pd.Series(hold(g, n), c.index)
    if depth: z = (-f).where(g).clip(1, 3); w = w * z.ffill(limit=n + 5).fillna(1) / 1.5
    w = w.shift(late + wait).fillna(0); ro = (o.shift(-1) / o - 1).fillna(0); p = (w.shift(1).fillna(0) * ro - w.shift(1).diff().abs().fillna(0) * cost * cm).shift(1).fillna(0); d = pd.date_range(c.index[0], c.index[-1]); h = w.shift(2).reindex(d).ffill().fillna(0); x = p.reindex(d).fillna(0) - (h * TB.reindex(d).fillna(0) if tb else 0); x[:c.index[min(200, len(c) - 1)]] = np.nan; return x
def trades(o, c, cost, **k):
    g, f = sig(c, k.get("ma", 200), k.get("k", 5)); w = hold(g, k.get("n", 5)); a = np.flatnonzero(np.diff(np.r_[0, w]) > 0); z = np.flatnonzero(np.diff(np.r_[w, 0]) < 0); O = o.values; r = [(c.index[i], O[j + 2] / O[i + 1] - 1 - 2 * cost, f.values[i]) for i, j in zip(a, z) if j + 2 < len(O) and i >= 200]; return pd.DataFrame(r, columns=["t", "r", "depth"])
def book(P, cost, **k): return pd.DataFrame({m: run(a.o, a.c, cost, **k) for m, a in P.items()}).mean(axis=1).dropna()
def randomhold(P, cost, seed=3, B=1000):
    """Same number of 5-session holds started on random up-trend days: how often do dips beat them (average a trade)?"""
    g = np.random.default_rng(seed); A, S = [], []
    for m, a in P.items():
        up = np.flatnonzero((a.c > a.c.rolling(200).mean()).values); up = up[(up >= 200) & (up < len(a) - 8)]; O = a.o.values; t = trades(a.o, a.c, cost); A.append((len(t), t.r.mean())); r = O[up + 6] / O[up + 1] - 1 - 2 * cost; S.append(r[g.integers(0, len(up), (B, max(len(t), 1)))].mean(1))
    n = np.array([x[0] for x in A]); k = n > 0; n = n[k]; v = np.average([x[1] for x in np.array(A, dtype=object)[k]], weights=n); s = np.average(np.array(S)[k], axis=0, weights=n); return dict(dip_pct=100 * float(v), random_uptrend_hold_pct=100 * float(s.mean()), beaten=float((v > s).mean()))
def go(code, P, cost, tb=True, **more):
    f = lambda **k: book(P, cost, tb=tb, **k); T = pd.concat([trades(a.o, a.c, cost).assign(m=m) for m, a in P.items()]); N = near(dict(fall_3d=f(k=3), fall_10d=f(k=10), trend_100=f(ma=100), hold_3=f(n=3), hold_10=f(n=10), wait_1=f(wait=1), wait_3=f(wait=3), depth_size=f(depth=True))); return stream(code, f(), f(cm=2), f(late=1), neighbours=N, markets=len(P), poker=b.expected_value(T.r), before_costs=near(dict(x=f(cm=0)))["x"], against_random=randomhold(P, cost), **more), T
IDX = "^AEX ^AXJO ^BSESN ^BVSP ^FCHI ^FTSE ^GDAXI ^GSPC ^GSPTSE ^HSI ^IBEX ^JKSE ^KLSE ^KS11 ^MXX ^N225 ^NZ50 ^SSMI ^STI ^STOXX50E ^TWII".split()
OLD8 = "^FTSE ^GDAXI ^N225 ^HSI ^AXJO ^GSPC".split(); FUNDX = "TLT LIT".split()
def funds():
    y = yahoo(); P = {m: a for m, a in y.items() if m[0] != "^" and "=" not in m and m not in ("GLD", "TLT", "DX-Y.NYB", "GDXJ")}
    for n in ("QQQ", "IWM", "EEM"):
        j = json.load(open(f"{RAW}/k5/y_{n}.json"))["chart"]["result"][0]; q = j["indicators"]["quote"][0]; a = pd.DataFrame(dict(o=q["open"], c=q["close"], v=q["volume"], adj=j["indicators"]["adjclose"][0]["adjclose"]), pd.to_datetime(j["timestamp"], unit="s").normalize()).dropna(); a = a[(a.index < END) & (a.o > 0)]; a = a[~a.index.duplicated()]; a["o"] *= a.adj / a.c; a["c"] = a.adj; P[n] = a
    return P
def gold():
    y = yahoo(); P = {}
    for m in ("GC=F", "SI=F", "PL=F", "PA=F", "HG=F"): a = y[m]["2000-06-01":]; c = repair(a.c); P[m] = pd.DataFrame(dict(o=c * (a.o / a.c).clip(.9, 1.1), c=c))
    g = {"GLD": y["GLD"]}; go("GOLD-DIPS", P, .0004, tb=False, gold_alone=alone(book(g, .0005)), gold_alone_added=near(dict(x=book(g, .0005)))["x"], gold_alone_random=randomhold(g, .0005), others_without_gold=alone(book({k: v for k, v in P.items() if k != "GC=F"}, .0004, tb=False)))
def btcpx():
    c = pd.read_csv(f"{RAW}/income/cm_btc.csv", index_col=0, parse_dates=True).iloc[:, 0]; return pd.DataFrame(dict(o=c, c=c))
def runbtc(c, cost, late=0, cm=1., n=5, wait=0, **k):
    """Bitcoin never closes: decided at the 00:00 close, held from then on (first change one day later than the signal day, as the bench)."""
    g, f = sig(c, k.get("ma", 200), k.get("k", 5)); w = pd.Series(hold(g, n), c.index); z = (-f).where(g).clip(1, 3).ffill(limit=n + 5).fillna(1) / 1.5 if k.get("depth") else 1.; h = (w * z).shift(1 + late + wait).fillna(0); r = c.pct_change().fillna(0); x = h * (r - TB.reindex(c.index).ffill()) - h.diff().abs().fillna(0) * cost * cm; return x[c.index[200]:]
def btc():
    r = b.rets().btc; c = (1 + r["2014-06-01":]).cumprod(); c0 = btcpx().c; c0 = c0["2011-03-01":"2015-12-31"]; f = lambda **k: runbtc(c, .001, **k); g, _ = sig(c); h = hold(g); a = np.flatnonzero(np.diff(np.r_[0, h]) > 0); z = np.flatnonzero(np.diff(np.r_[h, 0]) < 0); L = lambda c, a, z: [c.values[min(j + 1, len(c) - 1)] / c.values[i] - 1 - .002 for i, j in zip(a, z)]; T = L(c, a, z); g0, _ = sig(c0); h0 = hold(g0); a0 = np.flatnonzero(np.diff(np.r_[0, h0]) > 0); z0 = np.flatnonzero(np.diff(np.r_[h0, 0]) < 0); T0 = L(c0, a0, z0); up = np.flatnonzero((c > c.rolling(200).mean()).values); up = up[up < len(c) - 7]; q = np.random.default_rng(3); S = (c.values[up + 5] / c.values[up] - 1.002)[q.integers(0, len(up), (4000, len(T)))].mean(1); up0 = np.flatnonzero((c0 > c0.rolling(200).mean()).values); up0 = up0[up0 < len(c0) - 7]; S0 = (c0.values[up0 + 5] / c0.values[up0] - 1.002)[q.integers(0, len(up0), (4000, len(T0)))].mean(1)
    old = runbtc(c0, .001); own = M.h_btc[c.index[200]:]
    stream("BTC-DIPS", f(), f(cm=2), f(late=1), neighbours=near(dict(fall_3d=f(k=3), fall_10d=f(k=10), trend_100=f(ma=100), hold_3=f(n=3), hold_10=f(n=10), wait_1=f(wait=1), wait_3=f(wait=3), depth_size=f(depth=True))), poker=b.expected_value(T), against_random=dict(dip_pct=100 * np.mean(T), random_uptrend_hold_pct=100 * S.mean(), beaten=float((np.mean(T) > S).mean())), fresh_2011_2015=dict(alone(old), poker=b.expected_value(T0), random_pct=100 * float(S0.mean()), beaten=float((np.mean(T0) > S0).mean())), before_costs=near(dict(x=f(cm=0)))["x"], share_of_dip_days_mint_already_long=float((M.h_btc.reindex(c.index).fillna(0) > 0)[pd.Series(h, c.index).shift(1) > 0].mean()))
def index():
    y = yahoo(); P = {m: y[m].assign(c=repair(y[m].c)) for m in IDX}
    for m in P: a = y[m]; P[m]["o"] = P[m].c * (a.o / a.c).clip(.8, 1.25)
    new = {m: a for m, a in P.items() if m not in OLD8}
    go("INDEX-DIPS", P, .0003, new_indexes=alone(book(new, .0003)), old_indexes_before_2002=alone(book({m: a[:"2001-12-31"] for m, a in P.items() if m in OLD8}, .0003)))
def fund():
    P = funds(); print(len(P), "funds"); o, T = go("FUND-DIPS", P, .0005); T.to_parquet(f"{RES}/fund_trades.parquet")
    used = "SPY QQQ IWM EEM EWZ EWC EWP EWQ EWL EWD EWS EWM EWY EWT EWW EWI EWN EWO EWK XLE XLU XLV XLP XLY XLI XLB SMH IBB".split(); o["funds_the_old_tests_did_not_use"] = alone(book({m: a for m, a in P.items() if m not in used}, .0005)); dump("FUND-DIPS", o)
def panelc():
    A = pd.read_parquet(f"{RAW}/allcoins/coins.parquet" if os.path.exists(f"{RAW}/allcoins/coins.parquet") else f"{MY}/coins.parquet"); A = A[(A.date < END) & ~A.s.str.contains("USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI|USD1|XAUT|AEUR|USTC|SUSD")]; C = A.pivot_table(index="date", columns="s", values="c", aggfunc="last").asfreq("D"); V = A.pivot_table(index="date", columns="s", values="qv", aggfunc="last").reindex(C.index); return C, V
def coin():
    C, V = panelc(); U = (V.rolling(30, min_periods=20).median().rank(axis=1, ascending=False) <= 41).resample("MS").first().reindex(C.index, method="ffill").fillna(False).astype(bool); U["BTCUSDT"] = False; K = [n for n in C.columns[U.any()] if C[n].notna().sum() >= 230]; R = C.pct_change(fill_method=None).clip(-.9, 5); rb = R.BTCUSDT.fillna(0); beta = pd.DataFrame({n: R[n].rolling(60, min_periods=40).cov(rb) for n in K}).div(rb.rolling(60, min_periods=40).var(), axis=0).clip(0, 2.5)
    def f(late=0, cm=1., k=5, n=5, wait=0, ma=200, hedge=True, residual=True):
        W = {}
        for m in K:
            c = C[m].dropna()
            if residual: x = (R[m] - beta[m].shift(1) * rb).reindex(c.index).fillna(0).clip(-.9, 3); e = (1 + x).cumprod(); g = (c > c.rolling(ma).mean()) & sig(e, ma, k)[1].lt(-1)
            else: g = sig(c, ma, k)[0]
            W[m] = pd.Series(hold(g, n), c.index)
        W = pd.DataFrame(W).reindex(C.index).fillna(0).where(U[K], 0) / 40; H = W.shift(1 + late + wait).fillna(0); hb = (H * beta.shift(1 + late + wait)).sum(axis=1) if hedge else 0 * H.sum(axis=1); x = (H * R[K].fillna(0)).sum(axis=1) - hb * rb - H.diff().abs().sum(axis=1).fillna(0) * .0015 * cm - hb.diff().abs().fillna(0) * .001 * cm - (H.sum(axis=1) - hb).clip(lower=0) * TB.reindex(H.index).ffill(); return x["2018-06-01":]
    stream("COIN-DIPS", f(), f(cm=2), f(late=1), neighbours=near(dict(fall_3d=f(k=3), fall_10d=f(k=10), hold_10=f(n=10), dip_in_own_price_hedged=f(residual=False), not_hedged=f(residual=False, hedge=False), before_costs=f(cm=0))))
def excess():
    """Dip trades against the same market's average 5-session hold in an up-trend of the same era: % a trade, whole quarters as units."""
    y = yahoo(); I = {m: y[m].assign(c=repair(y[m].c)) for m in IDX}
    for m in I: a = y[m]; I[m]["o"] = I[m].c * (a.o / a.c).clip(.8, 1.25)
    Mt = {}
    for m in ("GC=F", "SI=F", "PL=F", "PA=F", "HG=F"): a = y[m]["2000-06-01":]; c = repair(a.c); Mt[m] = pd.DataFrame(dict(o=c * (a.o / a.c).clip(.9, 1.1), c=c))
    r = b.rets().btc; c = (1 + r["2014-06-01":]).cumprod(); c0 = btcpx().c["2011-03-01":"2015-12-31"]; O = {}
    def one(P, cost, eras):
        L = []
        for m, a in P.items():
            t = trades(a.o, a.c, cost); up = (a.c > a.c.rolling(200).mean()).values; q = (a.o.shift(-6) / a.o.shift(-1) - 1 - 2 * cost).where(up); q.iloc[:200] = np.nan
            for n, u, v in eras: k = (t.t >= u) & (t.t < v); L.append(pd.DataFrame(dict(t=t.t[k], x=t.r[k] - q[u:pd.Timestamp(v) - D].mean(), era=n)))
        T = pd.concat(L).dropna(); by = pd.DatetimeIndex(T.t).to_period("Q").astype(str).values; s = tstat(100 * T.x.values, by); return dict(link=s["mean"], se=s["se"], p=s["p"], n=s["n"], quarters=s["periods"], unit="% a trade above an ordinary 5-session hold in an up-trend", periods=[(lambda z: dict(name=n, value=z["mean"], se=z["se"], n=z["n"]))(tstat(100 * T.x.values[T.era == n], by[T.era == n])) for n, _, _ in eras if (T.era == n).any()])
    E3 = [("to 2009", "1980", "2010"), ("2010 to 2017", "2010", "2018"), ("2018 to June 2025", "2018", "2026")]; f = lambda c: pd.DataFrame(dict(o=c, c=c)); O["INDEX-DIPS"] = one(I, .0003, E3); O["FUND-DIPS"] = one(funds(), .0005, E3); O["GOLD-DIPS"] = one(Mt, .0004, E3); a, z = one({"new": f(c)}, .001, [("2015 to 2019", "2014", "2020"), ("2020 to June 2025", "2020", "2026")]), one({"old": f(c0)}, .001, [("2012 to 2015, not used before", "2011", "2016")]); a["periods"] = z["periods"] + a["periods"]; O["BTC-DIPS"] = a
    for k, v in O.items(): print(k, v)
    dump("dips_excess", O)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
