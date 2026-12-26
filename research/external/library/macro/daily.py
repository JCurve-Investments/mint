"""Daily market expectations: Treasury yields and breakevens (FRED), front fed funds future (Yahoo ZQ=F).
FRED stamp: H.15 is posted the next business day about 16:15 New York; vintage dates are not read, so the stamp is 'inferred'.
Yahoo: close of the bar; the bar is usable from 18:00 New York ('inferred')."""
import csv, io, json, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from net import get, OUT
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"


def fred(s):
    b = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=1990-01-01&coed=2025-06-26")
    d = pd.read_csv(io.BytesIO(b)); d.columns = ["event_time", "value"]; d = d[pd.to_numeric(d.value, errors="coerce").notna()]
    day = pd.to_datetime(d.event_time); r = pit.ny((day + pd.offsets.BDay(1)).values, "16:15").values
    return pit.make(d.assign(release_time_utc=pd.to_datetime(r, utc=True)), series_id=f"fred.{s}", unit="pct", vintage="latest", kind="quote", source="Federal Reserve H.15 via FRED",
                    source_url=f"https://fred.stlouisfed.org/series/{s}", stamp_quality="inferred", sha256=pit.sha(b))


def zq():
    b = get("https://query1.finance.yahoo.com/v8/finance/chart/ZQ=F?period1=946684800&period2=1751241600&interval=1d", ua=UA)
    r = json.loads(b)["chart"]["result"][0]; t = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York")
    d = pd.DataFrame(dict(event_time=t.tz_convert("UTC"), day=t.tz_localize(None).normalize(), value=r["indicators"]["quote"][0]["close"])).dropna()
    d = d[d.day < "2025-06-30"].drop_duplicates("day"); d["release_time_utc"] = pit.ny(d.day, "18:00").values
    d["release_time_utc"] = pd.to_datetime(d.release_time_utc, utc=True)
    return pit.make(d.drop(columns="day"), series_id="yahoo.ZQ=F", unit="price (100 minus rate)", vintage="latest", kind="quote", source="Yahoo Finance",
                    source_url="https://finance.yahoo.com/quote/ZQ=F", stamp_quality="inferred", sha256=pit.sha(b))


if __name__ == "__main__":
    L = [fred(s) for s in ("DGS2", "DGS10", "T5YIE", "T10YIE", "T5YIFR", "DFEDTARU", "DFF")]
    try:
        L.append(zq())
    except Exception as e:
        print("ZQ failed", repr(e)[:150])
    d = pit.write(pd.concat(L), f"{OUT}/daily.parquet", late="drop")
    print(d.groupby("series_id").agg(n=("value", "size"), first=("event_time", "min"), last=("event_time", "max")).to_string())
