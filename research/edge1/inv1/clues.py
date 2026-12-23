"""EDGE-1 inv1 clues, each indexed by the day at whose close (Bitcoin 24:00 UTC, gold New York close) it was already public. Bigger = higher price expected."""
import os, sys
sys.path.insert(0, "/home/user/wt/e8/research/intel1")
from perfect import *
HERE = os.path.dirname(os.path.abspath(__file__)); E1 = f"{RAW}/e1/inv1"
def out(n, o): json.dump(o, open(f"{HERE}/out/{n}.json", "w"), indent=1, default=lambda v: round(float(v), 5))
def al(s): a = pd.read_csv(f"{E1}/{s}.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna(); return a[a.index < END]
def cm():
    a = pd.read_csv(f"{E1}/cm.csv", index_col="time"); a.index = pd.to_datetime(a.index.str[:10]); return a[a.index < END].drop(columns="asset").astype(float)
def prices(a):
    """Daily closes: Bitcoin 24:00 UTC (Coin Metrics before the project's own series starts), gold GLD (GC future before Nov 2004)."""
    n, o = (partd.T.btcdays(), cm().PriceUSD) if a == "btc" else (yh("GLD").adj, yh("GCF").close); n = n.dropna(); o = o[o.index < n.index[0]].dropna(); return pd.concat([o / o.iloc[-1] * n.iloc[0], n]) if a == "gold" else pd.concat([o, n])
def onto(s, ix, lag, lim=10): s = s.dropna(); s = s[~s.index.duplicated(keep="last")]; s.index = s.index + lag * D; return s.reindex(ix, method="ffill", tolerance=lim * D)
def liq(ix, lag, wk=13):
    r = al("RRPONTSYD"); a = al("WALCL"); n = np.log(a - al("WDTGAL").reindex(a.index) - 1000 * r.reindex(a.index, method="ffill", tolerance=7 * D).fillna(0)); return onto(n - n.shift(wk), ix, lag)
z_ = lambda s, n, m=None: (s - s.rolling(n, min_periods=m or n // 2).mean()) / s.rolling(n, min_periods=m or n // 2).std()
def mvrv(ix, lag, n=730): m = np.log(cm().CapMVRVCur); return onto(-m if n is None else -z_(m, n), ix, lag)
def hash_(ix, lag, a=30, b=60, plain=False):
    h = cm().HashRate; f, s = h.rolling(a).mean(), h.rolling(b).mean()
    if plain: return onto(np.log(f / s), ix, lag)
    lo = (f < s).values; o = np.zeros(len(h)); d, run = 1e9, 0
    for i in range(len(h)): d = 0 if (not lo[i] and run >= 5) else d + 1; run = run + 1 if lo[i] else 0; o[i] = np.exp(-d / 30) if not lo[i] else 0.
    return onto(pd.Series(o, h.index), ix, lag)
def iss(ix, lag, n=365): q = cm().IssTotUSD; return onto(-np.log(q / q.rolling(n, min_periods=n // 2).mean()), ix, lag)
def adr(ix, lag, a=28, b=182, k="AdrActCnt"): q = cm()[k]; return onto(np.log(q.rolling(a).mean() / q.rolling(b).mean()), ix, lag)
def fxr(k): s = pd.read_csv(f"{E1}/fx_{k}.csv", index_col=0, parse_dates=True).c; return s[(s.index < END) & (s > 0)]
def usdt(ix, lag, a=5, b=60, who=("TRY", "BRL")):
    u = pd.read_parquet(f"{E1}/usdt.parquet"); O = {}
    for k in who: t = u[u.s == "USDT" + k].set_index("t").c; p = np.log(t / fxr(k).reindex(t.index, method="ffill", limit=5)).clip(-.15, .15); O[k] = p.rolling(a).mean() - p.shift(a).rolling(b, min_periods=b // 2).mean()
    return onto(pd.DataFrame(O).mean(axis=1), ix, lag, 2)
def gprem():
    g = yh("GBTC").close; u = (g.index + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); p = px6(); b = p.reindex(p.index.union(u)).interpolate("time").reindex(u).values  # 6-hourly prices, straight line between them
    coins = .000896 * np.exp(-.02 * (g.index - pd.Timestamp("2024-01-11")).days / 365.25); return pd.Series(g.values / (coins * b) / .9 - 1, g.index)  # Yahoo cuts all prices by 10% for the July 2024 spin-off; a constant, ranks do not change
def gbtc(ix, lag, n=5, ch=0): p = gprem(); q = p.rolling(n).mean(); return onto(q - q.shift(ch) if ch else q, ix, lag, 5)
LATE = [("2013-10-01", "2013-10-22", "2013-11-04"), ("2018-12-24", "2019-02-26", "2019-03-11"), ("2023-01-31", "2023-03-14", "2023-03-27")]
def oi(ix, m="GCF", wk=52, part=None, extra=0):
    c = pd.read_parquet(f"{E1}/cot.parquet"); c = c[c.m == m]; t = pd.to_datetime(c.report_date_as_yyyy_mm_dd.str[:10]); n = lambda k: pd.Series(pd.to_numeric(c[k], errors="coerce").values, t).sort_index(); f = lambda s: s[~s.index.duplicated(keep="last")].resample("W-TUE").last().ffill(limit=4)
    P = [np.log(f(n("open_interest_all"))).diff(wk), np.log(f(n("traders_tot_all"))).diff(wk), -f((n("conc_net_le_4_tdr_long_all") + n("conc_net_le_4_tdr_short_all")) / 2).diff(wk)]; P = [z_(p.replace([np.inf, -np.inf], np.nan), 156, 52).clip(-3, 3) for p in P]; x = P[part] if part is not None else sum(P) / 3; x = x.dropna(); av = x.index + (6 + extra) * D
    for a, b, d in LATE: av = av.where(~((x.index >= a) & (x.index <= b)), pd.Timestamp(d) + extra * D)
    x = pd.Series(x.values, av); x = x[~x.index.duplicated(keep="last")]; return x.reindex(ix, method="ffill", tolerance=45 * D)
def cur(ix, lag, n=21, euro=True):
    s = lambda k, up: up * np.log(fxr(k)).reindex(pd.date_range("2003-12-01", "2025-06-30", freq="B"), method="ffill", limit=5); a = pd.concat([s("AUD", 1), s("CAD", -1), s("NZD", 1), s("NOK", -1), s("ZAR", -1)], axis=1).diff().clip(-.08, .08).mean(axis=1) - (s("EUR", 1).diff().clip(-.08, .08) if euro else 0); return onto(a.rolling(n).sum(), ix, lag, 5)
F_ = lambda f, **k: (lambda ix, e: f(ix, k["lag"] + e, **{a: b for a, b in k.items() if a != "lag"}))
G_ = lambda **k: (lambda ix, e: oi(ix, extra=e, **k))
CLUE = {  # asset, practice from, exam from, exam to, main, neighbours
 "liqB": ("btc", "2012-01-01", "2021-01-01", "2025-06-30", F_(liq, lag=1), {f"{w} weeks": F_(liq, lag=1, wk=w) for w in (4, 8, 26, 52)}),
 "mvrv": ("btc", "2012-01-01", "2021-01-01", "2025-06-30", F_(mvrv, lag=1), {"1 year": F_(mvrv, lag=1, n=365), "3 years": F_(mvrv, lag=1, n=1095), "plain": F_(mvrv, lag=1, n=None)}),
 "hash": ("btc", "2012-01-01", "2021-01-01", "2025-06-30", F_(hash_, lag=1), {"20/40": F_(hash_, lag=1, a=20, b=40), "45/90": F_(hash_, lag=1, a=45, b=90), "plain ratio": F_(hash_, lag=1, plain=True)}),
 "iss": ("btc", "2012-01-01", "2021-01-01", "2025-06-30", F_(iss, lag=1), {"180": F_(iss, lag=1, n=180), "730": F_(iss, lag=1, n=730)}),
 "adr": ("btc", "2012-01-01", "2021-01-01", "2025-06-30", F_(adr, lag=1), {"14/91": F_(adr, lag=1, a=14, b=91), "28/365": F_(adr, lag=1, b=365), "TxCnt": F_(adr, lag=1, k="TxCnt")}),
 "usdt": ("btc", "2020-03-01", "2023-01-01", "2025-06-30", F_(usdt, lag=0), {"3/30": F_(usdt, lag=0, a=3, b=30), "10/120": F_(usdt, lag=0, a=10, b=120), "TRY": F_(usdt, lag=0, who=("TRY",)), "BRL": F_(usdt, lag=0, who=("BRL",))}),
 "gbtc": ("btc", "2015-06-01", "2019-01-01", "2021-02-28", F_(gbtc, lag=0), {"1 day": F_(gbtc, lag=0, n=1), "21 days": F_(gbtc, lag=0, n=21), "20-day change": F_(gbtc, lag=0, ch=20)}),
 "liqG": ("gold", "2004-01-01", "2014-01-01", "2025-06-30", F_(liq, lag=2), {f"{w} weeks": F_(liq, lag=2, wk=w) for w in (4, 8, 26, 52)}),
 "oi": ("gold", "2001-01-01", "2014-01-01", "2025-06-30", G_(), {"open interest": G_(part=0), "traders": G_(part=1), "concentration": G_(part=2), "26 weeks": G_(wk=26)}),
 "cur": ("gold", "2004-01-01", "2014-01-01", "2025-06-30", F_(cur, lag=1), {**{f"{n} days": F_(cur, lag=1, n=n) for n in (5, 10, 63)}, "euro kept": F_(cur, lag=1, euro=False)})}
CLUE["gbtcR"] = ("btc", "2015-06-01", "2019-01-01", "2024-01-10", lambda ix, e: -gbtc(ix, e), {"1 day": lambda ix, e: -gbtc(ix, e, n=1), "21 days": lambda ix, e: -gbtc(ix, e, n=21), "20-day change": lambda ix, e: -gbtc(ix, e, ch=20)})  # amendment 1
