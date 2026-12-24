"""DRAWDOWN-1 bench: MINT's engine rebuilt from raw prices, one ruler for every protection. Paper research. Nothing dated 2025-07-01 or later is read.
A market M holds the prices one run needs (real or made up). A candidate is a function M -> dict(wb=..., wg=..., extra=...):
  wb    Bitcoin holding on the 6-hour grid as a share of the Bitcoin half (average of the four books), decided at mark t from prices up to t, held from t to t+1
  wg    gold holding by calendar day as a share of the gold half, IN FORCE after that day's close (gold_hold already applies the one-session wait)
  extra optional daily array: return of the WHOLE account from anything else, above T-bills and after its own costs."""
import os, json, numpy as np, pandas as pd
from types import SimpleNamespace as NS
from numba import njit
RAW = os.environ.get("E8_RAW", "/tmp/e8/raw"); END = pd.Timestamp("2025-07-01"); START = "2015-10-01"; LAM = .5 ** (1 / 20); HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- markets
def make(p6, t6, pg, dec, ir, fund=.03, name="real"):
    """p6: Bitcoin at every 6-hour mark (t6, first mark 00:00 of days[0], one closing mark extra). pg: last known gold close per calendar day, dec: True on sessions."""
    n = len(pg); assert len(p6) == 4 * n + 1; return NS(p6=np.asarray(p6, float), t6=t6, days=t6[:-1:4].normalize(), pg=np.asarray(pg, float), dec=np.asarray(dec, bool), ir=np.asarray(ir, float), fund=np.full(n, fund) if np.isscalar(fund) else np.asarray(fund, float), n=n, name=name, r6=np.diff(p6) / p6[:-1])
def real(fund=.03):
    """fund: number a year, or 'actual' for the funding Binance charged (3% before Sep 2019). Rates a year."""
    p = pd.read_parquet(f"{RAW}/dd/btc6.parquet").px; g = gold_long(); d = pd.date_range("2015-07-21", "2025-06-30"); p = p.reindex(pd.date_range(d[0], END, freq="6h")).ffill(); assert p.index.max() <= END
    g = g.reindex(d); g["dec"] = g.dec.eq(True); g["px"] = g.px.ffill(); g["ir"] = g.ir.ffill()
    if isinstance(fund, str):
        f = pd.read_parquet(f"{RAW}/mind/funding.parquet"); f = f[f.s == "BTCUSDT"]; t = pd.to_datetime(f.t, unit="s"); f = f.f.astype(float).groupby(t.dt.normalize().values).sum() * 365; fund = f.reindex(d).fillna(.03).values
    return make(p.values, p.index, g.px.values, g.dec.values, g.ir.values, fund)
def gold_long():
    """Gold closes with the 280 calendar days before the bench starts, so the 200-day average exists from day one."""
    g = pd.read_parquet(f"{RAW}/dd/gold_day.parquet"); g.index = g.index - pd.Timedelta(days=1); return g   # the file stamps each close with the NEXT day (fault found by the Devil's Advocate, corrected 24 Dec after the first scoring)

# ---------------------------------------------------------------- MINT's parts, each replaceable
@njit(cache=True)
def _ewsd(r, lam):
    v = np.full(len(r), np.nan); x = np.nan
    for i in range(len(r)):
        if np.isfinite(r[i]): x = r[i] ** 2 if np.isnan(x) else lam * x + (1 - lam) * r[i] ** 2
        v[i] = x
    return np.sqrt(v)
def ewsd(r, half=20): return _ewsd(np.asarray(r, float), .5 ** (1 / half))
@njit(cache=True)
def _book(px, want, band, cap, dd, cut):
    """One book: want = wished holding before cap and brake; trades when more than band away or to leave."""
    n = len(px); w = np.zeros(n); eq = pk = 1.; h = 0.
    for i in range(n):
        if i: eq *= 1 + h * (px[i] / px[i - 1] - 1); pk = max(pk, eq)
        t = min(want[i] * (cut if eq < (1 - dd) * pk else 1.), cap) if want[i] == want[i] else 0.
        if abs(t - h) > band or (t == 0 and h > 0): h = t
        w[i] = h
    return w
def btc_sig(M, look=30):
    """1 where the price is above its price `look` days earlier, on the 6-hour grid."""
    p = M.p6[:-1]; k = 4 * look; s = np.zeros(len(p)); s[k:] = p[k:] > p[:-k]; return s
def btc_vol(M, half=20):
    """Daily volatility as MINT measures it: each of the four hours has its own memory of its own 24-hour moves. 6-hour grid."""
    p = M.p6[:-1]; o = np.zeros(len(p))
    for h in range(4): q = p[h::4]; o[h::4] = ewsd(np.r_[np.nan, q[1:] / q[:-1] - 1], half)
    return o
def btc_hold(M, sig=None, size=None, band=.2, cap=.85, brake=(.15, .5)):
    """Four books, one per decision hour; returns wb. sig, size: 6-hour arrays (defaults: 30-day trend; 40% / yearly volatility, at most 1)."""
    sig = btc_sig(M) if sig is None else sig; size = np.minimum(.4 / (btc_vol(M) * 365 ** .5), 1) if size is None else size; want = np.nan_to_num(sig * size); p = M.p6[:-1]; W = np.zeros((4, len(p)))
    for h in range(4): w = _book(p[h::4], want[h::4], band, cap, *brake); W[h] = np.repeat(np.r_[0., w], 4)[4 - h:][:len(p)]
    M.books = W; return W.mean(0)
def gold_sig(M, a=50, b=200):
    p = pd.Series(M.pg, M.days)
    if M.name == "real": L = gold_long().px; p = pd.concat([L[L.index < M.days[0]], p])
    return (p.rolling(a).mean() > p.rolling(b).mean()).reindex(M.days).values.astype(float)
def gold_vol(M, half=20):
    p = pd.Series(M.pg, M.days)[M.dec]
    if M.name == "real": L = gold_long(); L = L.px[L.dec]; p = pd.concat([L[L.index < M.days[0]], p])
    return pd.Series(ewsd(p.pct_change().values, half), p.index).reindex(M.days).ffill().values
def gold_hold(M, sig=None, size=None, band=.2, cap=.85, brake=(.15, .5)):
    """Decided on a session, filled at the NEXT session's close; returns the holding in force after each day's close."""
    sig = gold_sig(M) if sig is None else sig; size = np.minimum(.12 / (gold_vol(M) * 252 ** .5), 1) if size is None else size; i = np.flatnonzero(M.dec); w = _book(M.pg[i], np.nan_to_num(sig * size)[i], band, cap, *brake)
    o = np.full(M.n, np.nan); o[i] = np.r_[0., w[:-1]]; o[0] = np.nan_to_num(o[0]); return pd.Series(o).ffill().values
def mint(M): return dict(wb=btc_hold(M), wg=gold_hold(M))

# ---------------------------------------------------------------- the account
def account(M, c, mult=1., start=START, end=None, parts=False, late=0, funding=None):
    """Whole account, 6-hour steps, every identified cost: trading (Bitcoin .05% + .03% + .02 x volatility, gold .25% + .07% + .02 x volatility), daily resets of sizes and of the 50/50 split,
    gold fund fee .4% a year, hedge upkeep 1% a year, funding on the net futures position, T-bills less .25% on idle gold money. Returns daily returns (Series) or all parts in points of the account."""
    wb, wg = np.asarray(c["wb"], float), np.asarray(c["wg"], float)
    if late: wb = np.r_[np.zeros(late), wb[:-late]]
    sb = np.nan_to_num(btc_vol(M), nan=.04); sg = np.nan_to_num(gold_vol(M), nan=.01); f = M.fund if funding is None else np.full(M.n, funding); f6 = np.repeat(f, 4) / 1460
    tb = np.abs(np.diff(wb, prepend=0.)); cb = (.0008 + .02 * sb) * mult; tg = np.abs(np.diff(wg, prepend=0.)); cg = (.0032 + .02 * sg) * mult; pw = np.r_[0., wg[:-1]]; rg = np.r_[0., M.pg[1:] / M.pg[:-1] - 1]; irn = np.maximum(M.ir * 365 - 0, 0) / 365
    gb = .5 * wb * M.r6; kb = .5 * tb * cb; fb = .5 * (-(wb - .75) * f6 - .01 / 1460); gg = .5 * pw * rg; kg = .5 * tg * cg; ig = .5 * ((1 - pw) * irn - pw * .004 / 365)
    # daily resets: holdings drift with their own return, the 50/50 split with the difference of the halves
    rb1 = np.add.reduceat(M.r6, np.arange(0, 4 * M.n, 4)); wd = wb[::4]; R = .5 * wd * rb1 + .5 * pw * rg; kr = .5 * np.abs(wd * (rb1 - R)) * (.0008 + .02 * sb[::4]) * mult + .5 * np.abs(pw * (rg - R)) * (.0032 + .02 * sg) * mult * M.dec
    x = np.nan_to_num(np.asarray(c["extra"], float)) if c.get("extra") is not None else np.zeros(M.n); six = gb - kb + fb; six[3::4] += gg - kg + ig - kr + x; e = np.cumprod(1 + six); q = np.r_[1., e[3::4]]; r = pd.Series(q[1:] / q[:-1] - 1, M.days); S = slice(start, end)
    if not parts: return r[S]
    d = lambda z: np.add.reduceat(z, np.arange(0, 4 * M.n, 4)); return pd.DataFrame(dict(total=r.values, btc=d(gb), btc_cost=-d(kb), funding=d(fb), gold=gg, gold_cost=-kg, gold_cash=ig, resets=-kr, extra=x, wb=wd, wg=pw, rb=rb1, rg=rg), M.days)[S]
def rf(M, start=START, end=None): return pd.Series(np.maximum(M.ir, 0), M.days)[start:end]

# ---------------------------------------------------------------- rulers
def mdd(x): e = np.cumprod(1 + np.asarray(x, float), -1); return -np.min(e / np.maximum.accumulate(np.concatenate([np.ones(e.shape[:-1] + (1,)), e], -1), -1)[..., 1:] - 1, -1)
def cagr(x): x = np.asarray(x, float); return np.expm1(np.log1p(x).mean(-1) * 365)
def scale(x, c, k, spread=.015):
    """Hold k times as much and the rest in T-bills; above 1 the extra money is borrowed at T-bills + 1.5% a year (0 where only the shape is compared)."""
    x, c = np.asarray(x, float), np.asarray(c, float); return c + k * (x - c) - max(k - 1, 0) * spread / 365
def solve(f, target, lo=.02, hi=6.):
    if f(hi) < target: return np.nan
    for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < target else (lo, m)
    return (lo + hi) / 2
def metrics(x, c):
    """x daily returns, c T-bill returns, both Series on the same days."""
    v = np.asarray(x, float); cc = np.asarray(c, float); e = np.cumprod(1 + v); pk = np.maximum.accumulate(np.r_[1, e])[1:]; dd = e / pk - 1; u = dd < 0; z = np.diff(np.flatnonzero(np.r_[True, ~u, True])); ex = v - cc; m = (1 + pd.Series(v, x.index)).groupby(x.index.to_period("M")).prod() - 1; s = np.sort(v); ms = np.sort(m.values)
    return dict(cagr=100 * float(cagr(v)), vol=100 * v.std() * 365 ** .5, sharpe=float(v.mean() / v.std() * 365 ** .5), sharpe_over_cash=float(ex.mean() / ex.std() * 365 ** .5), sortino=float(ex.mean() * 365 / (np.minimum(ex, 0) ** 2).mean() ** .5 / 365 ** .5), maxdd=100 * float(-dd.min()), calmar=float(cagr(v) / -dd.min()), es5_day=-100 * s[:max(1, len(s) // 20)].mean(), es5_month=-100 * ms[:max(1, round(len(ms) / 20))].mean(), worst_day=-100 * s[0], worst_month=-100 * ms[0], ulcer=100 * float((dd ** 2).mean() ** .5), longest_underwater_days=int(z.max() - 1))
_ix = {}
def boot(n, B=2000, L=91, seed=11):
    if (n, B, L, seed) not in _ix: a = np.random.default_rng(seed).integers(0, n - L + 1, (B, n // L)); _ix[n, B, L, seed] = (a[..., None] + np.arange(L)).reshape(B, -1)
    return _ix[n, B, L, seed]
def fair(new, base, c, B=2000, seed=11, fall=(.05, .075, .10)):
    """Is a protection better than simply holding less of MINT? Every line is scale-free or at matched risk, so investing less earns nothing.
    at_equal_return_fall: worst fall of `new` once resized to MINT's yearly return, against MINT's. at_fall_X: yearly return of each when sized so that the PAST worst fall is X.
    rpf = yearly return above T-bills per point of worst fall; p = share of 2,000 paired histories (91-day blocks) where `new` has the lower rpf (two halves shown too)."""
    ix = new.index.intersection(base.index); a, b, r = new[ix].values, base[ix].values, c.reindex(ix).values; o = {}
    k = solve(lambda k: cagr(scale(a, r, k)), cagr(b)); o["size_for_equal_return"] = k; o["at_equal_return_fall"] = None if np.isnan(k) else [100 * float(mdd(scale(a, r, k))), 100 * float(mdd(b))]
    for f in fall: o[f"at_fall_{100*f:g}"] = [100 * float(cagr(scale(z, r, solve(lambda k: mdd(scale(z, r, k)), f)))) for z in (a, b)]
    j = boot(len(ix), B, seed=seed); kv = b.std() / a.std(); av = scale(a, r, kv, 0.); A, Q, C = av[j], b[j], r[j]; ma, mb = mdd(A), mdd(Q); ga, gb = np.log1p(A).mean(1) - np.log1p(C).mean(1), np.log1p(Q).mean(1) - np.log1p(C).mean(1); ra, rb = 365 * ga / ma, 365 * gb / mb
    o |= dict(rpf_new=float(np.median(ra)), rpf_mint=float(np.median(rb)), rpf_gain=float(np.median(ra - rb)), p=float((ra <= rb).mean()), equal_vol_gain_pts=36500 * float(av.mean() - b.mean()), equal_vol_se=36500 * float((A - Q).mean(1).std()), typical_fall_equal_vol=[100 * float(np.median(ma)), 100 * float(np.median(mb))], bad_fall_equal_vol=[100 * float(np.quantile(ma, .95)), 100 * float(np.quantile(mb, .95))])
    h = len(ix) // 2; e = lambda z, q: (np.log1p(z).mean() - np.log1p(q).mean()) * 365 / mdd(z); o["halves_rpf"] = [[float(e(av[s], r[s])), float(e(b[s], r[s]))] for s in (slice(0, h), slice(h, None))]
    mo = ix.to_period("M"); m = pd.DataFrame(dict(a=av, b=b), ix).groupby(mo).sum(); t = m.b.nlargest(max(3, len(m) // 5)).index; o["kept_best_months"] = 100 * float(m.a[t].sum() / m.b[t].sum()); t = m.b.nsmallest(max(3, len(m) // 5)).index; o["worst_months_left"] = 100 * float(m.a[t].sum() / m.b[t].sum()); return o
def full(cand, M=None, **k):
    """Everything about one candidate on real history."""
    M = M or real(); c = rf(M); b = account(M, mint(M)); d = cand(M); n = account(M, d); o = dict(metrics=metrics(n, c), fair=fair(n, b, c, **k)); wb0, wg0 = mint(M)["wb"], mint(M)["wg"]; s = M.days >= START; o["avg_hold"] = dict(btc=float(d["wb"][np.repeat(s, 4)].mean()), gold=float(d["wg"][s].mean()), mint_btc=float(wb0[np.repeat(s, 4)].mean()), mint_gold=float(wg0[s].mean()))
    o["turnover"] = dict(btc=float(.5 * np.abs(np.diff(d["wb"])).sum() / (M.n / 365)), mint_btc=float(.5 * np.abs(np.diff(wb0)).sum() / (M.n / 365)))
    for nm, kw in (("double_cost", dict(mult=2.)), ("late_6h", dict(late=1))): bb, nn = account(M, mint(M), **kw), account(M, d, **kw); f = fair(nn, bb, c, B=400); o[nm] = {q: f[q] for q in ("rpf_gain", "equal_vol_gain_pts", "at_equal_return_fall", "at_fall_10")}
    return o
def show(o): print(json.dumps(clean(o), indent=None))
def clean(o):
    if isinstance(o, dict): return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [clean(v) for v in o]
    if isinstance(o, (float, np.floating)): return None if not np.isfinite(o) else round(float(o), 4)
    return int(o) if isinstance(o, np.integer) else o
def put(team, name, result): d = f"{HERE}/teams/{team}/results"; os.makedirs(d, exist_ok=True); json.dump(clean(result), open(f"{d}/{name}.json", "w"), indent=1)

# ---------------------------------------------------------------- the same mechanism on markets MINT does not trade
def panel():
    """name -> (daily closes, periods a year, kind). Coins since 2019 and funds/futures/currencies/indexes; shares left out. Survivors: levels flatter buying, compare versions only."""
    O = {f"c_{k}": (s.dropna(), 365, "coin") for k, s in pd.read_parquet(f"{RAW}/trend/coins_daily.parquet").items()}; e = pd.read_csv(f"{RAW}/mind/etf22.csv", index_col=0, parse_dates=True)
    for k, s in e.items(): O[f"f_{k}"] = (s.dropna()["2005":], 252, "fund")
    y = pd.read_parquet(f"{RAW}/tech1/yahoo.parquet", columns=["date", "adj", "m", "kind"]); y = y[(y.kind != "share") & (y.date >= "2005")]
    for (k, m), g in y.groupby(["kind", "m"]):
        s = pd.Series(g.adj.values.astype(float), pd.to_datetime(g.date.values)); s = s[~s.index.duplicated()].dropna(); s = s[(s > 0) & (s.pct_change().abs().fillna(0) < .4)]
        if m not in e.columns and m.upper() not in ("GC=F", "GLD", "BTC-USD", "GCF", "TRY=X", "USDTRY=X") and "TRY" not in m and len(s) > 1500: O[f"y_{m}"] = (s, 252, str(k))
    assert all(s.index.max() < END for s, _, _ in O.values()); return O
def panel_base(p, ppy, kind):
    """MINT's rules on another market: coins as Bitcoin (30 days, 40% risk), the rest as gold (50/200 calendar days = 35/140 sessions, 12% risk). Returns (sig, size) known at each close."""
    s = pd.Series(np.asarray(p, float)); v = np.maximum(ewsd(s.pct_change().values), 1e-6)
    return ((s > s.shift(30)).values.astype(float), np.minimum(.4 / (v * 365 ** .5), 1)) if kind == "coin" else ((s.rolling(35).mean() > s.rolling(140).mean()).values.astype(float), np.minimum(.12 / (v * 252 ** .5), 1))
def panel_ret(p, want, kind, band=.2, cap=.85, brake=(.15, .5), late=0):
    p = np.asarray(p, float); w = _book(p, np.nan_to_num(np.asarray(want, float)), band, cap, *brake); lag = (0 if kind == "coin" else 1) + late; w = np.r_[np.zeros(lag + 1), w][:len(p)]; r = np.r_[0., p[1:] / p[:-1] - 1]; return w * r - np.abs(np.diff(w, append=w[-1])) * (.0015 if kind == "coin" else .0005)
def panel_test(fn, P=None, B=1000, L=91):
    """fn(price array, ppy, kind) -> wished holding per day (before band, cap and brake), or a dict(want=..., band=..., cap=..., brake=...). Return per point of worst fall against MINT's rule on every market, dates redrawn together."""
    P = P or panel(); a, b, kd = {}, {}, {}
    for k, (s, ppy, kind) in P.items(): sg, sz = panel_base(s.values, ppy, kind); d = fn(s.values, ppy, kind); d = d if isinstance(d, dict) else dict(want=d); a[k] = pd.Series(panel_ret(s.values, d.pop("want"), kind, **d), s.index); b[k] = pd.Series(panel_ret(s.values, sg * sz, kind), s.index); kd[k] = "coin" if kind == "coin" else "other"
    o = {}
    for g in ("coin", "other"):
        n = [k for k in kd if kd[k] == g]; A, Q = (pd.DataFrame({k: x[k] for k in n}).fillna(0)[("2019" if g == "coin" else "2007"):] for x in (a, b)); ppy = 365 if g == "coin" else 252; sa, sb = A.std(), Q.std(); A = A * (sb / sa.where(sa > 0)).fillna(0)
        f = lambda X: (X.mean(0) * ppy) / np.maximum(mdd(X.T), .02); fa, fb = f(A.values), f(Q.values); ix = boot(len(A), B, min(L, len(A) // 8)); z = np.array([(f(A.values[i]) - f(Q.values[i])).mean() for i in ix]); fall = lambda X: 100 * float(np.mean(mdd(X.values.T)))
        o[g] = dict(markets=len(n), rpf_gain=float((fa - fb).mean()), se=float(z.std()), p=float((z <= 0).mean()), better_share=float((fa > fb).mean()), equal_vol_gain_pts=100 * ppy * float((A - Q).values.mean()), avg_fall_equal_vol=[fall(A), fall(Q)])
    return o
