"""learn team, RESOLVE-153: weekly panels, learners, books, comparisons. Run from /tmp/work/learn."""
import os, sys, json, functools, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats as st
sys.path.insert(0, "/home/user/mint/research/resolve153"); import res; b = res.b
RAW, END, D = b.RAW, b.END, b.D; W_ = "/tmp/work/learn"; R1 = f"{RAW}/r153_learn"; os.makedirs(f"{W_}/out", exist_ok=True)
CL = "m1 m3 m12 w1 volchg hi calm volume dollar vix shares3m rate3m".split(); K = len(CL); VOTE = np.array([1, 1, 1, -1, -1, 1, 1, 1, -1, -1, 1, -1.])
WED = pd.date_range("1986-01-01", "2025-06-18", freq="W-WED")            # last outcome ends Thursday 26 June 2025
# ---------------------------------------------------------------- prices
def fix(P):
    """Single-day price errors (a jump above 35% that is undone the next day) become missing."""
    L = np.log(P); r = L.diff(); n = L.shift(-1) - L; bad = (r.abs() > .35) & (n.abs() > .35) & (np.sign(r) != np.sign(n)) & ((r + n).abs() < .15); return P.mask(bad)
@functools.lru_cache(None)
def macro():
    t = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["date", "c", "m"], filters=[("m", "in", ["DX-Y.NYB", "^VIX", "^GSPC", "^IRX"])]); t = t[t.date < END].pivot_table(index="date", columns="m", values="c", aggfunc="last"); t = t.reindex(pd.date_range(t.index[0], END - D)).ffill(limit=6); w = t[t.index.dayofweek < 5]
    l = np.log(w); z = lambda s, n=504, m=200: ((s - s.rolling(n, min_periods=m).mean()) / s.rolling(n, min_periods=m).std()).clip(-3, 3); sc = lambda s: (s / s.rolling(1000, min_periods=250).std()).clip(-3, 3)
    M = pd.DataFrame(dict(dollar=sc(l["DX-Y.NYB"] - l["DX-Y.NYB"].shift(63)), vix=z(l["^VIX"]), shares3m=sc(l["^GSPC"] - l["^GSPC"].shift(63)), rate3m=sc(w["^IRX"] - w["^IRX"].shift(63)), vixchg=sc(l["^VIX"] - l["^VIX"].shift(5)), shares1w=sc(l["^GSPC"] - l["^GSPC"].shift(5)))); return M, w
@functools.lru_cache(None)
def daily(name):
    """price (dividends in), open, volume, group, cost a side; days x markets on weekdays (coins: every day)."""
    f = f"{W_}/daily_{name}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    if name == "dev":
        t = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet"); t = t[(t.date < END) & t.kind.isin(["share", "other", "gold_like"]) & (t.c > 0) & (t.adj > 0) & ~t.m.isin(["GC=F", "GLD"])]; g = t.drop_duplicates("m").set_index("m").kind; cost = pd.Series(np.where(g.index.str.contains("[=]"), .0004, .0005), g.index)
    elif name == "new": t = pd.read_parquet(f"{R1}/reserve.parquet"); g = t.drop_duplicates("m").set_index("m").g; cost = pd.Series(np.where(g.index.str.contains("[=]"), .0004, .0005), g.index)
    elif name == "new4": t = pd.read_parquet(f"{R1}/reserve4.parquet"); g = t.drop_duplicates("m").set_index("m").g; cost = pd.Series(.0005, g.index)
    elif name == "coin":
        t = pd.read_parquet(f"{RAW}/income/coins.parquet").rename(columns=dict(s="m", qv="v")); t = t[(t.date < END) & (t.c > 0) & (t.m != "BTCUSDT")]; t["adj"] = t.c; g = pd.Series("coin", t.m.unique()); cost = pd.Series(.0015, g.index)
    piv = lambda c: t.pivot_table(index="date", columns="m", values=c, aggfunc="last").astype("float32")
    P = piv("adj"); O = piv("o") * (P / piv("c")); H = piv("h") * (P / piv("c")); L = piv("l") * (P / piv("c")); V = piv("v")
    if name != "coin": k = P.index.dayofweek < 5; P, O, H, L, V = [x[k] for x in (P, O, H, L, V)]
    P = fix(P); o = dict(P=P, O=O, H=H, L=L, V=V, g=g.reindex(P.columns), cost=cost.reindex(P.columns), coin=name == "coin")
    if name == "coin": o["liq"] = V.rolling(30, min_periods=20).median() > 5e6
    if name == "dev":                                                    # futures: contract jumps removed where the calendar is known
        sys.path.insert(0, "/home/user/wt/e8/research/edge1/inv3"); import data3; data3.GROUP["SI"] = "metal"; data3.LISTED["SI"] = "HKNUZ"
        for m in [c for c in P if c.endswith("=F")]:
            a = P[m].dropna(); q = m[:-2]
            if q not in data3.LISTED: print("no calendar", m); continue
            r = np.log(a).diff().clip(-.25, .25); k = data3.rolls(q, a.index); k = np.unique(np.r_[k, k + 1]).astype(int); k = k[(k > 0) & (k < len(r))]; r.iloc[k] = 0.; P[m] = np.exp(r.fillna(0).cumsum()).reindex(P.index).astype("float32")
    pd.to_pickle(o, f); return o
WIN = lambda coin: dict(w1=7, m1=30, m3=90, m12=365, s=(14, 90), y=365) if coin else dict(w1=5, m1=21, m3=63, m12=252, s=(10, 60), y=252)
def clues_daily(o):
    """The own-price clues on daily rows; missing where the market has too little past."""
    P = o["P"]; q = WIN(o["coin"]); L = np.log(P).ffill(limit=5); r = L.diff().where(P.notna()).clip(-.8, .8); v = (r ** 2).ewm(halflife=q["s"][1] * 2 / 3, min_periods=60, ignore_na=True).mean() ** .5; n = lambda k: ((L - L.shift(k)) / (v * k ** .5)).clip(-3, 3); vo = o["V"].where(o["V"] > 0)
    C = dict(m1=n(q["m1"]), m3=n(q["m3"]), m12=n(q["m12"]), w1=n(q["w1"]), volchg=np.log(r.rolling(q["s"][0], min_periods=q["s"][0] // 2).std() / v).clip(-3, 3), hi=((L - L.rolling(q["y"], min_periods=q["y"] // 2).max()) / (v * q["y"] ** .5)).clip(-3, 0) + .7, calm=-2 * np.log(v / v.rolling(q["y"], min_periods=100).median()).clip(-1.5, 1.5), volume=(1.5 * np.log(vo.rolling(q["w1"], min_periods=3).mean() / vo.rolling(q["s"][1] * 2, min_periods=60).mean())).clip(-3, 3))
    return C, L, r, v
@functools.lru_cache(None)
def panel(name):
    """Weekly panel: X [week, market, clue], y outcome in own volatility (past average removed), ret simple return Thursday to Thursday, v daily volatility."""
    f = f"{W_}/panel_{name}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    o = daily(name); C, L, r, v = clues_daily(o); at = lambda A, off=0: A.reindex(WED + off * D, method="ffill", tolerance=5 * D).values
    p0, p1 = at(L, 1), at(L, 8); live = np.isfinite(at(v)) & np.isfinite(at(C["m3"])) & np.isfinite(p0) & np.isfinite(p1) & ((at(r.notna().cumsum())) > (180 if o["coin"] else 260)) & (at(r.abs().rolling(20, min_periods=10).median()) > 0)
    if o["coin"]: live &= np.nan_to_num(at(o["liq"].astype(float))) > 0; live &= at(v) > .008
    m = macro()[0].reindex(WED, method="ffill", tolerance=6 * D); n = L.shape[1]; X = np.stack([at(C[c]) if c in C else np.repeat(m[c].values[:, None], n, 1) for c in CL], 2); X = np.nan_to_num(X).astype("float32"); vv = at(v); h = 7 if o["coin"] else 5
    ret = np.where(live, np.expm1(np.clip(p1 - p0, -2, 1.5)), np.nan); y = np.clip((p1 - p0) / (vv * h ** .5), -3, 3); y = np.where(live, y, np.nan); Y = pd.DataFrame(y); y = (Y - Y.expanding(26).mean().shift(2).fillna(0)).values
    z = dict(X=X, y=y, ret=ret, v=np.where(live, vv, np.nan), live=live, m=np.array(L.columns), g=o["g"].values.astype(str), cost=o["cost"].values.astype(float), h=h, coin=o["coin"]); pd.to_pickle(z, f); return z
def sub(p, k):
    """Markets k (boolean) of a panel."""
    return {a: (c[:, k] if a in ("X", "y", "ret", "v", "live") else c[k] if a in ("m", "g", "cost") else c) for a, c in p.items()}
def groups():
    n = panel("new"); fut = np.char.find(n["m"].astype(str), "=F") >= 0; gl = n["g"] == "goldlike"; return dict(shares=sub(n, ~gl), miners=sub(n, gl & ~fut), all1=sub(n, ~fut), metals=sub(n, fut), coins=panel("coin"))
T0 = lambda d: int(np.searchsorted(WED, pd.Timestamp(d)))
# ---------------------------------------------------------------- learners (weekly; an outcome of week t is known at week t+2)
LAG = 2
def moments(p, w, X=None, y=None):
    X = p["X"] if X is None else X; y = p["y"] if y is None else y; T, n, k = X.shape; ok = np.isfinite(y); A = np.zeros((T, k, k)); c = np.zeros((T, k))
    for t in range(T):
        q = ok[t]; a = X[t][q].astype(float); s = w / max(q.sum(), 1); A[t] = s * a.T @ a; c[t] = s * a.T @ y[t, q]
    return A, c
def pooled(A, c, mode, pen=300., freeze="2004-12-31", hl=36 * 4.35, every=4):
    """Weights per week from pooled moments. frozen | monthly | forget (yearly refit)."""
    T, k = c.shape; W = np.zeros((T, k)); a = np.zeros((k, k)); u = np.zeros(k); dec = .5 ** (1 / hl) if mode == "forget" else 1.; f = T0(freeze) if freeze else None; cur = np.zeros(k); I = np.eye(k); ev = 52 if mode == "forget" else every
    for t in range(T):
        if t >= LAG: a = dec * a + A[t - LAG]; u = dec * u + c[t - LAG]
        if mode == "frozen":
            if t == f: cur = np.linalg.solve(a + pen * I, u)
        elif t % ev == 0 and t > 104: cur = np.linalg.solve(a + pen * I, u)
        W[t] = cur
    return W
def apply(p, W): return np.where(p["live"], np.einsum("tnk,tk->tn", p["X"], W), np.nan)
def own(p, mode, pen=60., years=8, lam=.99, every=4):
    """Every market on its own past. Returns forecasts and the week each market's exam starts. Regime: calm or stormy weights pulled to the common ones."""
    X, y = p["X"].astype(float), p["y"]; T, n, k = X.shape; ok = np.isfinite(y); G = 2 if mode == "regime" else 1; A = np.zeros((G, n, k, k)); u = np.zeros((G, n, k)); W = np.zeros((G, n, k)); F = np.full((T, n), np.nan); I = np.eye(k); need = years * 52; seen = np.cumsum(ok, 0); reg = (X[:, :, CL.index("calm")] < 0).astype(int); done = np.zeros(n, bool); start = np.full(n, T); J = np.arange(n); dec = lam if mode == "rls" else 1.; pn = 10. if mode == "rls" else pen
    for t in range(T):
        if t >= LAG:
            s = t - LAG; q = ok[s]; xx = np.where(q[:, None], X[s], 0.); yy = np.where(q, y[s], 0.); i = reg[s] if G == 2 else np.zeros(n, int)
            if dec < 1: A *= np.where(q, dec, 1.)[None, :, None, None]; u *= np.where(q, dec, 1.)[None, :, None]
            A[i, J] += xx[:, :, None] * xx[:, None, :]; u[i, J] += xx * yy[:, None]
        c = seen[max(t - LAG, 0)]; new = (c >= need) & ~done; start[new] = t; done |= new
        fit = new if mode == "frozen" else (done if (mode == "rls" or t % every == 0) else new)
        if fit.any():
            j = np.flatnonzero(fit); a0, u0 = A.sum(0)[j], u.sum(0)[j]; w0 = np.linalg.solve(a0 + pn * I, u0[..., None])[..., 0]
            if G == 1: W[0, j] = w0
            else:
                for g in (0, 1): W[g, j] = np.linalg.solve(A[g, j] + pn * I, (u[g, j] + pn * w0)[..., None])[..., 0]
        r = reg[t] if G == 2 else np.zeros(n, int); F[t] = np.where(done & p["live"][t], (X[t] * W[r, J]).sum(1), np.nan)
    return F, start
# ---------------------------------------------------------------- books and comparisons
def standard(F, n=104, mp=26):
    x = pd.DataFrame(F); q = x.shift(1).rolling(n, min_periods=mp); return ((x - q.mean()) / q.std()).replace([np.inf, -np.inf], np.nan).clip(-3, 3).values
def book(p, Z, cm=1., direct=False, per_market=False):
    """Z in standard units (direct: already a holding in units of risk). Equal risk per market, weekly; mean over live markets. Returns weekly net."""
    v = np.maximum(p["v"], .004); w = np.nan_to_num((Z if direct else np.clip(Z, -2.5, 2.5)) * .10 / 365 ** .5 / v / (1 if p["coin"] else (365 / 252) ** -.5)); w = np.clip(w, -1.5, 1.5); dw = np.abs(np.diff(w, axis=0, prepend=0)); x = w * np.nan_to_num(p["ret"]) - dw * p["cost"] * cm; act = p["live"] & np.isfinite(Z)
    if per_market: return np.where(act, x, np.nan)
    n = act.sum(1); return np.where(n >= 3, np.where(act, x, 0).sum(1) / np.maximum(n, 1), np.nan)
def draws(n, L=13, B=4000, seed=5): L = min(L, max(2, n // 5)); g = np.random.default_rng(seed); return g.integers(0, n - L + 1, (B, n // L)), L
def _s(cols, i, L): C = np.c_[np.zeros(len(cols)), np.cumsum(np.asarray(cols, float), 1)]; return (C[:, i + L] - C[:, i]).sum(2) / (i.shape[1] * L)
def SR(x): x = x[np.isfinite(x)]; return float(x.mean() / x.std() * 52 ** .5)
def compare(new, old, ann=52., seed=5, L=13):
    """Reward for risk of the new book minus the old one on the same weeks, blocks redrawn together. Also as points for MINT (x 2.8)."""
    k = np.isfinite(new) & np.isfinite(old); x, y = new[k], old[k]; i, L = draws(len(x), L=L, seed=seed); f = lambda m, q: m / np.sqrt(np.maximum(q - m * m, 1e-18)) * ann ** .5; s = _s([x, x * x, y, y * y], i, L); d = f(s[0], s[1]) - f(s[2], s[3]); v = f(x.mean(), (x * x).mean()) - f(y.mean(), (y * y).mean()); e = float(d.std()); return dict(gain=2.8 * v, se=2.8 * e, lo=2.8 * (v - 1.645 * e), hi=2.8 * (v + 1.645 * e), p=float(st.norm.sf(v / e)), sr_difference=float(v), sr_se=e, sr_new=float(f(x.mean(), (x * x).mean())), sr_old=float(f(y.mean(), (y * y).mean())), weeks=int(k.sum()))
def alone(x, L=13, ann=52.):
    x = x[np.isfinite(x)]; i, L = draws(len(x), L=L); s = _s([x, x * x], i, L); q = s[0] / np.sqrt(np.maximum(s[1] - s[0] ** 2, 1e-18)) * ann ** .5; v = float(x.mean() / x.std() * ann ** .5); e = float(q.std()); return dict(sr=v, se=e, p=float(st.norm.sf(v / e)), lo=v - 1.645 * e, hi=v + 1.645 * e, n=len(x), years=len(x) / ann)
def link(F, y, L=13, start=0, minobs=52):
    """Rank link inside each market, pooled; error from 13-week blocks of all markets together."""
    f, u = pd.DataFrame(F[start:]), pd.DataFrame(y[start:]); ok = f.notna() & u.notna(); ok &= ok.sum() >= minobs; f, u = f.where(ok).rank(), u.where(ok).rank(); f, u = (f - f.mean()) / f.std(), (u - u.mean()) / u.std(); s = np.nan_to_num((f * u).values).sum(1); n = ok.values.sum(1).astype(float); k = n > 0; s, n = s[k], n[k]; i, L = draws(len(s), L=L); a = _s([s, n], i, L); v = float(s.sum() / n.sum()); e = float((a[0] / a[1]).std()); return dict(link=v, se=e, p=float(st.norm.sf(v / e)), lo=v - 1.645 * e, hi=v + 1.645 * e, n=int(n.sum()), weeks=len(s))
def bothbooks(p, Zn, Zo, s0=0, **k):
    c = np.isfinite(Zn) & np.isfinite(Zo); Zn, Zo = np.where(c, Zn, np.nan), np.where(c, Zo, np.nan); q = lambda Z, cm: book(p, Z, cm, **k)[s0:]; r = compare(q(Zn, 1.), q(Zo, 1.)); r["gross"] = compare(q(Zn, 0.), q(Zo, 0.))["gain"]; r["doubled_costs"] = compare(q(Zn, 2.), q(Zo, 2.))["gain"]
    a, o = q(Zn, 1.), q(Zo, 1.); y = WED[s0:].year; h = [compare(np.where(m, a, np.nan), np.where(m, o, np.nan)) for m in (y < 2015, y >= 2015) if np.isfinite(a[m]).sum() > 60]; r["before_and_after_2015"] = [[round(u["gain"], 3), round(u["se"], 3)] for u in h]; return r
def save(name, d): json.dump(b.clean(d), open(f"{W_}/out/{name}.json", "w"), indent=1); print(name, "saved", flush=True)
sh = lambda r: f"{r['gain']:+.3f} ({r['se']:.3f}) hi {r['hi']:+.3f} p {r['p']:.3f} | SR {r['sr_new']:.2f} vs {r['sr_old']:.2f} n{r['weeks']} gross {r.get('gross', 0):+.3f} x2 {r.get('doubled_costs', 0):+.3f} {r.get('before_and_after_2015', '')}"
sl = lambda r: f"link {r['link']:+.4f} ({r['se']:.4f}) p {r['p']:.3f} n{r['n']}"
