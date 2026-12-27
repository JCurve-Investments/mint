#!/usr/bin/env python3
"""Independent rebuild of "Best MINT" from written rules only (SPEC.md sections A, B, E, Statistics).

Usage:  python engine.py [cache_folder] [output.json] [gold]
gold = gcf    the written rule: COMEX gold future GC=F from Yahoo (default; stops with an error if Yahoo refuses)
       bills  no gold at all: the gold half sits in T-bills. Tests the Bitcoin half over the full windows.
       paxg   NOT the written rule: gold token PAXG (Coin Metrics), weekdays, readable from 1 October 2020 only
Needs Python 3.9+, pandas, numpy and internet access. Downloads its own public prices once into the
cache folder. Nothing dated 1 July 2025 or later is used (cut on load and asserted).
Simulated returns only; this is not a trading program.
"""
import sys, os, io, json, time, zipfile, urllib.request, urllib.error, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd

CUT = pd.Timestamp("2025-07-01")
START = pd.Timestamp("2015-07-21")
WINDOWS = {"2020-2025": ("2020-01-01", "2025-06-26"), "2015-2025": ("2015-10-01", "2025-06-30")}
BROWSER = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

# ---------------------------------------------------------------- downloads
def fetch(url, ua="python-urllib", tries=6, missing_ok=False):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": ua}), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 and missing_ok:
                return None
            if e.code not in (429, 500, 502, 503, 504) or k == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if k == tries - 1:
                raise
        time.sleep(3 * 2 ** k)

def cut(x):
    x = x[x.index < CUT]
    assert len(x) and x.index.max() < CUT
    return x

def cached(cache, name, make):
    f = os.path.join(cache, name)
    if not os.path.exists(f):
        x = cut(make())
        x.to_csv(f + ".tmp"); os.replace(f + ".tmp", f)
    return cut(pd.read_csv(f, index_col=0, parse_dates=True))

def dl_coinbase(product="BTC-USD", first="2015-07-20"):
    # Unbroken hourly history starts on 20 July 2015. Before that Coinbase returns only 38 scattered hours of 2015.
    starts = pd.date_range(first, CUT, freq="300h")
    def one(s):
        e = min(s + pd.Timedelta(hours=299), CUT - pd.Timedelta(hours=1))
        if e < s: return []
        q = urllib.parse.urlencode({"granularity": 3600, "start": s.isoformat() + "Z", "end": e.isoformat() + "Z"})
        time.sleep(0.4)
        return json.loads(fetch(f"https://api.exchange.coinbase.com/products/{product}/candles?{q}"))
    with ThreadPoolExecutor(3) as ex:
        rows = [r for part in ex.map(one, starts) for r in part]
    d = pd.DataFrame(rows, columns=["t", "low", "high", "open", "close", "volume"])
    d.index = pd.to_datetime(d.t, unit="s"); d.index.name = "open_time"
    return d[["open", "high", "low", "close"]].sort_index().groupby(level=0).first()

def dl_binance(symbol="BTCUSDT", first="2017-08"):
    base = f"https://data.binance.vision/data/spot/monthly/klines/{symbol}/1h/{symbol}-1h-"
    months = [m.strftime("%Y-%m") for m in pd.date_range(first + "-01", "2025-06-01", freq="MS")]
    with ThreadPoolExecutor(4) as ex:
        blobs = list(ex.map(lambda m: fetch(base + m + ".zip", missing_ok=True), months))
    out = []
    for b in blobs:
        if b is None: continue
        z = zipfile.ZipFile(io.BytesIO(b))
        d = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=range(5), names=["t", "open", "high", "low", "close"])
        d = d[pd.to_numeric(d.t, errors="coerce").notna()].astype(float)
        d["t"] = np.where(d.t > 1e14, d.t / 1e6, d.t / 1e3)       # microseconds since 2025
        out.append(d)
    d = pd.concat(out); d.index = pd.to_datetime(d.t.round().astype("int64"), unit="s"); d.index.name = "open_time"
    return d[["open", "high", "low", "close"]].sort_index().groupby(level=0).first()

def dl_gold():
    a, b = (int(pd.Timestamp(x).timestamp()) for x in ("2009-01-01", "2025-07-01"))
    u = f"/v8/finance/chart/GC=F?period1={a}&period2={b}&interval=1d"
    try: raw = fetch("https://query1.finance.yahoo.com" + u, BROWSER)
    except urllib.error.HTTPError: raw = fetch("https://query2.finance.yahoo.com" + u, BROWSER)
    j = json.loads(raw)["chart"]["result"][0]      # only the dated closes are used, never "meta"
    s = pd.DataFrame({"close": j["indicators"]["quote"][0]["close"]},
                     index=pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize())
    s.index.name = "date"
    return s.dropna().groupby(level=0).last()

def dl_paxg():
    j = json.loads(fetch("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=paxg&metrics=PriceUSD&frequency=1d&end_time=2025-06-30&page_size=10000"))["data"]
    s = pd.DataFrame({"close": [float(x["PriceUSD"]) for x in j]}, index=pd.to_datetime([x["time"][:10] for x in j])); s.index.name = "date"
    return s[s.index.dayofweek < 5]

def dl_tbill():
    d = pd.read_csv(io.BytesIO(fetch("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=2009-01-01&coed=2025-06-30", "curl/8")), na_values=".")
    d.index = pd.to_datetime(d.iloc[:, 0]); d.index.name = "date"
    return d[["DTB3"]].dropna()

def dl_funding(symbol="BTCUSDT"):
    out = []
    for m in pd.date_range("2020-01-01", "2025-06-01", freq="MS").strftime("%Y-%m"):
        b = fetch(f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{symbol}/{symbol}-fundingRate-{m}.zip", missing_ok=True)
        if b is None: continue
        z = zipfile.ZipFile(io.BytesIO(b)); out.append(pd.read_csv(z.open(z.namelist()[0])))
    d = pd.concat(out)
    d.index = pd.to_datetime(d.calc_time, unit="ms").dt.round("h"); d.index.name = "time"
    return d[["last_funding_rate"]].groupby(level=0).last()

def load(cache, gold="gcf"):
    os.makedirs(cache, exist_ok=True)
    D = dict(coinbase=cached(cache, "coinbase_btcusd_1h.csv", dl_coinbase),
             binance=cached(cache, "binance_btcusdt_1h.csv", dl_binance),
             tbill=cached(cache, "dtb3.csv", dl_tbill)["DTB3"],
             funding=cached(cache, "binance_btcusdt_funding.csv", dl_funding)["last_funding_rate"])
    if gold == "gcf": D["gold"] = cached(cache, "gold_gcf_daily.csv", dl_gold)["close"]
    elif gold == "paxg":
        D["gold"] = cached(cache, "paxg_daily.csv", dl_paxg)["close"]
        WINDOWS.clear(); WINDOWS["Oct 2020-2025 PAXG"] = ("2020-10-01", "2025-06-26")
    elif gold == "bills":       # a flat gold price: the signal is never on, so the half earns T-bills less 0.25%
        d = pd.bdate_range("2009-01-02", "2025-06-30"); D["gold"] = pd.Series(1.0, index=d)
    else: raise SystemExit("gold must be gcf, bills or paxg")
    return D

# ---------------------------------------------------------------- the rules
BASE = dict(trend=30, halflife=20, target=0.40, cap=0.85, band=0.20, brake=0.85, brake_mult=0.5, fee=0.0008, volfee=0.02,
            cost_x=1.0, ma200=False, ma_len=200, pair=0.75, gfast=50, gslow=200, gtarget=0.12, gfee=0.0032,
            gold_start=START, gold_index="held", gold_cost_vol="decision", bill_yield=False, bill_lag=0, reset_cost="net")

def ewvol(p, halflife):
    """One-day volatility after each price; nan at the first price."""
    r = p[1:] / p[:-1] - 1
    L = 0.5 ** (1 / halflife); out = np.full(len(p), np.nan); v = 0.0
    for i, x in enumerate(r * r):
        v = x if i == 0 else L * v + (1 - L) * x
        out[i + 1] = v
    return np.sqrt(out)

def rolling_mean(p, n):
    return pd.Series(p).rolling(n).mean().to_numpy()

def book(p, signal, vol, target, ann, c, half=None, lag=0):
    """Sizes held after each decision. lag=0: filled at the decision price. lag=1: filled at the next price.
    held[i] is the size owned from price i to price i+1."""
    n = len(p); held = np.zeros(n); decided = 0.0; prev = 0.0; index = top = 1.0; prev_half = False
    with np.errstate(divide="ignore", invalid="ignore"):
        wish0 = np.where(signal, np.minimum(target / (vol * np.sqrt(ann)), 1.0), 0.0)
    wish0 = np.nan_to_num(wish0)
    for i in range(n):
        if i:
            own = held[i - 1] if (lag == 0 or c["gold_index"] == "held") else decided
            index *= 1 + own * (p[i] / p[i - 1] - 1); top = max(top, index)
        w = wish0[i]; h = bool(half[i]) if half is not None else False
        if index < c["brake"] * top: w *= c["brake_mult"]
        if h: w *= 0.5
        w = min(w, c["cap"])
        old = decided
        if abs(w - old) > c["band"] or (w == 0 and old > 0) or (h != prev_half and w > 0): decided = w
        prev_half = h
        held[i] = old if lag else decided        # lag: decision i starts working at price i+1
    return held

def btc_half(hourly, c, start=START, label_shift=0, delay=None):
    """Four books on a 6-hour grid. Returns a frame per 6-hour step: price, average size, return before funding, turnover costs."""
    h = hourly.close.copy(); h.index = h.index + pd.Timedelta(hours=1)    # stamp = moment the hourly candle closes
    if label_shift: h.index = h.index - pd.Timedelta(hours=label_shift)
    full = h.reindex(pd.date_range(h.index[0].ceil("6h"), CUT, freq="h"), method="ffill")
    full = full[full.index <= CUT]
    grid = full[full.index.hour % 6 == 0]
    g0 = grid.index.searchsorted(start); W = np.zeros((len(grid), 4)); V = np.full((len(grid), 4), np.nan); D = np.zeros((len(grid), 4))
    fillgap = np.zeros(len(grid))
    if delay is not None:
        if delay == "open":
            o = hourly.open.reindex(grid.index).to_numpy(); fillgap = np.nan_to_num(o / grid.to_numpy() - 1)
        else:
            fillgap = np.nan_to_num(full.shift(-delay).reindex(grid.index).to_numpy() / grid.to_numpy() - 1)
    for k, hr in enumerate((0, 6, 12, 18)):
        pos = np.flatnonzero(grid.index.hour == hr); p = grid.to_numpy()[pos]
        vol = ewvol(p, c["halflife"])
        T = c["trend"]; sig = np.zeros(len(p), bool); sig[T:] = p[T:] > p[:-T]
        half = None
        if c["ma200"]:
            m = rolling_mean(p, c["ma_len"]); half = np.where(np.isnan(m), False, p < m)
        live = pos >= g0; f = np.flatnonzero(live)[0]
        held = np.zeros(len(p))
        held[f:] = book(p[f:], sig[f:], vol[f:], c["target"], 365, c, None if half is None else half[f:])
        d = np.diff(held, prepend=0.0)
        w = pd.Series(held, index=pos).reindex(range(len(grid))).ffill().fillna(0).to_numpy()
        W[:, k] = w; D[pos, k] = d; V[pos, k] = vol
    P = grid.to_numpy(); step = np.append(P[1:] / P[:-1] - 1, 0.0)
    rate = c["cost_x"] * (c["fee"] + c["volfee"] * np.nan_to_num(V))
    df = pd.DataFrame({"P": P, "w": W.mean(1), "step": step, "turn": np.abs(D).mean(1),
                       "cost": (np.abs(D) * rate).mean(1) + (D * fillgap[:, None]).mean(1),
                       "vol": pd.DataFrame(V).ffill().mean(axis=1).to_numpy()}, index=grid.index)
    keep = (df.index >= start) & (df.index < CUT); df = df[keep].copy()
    df["w0"], df["w1"], df["w2"], df["w3"] = W[keep].T          # size held by each book
    return df

def btc_daily(b, funding, c, account="steps"):
    """Daily return of the Bitcoin half (day d = 00:00 of d to 00:00 of d+1)."""
    if isinstance(funding, str):
        F = pd.Series(0.03 / 365 / 4, index=b.index)
    else:   # real 8-hour payments, charged to the 6-hour step that ends at or contains the payment; 3% before the archive starts
        k = funding.copy(); k.index = (k.index - pd.Timedelta(seconds=1)).floor("6h")
        F = k.groupby(level=0).sum().reindex(b.index).fillna(0.0)
        F[b.index < funding.index[0]] = 0.03 / 365 / 4
    r = b.w * b.step - b.cost - (b.w - c["pair"]) * F - 0.01 / 365 / 4
    day = b.index.normalize()
    if account == "sum": return r.groupby(day).sum()
    return (1 + r).groupby(day).prod() - 1

def bill_daily(tb, days, c):
    y = tb / 100
    if c["bill_yield"]: y = 365 * y / (360 - 91 * y)
    x = y.reindex(pd.date_range(tb.index[0], days[-1])).ffill().shift(c["bill_lag"])
    return (x / 365).reindex(days)

def gold_half(g, tb, days, c):
    cal = g.reindex(pd.date_range(g.index[0], g.index[-1])).ffill()
    sig = (cal.rolling(c["gfast"]).mean() > cal.rolling(c["gslow"]).mean()).reindex(g.index).to_numpy()
    p = g.to_numpy(); vol = ewvol(p, c["halflife"]); f = g.index.searchsorted(pd.Timestamp(c["gold_start"]))
    held = np.zeros(len(p)); held[f:] = book(p[f:], sig[f:], vol[f:], c["gtarget"], 252, c, lag=1)
    d = np.diff(held, prepend=0.0)                     # traded at session j, decided at j-1
    v = np.append(np.nan, vol[:-1]) if c["gold_cost_vol"] == "decision" else vol
    cost = np.abs(d) * c["cost_x"] * (c["gfee"] + c["volfee"] * np.nan_to_num(v))
    r = np.append(0.0, p[1:] / p[:-1] - 1)
    before = np.append(0.0, held[:-1])
    s = pd.DataFrame({"r": r, "ret": before * r, "cost": cost, "vol": vol}, index=g.index).reindex(days)
    own = pd.Series(held, index=g.index).reindex(pd.date_range(g.index[0], days[-1])).ffill().shift(1).reindex(days).fillna(0)
    out = pd.DataFrame({"w": own, "r": s.r.fillna(0), "vol": s.vol.ffill(), "cost": s.cost.fillna(0)}, index=days)
    out["ret"] = out.w * out.r - out.cost + (1 - out.w) * (bill_daily(tb, days, c) - 0.0025 / 365)
    out["trade"] = pd.Series(d, index=g.index).reindex(days).fillna(0)
    return out

def mint(D, venue="coinbase", funding="fixed", extra=False, account="steps", start=START, full=False, label_shift=0, delay=None, **over):
    c = {**BASE, **over}; b = btc_half(D[venue], c, start, label_shift, delay)
    B = btc_daily(b, "fixed" if funding == "fixed" else D["funding"], c, account); days = B.index
    G = gold_half(D["gold"], D["tbill"], days, c); r = 0.5 * B + 0.5 * G.ret
    if extra:
        day = days
        wb = b.w.groupby(b.index.normalize()).last(); vb = b.vol.groupby(b.index.normalize()).last()
        pr = (1 + b.step).groupby(b.index.normalize()).prod() - 1
        db = 0.5 * wb * ((1 + pr) / (1 + r) - 1); dg = 0.5 * G.w * ((1 + G.r) / (1 + r) - 1)
        if c["reset_cost"] == "net":      turn_b = db.abs()
        elif c["reset_cost"] == "legs":   # the hedged pair's coins and contracts are reset too
            turn_b = db.abs() + 2 * (0.5 * c["pair"] * ((1 + pr) / (1 + r) - 1)).abs()
        resets = turn_b * c["cost_x"] * (c["fee"] + c["volfee"] * vb) + dg.abs() * c["cost_x"] * (c["gfee"] + c["volfee"] * G.vol)
        r = r - resets - 0.5 * G.w * 0.004 / 365
    r = r[r.index < CUT]
    return (r, B, G, b) if full else r

# ---------------------------------------------------------------- statistics
def stats(r, bill, window=None):
    if window: r = r[window[0]:window[1]]
    e = np.append(1.0, np.cumprod(1 + r.to_numpy())); x = (r - bill.reindex(r.index)).to_numpy()
    lg = np.log1p(r.to_numpy()); nb = len(lg) // 91; bl = lg[len(lg) - nb * 91:].reshape(nb, 91).sum(1)
    return dict(growth=round(100 * (e[-1] ** (365 / len(r)) - 1), 2), worst_fall=round(100 * (e / np.maximum.accumulate(e) - 1).min(), 2),
                sharpe=round(r.mean() / r.std() * 365 ** .5, 3), sharpe_above_bills=round(x.mean() / x.std() * 365 ** .5, 3),
                growth_error_91d=round(100 * bl.std(ddof=1) / nb ** .5 * 365 / 91, 2) if nb > 1 else None, days=len(r))

def bh5050(D, days, venue="coinbase", reset=True, window=None):
    h = D[venue].close.copy(); h.index += pd.Timedelta(hours=1)
    p = h[h.index <= CUT].reindex(pd.date_range(days[0], CUT), method="ffill"); b = (p.shift(-1) / p - 1).reindex(days).fillna(0)
    c = D["gold"].reindex(pd.date_range(D["gold"].index[0], days[-1])).ffill(); g = (c / c.shift(1) - 1).reindex(days)
    if window: b, g = b[window[0]:window[1]], g[window[0]:window[1]]
    if reset: return 0.5 * b + 0.5 * g
    v = 0.5 * (1 + b).cumprod() + 0.5 * (1 + g).cumprod(); return v / v.shift(1).fillna(1.0) - 1

def table(D):
    out = {}
    for wn, w in WINDOWS.items():
        for venue in ("coinbase", "binance") if w[0] >= "2020" else ("coinbase",):
            st = START if venue == "coinbase" else pd.Timestamp("2017-08-18")
            T = {}
            for fn in ("fixed", "real"):
                for ex in (False, True):
                    tag = f"{'3% funding' if fn == 'fixed' else 'real funding'}, {'with' if ex else 'without'} two left-out costs"
                    a = mint(D, venue, fn, ex, start=st); l = mint(D, venue, fn, ex, start=st, ma200=True)
                    bill = bill_daily(D["tbill"], a.index, BASE)
                    T["Best MINT, " + tag] = stats(a, bill, w); T["200-day rule, " + tag] = stats(l, bill, w)
                    T["60% MINT + 40% T-bills, " + tag] = stats(0.6 * a + 0.4 * bill, bill, w)
            T["Buy and hold 50/50, reset daily"] = stats(bh5050(D, a.index, venue), bill, w)
            T["Buy and hold 50/50, never reset"] = stats(bh5050(D, a.index, venue, False, w), bill)
            out[f"{wn} {venue}"] = T
    return out

if __name__ == "__main__":
    cache = sys.argv[1] if len(sys.argv) > 1 else "./cache"
    D = load(cache, sys.argv[3] if len(sys.argv) > 3 else "gcf"); res = table(D)
    json.dump(res, open(sys.argv[2] if len(sys.argv) > 2 else "outputs.json", "w"), indent=1)
    for k, t in res.items():
        print(k)
        for n, s in t.items(): print(f"  {n:58s} growth {s['growth']:6.2f}  fall {s['worst_fall']:7.2f}  Sharpe {s['sharpe']:.2f} / {s['sharpe_above_bills']:.2f}")
