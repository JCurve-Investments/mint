"""Team risk, RESOLVE-153: shared parts. Run from /tmp/work/risk."""
import sys, os, json, warnings; warnings.filterwarnings("ignore")
for p in ("/home/user/mint/research/p226", "/home/user/mint/research/p226/teams/volopt/code", "/home/user/mint/research/resolve153"): sys.path.insert(0, p)
import res; b = res.b
from vl import *
import fcast as FC
R_ = f"{RAW}/r153_risk"; OUTR = f"{R_}/out"; os.makedirs(OUTR, exist_ok=True)
EV = "ZT=F ZF=F ZN=F ZB=F 6B=F 6A=F 6C=F 6S=F 6N=F 6M=F PL=F PA=F HG=F CL=F DIA MDY IJR VNQ XLF XLU KRE XHB XLK EURJPY=X NZDUSD=X USDCAD=X USDCHF=X USDNOK=X USDSEK=X".split()
def sv(n, r): json.dump(b.clean(r), open(f"{OUTR}/{n}.json", "w"), indent=1); print("##", n, json.dumps(b.clean(r))[:1500], flush=True); return r
def ld(n): return json.load(open(f"{OUTR}/{n}.json"))
def shares(k=1): return names(("share",))[::k]
_K = None
def coins(mn=1000):
    """Binance coins with at least mn days: daily range volatility like vl.mkt."""
    global _K
    if _K is None: _K = pd.read_parquet(f"{RAW}/income/coins.parquet"); _K["date"] = pd.to_datetime(_K.date); assert _K.date.max() < END
    o = {}
    for s, g in _K.groupby("s"):
        if len(g) < mn or s.startswith(("USDC", "TUSD", "BUSD", "FDUSD", "USDP", "PAX", "EUR", "GBP", "AUD", "DAI", "USTC", "BTCUSDT", "WBTC", "WBETH", "PAXG")) or s in ("USDSUSDT", "SUSDUSDT", "USTUSDT", "AEURUSDT"): continue
        g = g.set_index("date").sort_index(); g = g[~g.index.duplicated()]; g = g[(g[["o", "h", "l", "c"]] > 0).all(axis=1)]; r = np.log(g.c).diff().clip(-1, 1); on = np.log(g.o / g.c.shift(1)).clip(-1, 1); d = pd.DataFrame(dict(r=r, v=on ** 2 + np.log(g.h / g.l) ** 2 / (4 * np.log(2)), c=g.c, qv=g.qv)).dropna(); d["v"] = np.maximum(d.v, np.maximum(d.r.rolling(250, min_periods=60).var().bfill() * .01, 1e-8)); o[s] = d
    return o
def panel_loss(L, cuts=("2006-01-01", "2016-01-01"), Lb=60):
    r, m = pool(L); r["periods"] = [dict(name=f"{q.index[0].year}-{q.index[-1].year}", value=mean_se(q, Lb)["gain"], se=mean_se(q, Lb)["se"]) for q in [m[(m.index >= a) & (m.index < z)] for a, z in zip(("1900", *cuts), (*cuts, "2100"))] if len(q) > 40]; return r
# ------------------------------------------------------------ risk check
def _tail(X, ok):
    """mean over markets of the average worst 5% of months, and of the worst fall, both in units of the market's monthly spread. X: months x markets, 0 where missing."""
    Y = np.where(ok, X, np.inf); Y = np.sort(Y, 0); n = ok.sum(0); k = np.maximum(1, np.round(.05 * n).astype(int)); c = np.cumsum(np.where(np.isfinite(Y), Y, 0), 0); t = c[k - 1, np.arange(X.shape[1])] / k; e = np.cumsum(X, 0); d = (e - np.maximum.accumulate(np.maximum(e, 0), 0)).min(0); return float(t.mean()), float(d.mean())
def tails(new, twin, B=400, seed=3):
    """new, twin: dict market -> daily returns with the same average holding. Positive gain = the new one has the smaller loss."""
    A = pd.DataFrame({k: v.resample("ME").sum(min_count=10) for k, v in new.items()}); C = pd.DataFrame({k: v.resample("ME").sum(min_count=10) for k, v in twin.items()}).reindex_like(A); s = C.std(); A, C = A / s, C / s; ok = (A.notna() & C.notna()); keep = ok.sum() >= (18 if len(ok) < 60 else 36); A, C, ok = A.loc[:, keep].fillna(0).values, C.loc[:, keep].fillna(0).values, ok.loc[:, keep].values; f = lambda i: np.subtract(_tail(A[i], ok[i]), _tail(C[i], ok[i])); a = np.arange(len(A)); v = f(a); g = np.random.default_rng(seed); S = []
    for _ in range(B): i = (g.integers(0, len(A) - 2, len(A) // 3 + 1)[:, None] + np.arange(3)).ravel()[:len(A)]; S.append(f(i) if ok[i].sum(0).min() > 0 else (np.nan, np.nan))
    e = np.nanstd(S, 0); tn, tw = _tail(A, ok), _tail(C, ok); each = np.array([np.subtract(_tail(A[:, [j]], ok[:, [j]]), _tail(C[:, [j]], ok[:, [j]])) for j in range(A.shape[1])]); return dict(markets=int(keep.sum()), months=len(A), tail=tn[0], twin_tail=tw[0], tail_gain=float(v[0]), tail_se=float(e[0]), tail_p=float(st.norm.sf(v[0] / e[0])), worst_fall=tn[1], twin_worst_fall=tw[1], fall_gain=float(v[1]), fall_se=float(e[1]), fall_p=float(st.norm.sf(v[1] / e[1])), p=float(max(st.norm.sf(v[0] / e[0]), st.norm.sf(v[1] / e[1]))), better_tail=float((each[:, 0] > 0).mean()), better_fall=float((each[:, 1] > 0).mean()))
def run(d, f, lag, cost=.0005, cap=2.): s = np.sqrt(f); w = (s.expanding(250).median().shift(1) / s).clip(upper=cap).shift(lag); return w
def riskpair(D, F0, F1, lag=2, cost=.0005, trade=0.):
    """D: market -> frame, F0/F1: market -> forecast variance. Books sized on each forecast, against each other and against a constant, same average holding. Tails are measured before costs (trade=0): a flat .05% a day of resizing swamps two-year notes and hides the question. The reward for risk is after costs."""
    N, O, K, N2, O2 = {}, {}, {}, {}, {}
    for m in F0:
        r = np.expm1(D[m].r); a, c = run(D[m], F1[m].dropna(), lag).reindex(r.index), run(D[m], F0[m].dropna(), lag).reindex(r.index); k = a.notna() & c.notna()
        if k.sum() < 500: continue
        a, c, q = a[k], c[k], r[k]; c = c * a.mean() / c.mean(); net = lambda w, c_=cost: w * q - w.diff().abs().fillna(0) * c_; N2[m], O2[m], N[m], O[m], K[m] = net(a), net(c), net(a, trade), net(c, trade), a.mean() * q
    z = lambda X, Y: mean_se(pd.DataFrame({m: X[m] / X[m].std() - Y[m] / Y[m].std() for m in X}).mean(axis=1).dropna(), 60); g = lambda e: dict(sharpe_gain=e["gain"] * 252 ** .5, se=e["se"] * 252 ** .5); return dict(against_old_forecast=tails(N, O) | g(z(N2, O2)), against_constant=tails(N, K) | g(z(N2, K)))
def mint_risk(new, twin):
    """MINT's own account against its same-average twin."""
    ix = new.index.intersection(twin.index); t = tails({"m": new[ix]}, {"m": twin[ix]}, B=2000); ma, mb_ = (100 * x[ix].resample("ME").sum() for x in (new, twin)); w = lambda x: float(x.nsmallest(max(1, round(.05 * len(x)))).mean()); return dict(worst_fall=100 * b.drawdown(new[ix]), twin_worst_fall=100 * b.drawdown(twin[ix]), tail=w(ma), twin_tail=w(mb_), p=t["p"], tail_p=t["tail_p"], fall_p=t["fall_p"])
