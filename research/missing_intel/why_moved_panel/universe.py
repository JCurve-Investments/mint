#!/usr/bin/env python3
"""MI-1 Track C2: point-in-time universe from Binance Vision. Step 1 lists every USDT-margined perpetual ever archived
(delisted ones stay in the bucket), step 2 downloads daily bars, step 3 ranks by trailing traded volume at each quarter start.
No return is computed. Nothing dated 2025-07-01 or later is requested."""
import os, io, re, sys, time, json, zipfile, urllib.request, urllib.error, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
WP = os.environ.get("WP", "/tmp/mi1/why_moved_panel"); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?"; B = "https://data.binance.vision/"; CUT = pd.Timestamp("2025-07-01", tz="UTC")

def get(url, tries=6):
    for k in range(tries):
        try: return urllib.request.urlopen(url, timeout=90).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 ** k)
        except Exception: time.sleep(2 ** k)
    raise RuntimeError(url)
def ls(prefix, delim=False, start=""):
    """All keys (or sub-folders) under a prefix."""
    out, mk = [], start
    while True:
        q = {"prefix": prefix, "marker": mk}; q.update({"delimiter": "/"} if delim else {}); x = get(S3 + urllib.parse.urlencode(q)).decode()
        r = re.findall(r"<CommonPrefixes><Prefix>([^<]*)" if delim else r"<Key>([^<]*)</Key>", x); out += r
        if "<IsTruncated>true" not in x: return out
        mk = (re.findall(r"<NextMarker>([^<]*)", x) or [r[-1]])[0]
def unzip(b):
    with zipfile.ZipFile(io.BytesIO(b)) as z: return z.read(z.namelist()[0])
def kl(key):
    d = unzip(get(B + key)); d = pd.read_csv(io.BytesIO(d), header=None, skiprows=1 if d[:4] == b"open" else 0, usecols=[0, 1, 4, 5, 7, 9])
    d.columns = ["t", "o", "c", "v", "qv", "tb"]
    if d.t.iloc[0] > 1e14: d.t = d.t // 1000
    d["t"] = pd.to_datetime(d.t, unit="ms", utc=True); return d
def upto(keys): return [k for k in keys if k.endswith(".zip") and re.search(r"(\d{4}-\d{2})(-\d{2})?\.zip$", k).group(1) <= "2025-06"]

STABLE = {"USDC", "BUSD", "TUSD", "USDP", "FDUSD", "DAI", "UST", "EUR", "GBP", "USD1", "USDE", "PAXG", "XAUT", "XAU", "BTCDOM", "DEFI", "BLUEBIRD", "FOOTBALL"}
TOP = 40
def main():
    os.makedirs(OUT, exist_ok=True); f = f"{WP}/daily.parquet"
    if not os.path.exists(f):
        P = "data/futures/um/monthly/klines/"; s = [x.split("/")[-2] for x in ls(P, True)]; s = [x for x in s if re.fullmatch(r"[A-Z0-9]+USDT", x)]; print("USDT perpetuals ever listed", len(s), flush=True)
        with ThreadPoolExecutor(24) as ex: K = [k for r in ex.map(lambda x: upto(ls(f"{P}{x}/1d/")), s) for k in r]
        K = [k for k in K if k[-11:-4] >= "2020-05"]; print("daily files", len(K), flush=True)
        def g(k): return kl(k)[["t", "qv"]].assign(s=k.split("/")[5])
        with ThreadPoolExecutor(24) as ex: d = pd.concat(ex.map(g, K))
        d = d[d.t < CUT].drop_duplicates(["s", "t"]); d.to_parquet(f, index=False)
    d = pd.read_parquet(f); print("symbols with data before the cut", d.s.nunique()); q = d.pivot(index="t", columns="s", values="qv").sort_index()
    last = d[d.qv > 0].groupby("s").t.max(); first = d[d.qv > 0].groupby("s").t.min(); rows = []
    for a in [pd.Timestamp("2020-09-01", tz="UTC")] + list(pd.date_range("2020-10-01", "2025-04-01", freq="QS", tz="UTC")):
        w = q[(q.index >= a - pd.Timedelta("60D")) & (q.index < a)]; m = w.median()[w.notna().sum() >= 54]
        m = m[[x for x in m.index if x[:-4] not in STABLE and x != "BTCUSDT"]].sort_values(ascending=False)
        b = min(pd.Timestamp(a.year, 3 * ((a.month - 1) // 3) + 1, 1, tz="UTC") + pd.DateOffset(months=3), CUT)
        rows += [dict(q0=a, q1=b, s=x, rank=i + 1, med_qv=float(m[x]), eligible=len(m)) for i, x in enumerate(m.index[:TOP])]
    u = pd.DataFrame(rows); u["last_trade"] = u.s.map(last); u["first_trade"] = u.s.map(first); u.to_csv(f"{OUT}/universe.csv", index=False)
    print(u.groupby("q0").agg(n=("s", "size"), elig=("eligible", "first"), min_qv=("med_qv", "min")).to_string()); print("coins", u.s.nunique(), "stopped trading before the cut", sorted(set(u.s[u.last_trade < CUT - pd.Timedelta("2D")])))
if __name__ == "__main__": main()
