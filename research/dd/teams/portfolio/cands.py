"""Team 3 (portfolio architecture). CANDS run on any market M; STREAMS need outside data. Each takes cm (cost multiple) and late (days) for its OWN trading, so doubled cost and delay reach the stream too."""
import sys; sys.path.insert(0, "/home/user/mint/research/dd")
from dd import *
from functools import partial, lru_cache
from math import erf, exp, log, sqrt, pi
P2, MY, TEAM = f"{RAW}/p226", f"{RAW}/dd_portfolio", os.path.dirname(os.path.abspath(__file__)); TGT = .03; ALL = pd.date_range("1998-01-01", END - pd.Timedelta(days=1))
cal = lambda x: x.reindex(ALL).fillna(0.)
def sized(x, target=TGT, ref=None, late=0):
    """Bring a daily stream to a yearly volatility with its own past only: larger of 180 days and whole past, two days old, at most 1 unit of money. ref: stream whose volatility is used."""
    q = x if ref is None else ref; q = q[q.ne(0).cumsum() > 0]; v = np.maximum(q.rolling(180, min_periods=60).std(), q.expanding(60).std()).shift(2); w = (target / 365 ** .5 / v).clip(upper=1.).reindex(x.index).fillna(0.); return w * x, w
def onto(M, x): return dict(mint(M), extra=x.reindex(M.days).fillna(0.).values)
@lru_cache(None)
def tbill():
    s = pd.read_csv(f"{RAW}/t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; return (pd.to_numeric(s, errors="coerce").dropna() / 100).reindex(ALL).ffill().fillna(0.)
def fred(i): s = pd.to_numeric(pd.read_csv(f"{RAW}/income/fred_{i}.csv", index_col=0, parse_dates=True).iloc[:, 0], errors="coerce").dropna(); assert s.index.max() < END or True; return s[s.index < END]
def csv(t): d = pd.read_csv(f"{MY}/{t}.csv"); return pd.Series(d.adj.values, pd.to_datetime(d.t, unit="s").dt.normalize())
# ------------------------------------------------------------------ 1 diversified trend book
GROUP = dict(shares="SPY QQQ IWM EFA EEM EWJ VNQ", bonds="TLT IEF LQD TIP", goods="SLV PPLT DBB USO UNG DBA CORN", money="FXE FXY FXB FXA CAD CHF NOK SEK NZD MXN"); FX = dict(CAD=("DEXCAUS", -1, "CA"), CHF=("DEXSZUS", -1, "CH"), NOK=("DEXNOUS", -1, "NO"), SEK=("DEXSDUS", -1, "SE"), NZD=("DEXUSNZ", 1, "NZ"), MXN=("DEXMXUS", -1, "MX"))
@lru_cache(None)
def world():
    """Daily returns above T-bills of 28 markets on New York sessions."""
    e = pd.read_csv(f"{RAW}/mind/etf22.csv", index_col=0, parse_dates=True); e = e[e.index < END]; g = pd.Series(e.index, e.index).diff().dt.days.fillna(1); tb = tbill().reindex(e.index) * g / 365; R = e.ffill(limit=5).pct_change(fill_method=None).sub(tb, axis=0); us = fred("IR3TIB01USM156N")
    for k, (s, p, c) in FX.items():
        x = (fred(s) ** p).reindex(e.index).ffill(limit=5); r = fred(f"IR3TIB01{c}M156N"); gap = (r - us).dropna(); gap.index = gap.index + pd.DateOffset(months=2); R[k] = x.pct_change(fill_method=None) + gap.reindex(ALL).ffill().reindex(e.index) / 100 * g / 365
    return R
@lru_cache(None)
def book(speeds=(21, 63, 252), short=True, cm=1., late=0, group=None, end=None):
    """Unit book before sizing: each market at 10% yearly volatility over (4 groups x markets alive), average sign of the speeds, set at the last session of a week, filled at the next close."""
    R = world() if end is None else world()[:end]; L = np.log1p(R).fillna(0).cumsum(); ok = R.notna().rolling(252, min_periods=250).sum() >= 250; v = R.rolling(60, min_periods=50).std() * 252 ** .5; S = sum(np.sign(L - L.shift(k)) for k in speeds) / len(speeds); S = S if short else S.clip(lower=0); W = (S * .10 / v.clip(lower=.02)).where(ok); G = {k: s.split() for k, s in GROUP.items() if group is None or k == group}; O = pd.concat([W[c].div(ok[c].sum(axis=1).replace(0, np.nan), axis=0) / len(G) for c in G.values()], axis=1).fillna(0)
    wk = O.index.to_period("W"); last = pd.Series(wk != np.r_[wk[1:], wk[-1:] + 1], O.index); H = O.where(last, np.nan).ffill().fillna(0).shift(1 + late).fillna(0)     # held after the close of this date
    c = pd.Series({k: .0005 if k in FX else .001 for k in O}); x = (H.shift(1).fillna(0) * R[O.columns].fillna(0)).sum(axis=1) - (H.diff().abs().fillna(0) * c).sum(axis=1) * cm - H.clip(upper=0).abs().sum(axis=1).shift(1).fillna(0) * .005 / 252; return cal(x), H.abs().sum(axis=1).reindex(ALL).ffill()
def trend_book(M, target=TGT, cm=1., late=0, **k): x, _ = book(cm=cm, late=late, **k); return onto(M, sized(x, target, ref=book(**k)[0])[0])
# ------------------------------------------------------------------ 2 saved income streams
@lru_cache(None)
def saved(n):
    """What a saved Project 226 stream added to MINT each day (its own past-only size, after costs, above T-bills)."""
    if n == "FUND-MOMENTUM": d = pd.read_csv("/mnt/project-files/final109/fund_momentum.csv", index_col=0, parse_dates=True); return cal(d.book_return_after_costs)
    b = pd.read_parquet(f"{RAW}/t3/best.parquet").best; r = pd.read_parquet(f"{P2}/{n}.parquet").r; return cal((r - b.reindex(r.index)).round(12))
BUNDLE = ("FUND-MOMENTUM", "Q8-CARRY", "V2-MONTHEND", "INDEX-DIPS", "DEAR-OPTIONS")
def extra_cost(n):
    """Points a year that doubling costs took from the stream in its old record, as a daily charge at the old size (stand-in: the saved files hold net results only)."""
    if n == "FUND-MOMENTUM": return (1.63 - .82) / 36500, .2
    f = [p for p in __import__("glob").glob(f"{HERE}/../p226/teams/*/entries/{n}.json")][0]; r = json.load(open(f))["real"]; return max(r["eq_pp"] - r["x2cost_pp"], 0) / 36500, .2
def bundle_raw(names=BUNDLE, cm=1., late=0):
    A = []
    for n in names:
        s = saved(n); y, w = sized(s, .01)
        if cm > 1:
            q = extra_cost(n)[0] * (cm - 1); r0 = s["2015-10":].std()          # charge scaled with the size
            y = y - (w if n != "FUND-MOMENTUM" else w * s.std() / saved("Q8-CARRY")["2015-10":].std()) * q * (s.ne(0).cumsum() > 0)
        A.append(y)
    return pd.concat(A, axis=1).sum(axis=1).shift(late).fillna(0)
def income(M, names=BUNDLE, target=TGT, cm=1., late=0): x, _ = sized(bundle_raw(names, cm, late), target, ref=bundle_raw(names)); return onto(M, x)
# ------------------------------------------------------------------ 3-5 bought protection with traded prices
Nc = lambda x: .5 * (1 + erf(x / 1.4142135623730951))
def opt(F, K, T, v, w):
    """Black price (dollars), vega per volatility point."""
    s = v * sqrt(T); d = log(F / K) / s + s / 2; return w * (F * Nc(w * d) - K * Nc(w * (d - s))), F * exp(-d * d / 2) / 2.5066282746 * sqrt(T) / 100
@lru_cache(None)
def hourly(A): p = pd.read_parquet(f"{RAW}/trend/" + ("btc1h" if A == "BTC" else "coins_1h") + ".parquet"); return p
def expiries(days):
    """Stand-in calendar: last Fridays; the pair used is the first one at least 10 days away (as in the recorded data)."""
    m = pd.date_range(days[0], days[-1] + pd.Timedelta(days=70), freq="ME"); f = pd.DatetimeIndex([d - pd.Timedelta(days=(d.dayofweek - 4) % 7) for d in m]); return pd.DatetimeIndex([f[np.searchsorted(f, d + pd.Timedelta(days=10))] for d in days])
SM = json.load(open(f"{TEAM}/smile_fit.json")) if os.path.exists(f"{TEAM}/smile_fit.json") else None
def surface(M, real_from=None, coin="BTC"):
    """Per calendar day (known at its 00:00): at-the-money volatility, slope, curve, futures premium, expiry. Traded prices where they exist (real market only), else the stand-in fitted from past volatility."""
    p = pd.Series(M.p6[:-1:4], M.days); r = p.pct_change().values; a = np.log(np.maximum(np.nan_to_num(ewsd(r, 20), nan=.04), .002) * 365 ** .5); b = np.log(np.maximum(np.nan_to_num(ewsd(r, 90), nan=.04), .002) * 365 ** .5); c = SM["atm"]; o = pd.DataFrame(dict(atm=np.clip(np.exp(c[0] + c[1] * a + c[2] * b), .15, 3), b=SM["b"], c=SM["c"], prem=0., real=False), M.days); o["ex"] = expiries(M.days)
    if M.name in ("real", "eth"):
        q = pd.read_parquet(f"{MY}/smile_{coin}.parquet").reindex(M.days); k = q.atm.notna()
        for z in ("atm", "b", "c", "prem"): o.loc[k, z] = q.loc[k, z].astype(float)
        o.loc[k, "ex"] = q.loc[k, "ex"]; o.loc[k, "real"] = True
    return o
def protect(M, put=.9, low=.7, call=None, floor=0., cm=1., late=0, spread=1., wb=None, coin="BTC", detail=False):
    """Options on the held Bitcoin, marked every midnight. put bought at put x price, sold at low x price (None: none), call sold (None, 'even' = same price as the put, or a multiple of the price; covered by the coins held). Amount = holding at midnight, zero below `floor`. Returns daily result as a share of the whole account."""
    wb = mint(M)["wb"] if wb is None else wb; n = wb[::4].copy(); n[n < floor] = 0.; n = np.r_[np.zeros(late), n[:-late]] if late else n; S = M.p6[::4]; o = surface(M, coin=coin); atm, sb, sc, pr = (o[k].values for k in ("atm", "b", "c", "prem")); ex = o.ex.values.astype("datetime64[s]").astype(float) / 86400 + 8 / 24; dn = M.days.values.astype("datetime64[s]").astype(float) / 86400; N = M.n; X = np.zeros(N); C = np.zeros(N); q = 0.; leg = []; E = 0.
    def px(d, K, w): T = max(E - dn[d], .02) / 365; F = S[d] * (1 + pr[d] * T); x = min(max(log(K / F) / (atm[d] * sqrt(T)), -3.), 3.); return opt(F, K, T, atm[d] * min(max(1 + sb[d] * x + sc[d] * x * x, .6), 2.), w)
    def cost(d, L): return sum((spread * g + min(.0003 * S[d], .125 * max(v, 0))) for v, g in L) / S[d] * cm
    old = []
    for d in range(N):
        now = [px(d, K, w) for K, w, _ in leg] if q > 0 else []
        if q > 0: X[d - 1] += q * sum(s * (a[0] - b_[0]) for (_, _, s), a, b_ in zip(leg, now, old)) / S[d - 1]
        t = n[d]; roll = t > 0 and (q == 0 or ex[d] != E or E - dn[d] < 2)
        if roll:
            if q > 0: C[d] += q * cost(d, now)
            E = ex[d]; leg = [(put * S[d], -1, 1.)]
            if low: leg.append((low * S[d], -1, -1.))
            if call:
                K = call * S[d] if call != "even" else 0.
                if call == "even":
                    a, b_ = 1.03, 1.60; tg = px(d, put * S[d], -1)[0]
                    for _ in range(25): m = (a + b_) / 2; a, b_ = (m, b_) if px(d, m * S[d], 1)[0] > tg else (a, m)
                    K = a * S[d]
                leg.append((K, 1, -1.))
            now = [px(d, K, w) for K, w, _ in leg]; C[d] += t * cost(d, now)
        elif q > 0 and t != q: C[d] += abs(t - q) * cost(d, now)
        q, old = t, now
    x = .5 * (X - C); return (x, .5 * C, o.real.values) if detail else x
def hedge(M, cm=1., late=0, **k): return dict(mint(M), extra=protect(M, cm=cm, late=late, **k))
# ------------------------------------------------------------------ 6 another split of the money
def split(M, a=1 / 3, cm=1., late=0):
    """Share a of the money in the Bitcoin half, the rest in gold's; everything (funding book, upkeep, idle cash) scaled with it. The account formula assumes 50/50, `extra` repairs the difference."""
    d = mint(M); ir = np.maximum(M.ir, 0); return dict(wb=d["wb"] * 2 * a, wg=d["wg"] * 2 * (1 - a), extra=(a - .5) * (.75 * M.fund - .01) / 365 + (.5 - a) * ir)
# ------------------------------------------------------------------ 7 havens held while they rise
def haven_raw(names=("TLT", "IEF", "FXY", "UUP", "VIXY"), look=30, cm=1., late=0, on=False):
    e = pd.read_csv(f"{RAW}/mind/etf22.csv", index_col=0, parse_dates=True); P = pd.DataFrame({k: (e[k] if k == "FXY" else csv(k)) for k in names}); P = P[(P.index < END) & (P.index >= "2007-03-01")]; g = pd.Series(P.index, P.index).diff().dt.days.fillna(1); R = P.pct_change(fill_method=None); X = R.sub(tbill().reindex(P.index) * g / 365, axis=0).fillna(0); v = R.rolling(60, min_periods=50).std() * 252 ** .5
    D = P.reindex(pd.date_range(P.index[0], P.index[-1])).ffill(); s = (D > D.shift(look)).reindex(P.index).astype(float).where(v.notna(), 0.); s = v.notna().astype(float) if on else s; W = (s * .10 / v).fillna(0) / len(names); wk = W.index.to_period("W"); chg = (s != s.shift(1)) | pd.DataFrame({k: wk != np.r_[wk[1:], wk[-1:] + 1] for k in s}, s.index); H = W.where(chg, np.nan).ffill().fillna(0).shift(1 + late).fillna(0)
    return cal((H.shift(1).fillna(0) * X).sum(axis=1) - H.diff().abs().fillna(0).sum(axis=1) * .001 * cm), H.sum(axis=1).reindex(ALL).ffill()
def haven(M, cm=1., late=0, **k): return onto(M, sized(haven_raw(cm=cm, late=late, **k)[0], ref=haven_raw(on=True, **k)[0])[0])
# ------------------------------------------------------------------ 8 funding book only while it is paid
def park(M, back=.05, cm=1., late=0, detail=False):
    d = mint(M); f = M.fund; tb = np.maximum(M.ir, 0) * 365; f7 = pd.Series(f).rolling(7, min_periods=1).mean().shift(1 + late).bfill().values; on = np.ones(M.n); s = 1.
    for i in range(M.n): s = 0. if (s and f7[i] < tb[i]) else 1. if (not s and f7[i] > tb[i] + back) else s; on[i] = s
    u = np.maximum(.75 - d["wb"].reshape(-1, 4).mean(1), 0); x = .5 * (1 - on) * u * (tb - .0025 - f) / 365 - .5 * np.abs(np.diff(on, prepend=1.)) * u * .0016 * cm; return x if detail else dict(d, extra=x)
CANDS = {"PUT-SPREAD-ALWAYS": hedge, "PUT-SPREAD-LARGE": partial(hedge, floor=.5), "COLLAR": partial(hedge, low=None, call="even"), "SPLIT-1/3": split, "FUNDING-PARK-X": park}
STREAMS = {"TREND-BOOK": trend_book, "INCOME-BUNDLE": income, "HAVEN-TREND": haven}
