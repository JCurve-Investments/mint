"""Rebuild of the crypto funding reserve and the regulated futures reserve from the written rules only.
Use:  python3 reserves.py CACHE_FOLDER OUTPUT.json    (downloads its own free public data; needs curl, pandas, numpy)
Nothing dated 1 July 2025 or later is kept. Every choice the written rule leaves open is a named option in BASE_C / BASE_R."""
import io, json, os, sys, time, zipfile, subprocess
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, numpy as np
CUT = pd.Timestamp("2025-07-01", tz="UTC")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
BV = "https://data.binance.vision/data"

def fetch(url, path, ua=None, ok404=False):
    if os.path.exists(path): return open(path, "rb").read()
    for k in range(5):
        cmd = ["curl", "-sS", "-m", "60", "-w", "%{http_code}", "-o", path + ".tmp", url] + (["-A", ua] if ua else [])
        r = subprocess.run(cmd, capture_output=True, text=True)
        code = r.stdout.strip()[-3:]
        if code == "200":
            os.replace(path + ".tmp", path); return open(path, "rb").read()
        if code == "404" and ok404: return None
        time.sleep(3 * (k + 1))
    raise SystemExit(f"download failed {code} {url} {r.stderr[:200]}")

def _binance(cache, kind, sym, freq):
    months = [str(m) for m in pd.period_range("2019-12" if kind == "spot" else "2020-01", "2025-06", freq="M")]
    def one(m):
        if kind == "spot": u = f"{BV}/spot/monthly/klines/{sym}/{freq}/{sym}-{freq}-{m}.zip"
        elif kind == "mark": u = f"{BV}/futures/um/monthly/markPriceKlines/{sym}/{freq}/{sym}-{freq}-{m}.zip"
        elif kind == "perp": u = f"{BV}/futures/um/monthly/klines/{sym}/{freq}/{sym}-{freq}-{m}.zip"
        else: u = f"{BV}/futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{m}.zip"
        raw = fetch(u, os.path.join(cache, f"{kind}_{u.split('/')[-1]}"))
        z = zipfile.ZipFile(io.BytesIO(raw)); return z.read(z.namelist()[0])
    with ThreadPoolExecutor(6) as ex: raws = list(ex.map(one, months))
    out = []
    for r in raws:
        d = pd.read_csv(io.BytesIO(r), header=None, dtype=str)
        if not d.iloc[0, 0].isdigit(): d = d.iloc[1:]
        out.append(d.astype(float))
    d = pd.concat(out)
    t = d[0].where(d[0] < 1e14, d[0] / 1000)          # 2025 spot files are in microseconds
    d.index = pd.to_datetime(t.astype("int64"), unit="ms", utc=True)
    d = d[d.index < CUT].sort_index(); d = d[~d.index.duplicated()]
    if kind == "fund": return d[2].rename("rate")
    d = d[[1, 2, 3, 4]]; d.columns = ["open", "high", "low", "close"]; return d

def binance(cache, kind, sym, freq="1d"):
    p = os.path.join(cache, f"parsed_{kind}_{sym}_{freq}.pkl")
    if os.path.exists(p): return pd.read_pickle(p)
    d = _binance(cache, kind, sym, freq); d.to_pickle(p); return d

def tbill(cache):
    raw = fetch("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=2017-01-01&coed=2025-06-30", os.path.join(cache, "dtb3.csv"))
    d = pd.read_csv(io.BytesIO(raw)); s = pd.to_numeric(d.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(d.iloc[:, 0]).dt.tz_localize("UTC"); s = s[s.index < CUT].dropna(); return s / 100

def yahoo_btcf(cache):
    raw = fetch("https://query1.finance.yahoo.com/v8/finance/chart/BTC=F?period1=1512691200&period2=1751327999&interval=1d", os.path.join(cache, "btcf.json"), ua=UA)
    j = json.loads(raw)["chart"]["result"][0]
    d = pd.DataFrame(j["indicators"]["quote"][0])[["open", "high", "low", "close", "volume"]]
    d.index = pd.to_datetime(j["timestamp"], unit="s", utc=True).tz_convert("America/New_York").normalize().tz_localize(None)
    d = d.dropna(subset=["close"]); d = d[~d.index.duplicated()]; assert d.index.max() < pd.Timestamp("2025-07-01"); return d

def coinbase_hourly(cache):
    p = os.path.join(cache, "coinbase_1h.pkl")
    if os.path.exists(p): return pd.read_pickle(p)
    st = pd.date_range("2017-12-01", "2025-06-30 23:00", freq="300h", tz="UTC")
    def one(s):
        e = min(s + pd.Timedelta("299h"), pd.Timestamp("2025-06-30 23:00", tz="UTC"))
        u = f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=3600&start={s:%Y-%m-%dT%H:%M:%SZ}&end={e:%Y-%m-%dT%H:%M:%SZ}"
        return json.loads(fetch(u, os.path.join(cache, f"cb_{s:%Y%m%d%H}.json"), ua="python-client"))
    with ThreadPoolExecutor(3) as ex: rows = [r for x in ex.map(one, st) for r in x]
    d = pd.DataFrame(rows, columns=["t", "low", "high", "open", "close", "vol"])
    d.index = pd.to_datetime(d.t, unit="s", utc=True); d = d[~d.index.duplicated()].sort_index()
    d = d[d.index < CUT]; d.to_pickle(p); return d

# ---------------------------------------------------------------- rules
BASE_C = dict(cost=0.0015, drift=0.25, open_=0.10, coinshare=0.75, bill_lag=1, margin_bills=False, sleeves="separate",
              fund_day="calendar", cost_legs=1, drift_def="coin", entry_bill=True, rate_compound=False, lag=0, signal="rule")
BASE_R = dict(cost=0.0015, roll=0.0005, coin_fee=0.0025, open_=0.10, coinshare=0.50, bill_lag=1, expiry_gap="skip",
              roll_pnl="converge", lag=1, resize_at_roll=True, resize_cost=True, warm=5, signal="rule", margin_floor=0.5, median=5,
              coin_clock="16NY", margin_yield=1.0, weekend_carry=False)

def bills_daily(bill, days, lag):
    """T-bill yearly rate usable on each calendar day: last value dated at least `lag` days earlier."""
    b = bill.copy(); b.index = b.index + pd.Timedelta(days=lag)
    return b.reindex(b.index.union(days)).ffill().reindex(days)

def hysteresis(rate, bill, open_, entry_bill=True):
    on, out = False, np.zeros(len(rate), bool)
    for i, (r, b) in enumerate(zip(rate, bill)):
        if not np.isnan(r):
            if not on and r > open_ and (r > b or not entry_bill): on = True
            elif on and r < b: on = False
        out[i] = on
    return out

def funding_signal(fund, days, o):
    if o["fund_day"] == "next": fund = fund.copy(); fund.index = fund.index - pd.Timedelta("1h")   # 00:00 payment credited to the day before
    daily = fund.groupby(fund.index.floor("D")).sum().reindex(days).fillna(0.0)
    s7 = daily.rolling(7).sum().shift(1 + o["lag"])                                               # days d-7..d-1, known at 00:00 of d
    return daily, (1 + s7 / 7) ** 365 - 1 if o["rate_compound"] else s7 * 365 / 7

def crypto_pair(spot, perp, fund, bill, o, on=None):
    """One coin. Returns the frame of daily returns, each day from 00:00 to 24:00."""
    days = perp.index; b = bills_daily(bill, days, o["bill_lag"]).values
    fd, rate = funding_signal(fund, days, o)
    if on is None: on = np.ones(len(days), bool) if o["signal"] == "always" else hysteresis(rate.values, b, o["open_"], o["entry_bill"])
    s0 = spot.close.shift(1).reindex(days).values; s1 = spot.close.reindex(days).values
    p1 = perp.close.values; p0 = np.r_[perp.open.values[0], p1[:-1]]; f = fd.values
    E, q, held = 1.0, 0.0, False; ret = np.zeros(len(days)); tr = np.zeros(len(days), int); c = o["cost"] * o["cost_legs"]; cs = o["coinshare"]; mshare = np.full(len(days), np.nan); wt = np.zeros(len(days))
    for i in range(len(days)):
        E0 = E
        if on[i] and not held: q = cs * E / s0[i]; E -= c * q * s0[i]; held = True; tr[i] = 1
        elif not on[i] and held: E -= c * q * s0[i]; q = 0.0; held = False; tr[i] = -1
        elif held:
            w = q * s0[i] / E; x = abs(w / cs - 1) if o["drift_def"] == "coin" else abs((1 - w) / (1 - cs) - 1) if o["drift_def"] == "margin" else abs(w - cs)
            if x > o["drift"]: qn = cs * E / s0[i]; E -= c * abs(qn - q) * s0[i]; q = qn; tr[i] = 2
        if held:
            m = max(E - q * s0[i], 0); mshare[i] = m / (q * p0[i]); wt[i] = q * s0[i] / E
            E += q * (s1[i] - s0[i]) - q * (p1[i] - p0[i]) + q * p0[i] * f[i]
            if o["margin_bills"]: E += m * b[i] / 365
        else: E *= 1 + b[i] / 365
        ret[i] = E / E0 - 1
    return pd.DataFrame(dict(ret=ret, on=on, trade=tr, rate=rate.values, bill=b / 365, f=f, mshare=mshare, w=wt), index=days)

def crypto(D, **kw):
    o = {**BASE_C, **kw}; P = {c: crypto_pair(D[c, "spot"], D[c, "perp"], D[c, "fund"], D["bill"], o) for c in ("BTCUSDT", "ETHUSDT")}
    r = pd.DataFrame({c: P[c].ret for c in P})
    tot = r.mean(axis=1) if o["sleeves"] == "daily" else (1 + r).cumprod().mean(axis=1).pipe(lambda e: e / e.shift(1).fillna(1.0) - 1)
    x = P["BTCUSDT"]; return pd.DataFrame(dict(ret=tot, bill=x.bill, on=sum(P[c].on for c in P) / 2, days=1.0)), P

def last_friday(per):
    e = per.to_timestamp(how="end").normalize(); return e - pd.Timedelta(days=(e.dayofweek - 4) % 7)

def futures_frame(y, cb, clock="16NY"):
    d = y[["open", "high", "low", "close"]].copy()
    hr = {"16NY": 15, "17NY": 16}[clock]                      # hourly candle that ends at the wanted hour
    t = (d.index + pd.Timedelta(hours=hr)).tz_localize("America/New_York").tz_convert("UTC")
    d["s"] = cb.close.reindex(cb.index.union(t)).ffill().reindex(t).values
    exp = []
    for x in d.index:
        p = x.to_period("M"); f = last_friday(p); exp.append(f if x <= f else last_friday(p + 1))
    d["exp"] = exp; d["dte"] = (d.exp - d.index).dt.days
    d["last"] = d.exp != d.exp.shift(-1); d.loc[d.index[-1], "last"] = False   # last session of a contract (holiday safe)
    return d

def regulated(D, on=None, **kw):
    """Session t to session t+1, at the 16:00 New York close."""
    o = {**BASE_R, **kw}; d = futures_frame(D["btcf"], D["cb"], o["coin_clock"]) if "fut" not in D else D["fut"]
    n = len(d); F, S = d.close.values, d.s.values; b = bills_daily(D["bill"], d.index.tz_localize("UTC"), o["bill_lag"]).values
    dte = d.dte.values.astype(float); last = d["last"].values
    gap = (F / S - 1) * 365 / np.where(dte > 0, dte, np.nan if o["expiry_gap"] == "skip" else 1.0)
    if o["expiry_gap"] == "skip": gap = np.where(last, np.nan, gap)
    g = pd.Series(gap, d.index); med = g.dropna().rolling(o["median"]).median().reindex(d.index).ffill()
    sig = np.ones(n, bool) if o["signal"] == "always" else hysteresis(med.values, b, o["open_"])
    if on is None: on = np.r_[np.zeros(o["lag"], bool), sig[:n - o["lag"]]] if o["lag"] else sig      # held after the close of session t
    E, q, held = 1.0, 0.0, False; days = np.diff(d.index.values).astype("timedelta64[D]").astype(float)
    ret = np.zeros(n); tr = np.zeros(n, int); c = o["cost"]; ms = np.full(n, np.nan); wt = np.zeros(n); cs = o["coinshare"]
    for i in range(n - 1):
        E0 = E; new = i > 0 and last[i - 1]
        if on[i] and not held: q = cs * E / S[i]; E -= c * q * S[i]; held = True; tr[i] = 1
        elif not on[i] and held: E -= c * q * S[i]; q = 0.0; held = False; tr[i] = -1
        elif held:
            if new: E -= o["roll"] * q * S[i]; tr[i] = 3
            if (new and o["resize_at_roll"]) or (E - q * S[i]) < o["margin_floor"] * q * F[i]:
                qn = cs * E / S[i]; E -= c * abs(qn - q) * S[i] * o["resize_cost"]; q = qn; tr[i] = tr[i] or 2
        if held:
            m = max(E - q * S[i], 0); ms[i] = m / (q * F[i]); wt[i] = q * S[i] / E
            if o["roll_pnl"] == "converge":       # the last gap of a contract is collected at expiry; the next contract starts at its first seen gap
                if last[i]: pnl = q * (F[i + 1] - S[i + 1]) * days[i] / max(dte[i + 1], 1) if o["weekend_carry"] else 0.0
                elif last[i + 1]: pnl = q * (F[i] - S[i])
                else: pnl = q * ((S[i + 1] - S[i]) - (F[i + 1] - F[i]))
            elif o["roll_pnl"] == "raw":          # uses the printed expiry price against the 16:00 New York coin price
                pnl = 0.0 if last[i] else q * ((S[i + 1] - S[i]) - (F[i + 1] - F[i]))
            elif o["roll_pnl"] == "raw_unhedged": # as raw, no future over the gap to the first session of the next contract
                pnl = q * (S[i + 1] - S[i]) if last[i] else q * ((S[i + 1] - S[i]) - (F[i + 1] - F[i]))
            else: pnl = q * ((S[i + 1] - S[i]) - (F[i + 1] - F[i]))        # splice: chains different contracts
            E += pnl + o["margin_yield"] * m * b[i] * days[i] / 365 - o["coin_fee"] * q * S[i] * days[i] / 365
        else: E *= 1 + b[i] * days[i] / 365
        ret[i + 1] = E / E0 - 1
    onr = np.r_[False, on[:-1]]
    R = pd.DataFrame(dict(ret=ret, bill=np.r_[0, b[:-1] * days / 365], on=onr.astype(float), days=np.r_[0, days]), index=d.index)
    return R, d.assign(gap=gap, med=med, trade=tr, mshare=ms, w=wt, hold=on)

# ---------------------------------------------------------------- statistics
def rnd(x, n): return round(float(x), n)
def pct(x, n): return round(100 * float(x), n)

def stats(R, start=None):
    r = R if start is None else R[R.index >= (pd.Timestamp(start, tz=R.index.tz))]
    T = r.days.sum(); eq = (1 + r.ret).cumprod(); eb = (1 + r.bill).cumprod()
    g, gb = eq.iloc[-1] ** (365 / T) - 1, eb.iloc[-1] ** (365 / T) - 1
    x = r.ret - r.bill; k = (r.days.cumsum() - 1e-9) // 91; bl = x.groupby(k).sum() / r.days.groupby(k).sum() * 365
    full = r.days.groupby(k).sum() > 80; bl = bl[full]
    e1 = np.r_[1.0, eq.values]; dd = (e1 / np.maximum.accumulate(e1) - 1).min()
    e2 = np.r_[1.0, (eq / eb).values]
    ny = 365 / (T / len(r))
    return dict(growth=pct(g, 3), bills=pct(gb, 3), extra=pct((g - gb), 3), extra_mean=pct(x.sum() * 365 / T, 3),
                block_se=pct(bl.std(ddof=1) / np.sqrt(len(bl)), 3), blocks=int(len(bl)), worst_fall=pct(dd, 3),
                worst_fall_vs_bills=pct((e2 / np.maximum.accumulate(e2) - 1).min(), 3), time_in_trade=pct((r.on * r.days).sum() / T, 2),
                sharpe=rnd(r.ret.mean() / r.ret.std() * np.sqrt(ny), 2), sharpe_excess=rnd(x.mean() / x.std() * np.sqrt(ny), 2))

def by_year(R):
    y = R.groupby(R.index.year); a = y.ret.apply(lambda v: (1 + v).prod() - 1); b = y.bill.apply(lambda v: (1 + v).prod() - 1)
    t = y.apply(lambda v: (v.on * v.days).sum() / max(v.days.sum(), 1)); return {int(k): dict(reserve=pct(a[k], 2), bills=pct(b[k], 2), extra=pct((a[k] - b[k]), 2), in_trade=pct(t[k], 1)) for k in a.index}

def load(cache):
    os.makedirs(cache, exist_ok=True); D = {}
    for s in ("BTCUSDT", "ETHUSDT"):
        for k in ("spot", "perp", "fund"): D[s, k] = binance(cache, k, s)
    D["bill"] = tbill(cache); D["btcf"] = yahoo_btcf(cache); D["cb"] = coinbase_hourly(cache)
    for k, v in D.items(): assert v.index.max() < (CUT if v.index.tz is not None else CUT.tz_localize(None)), k
    return D

VAR_C = {"bills of the same day (no publication delay)": dict(bill_lag=0), "bills two days late": dict(bill_lag=2), "margin also earns T-bills": dict(margin_bills=True),
         "halves levelled every day": dict(sleeves="daily"), "00:00 funding belongs to the day before": dict(fund_day="next"), "cost charged on each leg": dict(cost_legs=2),
         "drift measured on the margin share": dict(drift_def="margin"), "drift of 25 points": dict(drift_def="points"), "compounded yearly rate": dict(rate_compound=True), "acted on one day later": dict(lag=1)}
VAR_R = {"expiry-day gap uses 1 day": dict(expiry_gap="one"), "printed expiry price, next contract held over weekend": dict(roll_pnl="raw"), "printed expiry price, no future over weekend": dict(roll_pnl="raw_unhedged"),
         "contracts chained as printed": dict(roll_pnl="splice"), "acted on the same close": dict(lag=0), "acted on two sessions later": dict(lag=2), "no resize at contract change": dict(resize_at_roll=False),
         "resize at contract change free": dict(resize_cost=False), "coin at 17:00 New York": dict(coin_clock="17NY"), "margin floor never used": dict(margin_floor=-9), "next contract sold at expiry, weekend carry counted": dict(weekend_carry=True)}

def main(cache, out):
    D = load(cache); res = {}
    for name, fn, V, dbl in (("crypto", crypto, VAR_C, dict(cost=.003)), ("regulated", regulated, VAR_R, dict(cost=.003, roll=.001, coin_fee=.005))):
        R, _ = fn(D); R2, _ = fn(D, **dbl)
        res[name] = dict(all=stats(R), since_2022=stats(R, "2022-01-01"), by_year=by_year(R), double_costs=stats(R2), double_costs_since_2022=stats(R2, "2022-01-01"),
                         readings={k: {a: s[a] for a in ("extra", "worst_fall", "time_in_trade")} for k, v in V.items() for s in [stats(fn(D, **v)[0])]})
    res["regulated"]["readings"]["double trading costs only"] = {a: v for a, v in stats(regulated(D, cost=.003, roll=.001)[0]).items() if a in ("extra", "worst_fall", "time_in_trade")}
    json.dump(res, open(out, "w"), indent=1); return res

if __name__ == "__main__":
    r = main(sys.argv[1], sys.argv[2])
    for k in ("crypto", "regulated"):
        for m in ("all", "since_2022", "double_costs", "double_costs_since_2022"): print(k, m, r[k][m])
        for y, v in r[k]["by_year"].items(): print("  ", y, v)
        for y, v in r[k]["readings"].items(): print("   ", y, v)
