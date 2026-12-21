#!/usr/bin/env python3
"""REV-1 data. Hard cut: nothing dated 2025-07-01 or later is kept. Output $RDATA (default /home/user/rdata)."""
import io, json, os, sys, time, urllib.request, zipfile
import pandas as pd

RDATA = os.environ.get("RDATA", "/home/user/rdata")
CUT = pd.Timestamp("2025-07-01")
UA = {"User-Agent": "Mozilla/5.0"}


def get(url, tries=5):
    for k in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        except Exception as e:  # noqa: BLE001
            print("retry", url[:90], e, file=sys.stderr); time.sleep(2 ** k)
    raise RuntimeError(url)


def binance_monthly(path, sym, kind, a, b, cols):
    parts = []
    p = pd.Period(a, "M")
    while p <= pd.Period(b, "M"):
        url = f"https://data.binance.vision/data/{path}/monthly/{kind}/{sym}/" + (
            f"1d/{sym}-1d-{p}.zip" if kind == "klines" else f"{sym}-fundingRate-{p}.zip")
        try:
            z = zipfile.ZipFile(io.BytesIO(get(url, tries=1 if kind != "klines" else 5)))
        except RuntimeError:
            print("missing", sym, p, file=sys.stderr); p += 1; continue
        df = pd.read_csv(z.open(z.namelist()[0]), header=None)
        if not str(df.iloc[0, 0]).replace(".", "").isdigit():
            df = df.iloc[1:]
        parts.append(df.iloc[:, cols]); p += 1
    return pd.concat(parts).astype(float)


def btc():
    df = binance_monthly("spot", "BTCUSDT", "klines", "2017-08", "2025-06", [0, 4, 7])
    df.columns = ["t", "c", "qv"]
    df["t"] = df["t"].where(df["t"] < 1e14, df["t"] // 1000)
    df["date"] = pd.to_datetime(df["t"], unit="ms").dt.normalize()
    df = df[df.date < CUT].drop_duplicates("date").sort_values("date")[["date", "c", "qv"]]
    df.to_parquet(f"{RDATA}/btc_1d.parquet", index=False); print("btc", len(df), df.date.min(), df.date.max())
    f = binance_monthly("futures/um", "BTCUSDT", "fundingRate", "2019-09", "2025-06", [0, 2])
    f.columns = ["t", "rate"]
    f["date"] = pd.to_datetime(f["t"], unit="ms").dt.normalize()
    f = f[f.date < CUT].groupby("date").rate.sum().reset_index()
    f.to_parquet(f"{RDATA}/btc_funding.parquet", index=False); print("funding", len(f))


def yahoo(sym, name):
    u = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(sym)}?period1=946684800"
         f"&period2=1751241600&interval=1d")
    j = json.loads(get(u))["chart"]["result"][0]
    q = j["indicators"]["quote"][0]
    df = pd.DataFrame({"date": pd.to_datetime(j["timestamp"], unit="s").normalize(), "c": q["close"],
                       "v": q.get("volume")}).dropna(subset=["c"])
    df = df[df.date < CUT].drop_duplicates("date", keep="last")
    df.to_parquet(f"{RDATA}/{name}.parquet", index=False); print(name, len(df), df.date.min(), df.date.max())


def cot():
    u = ("https://publicreporting.cftc.gov/resource/72hh-3qpy.json?$limit=5000&cftc_contract_market_code=088691"
         "&$select=report_date_as_yyyy_mm_dd,open_interest_all,m_money_positions_long_all,m_money_positions_short_all"
         "&$order=report_date_as_yyyy_mm_dd")
    df = pd.DataFrame(json.loads(get(u)))
    df["date"] = pd.to_datetime(df.report_date_as_yyyy_mm_dd).dt.normalize()
    for c in ["open_interest_all", "m_money_positions_long_all", "m_money_positions_short_all"]:
        df[c] = df[c].astype(float)
    df["mm_net_oi"] = (df.m_money_positions_long_all - df.m_money_positions_short_all) / df.open_interest_all
    df = df[df.date < CUT][["date", "mm_net_oi"]]
    df.to_parquet(f"{RDATA}/gold_cot.parquet", index=False); print("cot", len(df), df.date.min(), df.date.max())


if __name__ == "__main__":
    os.makedirs(RDATA, exist_ok=True)
    if "btc" in sys.argv:
        btc(); sys.exit()
    for s, n in [("GC=F", "gold_1d"), ("^VIX", "vix"), ("DX-Y.NYB", "dxy"), ("^TNX", "tnx"), ("^GSPC", "spx")]:
        yahoo(s, n)
    cot()
    btc()
