"""EIGHT-1 shared parts. Needs ENGINE_ROOT and TRY=3; E8_RAW = folder filled by fetch.py."""
import glob, io, json, math, os, sys, zipfile
import numpy as np, pandas as pd
from scipy import stats as st
from scipy.stats import norm
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.environ.get("E8_RAW", "/tmp/e8/raw"); os.environ["TRY"] = "3"
for p in ("split", "filter"): sys.path.insert(0, os.path.join(HERE, "..", "ideal", p))
import split1 as P1
V, F, Z, HOURS = P1.V, P1.F, P1.Z, P1.HOURS; BASE = V.signal; CAP = Z.NEW["cap"]; END = pd.Timestamp("2025-07-01"); D = pd.Timedelta(days=1); ann = 365 ** .5


def save(name, r):
    json.dump(r, open(f"{HERE}/out/{name}.json", "w"), indent=1, default=lambda o: round(float(o), 5)); print(name, json.dumps(r, default=lambda o: round(float(o), 4)), flush=True)


# ------------------------------------------------------------ statistics
def bidx(n, L=91, B=10000, seed=94):
    r = np.random.default_rng(seed).integers(0, n - L + 1, (B, n // L + 1)); return r, L
def bootsum(cols, L=91, B=10000, seed=94):
    """Block-bootstrap means of each column, computed with running sums (last block cut to length)."""
    X = np.asarray(cols, float); n = X.shape[1]; k = n // L; rest = n - k * L; g = np.random.default_rng(seed); C = np.c_[np.zeros(len(X)), np.cumsum(X, 1)]
    a = g.integers(0, n - L + 1, (B, k)); S = (C[:, a + L] - C[:, a]).sum(2)
    if rest: b = g.integers(0, n - rest + 1, B); S += C[:, b + rest] - C[:, b]
    return S / n
def gain_stats(x, y, days, y2=None):
    """Equal-risk gain of y over x, daily returns."""
    x, y = np.asarray(x, float), np.asarray(y, float); g = P1.gain(x, y); m = bootsum([x, x * x, y, y * y]); s = lambda a, b: np.sqrt(np.maximum(b - a * a, 1e-18)); sx, sy = s(m[0], m[1]), s(m[2], m[3]); b = 100 * (m[2] / sy - m[0] / sx) * sx * 365
    yr = pd.DatetimeIndex(days).year; Y = {int(t): round(float(P1.gain(x[yr == t], y[yr == t])), 2) for t in np.unique(yr) if x[yr == t].std() > 0 and y[yr == t].std() > 0}; h = len(x) // 2; cg = lambda z: 100 * (np.prod(1 + z) ** (365 / len(z)) - 1)
    r = dict(n_days=len(x), gain=g, se=b.std(), p=float((b - b.mean() >= g).mean()), smallest_visible=2.49 * b.std(), halves=[P1.gain(x[:h], y[:h]), P1.gain(x[h:], y[h:])], years=Y, years_better=f"{sum(v > 0 for v in Y.values())}/{len(Y)}", per_year=[cg(x), cg(y)], sharpe=[P1.sharpe(x), P1.sharpe(y)], worst_fall=[P1.dd(x), P1.dd(y)])
    if y2 is not None: r["gain_double_cost"] = P1.gain(np.asarray(y2[0]), np.asarray(y2[1]))
    return r
def loss_stats(la, lb):
    """la = base loss, lb = new loss; gain = mean(la - lb)."""
    d = np.asarray(la) - np.asarray(lb); m = bootsum([d])[0]; h = len(d) // 2
    return dict(n=len(d), base_loss=np.mean(la), gain=d.mean(), se=m.std(), p=float((m - m.mean() >= d.mean()).mean()), smallest_visible=2.49 * m.std(), halves=[d[:h].mean(), d[h:].mean()])
def rank_stats(x, y, month, t):
    import filter1 as F1
    r, z = F1.rho(x, y, month); o = np.argsort(t); h = len(o) // 2; c = lambda i: float(st.spearmanr(x[i], y[i])[0]); lo, hi = x < 0, x >= 0
    return dict(n=len(x), months=len(set(month)), rho=r, se=r / z, p=float(norm.sf(z)), smallest_visible=2.49 * abs(r / z), halves=[c(o[:h]), c(o[h:])], faded_pct_score_below0=100 * (y[lo] <= 0).mean(), faded_pct_score_above0=100 * (y[hi] <= 0).mean(), avg_result=[y[lo].mean(), y[hi].mean()], n_below0=int(lo.sum()))


# ------------------------------------------------------------ prices and base books
def px6(): return P1.hourly(f"{RAW}/spot")
def day(s): return s.groupby((s.index - pd.Timedelta(seconds=1)).normalize()).sum()
def books(p, sig=None, cost=1.0):
    """Average of the four books per day. sig(h, q) -> replacement signal for book h, or None for version 1."""
    O = {}; old = V.leg
    for h in HOURS:
        q = p[p.index.hour == h]
        if sig is not None: f = np.asarray(sig(h, q), float); V.signal = lambda rule, a, px, f=f: f[None]
        V.leg = lambda *a, **k: old(*a, on_change=sig is not None, cost_mult=cost, **k)
        try: O[h] = day(P1.book(p, h)[0])
        finally: V.leg, V.signal = old, BASE
    return pd.DataFrame(O).mean(axis=1)
def on_signal(q): return BASE("A0", "btc", q.values[None])[0] > 0
def overlay(score):
    """Half size while a trade started with score < 0, full from the first decision with score >= 0."""
    def f(h, q):
        on = on_signal(q); s = score.reindex(q.index).values; o = np.zeros(len(q)); lv = 0.
        for i in range(len(q)):
            if not on[i]: lv = 0.
            elif lv == 0: lv = .5 if s[i] < 0 else 1.
            elif lv == .5 and not s[i] < 0: lv = 1.
            o[i] = lv
        return o
    return f
def money(p, sig, start, end=END):
    k = lambda s: s[pd.Timestamp(start):end - D]
    a, b, a2, b2 = k(books(p)), k(books(p, sig)), k(books(p, None, 2.)), k(books(p, sig, 2.)); return gain_stats(a, b, a.index, (a2, b2)), a, b
def gold_world():
    P = {k: v.reshape(1, -1) for k, v in Z.WK["full"].items()}; k = next(i for i, d in enumerate(Z.Db.days) if i > 5 and d.weekday() == 0); return P, pd.DatetimeIndex(pd.to_datetime(Z.Db.days[k:k + P["rb"].shape[1]]))


# ------------------------------------------------------------ raw series; index = time the value is known
def kl(kind):
    L = []
    for f in sorted(glob.glob(f"{RAW}/{kind}/*.zip")):
        z = zipfile.ZipFile(f); a = pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str, usecols=[0, 4, 5, 9]); L.append(a[a[0].str.isdigit()].astype(float))
    a = pd.concat(L).set_axis(["t", "c", "v", "b"], axis=1); a.t = np.where(a.t > 1e14, a.t / 1000, a.t); a.index = pd.to_datetime(a.t, unit="ms") + pd.Timedelta(hours=1); a = a[a.index <= END]; return a[~a.index.duplicated()][["c", "v", "b"]].reindex(pd.date_range(a.index[0], END, freq="h"))
def z90(s, days=90):
    """z-score against the previous 90 days, own value left out."""
    b = s.shift(1).rolling(f"{days}D", min_periods=max(10, int(s.rolling("30D").count().median() * .8))); return ((s - b.mean()) / b.std()).replace([np.inf, -np.inf], np.nan).clip(-3, 3)
def hourly(s, stale):
    g = pd.date_range("2017-08-18", END, freq="h"); return s.dropna().sort_index().reindex(g, method="ffill", tolerance=pd.Timedelta(days=stale))
def biv(price, Fw, K, T, cp):
    lo, hi = np.full(len(price), .02), np.full(len(price), 6.); w = np.where(cp == "C", 1., -1.)
    def f(v): s = v * np.sqrt(T); d = np.log(Fw / K) / s + s / 2; return w * (Fw * norm.cdf(w * d) - K * norm.cdf(w * (d - s)))
    bad = ~((price > f(lo)) & (price < f(hi)))
    for _ in range(40): m = (lo + hi) / 2; u = f(m) < price; lo, hi = np.where(u, m, lo), np.where(u, hi, m)
    return np.where(bad, np.nan, (lo + hi) / 2)
def skew():
    """Daily skew level, at-the-money implied volatility (about 25 days), index = midnight at which it is known."""
    c = f"{RAW}/skew_daily.csv"
    if os.path.exists(c): return pd.read_csv(c, index_col=0, parse_dates=True)
    S = kl("spot").c; R = []
    for l in open(f"{RAW}/skew.jsonl"):
        d, n, x = json.loads(l); _, e, K, cp = n.split("-"); R += [(d, e, float(K), cp, t, a, v) for t, a, v in x]
    o = pd.DataFrame(R, columns=["d", "e", "K", "cp", "t", "c", "v"]); o["u"] = pd.to_datetime(o.t, unit="ms") + pd.Timedelta(hours=1); o["d"] = pd.to_datetime(o.d); assert (o.u <= o.d).all()
    o["S"] = S.reindex(o.u).values; o["T"] = ((pd.to_datetime(o.e, format="%d%b%y") + pd.Timedelta(hours=8)) - o.u) / pd.Timedelta(days=365); o = o.dropna()
    a = o[(o.K / o.S - 1).abs() < .06]; m = a[a.cp == "C"].merge(a[a.cp == "P"], on=["d", "K", "u"]); m["b"] = m.K / (1 - (m.c_x - m.c_y)) / m.S_x; b = m.groupby("d").b.median(); b = b[(b > .95) & (b < 1.1)]
    g = pd.date_range(o.d.min(), o.d.max()); b = b.reindex(g).fillna(b.reindex(g).rolling(5, min_periods=1).median()).fillna(1.); o["F"] = o.S * b.reindex(o.d).values; o["iv"] = biv((o.c * o.F).values, o.F.values, o.K.values, o["T"].values, o.cp.values); o = o.dropna(); k = o.K / o.F
    def wm(q): q = q.sort_values("iv"); w = q.v.cumsum().values; return q.iv.values[np.searchsorted(w, w[-1] / 2)]
    f = lambda q: q.groupby("d")[["iv", "v"]].apply(wm); r = pd.DataFrame(dict(atm=f(o[(k - 1).abs() < .06]), put=f(o[(o.cp == "P") & (k > .8) & (k < .96)]), call=f(o[(o.cp == "C") & (k > 1.04) & (k < 1.25)])), index=g); r["rr"] = (r.call - r.put) / r.atm; r["basis"] = b; r.to_csv(c); return r
def iv1d(): return pd.read_csv(f"{RAW}/btc_atm_iv_1d.csv", index_col=0, parse_dates=True).iloc[:, 0]        # from ../missing_intel (branch 2s4rjn), known at that midnight
def liqs():
    k = pd.read_csv(f"{RAW}/kraken.csv"); k = k[k.m == "liquidation-volume"]; s = pd.Series([float(json.loads(x)) if x[0] != '"' else float(x.strip('"')) for x in k.v], pd.to_datetime(k.t, unit="s") + pd.Timedelta(hours=1)).sort_index(); return s
def scores():
    """The two bluff scores and their clues on an hourly grid."""
    s, u = kl("spot"), kl("um"); r = lambda x: x.rolling(24, min_periods=20).sum(); C = {}
    sk = skew().rr; sk = sk[sk.notna()]; f = sk.reindex(pd.date_range(sk.index[0], sk.index[-1])).ffill(limit=3); oi = pd.read_csv(f"{RAW}/um_metrics.csv", index_col=0, parse_dates=True).oi; loi = np.log(oi[oi > 0])
    C["skew level"] = hourly(z90(sk), 3); C["skew change"] = hourly(z90((f - f.shift(5)).dropna()), 3)
    ts, tu = r(s.b) / r(s.v), (r(u.b) / r(u.v)).reindex(s.index); C["spot minus perp buying"] = hourly(z90((ts - tu).dropna()), 1); C["spot share of volume"] = hourly(z90((r(s.v) / (r(s.v) + r(u.v).reindex(s.index))).dropna()), 1)
    C["open interest growth (-)"] = hourly(-z90((loi - loi.reindex(loi.index - 5 * D, method="ffill", tolerance=pd.Timedelta(hours=12)).values).dropna()), 1)
    P = pd.DataFrame(C); B = {}
    e = pd.read_csv(f"{RAW}/exflow.csv"); e.index = pd.to_datetime(e.time.str[:10]) + 2 * D; e = e.iloc[:, 1:].astype(float); B["exchange inflow (-)"] = hourly(-z90(((e.FlowInExNtv - e.FlowOutExNtv).rolling(7).sum() / e.SplyExNtv).dropna()), 3)
    c = pd.read_csv(f"{RAW}/cot_btc.csv"); c.index = pd.to_datetime(c.report_date_as_yyyy_mm_dd.str[:10]) + 4 * D; n = ((c.asset_mgr_positions_long - c.asset_mgr_positions_short) / c.open_interest_all).sort_index(); q = n - n.shift(4); b = q.shift(1).rolling(13, min_periods=8); B["fund managers buying"] = hourly(((q - b.mean()) / b.std()).clip(-3, 3), 10)
    B["spot buying"] = hourly(z90(ts.dropna()), 1); L = liqs(); l24 = np.log(L.rolling("24h").sum() + 1); B["liquidations (-)"] = hourly(-z90((l24 - l24.rolling("30D").mean()).iloc[24 * 30:]), 1)
    dp = pd.read_csv(f"{RAW}/um_bookDepth.csv", index_col=0, parse_dates=True); B["bid minus ask depth"] = hourly(z90(((dp["n-5"] - dp.n5) / (dp["n-5"] + dp.n5)).dropna()), 2); B = pd.DataFrame(B)
    avg = lambda X: X.mean(axis=1).where(X.notna().sum(axis=1) >= 2); return avg(P), P, avg(B), B
