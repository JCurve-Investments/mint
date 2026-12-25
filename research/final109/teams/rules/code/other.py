"""B, C and D of the plan. usage: other.py wait|alloc|matched|breaks [reserve]|dips|hedge|value|frog|funds"""
from rl import *
def bs(x, L=60, B=3000, seed=5):
    """Mean of a daily series with block error."""
    x = np.asarray(pd.Series(x).dropna(), float); n = len(x); L = min(L, n // 5); g = np.random.default_rng(seed); c = np.r_[0, np.cumsum(np.r_[x, x[:L]])]; k = n // L; i = g.integers(0, n, (B, k)); m = (c[i + L] - c[i]).sum(1) / (k * L); return float(x.mean()), float(m.std())
def put(n, o): dump(n, o); os.replace(f"{qx.W}/{n}.json", f"{WD}/{n}.json"); print("##", n, json.dumps(b.clean(o))[:3500], flush=True)
def calm(x): return x.dropna().pipe(lambda x: x.reindex(pd.date_range(x.index[0], min(x.index[-1], END - D))).fillna(0))
def money(name, f):
    """f(cost multiple) -> daily result of the book above T-bills; as a 20% book beside MINT."""
    g, n, n2 = (calm(f(c)) for c in (0, 1, 2)); s = n[n.ne(0).cumsum() > 0]; o = dict(sr=res.sr(s), sr2=res.sr(n2.reindex(s.index).fillna(0)), gross=res.sr(g.reindex(s.index).fillna(0)), first=str(s.index[0])[:10])
    if (s.index >= "2015").sum() > 700: o["from_2015"] = res.sr(s["2015":])
    if s.index[-1] > pd.Timestamp("2024-01-01"): j = res.judge(g, n, n2, late=n.shift(1).fillna(0)); a = j.pop("account"); os.makedirs(f"{b.RAW}/f109", exist_ok=True); pd.DataFrame(dict(r=a)).to_parquet(f"{b.RAW}/f109/{name}.parquet"); o["money"] = {k: j[k] for k in ("eq_pp", "se", "lo", "hi", "x2cost_pp", "gross_pp", "link_with_mint", "worth_if_perfectly_sized", "own", "worst_fall_mint", "worst_fall_new")}
    return o
def wait(late=False):
    """late=True: the later years (from Dec 2021), all coins but Project 226's eleven, only for the pooled model."""
    H = pd.read_parquet(f"{b.RAW}/income/h1.parquet", columns=["s", "h", "c"]) if late else pd.read_parquet(f"{F1}/h1_early.parquet"); H = H[~H.s.isin(STABLE + ["BTCUSDT"] + [t + "USDT" for t in TEN])]; Z = {1: {}, 2: {}}
    for m, g in H.groupby("s"):
        if len(g) < 6000: continue
        c = pd.Series(g.c.values, pd.to_datetime(g.h.values * 3600, unit="s") + pd.Timedelta(hours=1)).sort_index(); c = c[~c.index.duplicated()]; c = c.reindex(pd.date_range(c.index[0], c.index[-1], freq="h")).ffill(limit=48); c = c[c.index < END]; r = c.pct_change().fillna(0).clip(-.6, 2).values; x = c.values; n = len(x); on = np.zeros(n, bool); on[720:] = x[720:] > x[:-720]; dec = c.index.hour == 0; d = c[dec]; v = np.sqrt((d.pct_change() ** 2).ewm(halflife=20, min_periods=20).mean()).reindex(c.index).ffill().values
        base, new = np.zeros(n), np.zeros(n); hb = hn = 0.; sg = np.nan; t0 = -1
        for i in range(n):
            if dec[i]:
                if on[i] and hb == 0 and v[i] > 0: hb = min(.4 / (v[i] * 365 ** .5), 1.); sg, t0 = x[i], i
                if not on[i]: hb = hn = 0.; t0 = -1
            if t0 >= 0 and hn == 0 and i >= t0 + 12 and on[i] and x[i] >= sg and v[i] > 0: hn = min(.4 / (v[i] * 365 ** .5), 1.)
            base[i], new[i] = hb, hn
        f = lambda w, cm: pd.Series(np.r_[0, w[:-1]] * r - np.abs(np.diff(w, prepend=0)) * .0015 * cm, c.index).resample("D").sum()
        for cm in (1, 2): Z[cm][m] = sums(f(new, cm), f(base, cm))
    pickle.dump(Z, open(f"{WD}/B_wait{'_late' if late else ''}.pkl", "wb")); O = {}
    for cm in (1, 2): k = klass(draws(Z[cm], 365)); O[cm] = {q: k[q] for q in ("mean", "se", "tau", "n", "better")}
    put("wait" + ("_late" if late else ""), O)
def waitlate(): wait(True)
def goldprice():
    Y = yahoo_new()["goldfund"]; f = pd.DataFrame(Y).pct_change(fill_method=None).clip(-.2, .2).median(axis=1); g = b.rets().gold; return f, g
def alloc():
    """Trend books of early coins and of old Bitcoin beside gold's own trend book. The metal: COMEX gold future from 2000 (GLD-like), funds before."""
    E_, btc, _ = early(); E_["BTC0"] = btc; y = pd.read_parquet(f"{b.RAW}/tech1/yahoo.parquet"); y = y[(y.m == "GC=F") & (y.date < END)].drop_duplicates("date").set_index("date"); y.index = y.index.astype("datetime64[ns]"); gc = repair(y.adj.sort_index()); gc = gc[gc.index.dayofweek < 5]
    def gold():
        r = gc.pct_change().fillna(0); on = (gc.rolling(50).mean() > gc.rolling(200).mean()).astype(float); s = np.sqrt((r ** 2).ewm(halflife=20, min_periods=30).mean()); h = (on * (.12 / 252 ** .5 / s).clip(upper=1)).shift(2).fillna(0); return pd.DataFrame(dict(r=h * r - h.diff().abs().fillna(0) * .0002, on=on.shift(2))).dropna()
    G_ = gold()
    def coin(c):
        r = c.pct_change().fillna(0).clip(-.9, 3); on = (c > c.shift(30)).astype(float); s = np.sqrt((r ** 2).ewm(halflife=20, min_periods=20).mean()); h = (on * (.4 / 365 ** .5 / s).clip(upper=1)).shift(2).fillna(0); z = pd.DataFrame(dict(r=h * r - h.diff().abs().fillna(0) * .0015, on=on.shift(2))).dropna(); i = G_.index[(G_.index >= z.index[0]) & (G_.index <= z.index[-1])]; e = z.r.cumsum().reindex(i, method="ffill"); return pd.DataFrame(dict(r=e.diff().fillna(0), on=z.on.reindex(i, method="ffill"))).dropna()
    def w_(k, A, B_, on):
        if k == "RISK-SPLIT": va, vb = (x.rolling(60, min_periods=40).std() for x in (A, B_)); w = (vb / (va + vb)).clip(.2, .8).where((va > 0) | (vb > 0)); p = pd.Series(A.index.to_period("M"), A.index); return w.shift(2).where(p != p.shift(1)).ffill()
        if k == "SWITCH": x, z = np.where(on.iloc[:, 0] > 0, 1., .5), np.where(on.iloc[:, 1] > 0, 1., .5); return pd.Series(x / (x + z), A.index).where(A.index.dayofweek == 0).ffill()
        z = 10 * (A.rolling(63).sum() - B_.rolling(63).sum()); return (1 / (1 + np.exp(-z))).shift(2)
    S = {m: coin(c) for m, c in E_.items() if len(c) >= 450}; Z = {}
    for k in ("RISK-SPLIT", "SWITCH", "TM-BANDIT"):
        for m, a in S.items():
            c = G_.reindex(a.index); w = w_(k, a.r, c.r, pd.concat([a.on, c.on], axis=1)); q = w.notna(); a_, c_, w = a[q], c[q], w[q]
            if len(w) < 250: continue
            h = w.diff().abs().fillna(0); half = .5 * a_.r + .5 * c_.r; tw = w.mean() * a_.r + (1 - w.mean()) * c_.r
            for cm in (1, 2): new = w * a_.r + (1 - w) * c_.r - h * (.0015 + .0002) * cm; Z.setdefault((k, "BTC0" if m == "BTC0" else "coins", cm), {})[m] = sums(new, half); Z.setdefault((k + "|twin", "BTC0" if m == "BTC0" else "coins", cm), {})[m] = sums(new, tw)
    pickle.dump(Z, open(f"{WD}/C_alloc.pkl", "wb")); O = {}
    for k, T in Z.items(): r = klass(draws(T, 252)); O["|".join(map(str, k))] = {q: r[q] for q in ("mean", "se", "tau", "n", "better")}
    put("alloc", O)
if __name__ == "__main__":
    import other2
    globals().get(sys.argv[1], getattr(other2, sys.argv[1], None))()
