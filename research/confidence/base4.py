"""CONF-1 shared parts: news inputs, simulators, tests. Only data before 2025-07-01."""
import os, sys, re
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "three"))
import base3
from base3 import *
HERE = os.path.dirname(os.path.abspath(__file__)); C1 = f"{RAW}/c1"; LAG2 = pd.Timedelta(hours=2)
def save(n, r): json.dump(r, open(f"{HERE}/out/{n}.json", "w"), indent=1, default=lambda o: round(float(o), 5)); print("##", n, json.dumps(r, default=lambda o: round(float(o), 4)), flush=True)
def zz(s, n=90, m=45): b = s.shift(1).rolling(n, min_periods=m); return ((s - b.mean()) / b.std()).clip(-3, 3)
def zt(s, days=90, m=30):
    """Like zz, but the past is counted in days, not rows."""
    b = s.shift(1).rolling(f"{days}D", min_periods=m); return ((s - b.mean()) / b.std()).clip(-3, 3)
COMMON = frozenset("bitcoin crypto cryptocurrency price prices market markets blockchain ethereum token tokens digital after with from this that will says over into more than have what amid here their about your coin coins week today first million billion trading exchange could would news".split())
def gd(name):
    r = json.load(open(f"{C1}/g_{name}.json"))["rows"]; s = pd.Series({pd.Timestamp(a): float(b) for a, b in r}); return s[~s.index.duplicated()].asfreq("D")[:"2025-06-14"].ffill(limit=3)
def gdelt(asset):
    """Index = UTC day the news belongs to. tone: 3-day mean against its past 90 days; vol: log volume the same way."""
    f = lambda n: zz(np.log1p(gd(n).rolling(3).mean())); return pd.DataFrame(dict(tone=zz(gd(f"{asset}_timelinetone").rolling(3).mean()), news=f(f"{asset}_timelinevol"), cb=f("cb_timelinevol"), war=f("geo_timelinevol"), infl=f("infl_timelinevol")))
# ---------------------------------------------------------- headlines
GOOD = re.compile(r"\b(approv\w+|greenlight\w*|adopts?|adoption|legal tender|buys?|bought|purchas\w+|acquir\w+|invests?|investment|inflows?|launch\w*|accept\w*|partner\w*|integrat\w+|rate cuts?|cuts? rates?|stimulus|easing|dovish|halving|wins?|raises?|fund(?:s|ing)?|strong demand|safe.haven|tensions?|war|crisis|weak(?:er)? dollar|dollar (?:falls?|drops?|slips?|weak\w*)|central banks? (?:buy|add)\w*|imports? (?:rise|jump|surge)\w*|demand (?:rises?|jumps?|surges?|picks? up))\b", re.I)
BAD = re.compile(r"\b(hack\w*|exploit\w*|stolen|ban(?:s|ned)?|crackdown|sues?|lawsuit|charg(?:es|ed)|fraud|bankrupt\w*|collapse\w*|outflows?|liquidat\w+|crash\w*|plung\w+|tumbl\w+|rate hikes?|hawkish|sell.?off|investigat\w+|probe|arrest\w*|reject\w*|delay\w*|weak demand|strong(?:er)? dollar|dollar (?:rises?|gains?|firms?|strength\w*)|imports? (?:fall|drop)\w*|duty|tax)\b", re.I)
TALK = re.compile(r"\b(price analysis|prediction|predicts?|forecast\w*|could|may|might|will|analysts?|why|how|top|here.?s|technical|resistance|support|outlook|opinion|should)\b", re.I)
BT = re.compile(r"\b(bitcoins?|btc|crypto\w*|digital assets?|stablecoins?|tether|usdt|etfs?|sec|fed|federal reserve|powell|inflation|cpi|rate (?:cut|hike)s?|microstrategy|saylor|blackrock|grayscale|coinbase|binance|ftx|miners?|halving|treasury|china|trump|biden)\b", re.I)
UNSURE = re.compile(r"\b(uncertain\w*|volatil\w*|fears?|panic|risks?|warn\w*|turmoil|crisis|investigat\w+|probe|liquidat\w+|crash\w*|plung\w+|emergency|halt\w*|war|default)\b", re.I)
def heads():
    """All held pages, one row a title, only times inside unbroken page runs. Returns titles and covered intervals."""
    a = pd.read_parquet("/mnt/project-files/news_test/news_cd.parquet")[["t", "title", "source", "page"]]; L = [a.assign(t=pd.to_datetime(a.t, utc=True).dt.tz_localize(None))]
    for f in glob.glob(f"{RAW}/news/cd/*.json"):
        r = json.load(open(f)); x = pd.DataFrame(r, columns=["t", "title", "source"]); x["t"] = [pd.to_datetime(v, utc=True) if not str(v).replace(".", "").isdigit() else pd.to_datetime(float(v), unit="s", utc=True) for v in x.t]; x["t"] = pd.to_datetime(x.t, utc=True).dt.tz_localize(None); L.append(x.assign(page=int(os.path.basename(f)[:-5])))
    a = pd.concat(L).dropna(subset=["t", "title"]).drop_duplicates(["t", "title", "source"]).sort_values("t"); g = a.groupby("page").t.agg(["min", "max"]).sort_index(); p = g.index.values; run = np.r_[0, np.cumsum(np.diff(p) > 1)]; C = [(g["min"].values[run == k].min(), g["max"].values[run == k].max()) for k in range(run[-1] + 1)]; return a.reset_index(drop=True), C, len(p)
W4 = lambda s: frozenset(w for w in re.findall(r"[a-z]{4,}", s.lower()) if w not in COMMON)
# ---------------------------------------------------------- tests
def clean_rank(y, X):
    """Ranks of y with the part explained by ranks of X (and squares) removed."""
    k = np.isfinite(y) & np.isfinite(X).all(axis=1); R = lambda v: (st.rankdata(v) / len(v) - .5); o = np.full(len(y), np.nan); Q = np.column_stack([R(X[k][:, j]) for j in range(X.shape[1])]); Q = np.c_[np.ones(k.sum()), Q, Q ** 2]; r = R(y[k]); o[k] = r - Q @ np.linalg.lstsq(Q, r, rcond=None)[0]; return o
def link(x, y, L=60, B=4000, sign=1):
    """Correlation of two cleaned series, blocks of L rows resampled."""
    k = np.isfinite(x) & np.isfinite(y); a, b = x[k], y[k]; n = len(a)
    if n < 3 * L: return dict(n=n)
    a, b = (a - a.mean()) / a.std(), (b - b.mean()) / b.std(); M = np.c_[a, b, a * a, b * b, a * b]; C = np.r_[np.zeros((1, 5)), np.cumsum(M, 0)]; i = np.random.default_rng(98).integers(0, n - L + 1, (B, n // L)); S = (C[i + L] - C[i]).sum(1) / (n // L * L); r = (S[:, 4] - S[:, 0] * S[:, 1]) / np.sqrt((S[:, 2] - S[:, 0] ** 2) * (S[:, 3] - S[:, 1] ** 2)); v = float((a * b).mean()); return dict(n=n, link=v, se=float(r.std()), p=float((sign * (r - r.mean()) >= sign * v).mean()))
# ---------------------------------------------------------- simulators
FULL6 = px6
def sim_book(q, m, fixed=None, late=0, cost=1., full=None):
    """Bitcoin book deciding at the times of q. m: size multiplier by decision (array). fixed: constant size instead of volatility sizing. Trades on a gap above 0.2, on entry or exit, or when m changes."""
    x = q.values; r = np.r_[np.nan, x[1:] / x[:-1] - 1]; v = pd.Series(r ** 2).ewm(alpha=1 - F.LAM, min_periods=30).mean().values ** .5; on = on_signal(q); held, eq, pk, pm = 0., 1., 1., 1.; H, C = np.zeros(len(x)), np.zeros(len(x)); was = False
    for i in range(len(x)):
        if i: eq *= 1 + held * r[i]; pk = max(pk, eq)
        s = min(.4 / (v[i] * ann), 1.) if np.isfinite(v[i]) else 0.; s = s if fixed is None else fixed[i]; w = min(on[i] * s * m[i] * (.5 if eq < .85 * pk else 1.), CAP)
        if abs(w - held) > .2 or on[i] != was or (on[i] and m[i] != pm): C[i] = abs(w - held) * (.0008 + .02 * np.nan_to_num(v[i], nan=.04)) * cost; held = w
        was, pm = on[i], m[i]; H[i] = held
    k = q.index + pd.Timedelta(hours=late); h = pd.Series(H, k).reindex(full.index).ffill().shift(1).fillna(0); c = pd.Series(C, k).reindex(full.index).fillna(0); return day(h * full.pct_change().fillna(0) - c - h * .03 / 1460), pd.Series(H, q.index)
def btc_books(p, mult=None, fixed=None, late=0, cost=1.):
    """mult(h, q) -> array; average of the four books by day."""
    O, S = {}, {}
    for h in HOURS: q = p[p.index.hour == h]; m = np.ones(len(q)) if mult is None else np.asarray(mult(h, q), float); fx = None if fixed is None else fixed(h, q); O[h], S[h] = sim_book(q, m, fx, late, cost, p)
    return pd.DataFrame(O).mean(axis=1), S
def gold_px(): return yh("GLD").adj
def gold_on(g): c = g.reindex(pd.date_range(g.index[0], g.index[-1])).ffill(); return (c.rolling(50).mean() > c.rolling(200).mean()).reindex(g.index).values
def gold_book(g, m, fixed=None, cost=1.):
    """Decided after a session's close, filled at the next close. Session returns."""
    x = g.values; r = np.r_[np.nan, x[1:] / x[:-1] - 1]; v = pd.Series(r ** 2).ewm(alpha=1 - F.LAM, min_periods=30).mean().values ** .5; on = gold_on(g); held, eq, pk, pm = 0., 1., 1., 1.; prev = 0.; H, C = np.zeros(len(x)), np.zeros(len(x)); was = False
    for i in range(len(x)):
        if i: eq *= 1 + prev * r[i]; pk = max(pk, eq)
        s = min(.12 / (v[i] * 252 ** .5), 1.) if np.isfinite(v[i]) else 0.; s = s if fixed is None else fixed[i]; w = min(on[i] * s * m[i] * (.5 if eq < .85 * pk else 1.), CAP); prev = held
        if abs(w - held) > .2 or on[i] != was or (on[i] and m[i] != pm): C[i] = abs(w - held) * (.0012 + .02 * np.nan_to_num(v[i], nan=.01)) * cost; held = w
        was, pm = on[i], m[i]; H[i] = held
    H = pd.Series(H, g.index); R = pd.Series(np.nan_to_num(r), g.index); return H.shift(2).fillna(0) * R - pd.Series(C, g.index).shift(1).fillna(0), H
def cmp_(a, b, start, a2=None, b2=None):
    """b against a at a's risk."""
    a, b = a[start:END - D], b[start:END - D]; r = gain_stats(a, b, a.index, None if a2 is None else (a2[start:END - D], b2[start:END - D])); return {k: r[k] for k in ("gain", "se", "p", "halves", "years_better", "per_year", "sharpe", "worst_fall") if k in r} | ({"gain_double_cost": r["gain_double_cost"]} if a2 is not None else {})
