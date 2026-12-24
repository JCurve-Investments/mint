"""Cleveland Fed inflation nowcasts, every published day since July 2013 (month-over-month) from the file behind the public chart.
Stamp: the page says nowcasts are updated each business day around 10:00 New York time; the day is recorded, the minute is not (day_only -> usable from 23:59)."""
import datetime as dt, json, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from net import get, OUT
NAMES = {"CPI Inflation": "cpi", "Core CPI Inflation": "core_cpi", "PCE Inflation": "pce", "Core PCE Inflation": "core_pce"}


def table(kind="month"):
    url = f"https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_{kind}.json?sc_lang=en"
    b = get(url); rows = []
    for blk in json.loads(b):
        ty, tm = map(int, blk["chart"]["subcaption"].split("-"))
        lab = [c["label"] for c in blk["categories"][0]["category"] if not c.get("vline")]
        for s in blk["dataset"]:
            n = NAMES.get(s["seriesname"])
            for l, x in zip(lab, s["data"]) if n else []:
                if x.get("value") in (None, ""):
                    continue
                m, d = map(int, l.split("/")); y = ty + 1 if m < tm - 6 else ty - 1 if m > tm + 6 else ty
                rows.append((f"cleveland.{n}_mom", dt.date(ty, tm, 1), dt.date(y, m, d), float(x["value"])))
    d = pd.DataFrame(rows, columns=["series_id", "event_time", "day", "value"])
    d["release_time_utc"] = pit.ny(d.day, "10:00"); d["available_time_utc"] = pit.ny(d.day, "23:59"); d["vintage"] = d.day.astype(str)
    # the public page opened on 20 May 2014 (Cleveland Fed press release); older days in the file cannot be shown to have been public
    d["stamp_quality"] = ["day_only" if x >= dt.date(2014, 5, 20) else "inferred" for x in d.day]
    return pit.make(d.drop(columns="day"), unit="pct_mom", kind="forecast", source="Federal Reserve Bank of Cleveland", source_url=url, sha256=pit.sha(b))


if __name__ == "__main__":
    d = pit.write(table(), f"{OUT}/cleveland.parquet", late="drop")
    print(d.groupby("series_id").agg(rows=("value", "size"), months=("event_time", "nunique"), first=("release_time_utc", "min"), last=("release_time_utc", "max")).to_string())
