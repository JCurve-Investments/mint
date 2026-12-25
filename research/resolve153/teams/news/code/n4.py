"""N4: inflation surprises against the Cleveland Fed's nowcast (Aug 2017 to Jan 2022) and other coins on the Kalshi days. Registered rule: from minute 6 after the release, 60 minutes, against the surprise."""
import sys, os, json, io, zipfile, urllib.request, pickle, re; sys.path[:0] = ["/tmp/work/news", "/home/user/mint/research/resolve153"]
import res, numpy as np, pandas as pd; from concurrent.futures import ThreadPoolExecutor; from zoneinfo import ZoneInfo; from rd import dates; b = res.b; M = "/tmp/e8/raw/r153_news/min"; os.makedirs(M, exist_ok=True); END = pd.Timestamp("2025-06-30")
def nowcast():
    O = []
    for q in json.load(open("/tmp/e8/raw/r153_news/rel/nowcast_month.json")):
        y, m = map(int, q["chart"]["subcaption"].split("-")); S = {s["seriesname"]: [v.get("value") for v in s["data"]] for s in q["dataset"]}
        f = lambda n: ([float(v) for v in S.get(n, []) if v not in ("", None)] or [np.nan])
        O.append(dict(month=pd.Timestamp(y, m, 1), h=f("Actual CPI Inflation")[0] - f("CPI Inflation")[-1], c=f("Actual Core CPI Inflation")[0] - f("Core CPI Inflation")[-1]))
    d = pd.DataFrame(O).set_index("month").sort_index(); d = d[:"2025-05"]; R = dates(10); d["rel"] = [next((r for r in R if r > m + pd.offsets.MonthEnd(0) and r < m + pd.offsets.MonthEnd(0) + pd.Timedelta(days=50)), pd.NaT) for m in d.index]; z = pd.DataFrame({k: d[k] / d[k].shift(1).expanding(12).std() for k in "hc"}); d["z"] = z.mean(axis=1); return d.dropna()
NY = ZoneInfo("America/New_York"); utc = lambda d: pd.Timestamp(d.year, d.month, d.day, 8, 30, tz=NY).tz_convert("UTC").tz_localize(None)
def get(a):
    s, d = a; f = f"{M}/{s}_{d:%Y%m%d}.npy"
    if not os.path.exists(f):
        try: z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(f"https://data.binance.vision/data/spot/daily/klines/{s}/1m/{s}-1m-{d:%Y-%m-%d}.zip", timeout=60).read()))
        except urllib.error.HTTPError as e:
            if e.code == 404: return a, None
            raise
        x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1], dtype=str); x = x[x[0].str.isdigit()].astype(float).values; t = np.where(x[:, 0] > 1e14, x[:, 0] / 6e7, x[:, 0] / 6e4).astype(int); k = t - int(d.timestamp()) // 60; p = np.full(1440, np.nan); p[k] = x[:, 1]; np.save(f, pd.Series(p).ffill().values)
    return a, np.load(f)
def trades(ev, coins):
    J = [(c, pd.Timestamp(t).floor("D")) for t in ev.t for c in coins]
    with ThreadPoolExecutor(6) as ex: P = dict(ex.map(get, J))
    O = []
    for t, z in zip(ev.t, ev.z):
        for c in coins:
            p = P[(c, t.floor("D"))]
            if p is None or abs(z) < .25: continue
            i = t.hour * 60 + t.minute; sd = -np.sign(z)          # opening price of minute i+6 = the price six minutes after the release
            O.append(dict(t=t, m=c, z=z, first=sd * (p[i + 5] / p[i] - 1), g=sd * (p[i + 66] / p[i + 6] - 1), g15=sd * (p[i + 21] / p[i + 6] - 1), g240=sd * (p[i + 246] / p[i + 6] - 1)))
    return pd.DataFrame(O)
def bp(t, k="g"): d = t.groupby("t")[k].mean() * 1e4; return [round(float(d.mean()), 1), round(float(d.std() / len(d) ** .5), 1), len(d)]
if __name__ == "__main__":
    d = nowcast(); d = d[(d.rel >= "2017-08-18") & (d.rel < "2022-02-01")]; A = pd.DataFrame(dict(t=[utc(x) for x in d.rel], z=d.z.values)); E = [x for x in json.load(open("/tmp/work/news/old/chal/research/intel/stage6/data/events.json")) if x["date"] < "2025-06-30"]; B = pd.DataFrame(dict(t=[pd.Timestamp(x["release_utc"]).tz_convert("UTC").tz_localize(None) for x in E], z=[x["z"] for x in E])); O = {}
    print(len(A), A.t.min(), A.t.max(), len(B)); AL = ["ETHUSDT", "BNBUSDT", "XRPUSDT", "LTCUSDT", "ADAUSDT"]
    for nm, ev, co in (("Bitcoin, nowcast 2017-2022", A, ["BTCUSDT"]), ("other coins, nowcast 2017-2022", A, AL), ("Bitcoin, Kalshi days (old test)", B, ["BTCUSDT"]), ("other coins, Kalshi days", B, AL)): t = trades(ev, co); O[nm] = {k: bp(t, k) for k in ("first", "g", "g15", "g240")}; print(nm, O[nm], {m: bp(q) for m, q in t.groupby("m")}, flush=True); O[nm + " rows"] = t
    f = d.copy(); print(f[["h", "c", "z"]].describe().round(2).to_string()); pickle.dump(O, open("/tmp/work/news/n4.pkl", "wb"))
