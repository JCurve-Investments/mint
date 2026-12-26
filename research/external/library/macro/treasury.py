"""Treasury press releases: titles and publication minutes from the site's own public list files. Titles stay outside the repo.
Before 2018 only the day is trusted."""
import json, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from net import get, OUT
B = "https://home.treasury.gov"
if __name__ == "__main__":
    m = json.loads(get(B + "/news-data/press-releases/manifest.json")); rows = []
    for s in m["searchShards"]:
        if s["startYear"] <= 2025:
            x = json.loads(get(B + s["path"])); x = x if isinstance(x, list) else next(v for v in x.values() if isinstance(v, list)); rows += x
    if "--show" in sys.argv:
        print(len(rows), rows[0], rows[len(rows) // 2], sep="\n"); sys.exit()
    d = pd.DataFrame(rows); col = next(c for c in d if str(d[c].iloc[0])[:2] == "20" and "T" in str(d[c].iloc[0])); u = next(c for c in d if str(d[c].iloc[0]).startswith("/news"))
    # The site labels its times 'Z' (UTC) but they are New York clock times: the quarterly refunding statement, always issued at 8:30
    # New York, stands at 08:30Z in summer AND winter. Before 2018 the time of day is a migration default (07:00, 08:00): day only.
    w = pd.to_datetime(d[col], utc=True).dt.tz_localize(None); d["t"] = w.dt.tz_localize("America/New_York", nonexistent="shift_forward", ambiguous=False).dt.tz_convert("UTC")
    d = d[d.t < pit.CUT].drop_duplicates(u); w = w[d.index]; loc = d.t.dt.tz_convert("America/New_York")
    rnd = (w < "2018-01-01") | (w.dt.strftime("%H:%M") == "00:00")
    q = d[d["title"].str.contains("Quarterly Refunding Statement", na=False) & ~rnd]; mins = w[q.index].dt.hour * 60 + w[q.index].dt.minute - 510
    print("refunding statements since 2018:", len(q), "within 15 minutes of 08:30:", int((mins.abs() <= 15).sum()), "largest gap", int(mins.abs().max()))
    day = loc.dt.tz_localize(None).dt.normalize(); eod = pd.Series(pit.ny(day, "23:59").values, index=d.index).pipe(pd.to_datetime, utc=True)
    o = pit.make(pd.DataFrame(dict(event_time=d.t, release_time_utc=d.t, available_time_utc=d.t.where(~rnd, eod.where(eod > d.t, d.t)), stamp_quality=rnd.map({True: "day_only", False: "exact"}), title=d["title"], source_url=B + d[u], vintage=d[u], sha256=[pit.sha(str(x)) for x in d["title"]])),
                 series_id="treasury.press", value=1.0, unit="release (hash of title)", kind="text", source="US Treasury")
    print(len(pit.write(o, f"{OUT}/treasury_press.parquet")), o.release_time_utc.min(), o.release_time_utc.max(), o.stamp_quality.value_counts().to_dict())
