#!/usr/bin/env python3
"""BRK-2 data: DefiLlama stablecoin supply, Coinbase BTC-USD / USDT-USD daily, CoinMetrics community exchange flows.
Hard cut: nothing dated >= 2025-07-01 is written. Output to $BDATA."""
import json, os, time, urllib.request
import pandas as pd

BDATA = os.environ.get("BDATA", "/home/user/bdata")
CUT = pd.Timestamp("2025-07-01", tz="UTC")
UA = {"User-Agent": "mint-research"}


def get(u):
    for k in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60))
        except Exception as e:  # noqa: BLE001
            print("retry", e); time.sleep(2 + 3 * k)
    raise RuntimeError(u)


def cut(df):
    return df[df.t < CUT].sort_values("t").reset_index(drop=True)


def llama():
    j = get("https://stablecoins.llama.fi/stablecoincharts/all")
    df = pd.DataFrame({"t": pd.to_datetime([int(x["date"]) for x in j], unit="s", utc=True),
                       "supply": [x.get("totalCirculatingUSD", {}).get("peggedUSD", float("nan")) for x in j]})
    cut(df).to_parquet(f"{BDATA}/stable.parquet", index=False); print("stable", len(df))


def coinbase(prod):
    rows = []; s = pd.Timestamp("2017-06-01", tz="UTC")
    while s < CUT:
        e = min(s + pd.Timedelta(days=299), CUT)
        u = (f"https://api.exchange.coinbase.com/products/{prod}/candles?granularity=86400"
             f"&start={s:%Y-%m-%dT%H:%M:%SZ}&end={e:%Y-%m-%dT%H:%M:%SZ}")
        rows += get(u); s = e; time.sleep(0.4)
    df = pd.DataFrame(rows, columns=["t", "l", "h", "o", "c", "v"]).drop_duplicates("t")
    df["t"] = pd.to_datetime(df.t, unit="s", utc=True)
    cut(df).to_parquet(f"{BDATA}/cb_{prod}.parquet", index=False); print(prod, len(df))


def coinmetrics():
    rows = []
    u = ("https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc"
         "&metrics=FlowInExNtv,FlowOutExNtv,SplyCur&start_time=2017-06-01&end_time=2025-06-30&page_size=10000")
    while u:
        j = get(u); rows += j.get("data", []); u = j.get("next_page_url")
    df = pd.DataFrame(rows)
    df["t"] = pd.to_datetime(df.time, utc=True)
    for c in ("FlowInExNtv", "FlowOutExNtv", "SplyCur"):
        df[c] = pd.to_numeric(df.get(c), errors="coerce")
    cut(df[["t", "FlowInExNtv", "FlowOutExNtv", "SplyCur"]]).to_parquet(f"{BDATA}/cm_btc.parquet", index=False)
    print("cm", len(df), df[["FlowInExNtv", "FlowOutExNtv"]].notna().sum().to_dict())


if __name__ == "__main__":
    llama(); coinbase("BTC-USD"); coinbase("USDT-USD"); coinmetrics()
