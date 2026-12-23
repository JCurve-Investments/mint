"""Daily Binance spot prices for every USDT pair, delisted ones included. Files for months after 2025-06 are never requested."""
import io, os, re, sys, urllib.parse, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
OUT = os.environ.get("RDATA", "/home/user/rdata"); S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"; P = "data/spot/monthly/klines/"
SKIP = set("USDC BUSD TUSD PAX USDP USDS USDSB DAI FDUSD UST USTC SUSD AEUR EURI EUR GBP AUD TRY BRL RUB UAH NGN ZAR IDRT BIDR BKRW BVND BTC WBTC WBETH BTCB PAXG XAUT XUSD USD1 USDE BFUSD U RLUSD".split())
def get(u):
    for k in range(5):
        try: return urllib.request.urlopen(u, timeout=60).read()
        except Exception as e: err = e
    raise RuntimeError(f"{u} {err}")
def ls(prefix):
    m, o = "", []
    while True:
        x = get(S3 + "?" + urllib.parse.urlencode(dict(prefix=prefix, delimiter="/", marker=m))).decode(); p = re.findall(r"<CommonPrefixes><Prefix>([^<]+)", x) + re.findall(r"<Key>([^<]+)", x); o += p
        if "<IsTruncated>true" not in x: return o
        n = re.findall(r"<NextMarker>([^<]+)", x); m = n[0] if n else p[-1]
def coin(s):
    f = [k for k in ls(f"{P}{s}/1d/") if k.endswith(".zip") and k[-11:-4] <= "2025-06"]; d = []
    for k in f:
        z = zipfile.ZipFile(io.BytesIO(get("https://data.binance.vision/" + k))); x = pd.read_csv(z.open(z.namelist()[0]), header=None)
        if not str(x.iloc[0, 0]).isdigit(): x = x.iloc[1:]
        d.append(x.iloc[:, [0, 4, 7]].astype(float))
    if not d: return None
    d = pd.concat(d); d.columns = ["t", "c", "qv"]; d["t"] = d.t.where(d.t < 1e14, d.t // 1000); d["date"] = pd.to_datetime(d.t, unit="ms").dt.normalize(); d["s"] = s
    return d[d.date <= "2025-06-30"].drop_duplicates("date")[["s", "date", "c", "qv"]]
if __name__ == "__main__":
    sy = [p.split("/")[-2] for p in ls(P)]; sy = [s for s in sy if s.endswith("USDT") and s[:-4] not in SKIP and not (re.search(r"(UP|DOWN|BULL|BEAR)$", s[:-4]) and s not in ("JUPUSDT", "SYRUPUSDT"))]
    with ThreadPoolExecutor(48) as ex: r = [x for x in ex.map(coin, sy) if x is not None]
    D = pd.concat(r); D.to_parquet(f"{OUT}/coins.parquet", index=False); l = D.groupby("s").date.max(); print(len(sy), "pairs listed;", len(l), "with data to 2025-06;", (l < "2025-06-01").sum(), "ended earlier;", len(D), "rows", D.date.min(), D.date.max())
