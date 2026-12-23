"""BOTTLENECK-1 shared data. Everything is cut to before 2025-07-01 while it is read."""
import csv, gzip, os, sys, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "eight"))
import lib
from lib import *
sys.path.insert(0, os.path.join(HERE, "..", "recovery") if "recovery" not in HERE else HERE); HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(os.path.join(HERE, "..", "recovery")); STORE = os.environ["ENGINE_ROOT"] + "/research/timemachine/data/store"
def save(n, r): json.dump(r, open(f"{HERE}/out/{n}.json", "w"), indent=1, default=lambda o: round(float(o), 5)); print("##", n, json.dumps(r, default=lambda o: round(float(o), 4)), flush=True)
def yh(s): a = pd.read_csv(f"{RAW}/b1/{s}.csv", index_col=0, parse_dates=True); a = a[~a.index.duplicated(keep="last")]; assert a.index.max() < END; return a
def store(name, field):
    """Values by the time they were available; rows from July 2025 on are dropped line by line."""
    t, v = [], []
    with gzip.open(f"{STORE}/{name}.csv.gz", "rt") as f:
        for r in csv.DictReader(f):
            if max(r["t"], r["available_at"]) >= "2025-07-01": continue
            if r[field] not in ("", "None"): t.append(r["available_at"][:19]); v.append(float(r[field]))
    s = pd.Series(v, pd.to_datetime(t)); return s[~s.index.duplicated(keep="last")].sort_index()
def rho(x, y):
    k = np.isfinite(x) & np.isfinite(y); return float(st.spearmanr(np.asarray(x)[k], np.asarray(y)[k])[0]), int(k.sum())
def btc_day():
    """Bitcoin at 00:00 UTC."""
    c = kl("spot").c; return c[c.index.hour == 0].dropna()
def beta_resid(y, x, n=250):
    """Part of y not explained by x, slope from the previous n days only."""
    c = y.rolling(n, min_periods=120).cov(x).shift(1); v = x.rolling(n, min_periods=120).var().shift(1); return y - c / v * x
def miners():
    """Mean unexplained daily return of the US Bitcoin stocks known that day: MARA, RIOT, MSTR, COIN against Bitcoin over the same 16:00-to-16:00 New York hours. Index: New York date."""
    c = np.log(kl("spot").c.ffill()); O = {}
    for s in ("MARA", "RIOT", "MSTR", "COIN"):
        a = yh(s); r = np.log(a.adj).diff(); u = (a.index + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None); b = pd.Series(c.reindex(u).values, a.index).diff(); r = r.where(r.index >= ("2020-09-01" if s == "MSTR" else "2017-12-01")); e = beta_resid(r, b); O[s] = e / e.rolling(250, min_periods=60).std().shift(1)
    return pd.DataFrame(O).clip(-4, 4)
def trend_book(b):
    """What trend funds would hold: mean of four trend signals (1, 3, 6, 12 months) over volatility. Returns today's holding and the holding in 5 days if the price stands still."""
    l = np.log(b); r = l.diff(); v = np.sqrt((r ** 2).ewm(halflife=20, min_periods=60).mean()); m = lambda k, h: np.tanh((l - l.shift(k - h)) / (v * k ** .5)); K = (21, 63, 126, 252); dec = .5 ** (5 / 20)
    a = sum(m(k, 0) for k in K) / 4 / v; z = sum(m(k, 5) for k in K) / 4 / v; return a * v.rolling(250, min_periods=120).median(), z * v.rolling(250, min_periods=120).median()
