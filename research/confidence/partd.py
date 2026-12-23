"""CONF-1 part D. usage: partd.py d1a|d1b|d2|d3|d4|d5"""
from base4 import *
sys.path.insert(0, os.path.join(HERE, "..", "three")); import streams as T
def yj(s):
    r = json.load(open(f"{C1}/y_{s}.json"))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; ix = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"]).tz_localize(None).normalize(); a = pd.DataFrame(dict(open=q["open"], close=q["close"], adj=r["indicators"]["adjclose"][0]["adjclose"]), ix).dropna(); a = a[~a.index.duplicated()]; assert a.index.max() < END; return a
f_ = lambda s: float(s.mean() / s.std() * ann) if s.std() > 0 else 0.
def rep(n, x, nb, info=None):
    h = len(x) // 2; save(n, dict(first=str(x.index[0])[:10], last=str(x.index[-1])[:10], per_year_pct=100 * 365 * x.mean(), volatility_pct=100 * x.std() * ann, **meanboot(x), halves_sharpe=[f_(x[:h]), f_(x[h:])], neighbours_sharpe={k: f_(v) for k, v in nb.items()}, worst_fall_pct=100 * float(F.maxdd(x.values[None])[0]), by_year={int(y): round(100 * v.sum(), 1) for y, v in x.groupby(x.index.year)}, **(info or {})))
def tb(ix):
    b = T.TB.reindex(ix); i = yh("TNX").close.reindex(ix).ffill() / 36500; return b.fillna(i).fillna(.05 / 365)
def dip_close(c, cost=.0003, **k): return T.dip(c.shift(1), c, cost, **k)
def d1a():
    """Close-to-close version (indexes had no true opens): signal at a close, bought at the next close."""
    S = {"S&P 500": yh("GSPC"), "Nasdaq-100": yj("NDX"), "FTSE": yh("FTSE"), "Nikkei": yh("N225"), "Hang Seng": yh("HSI"), "Canada": yj("GSPTSE"), "Russell 2000": yj("RUT")}
    def run(**k):
        L = {}
        for n, a in S.items(): c = a.close[:"2001-12-31"]; c = c[c > 0]; L[n] = T.dip(c.shift(1).shift(-1), c, .0003, **k)[0] if len(c) > 500 else None
        return pd.DataFrame({n: x for n, x in L.items() if x is not None})
    T.TB = tb(pd.date_range("1980-01-01", END - D)); M = run(); s = "1986-01-01"; m = M.mean(axis=1)[s:"2001-12-31"]; rep("d1a_old_indexes", m, {"hold 3": run(hold=3).mean(axis=1)[s:"2001-12-31"], "hold 8": run(hold=8).mean(axis=1)[s:"2001-12-31"], "fall over 3 days": run(k=3).mean(axis=1)[s:"2001-12-31"], "fall over 10 days": run(k=10).mean(axis=1)[s:"2001-12-31"]}, dict(each_market_sharpe={n: f_(M[n][s:"2001-12-31"].dropna()) for n in M}))
FUNDS = ["IWM", "EFA", "EEM", "QQQ", "EWG", "EWU", "EWJ", "EWH", "EWA", "XLF", "XLK"]
def funds(**k):
    L = {}
    for n in FUNDS: a = yj(n)["2001-01-01":]; L[n] = T.dip(a.open * a.adj / a.close, a.adj, .0003, **k)[0]
    return pd.DataFrame(L)
def d1b():
    M = funds(); s = "2002-01-01"; rep("d1b_other_funds", M.mean(axis=1)[s:END - D], {k: funds(**v).mean(axis=1)[s:END - D] for k, v in {"hold 3": dict(hold=3), "hold 8": dict(hold=8), "fall over 3 days": dict(k=3), "fall over 10 days": dict(k=10)}.items()}, dict(each_sharpe={n: f_(M[n][s:].dropna()) for n in M}))
def coins(**k):
    A = pd.read_parquet(f"{RAW}/allcoins/coins.parquet"); A = A[~A.s.str.contains("USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI")]; C = A.pivot_table(index="date", columns="s", values="c", aggfunc="last").asfreq("D"); Q = A.pivot_table(index="date", columns="s", values="qv", aggfunc="last").reindex(C.index); U = (Q.rolling(30, min_periods=20).median().rank(axis=1, ascending=False) <= 40).resample("MS").first().reindex(C.index, method="ffill"); W, R = {}, C.pct_change(fill_method=None)
    for n in C.columns[U.any()]:
        c = C[n].dropna()
        if len(c) < 230: continue
        _, sg, w = T.dip(c.shift(1).shift(-1), c, 0, **k); W[n] = w
    W = pd.DataFrame(W).reindex(C.index).fillna(0); W = W.where(U[W.columns].fillna(False).astype(bool), 0) / 40; H = W.shift(2).fillna(0); return (H * R[W.columns].fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).fillna(0) * .001 - H.sum(axis=1) * T.TB.reindex(H.index).fillna(0), H.sum(axis=1), R[U.columns].where(U.astype(bool)).mean(axis=1)
def d2():
    m, h, mk = coins(); s = "2018-06-01"; m = m[s:END - D]; b = pd.read_parquet(f"{T3}/st_o2.parquet").r; rep("d2_dips_other_coins", m, {k: coins(**v)[0][s:END - D] for k, v in {"hold 3": dict(hold=3), "hold 8": dict(hold=8), "fall over 3 days": dict(k=3), "fall over 10 days": dict(k=10)}.items()}, dict(average_money_used=float(h[s:].mean()), link_with_bitcoin_dips=float(m.corr(b.reindex(m.index)))))
def d3():
    B = pd.read_parquet(f"{T3}/best.parquet").fillna(0)["2018-01-01":]; b = B.best; O = {}; o2, o4 = (pd.read_parquet(f"{T3}/st_{n}.parquet").r.reindex(b.index).fillna(0) for n in ("o2", "o4")); fu = funds().mean(axis=1).reindex(b.index).fillna(0)
    for n, x in (("Bitcoin dips", o2), ("share-index dips", o4), ("dips on other funds", fu)):
        M = pd.DataFrame(dict(b=b, t=B.btc, x=x)).resample("MS").sum(); O[n] = dict(months=len(M), months_best_loses=int((M.b < 0).sum()), average_month_when_best_loses=100 * M.x[M.b < 0].mean(), se=100 * M.x[M.b < 0].std() / (M.b < 0).sum() ** .5, average_month_when_best_wins=100 * M.x[M.b >= 0].mean(), when_bitcoin_trend_loses=100 * M.x[M.t < 0].mean(), monthly_link=float(M.b.corr(M.x)), days_best_loses=100 * x[b < 0].mean(), days_best_wins=100 * x[b > 0].mean())
    for w in (.1, .2): O[f"add {w:.0%} in Bitcoin dips"] = cmp_(b, b + w * o2, "2018-01-01")
    O["add 30% in share-index dips"] = cmp_(b, b + .3 * o4, "2018-01-01"); O["add both"] = cmp_(b, b + .1 * o2 + .3 * o4, "2018-01-01"); save("d3_when_trend_loses", O)
def d4():
    x, a, b = yj("VIXY"), yh("VIX").close, yj("VIX3M").close; r = x.adj.pct_change(); v = r.rolling(60, min_periods=40).std().shift(1) * 252 ** .5
    def f(th=1.):
        on = ((a / b).reindex(x.index).ffill(limit=2) < th).astype(float); w = (.1 / v).clip(upper=.3) * on; h = w.shift(2).fillna(0); w1 = h.copy(); p = -h * r.fillna(0) - h.diff().abs().fillna(0) * .001 - h * .03 / 252; return p.reindex(pd.date_range(p.index[0], p.index[-1])).fillna(0)["2011-06-01":END - D]
    B = pd.read_parquet(f"{T3}/best.parquet").fillna(0).best; m = f(); m = m.reindex(pd.date_range(m.index[0], END - D)).fillna(0); sp = yh("SPY").adj.pct_change(); m.to_frame("r").to_parquet(f"{T3}/st_d4.parquet"); rep("d4_vix_roll", m, {"ratio below 0.95": f(.95), "ratio below 1.05": f(1.05)}, dict(link_with_best=float(m.corr(B.reindex(m.index))), link_with_shares=float(m.corr(sp.reindex(m.index).fillna(0))), extra_over_shares_per_year=alpha(m, sp.reindex(m.index).fillna(0)), adding_20pct_of_risk=cmp_(B["2014-10-01":], .8 * B["2014-10-01":] + .2 * m["2014-10-01":] / m["2014-10-01":].std() * B["2014-10-01":].std(), "2015-01-01")))
def alpha(y, x): A = np.c_[np.ones(len(x)), x]; b = np.linalg.lstsq(A, y.values, rcond=None)[0]; e = y - x * b[1]; return dict(share_beta=b[1], per_year=100 * 365 * e.mean(), **meanboot(e))
def d5():
    a = yh("SPY"); r = a.adj.pct_change().fillna(0); ix = a.index; mth = ix.to_period("M"); k = pd.Series(np.arange(len(ix)), ix).groupby(mth).transform(lambda z: np.arange(len(z))); n = pd.Series(1, ix).groupby(mth).transform("sum")
    def f(last=1, first=3): w = (((n - k) <= last) | (k < first)).astype(float); t = T.TB.reindex(ix).ffill().fillna(0) * ix.to_series().diff().dt.days.fillna(1); p = w * (r - t) - w.diff().abs().fillna(0) * .0003; return p.reindex(pd.date_range(ix[0], ix[-1])).fillna(0)["2000-06-01":END - D], w
    m, w = f(); B = pd.read_parquet(f"{T3}/best.parquet").fillna(0).best; al = (r[w > 0].mean() - r[w == 0].mean()); m.to_frame("r").to_parquet(f"{T3}/st_d5.parquet"); rep("d5_turn_of_month", m, {"last 1, first 1": f(1, 1)[0], "last 1, first 5": f(1, 5)[0], "last 2, first 3": f(2, 3)[0], "last 0, first 3": f(0, 3)[0]}, dict(share_of_days=float(w.mean()), day_average_inside_minus_outside_pct=100 * al, link_with_best=float(m.reindex(B.index).fillna(0).corr(B))))
def d6():
    """Not a registered test: are the dips on other funds more than simply holding them, or holding them in up-trends? Same number of random 5-day holds inside up-trends."""
    g = np.random.default_rng(6); O = {}; P = []; Q = []; R_ = []
    for n in FUNDS:
        a = yj(n)["2001-01-01":]; o = a.open * a.adj / a.close; c = a.adj; _, _, w = T.dip(o, c, 0); ro = (o.shift(-2) / o.shift(-1) - 1).values; up = (c > c.rolling(200).mean()).values & np.isfinite(ro); v = (w.values > 0) & np.isfinite(ro); e = int((np.diff(np.r_[0, v]) > 0).sum()); s_ = np.flatnonzero(up)[:-10]; k = [ro[np.unique((g.choice(s_, e)[:, None] + np.arange(5)).ravel())].mean() for _ in range(500)]; O[n] = [100 * ro[v].mean(), 100 * ro[up].mean(), float((ro[v].mean() > np.array(k)).mean())]; P.append(ro[v].mean()); Q.append(ro[up].mean()); R_.append(k)
    m = funds().mean(axis=1)["2002-01-01":END - D]; sp = yh("SPY").adj.pct_change().reindex(m.index).fillna(0); save("d6_dip_or_trend", dict(columns=["dip day", "any up-trend day", "random holds beaten"], funds=O, all_funds=[100 * np.mean(P), 100 * np.mean(Q), float((np.mean(P) > np.mean(R_, axis=0)).mean())], against_share_market=alpha(m, sp)))
if __name__ == "__main__": globals()[sys.argv[1]]()
