"""Fetch Binance Vision daily klines (with taker-buy volume) for all USDT spot pairs and all BTC
fiat/stablecoin pairs, plus USD-M BTCUSDT perp, plus Kraken Futures PF_XBTUSD aggressor differential.
Holdout guard: nothing dated on/after 2025-07-01 is written. Raw output goes OUTSIDE the repo.
Usage: python -I fetch_flow.py /tmp/bnv/raw
"""
import sys, os, io, zipfile, re, json, urllib.request, concurrent.futures as cf
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
BASE = "https://data.binance.vision/"
CUTOFF_MS = 1751328000000  # 2025-07-01 00:00 UTC
BTC_QUOTES = "EUR GBP TRY BRL RUB AUD UAH ZAR NGN PLN JPY ARS MXN RON BIDR IDRT BKRW USDT BUSD USDC TUSD FDUSD DAI PAX USDP".split()
STABLE_BASES = set("USDC BUSD TUSD USDP PAX DAI FDUSD EUR GBP AUD AEUR EURI USDS USDSB SUSD UST USTC FRAX PYUSD XUSD USD1 BKRW TRY BRL RUB".split())

def get(url, tries=4):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=60) as r: return r.read()
        except Exception as e:
            if k == tries - 1: raise
def list_keys(prefix):
    keys, marker = [], ""
    while True:
        x = get(f"{S3}?prefix={prefix}&marker={marker}").decode()
        ks = re.findall(r"<Key>([^<]+)</Key>", x); keys += ks
        if "<IsTruncated>true" not in x or not ks: return keys
        marker = ks[-1]
def month_ok(key):
    m = re.search(r"-(\d{4})-(\d{2})\.zip$", key)
    return m and (int(m.group(1)), int(m.group(2))) <= (2025, 6)
def fetch_symbol(market, sym):
    pre = f"data/{market}/monthly/klines/{sym}/1d/"
    keys = [k for k in list_keys(pre) if k.endswith(".zip") and month_ok(k)]
    rows = []
    for k in sorted(keys):
        z = zipfile.ZipFile(io.BytesIO(get(BASE + k)))
        for line in z.read(z.namelist()[0]).decode().splitlines():
            p = line.split(",")
            if not p[0].isdigit(): continue
            t = int(p[0]); t = t // 1000 if t > 1e14 else t  # 2025+ files use microseconds
            if t >= CUTOFF_MS: continue
            rows.append([t] + p[1:11])
    if rows:
        with open(os.path.join(OUT, f"{market.replace('/','_')}__{sym}.csv"), "w") as f:
            f.write("open_ms,open,high,low,close,volume,close_ms,quote_vol,trades,taker_buy_base,taker_buy_quote\n")
            for r in rows: f.write(",".join(map(str, r)) + "\n")
    return sym, len(rows)

if __name__ == "__main__":
    syms = [l.strip() for l in open(os.path.join(os.path.dirname(OUT), "syms.txt"))]
    usdt = [s for s in syms if s.endswith("USDT") and s[:-4] not in STABLE_BASES and not re.search(r"(UP|DOWN|BULL|BEAR)USDT$", s)]
    btc = [s for s in syms if s.startswith("BTC") and s[3:] in BTC_QUOTES]
    jobs = [("spot", s) for s in sorted(set(usdt + btc))] + [("futures/um", "BTCUSDT"), ("futures/um", "ETHUSDT")]
    got = {}
    with cf.ThreadPoolExecutor(24) as ex:
        for fut in cf.as_completed([ex.submit(fetch_symbol, m, s) for m, s in jobs]):
            try: s, n = fut.result(); got[s] = got.get(s, 0) + n
            except Exception as e: print("ERR", e)
    # Kraken Futures PF_XBTUSD signed flow (aggressor differential) + trade volume, daily
    for kind in ["aggressor-differential", "trade-volume"]:
        u = f"https://futures.kraken.com/api/charts/v1/analytics/PF_XBTUSD/{kind}?since=1546300800&to=1751327999&interval=86400"
        open(os.path.join(OUT, f"kraken__PF_XBTUSD__{kind}.json"), "wb").write(get(u))
    json.dump(got, open(os.path.join(OUT, "_manifest.json"), "w"), indent=0)
    print(len(got), "symbols;", sum(1 for v in got.values() if v), "non-empty")
