"""EIGHT-1 downloads. usage: fetch.py <raw folder> <part>. Nothing on or after 2025-07-01 is ever requested."""
import csv, io, json, os, sys, time, urllib.request, urllib.error, zipfile, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
RAW, PART = sys.argv[1:3]; os.makedirs(RAW, exist_ok=True); UTC = dt.timezone.utc; END = pd.Timestamp("2025-07-01"); ENDMS = int(END.timestamp() * 1000)
BV = "https://data.binance.vision/data/"; DB = "https://www.deribit.com/api/v2/public/"


def get(u, tries=7, miss=None):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return miss
        except Exception: pass
        time.sleep(1.5 * 2 ** k)
    raise RuntimeError(u)


def rows(b):
    z = zipfile.ZipFile(io.BytesIO(b)); return pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str)


def klines(kind, start):
    d = f"{RAW}/{kind}"; os.makedirs(d, exist_ok=True); path = {"spot": "spot", "um": "futures/um"}[kind]
    def one(p):
        f = f"{d}/BTCUSDT-1h-{p}.zip"
        if not os.path.exists(f):
            b = get(f"{BV}{path}/monthly/klines/BTCUSDT/1h/BTCUSDT-1h-{p}.zip")
            if b: open(f, "wb").write(b)
    with ThreadPoolExecutor(8) as ex: list(ex.map(one, pd.period_range(start, "2025-06", freq="M")))


def daily(kind, start, agg):
    """One zip a day -> one row a day (or several); kept small."""
    out = f"{RAW}/{kind.replace('/', '_')}.csv"
    if os.path.exists(out): return
    sym = "BTCUSD_PERP" if kind.startswith("cm") else "BTCUSDT"; m = kind.split("/")[-1]
    def one(d):
        b = get(f"{BV}futures/{kind.split('/')[0]}/daily/{m}/{sym}/{sym}-{m}-{d:%Y-%m-%d}.zip"); return None if b is None else agg(d, rows(b))
    days = pd.date_range(start, "2025-06-30")
    with ThreadPoolExecutor(16) as ex: L = [r for q in ex.map(one, days) if q for r in q]
    pd.DataFrame(L).to_csv(out, index=False); print(kind, len(L), flush=True)


def metrics(d, a):
    a = a[a[0].str[:2] == "20"]; o = []
    for h in range(0, 24, 6):                                   # last value in each 6-hour block
        q = a[(pd.to_datetime(a[0]) > d + pd.Timedelta(hours=h)) & (pd.to_datetime(a[0]) <= d + pd.Timedelta(hours=h + 6))]
        if len(q): o.append(dict(t=d + pd.Timedelta(hours=h + 6), oi=float(q[2].iloc[-1])))
    return o


def depth(d, a):
    a = a[a[0].str[:2] == "20"]; p = a[1].astype(float); n = a[3].astype(float); o = {"t": d + pd.Timedelta(days=1)}
    for k in (-5, -1, 1, 5): o[f"n{k}"] = n[p == k].median()
    return [o]


def liq(d, a):
    a = a[a[0].str.isdigit()]; q = a[a.columns[-2]].astype(float) if len(a) else pd.Series(dtype=float); o = {"t": d + pd.Timedelta(days=1)}
    s = a[1] if len(a) else pd.Series(dtype=str)
    return [o | {k: float(q[s == k].sum()) for k in ("BUY", "SELL")}]


def kraken():
    L = []; a = pd.Timestamp("2022-03-01")
    for m in ("liquidation-volume", "open-interest"):
        t = a
        while t < END:
            e = min(t + pd.Timedelta(days=60), END); r = json.loads(get(f"https://futures.kraken.com/api/charts/v1/analytics/PF_XBTUSD/{m}?since={int(t.timestamp())}&to={int(e.timestamp()) - 1}&interval=3600"))["result"]
            v = r["data"]; L += [(m, x, json.dumps(y)) for x, y in zip(r["timestamp"], v if isinstance(v, list) else v.get("close", []))]; t = e
    pd.DataFrame(L, columns=["m", "t", "v"]).drop_duplicates(["m", "t"]).to_csv(f"{RAW}/kraken.csv", index=False); print("kraken", len(L))


def coinmetrics():
    u = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=FlowInExNtv,FlowOutExNtv,SplyExNtv&start_time=2012-01-01&end_time=2025-06-30&page_size=5000"; L = []
    while u: r = json.loads(get(u)); L += r["data"]; u = r.get("next_page_url")
    d = pd.DataFrame(L)[["time", "FlowInExNtv", "FlowOutExNtv", "SplyExNtv"]]; assert d.time.max() < "2025-07-01"; d.to_csv(f"{RAW}/exflow.csv", index=False); print("exflow", len(d), d.time.min())


def cot():
    q = urllib.request.quote("contract_market_name='BITCOIN' AND report_date_as_yyyy_mm_dd < '2025-06-25'")
    r = json.loads(get(f"https://publicreporting.cftc.gov/resource/gpe5-46if.json?$where={q}&$limit=5000&$order=report_date_as_yyyy_mm_dd")); d = pd.DataFrame(r)
    d.to_csv(f"{RAW}/cot_btc.csv", index=False); print("cot", len(d), list(d.columns)[:30])


def yahoo():
    for s in ("SI=F", "GDX", "SLV", "GLD", "^GVZ", "^VIX", "IBIT", "DX-Y.NYB"):
        r = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(s)}?period1=946684800&period2={int(END.timestamp()) - 1}&interval=1d&events=div"))["chart"]["result"][0]; q = r["indicators"]["quote"][0]
        d = pd.DataFrame(dict(t=pd.to_datetime(np.array(r["timestamp"]) + r["meta"]["gmtoffset"], unit="s").normalize(), close=q["close"], volume=q["volume"], adj=r["indicators"].get("adjclose", [{"adjclose": q["close"]}])[0]["adjclose"])).dropna(subset=["close"])
        assert d.t.max() < END; d.to_csv(f"{RAW}/y_{s.strip('^').replace('=', '').replace('-', '')}.csv", index=False); print(s, len(d), d.t.min(), d.t.max())


def coinbase():
    a, z = pd.Timestamp("2015-07-20"), pd.Timestamp("2017-08-18"); L = []
    def one(t): return json.loads(get(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=3600&start={t.isoformat()}&end={min(t + pd.Timedelta(hours=299), z).isoformat()}"))
    with ThreadPoolExecutor(3) as ex: L = [x for r in ex.map(one, pd.date_range(a, z, freq="300h")) for x in r]
    L = sorted({x[0]: x for x in L}.values()); json.dump(L, open(f"{RAW}/cb.json", "w")); print("coinbase", len(L))


def skew():
    """Traded option prices: every day, expiry nearest 25 days out (10 to 60), 4 puts nearest 0.90 x spot, 4 calls nearest 1.10 x, call and put at the 2 nearest strikes."""
    S = {}
    for f in sorted(os.listdir(f"{RAW}/spot")):
        a = rows(open(f"{RAW}/spot/{f}", "rb").read()); a = a[a[0].str.isdigit()]
        for t, c in zip(a[0].astype("int64"), a[4].astype(float)): S[t // 1000 if t > 1e14 else t] = c
    r = json.loads(get("https://history.deribit.com/api/v2/public/get_instruments?currency=BTC&kind=option&expired=true&include_old=true&count=10000"))["result"]
    I = pd.DataFrame([(x["instrument_name"], x["expiration_timestamp"], x["creation_timestamp"], x["strike"], x["option_type"][0].upper()) for x in r if x["expiration_timestamp"] < ENDMS + 60 * 864e5], columns=["name", "exp", "cr", "K", "cp"]).drop_duplicates("name")
    print("instruments", len(I), flush=True); jobs = []
    for d in pd.date_range("2019-04-01", "2025-07-01"):
        t = int(d.timestamp() * 1000); s = S.get(t - 3600000)
        if not s: continue
        J = I[(I.cr < t - 864e5) & (I.exp > t + 10 * 864e5) & (I.exp < t + 60 * 864e5)]
        if J.empty: continue
        n = J.groupby("exp").size(); n = n[n >= 12]
        if n.empty: continue
        e = min(n.index, key=lambda x: abs(x - t - 25 * 864e5)); J = J[J.exp == e]
        def near(cp, k, m): q = J[(J.cp == cp) & ((J.K < s) if cp == "P" and k < 1 else (J.K > s) if k > 1 else True)]; return q.assign(z=(q.K / s - k).abs()).nsmallest(m, "z").name.tolist()
        jobs += [(str(d.date()), t, n_) for n_ in set(near("P", .9, 4) + near("C", 1.1, 4) + near("P", 1., 2) + near("C", 1., 2))]
    out = f"{RAW}/skew.jsonl"; done = {tuple(json.loads(l)[:2]) for l in open(out)} if os.path.exists(out) else set(); jobs = [j for j in jobs if (j[0], j[2]) not in done]; print("requests", len(jobs), flush=True)
    def one(j):
        d, t, n = j; r = json.loads(get(f"{DB}get_tradingview_chart_data?instrument_name={n}&start_timestamp={t - 86400000}&end_timestamp={t - 1}&resolution=60"))["result"]
        return json.dumps([d, n, [(a, c, v) for a, c, v in zip(r["ticks"], r["close"], r["volume"]) if v > 0 and a < t]])
    with ThreadPoolExecutor(12) as ex, open(out, "a") as f:
        for i, l in enumerate(ex.map(one, jobs)):
            f.write(l + "\n")
            if i % 2000 == 0: print(i, time.strftime("%H:%M:%S"), flush=True); f.flush()


if __name__ == "__main__":
    {"spot": lambda: klines("spot", "2017-08"), "um": lambda: klines("um", "2020-01"), "metrics": lambda: daily("um/metrics", "2020-09-01", metrics), "depth": lambda: daily("um/bookDepth", "2023-01-01", depth),
     "liq": lambda: daily("cm/liquidationSnapshot", "2023-06-25", liq), "kraken": kraken, "exflow": coinmetrics, "cot": cot, "yahoo": yahoo, "coinbase": coinbase, "skew": skew}[PART]()
