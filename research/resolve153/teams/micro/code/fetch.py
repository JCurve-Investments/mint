"""Free Binance archive and Deribit funding, all months to June 2025 only. usage: fetch.py group..."""
import io, os, re, sys, time, zipfile, urllib.request, json
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
RAW = "/tmp/e8/raw"; O = f"{RAW}/r153_micro"; os.makedirs(O, exist_ok=True); V = "https://data.binance.vision/data/"; L_ = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix="
END = pd.Timestamp("2025-07-01"); BAD = "USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI|USD1|XAUT|USTC|SUSD|USDE|DEFI|BTCDOM|BLUEBIRD|FOOTBALL"
MON = [str(p) for p in pd.period_range("2020-01", "2025-06", freq="M")]
def get(u):
    for k in range(4):
        try: return urllib.request.urlopen(u, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
        except Exception: time.sleep(1)
def table(u):
    x = get(u)
    if x is None: return None
    z = zipfile.ZipFile(io.BytesIO(x)); return pd.read_csv(z.open(z.namelist()[0]), header=None, dtype=str)
def run(f, J, name, n=8):
    t = time.time()
    with ThreadPoolExecutor(n) as ex: r = [x for x in ex.map(f, J) if x is not None and len(x)]
    d = pd.concat(r, ignore_index=True); d.to_parquet(f"{O}/{name}.parquet", index=False); print(name, len(J), "files,", len(d), "rows,", round(time.time() - t), "s", flush=True)
def kl(iv, kind="um", cols="ohlcvqb"):
    ix = dict(o=1, h=2, l=3, c=4, v=5, q=7, b=9)
    def f(j):
        a = table(f"{V}futures/{kind}/monthly/klines/{j[0]}/{iv}/{j[0]}-{iv}-{j[1]}.zip")
        if a is None: return None
        a = a[a[0].str.isdigit()]; return pd.DataFrame(dict(s=j[0], t=(a[0].astype("int64") // 60000).astype("int32"), **{k: a[ix[k]].astype("float32") for k in cols}))
    return f
def lists():
    P = pd.read_parquet(f"{RAW}/income/perp.parquet", columns=["s", "date", "qv"]); P = P[~P.s.str.contains(BAD)]; g = P.groupby("s").agg(a=("date", "min"), z=("date", "max"), q=("qv", "median"), n=("date", "size")); u = set(pd.read_parquet(f"{RAW}/income/uni.parquet").s)
    old = {x + "USDT" for x in "BTC ETH XRP BNB LTC ADA SOL DOGE LINK".split()}; A = g[~g.index.isin(old) & (g.a < "2021-07-01") & (g.n > 1300)].sort_values("q", ascending=False).index[:40]; N = g[~g.index.isin(u) & (g.n > 250) & (g.z > "2022-06-01")].sort_values("q", ascending=False).index[:40]; E = g[g.a < "2021-11-01"].index; return g, list(A), list(N), list(E)
def months(g, s, a="2020-01", z="2025-06"): x = g.loc[s]; return [m for m in MON if max(a, str(x.a)[:7]) <= m <= min(z, str(x.z)[:7])]
def k15(): g, A, N, E = lists(); run(kl("15m", cols="hlcqb"), [(s, m) for s in A for m in months(g, s)], "k15")
def early(): g, A, N, E = lists(); run(kl("1h"), [(s, m) for s in E for m in months(g, s, z="2021-12")], "h1_early")
def newh(): g, A, N, E = lists(); run(kl("1h"), [(s, m) for s in N + ["BTCUSDT"] for m in months(g, s, "2021-10") if s != "BTCUSDT" or m >= "2021-10"], "h1_new")
def names(p):
    o = []; mk = ""
    while True:
        x = get(L_ + p + ("&marker=" + mk if mk else "")).decode(); k = re.findall(r"<Key>([^<]*)</Key>", x) + re.findall(r"<CommonPrefixes><Prefix>([^<]*)</Prefix>", x); o += k
        if "<IsTruncated>true" not in x: return o
        m = re.findall(r"<NextMarker>([^<]*)<", x); mk = m[0] if m else k[-1]
def oi():
    g, A, N, E = lists(); J = [(s, str(d)[:10]) for s in N for d in pd.date_range(max(g.a[s], pd.Timestamp("2021-12-01")), min(g.z[s], END - pd.Timedelta(days=1)))]
    def f(j):
        a = table(f"{V}futures/um/daily/metrics/{j[0]}/{j[0]}-metrics-{j[1]}.zip")
        if a is None: return None
        a = a[a[0].str[:2] == "20"]; a = a[a[0].str[14:16] == "00"]; return pd.DataFrame(dict(s=j[0], t=a[0].str[:13], oi=pd.to_numeric(a[2], errors="coerce")))
    run(f, J, "oi_new")
def liq():
    done = set(pd.read_parquet(f"{RAW}/income/liq.parquet").s); S = [x.split("/")[-2] for x in names("data/futures/cm/daily/liquidationSnapshot/") if "_PERP" in x]; S = [s for s in S if s.split("USD_")[0] not in done]; print(len(S), "new coins")
    def f(j):
        a = table(f"{V}futures/cm/daily/liquidationSnapshot/{j[0]}/{j[0]}-liquidationSnapshot-{j[1]}.zip")
        if a is None: return None
        h = a.iloc[0].tolist(); a = a[a[0].str.isdigit()]; return a.assign(s=j[0].split("USD_")[0]).rename(columns={i: str(i) if a[0].str.isdigit().all() and str(h[0]).isdigit() else str(n) for i, n in enumerate(h)})
    run(f, [(s, str(d)[:10]) for s in S for d in pd.date_range("2023-06-25", "2024-10-14")], "liq_new")
def carry():
    S = [x.split("/")[-2] for x in names("data/futures/cm/monthly/fundingRate/")]
    def f(j):
        a = table(f"{V}futures/cm/monthly/fundingRate/{j[0]}/{j[0]}-fundingRate-{j[1]}.zip")
        if a is None: return None
        a = a[a[0].str.isdigit()]; return pd.DataFrame(dict(s=j[0], t=a[0].astype("int64") // 1000, f=a[2].astype(float)))
    run(f, [(s, m) for s in S for m in MON[6:]], "cm_funding")
    Q = [x.split("/")[-2] for k in ("cm", "um") for x in names(f"data/futures/{k}/monthly/klines/") if re.search(r"_\d{6}/$", x)]; J = []
    for s in sorted(set(Q)):
        e = pd.Timestamp("20" + s[-6:])
        if e < END + pd.Timedelta(days=100): J += [(s, str(p)) for p in pd.period_range(e - pd.Timedelta(days=200), min(e, END - pd.Timedelta(days=1)), freq="M") if str(p) >= "2020-06"]
    run(kl("1d", "cm", "c"), [j for j in J if "USD_" in j[0]], "cm_dated"); run(kl("1d", "um", "c"), [j for j in J if "USDT_" in j[0]], "um_dated")
def deribit():
    O_ = []
    for s in ("ETH-PERPETUAL", "BTC-PERPETUAL"):
        for a in pd.date_range("2019-05-01", "2025-06-30", freq="25D"):
            z = min(a + pd.Timedelta(days=25), END - pd.Timedelta(hours=1)); x = json.loads(get(f"https://www.deribit.com/api/v2/public/get_funding_rate_history?instrument_name={s}&start_timestamp={int(a.value // 10**6)}&end_timestamp={int(z.value // 10**6)}"))["result"]; O_.append(pd.DataFrame([dict(s=s[:3], t=q["timestamp"] // 1000, f=q["interest_1h"], px=q["index_price"]) for q in x]))
    d = pd.concat(O_).drop_duplicates(["s", "t"]); d.to_parquet(f"{O}/deribit.parquet"); print("deribit", len(d), d.groupby("s").t.agg(["min", "max", "size"]), flush=True)
def fall_spot():
    A = pd.read_parquet(f"{RAW}/income/coins.parquet", columns=["s", "date"]); A = A[~A.s.str.contains("^(?:" + BAD + ")") & (A.date < "2020-01-01")]; g = A.groupby("s").date.agg(["min", "max"]); old = {x + "USDT" for x in "BTC ETH XRP BNB LTC ADA SOL DOGE LINK".split()}; f0 = kl("15m", cols="hlcqb")
    def f(j):
        a = table(f"{V}spot/monthly/klines/{j[0]}/15m/{j[0]}-15m-{j[1]}.zip")
        if a is None: return None
        a = a[a[0].str.isdigit()]; return pd.DataFrame(dict(s=j[0], t=(a[0].astype("int64") // 60000).astype("int32"), h=a[2].astype("float32"), l=a[3].astype("float32"), c=a[4].astype("float32"), q=a[7].astype("float32")))
    run(f, [(s, str(m)) for s, r in g.iterrows() if s not in old for m in pd.period_range(max(r["min"], pd.Timestamp("2017-09-01")), r["max"], freq="M")], "f15_spot")
def fall_perp():
    P = pd.read_parquet(f"{RAW}/income/perp.parquet", columns=["s", "date", "qv"]); P = P[~P.s.str.contains("^(?:" + BAD + ")")]; g = P.groupby("s").agg(a=("date", "min"), z=("date", "max"), q=("qv", "median"), n=("date", "size")); A = lists()[1]; old = {x + "USDT" for x in "BTC ETH XRP BNB LTC ADA SOL DOGE LINK".split()}; S = g[~g.index.isin(set(A) | old) & (g.a < "2024-01-01") & (g.n > 300)].sort_values("q", ascending=False).index[:60]; print(list(S)); run(kl("15m", cols="hlcq"), [(s, m) for s in S for m in months(g, s)], "f15_perp")
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
