"""Download free public data for the FOMC causal pilot. Everything is truncated at 2025-06-30 (holdout locked)."""
import json, os, time, urllib.request
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data"); os.makedirs(OUT, exist_ok=True)
CUTOFF = pd.Timestamp("2025-07-01", tz="UTC")   # nothing at or after this is kept
UA = {"User-Agent": "Mozilla/5.0"}

def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except Exception as e:
            if i == 3: raise
            time.sleep(2 ** i)

def jk():
    raw = get("https://raw.githubusercontent.com/marekjarocinski/jkshocks_update_fed/main/source_data/fomc_surprises_jk.csv")
    open(os.path.join(OUT, "fomc_surprises_jk.csv"), "wb").write(raw)

def yahoo(sym, start=946684800):
    j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={start}&period2=1751328000&interval=1d"))
    r = j["chart"]["result"][0]
    tz = r["meta"]["exchangeTimezoneName"]            # America/New_York for GC=F, UTC for BTC-USD
    ts = pd.to_datetime(r["timestamp"], unit="s", utc=True)
    df = pd.DataFrame({"utc_ts": ts, "close": r["indicators"]["quote"][0]["close"]})
    # Correct dating: the bar's own exchange-local calendar date, DST-aware (pit.py bug avoided).
    df["date"] = ts.tz_convert(tz).date
    df = df.dropna()
    df = df[df.utc_ts < CUTOFF]
    df.to_csv(os.path.join(OUT, f"yahoo_{sym.replace('=', '')}.csv"), index=False)

def kraken(sym, start):
    rows, frm = [], start
    while True:
        j = json.loads(get(f"https://futures.kraken.com/api/charts/v1/spot/{sym}/1h?from={frm}&to=1751328000"))
        c = j.get("candles", [])
        if not c: break
        rows += c
        last = c[-1]["time"] // 1000
        if not j.get("more_candles") or last + 3600 >= 1751328000: break
        frm = last + 3600
    df = pd.DataFrame(rows).drop_duplicates("time")
    df["open_ts"] = pd.to_datetime(df.time, unit="ms", utc=True)
    for k in ("open", "high", "low", "close"): df[k] = df[k].astype(float)
    df = df[df.open_ts + pd.Timedelta(hours=1) <= CUTOFF][["open_ts", "open", "high", "low", "close"]]
    df.to_csv(os.path.join(OUT, f"kraken_{sym}.csv"), index=False)

if __name__ == "__main__":
    jk()
    yahoo("BTC-USD", 1410000000); yahoo("GC=F")
    kraken("PF_XBTUSD", 1640995200); kraken("PF_PAXGUSD", 1640995200)
    print(sorted(os.listdir(OUT)))
