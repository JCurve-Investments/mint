"""Quant team, shared parts: the new markets, the reserve, joint errors. Run from /tmp/work/quant."""
import os, sys, json, hashlib, warnings; warnings.filterwarnings("ignore")
sys.path[:0] = ["/home/user/mint/research/resolve153", "/home/user/mint/research/p226/teams/trend/code"]
import numpy as np, pandas as pd
import res; b = res.b
from scipy import stats as st
END, D = b.END, b.D; R1 = f"{b.RAW}/r153_quant"; W = "/tmp/work/quant"; os.makedirs(W, exist_ok=True)
reserve = lambda m: int(hashlib.md5(m.encode()).hexdigest(), 16) % 4 == 0
def repair(c):
    c = c.copy()
    for _ in range(2): r = np.log(c).diff(); v = r.ewm(halflife=40, min_periods=30).std().shift(1); k = (r.abs() > 6 * v) & (r.abs() > .03) & ((r + r.shift(-1)).abs() < .3 * r.abs()); c[k] = c.shift(1)[k]
    r = np.log(c).diff().clip(-.3, .3).fillna(0); return np.exp(r.cumsum()) * c.iloc[0]
def _csv(f): return pd.to_numeric(pd.read_csv(f, index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna()
def tbill():
    """T-bill return a day (rate / 365), known the day before; 0.5% a year before 1934."""
    ix = pd.date_range("1927-01-01", END - D); a = _csv(f"{R1}/TB3MS.csv").reindex(ix).ffill(); d = _csv(f"{R1}/DTB3.csv").reindex(ix).ffill(); return (d.fillna(a).fillna(.5) / 36500).shift(1).bfill()
TB = tbill()
def rf(ix): g = pd.Series(ix, ix).diff().dt.days.fillna(1); return TB.reindex(ix).ffill() * g
US_OLD = "^DJI ^DJT ^DJU ^NYA ^IXIC ^NDX ^SOX ^RUT ^MID ^XAX ^BKX ^OSX ^NBI ^AORD".split(); DROP = "ES=F NQ=F YM=F RTY=F NKD=F ^N300 ^BVSP 6L=F XU100.IS XU030.IS".split()
_C = None
def panels(which=("shares", "index", "raw", "money", "ushares", "coins"), which_part="open", ohlcv=False):
    """{class: {market: close}} (or frame o h l c v). which_part: open (three quarters), reserve, all."""
    ok = lambda m: which_part == "all" or reserve(m) == (which_part == "reserve"); P = {}; N = pd.read_parquet(f"{R1}/new.parquet"); fx = None
    def frame(g):
        g = g.drop_duplicates("date").set_index("date").sort_index(); g.index = g.index.astype("datetime64[ns]"); g = g[g.index.dayofweek < 5]; k = g.adj / g.c; c = repair(g.adj); q = c / g.adj
        F = pd.DataFrame({"c": c}); [F.__setitem__(x, g[x].where(g[x] > 0) * k * q) for x in "ohl"]; F["o"] = F.o.where((F.o / F.c - 1).abs() < .25, F.c); F["v"] = g.v; return F
    keep = lambda F: len(F) >= 600 and (F.c.pct_change().abs() < 1e-9).mean() < .25
    for cl, sel in (("shares", N.kind.str.startswith("share") & (N.kind != "share_TR")), ("index", N.kind == "index"), ("raw", N.kind == "future")):
        if cl not in which: continue
        P[cl] = {}
        for (k, m), g in N[sel].groupby(["kind", "m"]):
            if m in DROP or not ok(m): continue
            F = frame(g)
            if m == "^GSPC": F = F[:"1984-12-31"]
            if m in US_OLD: F = F[:"2000-12-31"]
            if k == "share_BR":
                fx = _csv(f"{b.RAW}/income/fred_DEXBZUS.csv") if fx is None else fx; q = fx.reindex(F.index, method="ffill"); F[list("ohlc")] = F[list("ohlc")].div(q, axis=0); F = F[F.c.notna()]
            if keep(F): F.attrs["grp"] = k; P[cl][m] = F
    if "raw" in which:
        for s in "DCOILWTICO DCOILBRENTEU DHHNGSP DGASNYH DHOILNYH DJFUELUSGULF DPROPANEMBTX".split():
            if ok(s): c = repair(_csv(f"{R1}/fred/{s}.csv")[:"2000-12-31"].loc[lambda x: x > 0]); F = pd.DataFrame(dict(o=c, h=c, l=c, c=c, v=np.nan)); F.index = F.index.astype("datetime64[ns]"); F.attrs["grp"] = "spot"; (P["raw"].__setitem__(s, F) if keep(F) else None)
    if "money" in which:
        P["money"] = {}
        for s in "DEXJPUS DEXUSUK DEXCAUS DEXSZUS DEXUSAL DEXUSNZ DEXSDUS DEXNOUS DEXDNUS DEXINUS DEXTHUS DEXSFUS DEXTAUS DEXSIUS DEXMAUS DEXSLUS".split():
            if ok(s): c = _csv(f"{R1}/fred/{s}.csv")[:"2000-12-31"]; c = repair(c if s.startswith("DEXUS") else 1 / c); F = pd.DataFrame(dict(o=c, h=c, l=c, c=c, v=np.nan)); F.index = F.index.astype("datetime64[ns]"); F.attrs["grp"] = "money"; (P["money"].__setitem__(s, F) if keep(F) else None)
    if "ushares" in which:
        y = pd.read_parquet(f"{b.RAW}/tech1/yahoo.parquet"); y = y[(y.kind == "share") & (y.date < END)]; P["ushares"] = {}
        for m, g in y.groupby("m"):
            if ok(m): F = frame(g); F.attrs["grp"] = "share_US"; P["ushares"][m] = F
    if "coins" in which: P["coins"] = coins(ok)
    return P if ohlcv else {k: {m: F.c for m, F in v.items()} for k, v in P.items()}
STABLE = "USDCUSDT BUSDUSDT TUSDUSDT FDUSDUSDT USDPUSDT DAIUSDT EURUSDT GBPUSDT PAXUSDT USDSUSDT SUSDUSDT AUDUSDT USTCUSDT PAXGUSDT WBTCUSDT AEURUSDT USD1USDT XUSDUSDT EURIUSDT USDSBUSDT BFUSDUSDT USTUSDT WBETHUSDT BNSOLUSDT XAUTUSDT USDEUSDT".split(); TEN = "ETH SOL XRP DOGE ADA LTC LINK BCH AVAX DOT".split()
def coins(ok=lambda m: True, ten=False):
    A = pd.read_parquet(f"{b.RAW}/income/coins.parquet"); A = A[(A.date < END) & ~A.s.isin(STABLE + ["BTCUSDT"] + ([] if ten else [t + "USDT" for t in TEN]))].drop_duplicates(["s", "date"]).sort_values(["s", "date"]); k = (A.groupby("s").date.diff().dt.days >= 3).groupby(A.s).cumsum(); A["q"] = A.s + k.map(lambda i: f"#{i}" if i else ""); O = {}
    for m, g in A.groupby("q"):
        if not ok(m.split("#")[0]) or len(g) < 400: continue
        F = g.set_index("date")[["o", "h", "l", "c", "qv"]].rename(columns={"qv": "v"}); F.index = F.index.astype("datetime64[ns]"); F = F.reindex(pd.date_range(F.index[0], F.index[-1])).ffill(); F.attrs["grp"] = "coin"; O[m] = F
    return O
# ---------------------------------------------------------------- joint errors: 91-day calendar blocks over all markets together
def blk(ix): return ((ix - pd.Timestamp("1927-01-01")).days // 91).values
def sums(x, y=None):
    """Block sums of one market: n, x, xx, (y, yy)."""
    x = x.dropna(); C = [np.ones(len(x)), x.values, x.values ** 2] + ([] if y is None else [(q := y.reindex(x.index).fillna(0).values), q ** 2]); k = blk(x.index); u, i = np.unique(k, return_inverse=True); return pd.DataFrame({j: np.bincount(i, c) for j, c in enumerate(C)}, index=u)
def sr_(S, ppy): n, x, xx = S; m = x / n; return m / np.sqrt(np.maximum(xx / n - m * m, 1e-18)) * np.sqrt(ppy)
def joint(T, ppy, lo=None, hi=None, B=2000, seed=5):
    """T {market: block sums}: average over markets (root of years) of the difference in yearly reward for risk, new (0-2) minus old (0, 3, 4). Returns draws too."""
    f = lambda d: int((pd.Timestamp(d) - pd.Timestamp("1927-01-01")).days // 91); T = {m: s[(s.index >= (f(lo) if lo else -1)) & (s.index < (f(hi) if hi else 10 ** 6))] for m, s in T.items()}; T = {m: s for m, s in T.items() if s[0].sum() >= 150}
    if len(T) < 2: return None
    ks = sorted(set().union(*[s.index for s in T.values()])); A = np.stack([s.reindex(ks).fillna(0).values for s in T.values()], 1); K = len(ks); p = np.array([ppy[m] if isinstance(ppy, dict) else ppy for m in T], float); two = A.shape[2] == 5     # blocks x markets x sums
    def val(Z): n = np.maximum(Z[..., 0], 1); a = sr_((n, Z[..., 1], Z[..., 2]), p); return a - sr_((n, Z[..., 3], Z[..., 4]), p) if two else a
    w = np.sqrt(A[..., 0].sum(0)); w = w / w.sum(); v = val(A.sum(0)); C = np.random.default_rng(seed).multinomial(K, np.ones(K) / K, B).astype(float); Z = np.tensordot(C, A, 1); d = val(Z); enough = Z[..., 0] >= 100; ww = w * enough; dr = (np.where(enough, d, 0) * ww).sum(1) / ww.sum(1); return dict(value=float((w * v).sum()), se=float(dr.std()), draws=dr - dr.mean(), markets=len(T), years=float(A[..., 0].sum() / p.mean()), better=float((v > 0).mean()), old=float((w * sr_((A.sum(0)[:, 0], A.sum(0)[:, 3], A.sum(0)[:, 4]), p)).sum()) if two else None)
def classes(R):
    """Join classes by precision; the same block draws were used, but blocks differ by class, so classes are treated as sharing the average link .3."""
    R = {k: r for k, r in R.items() if r}; k = list(R); v = np.array([R[i]["value"] for i in k]); s = np.array([R[i]["se"] for i in k]); w = 1 / s ** 2; w /= w.sum(); C = np.outer(s, s) * (.3 + .7 * np.eye(len(k))); m = float(w @ v); e = float(np.sqrt(w @ C @ w)); return dict(value=m, se=e, p=float(st.norm.sf(m / e)), lo=m - 1.645 * e, hi=m + 1.645 * e, markets=int(sum(R[i]["markets"] for i in k)), by_class={i: {q: R[i][q] for q in ("value", "se", "markets", "better", "old")} for i in k})
def dump(n, o): json.dump(b.clean(o), open(f"{W}/{n}.json", "w"), indent=1)
