"""FWD-PIC (FWD_PIC_PREREG.md): weekly paper record of the chart-picture reader. usage: reader.py run | status. Needs numpy only."""
import csv, datetime as dt, hashlib, json, os, sys, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); LOG = f"{HERE}/log"; UTC = dt.timezone.utc; START = dt.date(2026, 12, 23)
COLS = "week market kind score vol close quote quote_time logged late rules previous_hash".split()
RULES = hashlib.sha256(b"".join(open(f"{HERE}/{f}", "rb").read() for f in ("reader.py", "evaluate.py", "FWD_PIC_PREREG.md", "markets.csv", "weights.npz"))).hexdigest()[:16]
def markets(): return [(r["market"], r["kind"]) for r in csv.DictReader(open(f"{HERE}/markets.csv"))]

def get(url):
    for k in range(5):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read())
        except urllib.error.HTTPError as e:
            err = e
            if e.code == 404: break
        except Exception as e: err = e
        time.sleep(2 ** k)
    raise RuntimeError(str(err))
def fetch(symbol, start):
    """Daily bars since start. Returns the header and columns t (bar's opening time), day, o, h, l, c, v, adj."""
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}?period1={int(start.timestamp())}&period2={int(time.time()) + 86400}&interval=1d")["chart"]["result"][0]
    q, m = r["indicators"]["quote"][0], r["meta"]; z = ZoneInfo(m["exchangeTimezoneName"]); adj = (r["indicators"].get("adjclose") or [{}])[0].get("adjclose") or q["close"]; B = {}
    for t, *x in zip(r["timestamp"], q["open"], q["high"], q["low"], q["close"], q["volume"], adj):
        d = dt.datetime.fromtimestamp(t, z).date(); x = [np.nan if y is None else float(y) for y in x]
        if x[3] != x[3] and d == dt.datetime.fromtimestamp(m["regularMarketTime"], z).date(): x[3] = x[5] = float(m["regularMarketPrice"])   # Yahoo leaves the newest close empty for some hours; the header holds it
        if x[3] > 0 and x[5] > 0 and d not in B: B[d] = [t, d] + x
    return m, [B[d] for d in sorted(B)]

def prepare(o, h, l, c, v, adj):
    """The study's cleaning (panel.py, picture.py): log closes, highs, lows, volume and the 30-day-half-life volatility of the last bar. None if the series is unusable."""
    f = adj / c; h, l, c = h * f, l * f, c * f; turn = v * c
    r = np.r_[np.nan, np.diff(np.log(c))]; s = np.full(len(r), np.nan)
    for i in range(1, len(r)):
        w = r[max(0, i - 60):i]; w = w[np.isfinite(w)]
        if len(w) >= 20: s[i] = w.std(ddof=1)
    nx = np.r_[r[1:], np.nan]
    with np.errstate(invalid="ignore"): bad = (np.abs(r) > 8 * s) & (nx * r < 0) & (np.abs(nx) > .5 * np.abs(r)) & (np.abs(r) > .05)
    h, l, c, turn = (x[~bad] for x in (h, l, c, turn))
    if len(c) < 120: return None
    lc = np.log(c); r = np.diff(lc)
    if (np.abs(r) < 1e-9).mean() > .2: return None
    with np.errstate(invalid="ignore", divide="ignore"): hi, lo = np.fmax(np.log(np.maximum(h, 1e-12)), lc), np.fmin(np.log(np.maximum(l, 1e-12)), lc)
    far = ~(hi - lo < .5); hi, lo = np.where(far, lc, hi), np.where(far, lc, lo); w = .5 ** (np.arange(len(r))[::-1] / 30)
    return lc.astype("f4"), hi.astype("f4"), lo.astype("f4"), np.log1p(np.nan_to_num(turn)).astype("f4"), max(float((w * r ** 2).sum() / w.sum()) ** .5, 1e-5)
def paint(c, h, l, v):
    """Last 60 bars as a 50 x 60 picture, exactly as in training."""
    c, h, l, v = (x[-60:].astype(float) for x in (c, h, l, v)); out = np.zeros((50, 60), np.uint8); lo, hi = min(1e9, l.min()), max(-1e9, h.max()); s = 39 / max(hi - lo, 1e-9); a, b = v.min(), max(0., v.max())
    for j in range(60):
        out[int((l[j] - lo) * s):int((h[j] - lo) * s) + 1, j] = 110; out[int((c[j] - lo) * s), j] = 255
        if b > a: out[40:41 + int(9 * (v[j] - a) / (b - a)), j] = 180
    return out
def conv(x, w, b, s):
    """2-d convolution with 'SAME' padding, then leaky ReLU. x: n, height, width, channels."""
    k = w.shape[:2]; p = []
    for i in (0, 1): n = x.shape[i + 1]; t = max((-(-n // s[i]) - 1) * s[i] + k[i] - n, 0); p.append((t // 2, t - t // 2))
    x = np.pad(x, ((0, 0), *p, (0, 0))); q = np.lib.stride_tricks.sliding_window_view(x, k, axis=(1, 2))[:, ::s[0], ::s[1]]; y = np.einsum("nhwcij,ijco->nhwo", q, w, optimize=True) + b; return np.where(y > 0, y, .01 * y)
def score(pics):
    """Average output of the two frozen nets."""
    W = np.load(f"{HERE}/weights.npz"); out = 0.
    for n in "01":
        x = np.asarray(pics, np.float32)[..., None] / 255
        for a, s in (("a", (2, 2)), ("b", (3, 2)), ("c", (2, 2))): x = conv(x, W[f"{n}_{a}"], W[f"{n}_b{a}"], s)
        x = x.reshape(len(x), -1)[:, :1024] @ W[f"{n}_d"] + W[f"{n}_bd"]; x = np.where(x > 0, x, .01 * x); out = out + (x @ W[f"{n}_e"] + W[f"{n}_be"])[:, 0] / 2
    return out

def files(): return sorted(f for f in os.listdir(LOG) if f.endswith(".csv"))
def rows(f): return list(csv.DictReader(open(f"{LOG}/{f}")))
def run():
    now = dt.datetime.now(UTC); week = now.date() - dt.timedelta(days=1)
    if week.weekday() != 2 or week < START or (now.hour, now.minute) >= (14, 30): print("Nothing recorded: decisions are made on Thursdays before 14:30 UTC."); return
    f = f"{week}.csv"; os.makedirs(LOG, exist_ok=True); have = {r["market"] for r in rows(f)} if f in files() else set(); todo = [x for x in markets() if x[0] not in have]; start = now - dt.timedelta(days=230)
    def one(x):
        try:
            m, b = fetch(x[0], start); b = [y for y in b if y[1] <= week]
            if not b or b[-1][1] != week: return x[0], "no bar for this Wednesday"
            p = prepare(*(np.array([y[k] for y in b]) for k in range(2, 8)))
            return (x[0], "series unusable") if p is None else (x, paint(*p[:4]), p[4], b[-1][5], m["regularMarketPrice"], m["regularMarketTime"])
        except Exception as e: return x[0], str(e)[:60]
    with ThreadPoolExecutor(8) as ex: L = list(ex.map(one, todo))
    good, bad = [x for x in L if len(x) > 2], [x for x in L if len(x) == 2]
    if good:
        s = score([g[1] for g in good]); old = [x for x in files() if x < f]; h = hashlib.sha256(open(f"{LOG}/{old[-1]}", "rb").read()).hexdigest()[:16] if old else "start"; now = dt.datetime.now(UTC); late = int((now.hour, now.minute) >= (14, 30)); new = not os.path.exists(f"{LOG}/{f}")
        with open(f"{LOG}/{f}", "a", newline="") as o:
            w = csv.writer(o)
            if new: w.writerow(COLS)
            for (x, _, vol, c, q, qt), y in zip(good, s): w.writerow([week, *x, f"{y:.6f}", f"{vol:.6f}", c, q, qt, f"{now:%Y-%m-%dT%H:%M:%SZ}", late, RULES, h])
    print(f"week {week}: {len(good)} new rows, {len(have) + len(good)} of {len(markets())} markets recorded"); why = {}
    for a, b in bad: why.setdefault(b, []).append(a)
    for b, a in why.items(): print(f"  skipped {len(a)}, {b}: {' '.join(a[:12])}{' ...' if len(a) > 12 else ''}")
def intact():
    """True if every row carries today's rules hash and every week's file still matches the hash written the week after."""
    F = files(); R = [rows(f) for f in F]; ok = {r["rules"] for x in R for r in x} <= {RULES}; print("rules unchanged" if ok else "RULES CHANGED")
    for a, x in zip(F, R[1:]):
        if any(r["previous_hash"] != hashlib.sha256(open(f"{LOG}/{a}", "rb").read()).hexdigest()[:16] for r in x): print("RECORDS ALTERED:", a); ok = False
    return ok
def status(): F = files(); print(len(F), "weeks,", [len(rows(f)) for f in F[-4:]], "markets in the last ones"); intact()
if __name__ == "__main__": dict(run=run, status=status)[sys.argv[1]]()
