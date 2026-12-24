"""Was the consensus fixed before the release? Uses the dated versions made by consensus.py (a, b) and the two undated scrapes.
Writes consensus_timing.csv (counts only) and the point-in-time files ff_git, te_git (exact: commit time) and ff_dump, te_hist (inferred)."""
import os, re, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from consensus import num
from net import OUT, ROOT
KEY = r"^(CPI [my]/[my]|Core CPI m/m|Non-Farm Emp|Unemployment (Rate|Claims)|Retail Sales m/m|Core PCE|Advance GDP|ISM (Man|Ser|Non)\w*[ -]?\w* PMI|PPI m/m|Average Hourly|Inflation Rate|Core Inflation Rate|Non Farm Payrolls|Initial Jobless|Retail Sales MoM|GDP Growth Rate QoQ Adv|PPI MoM)"


def stats(name, d, fc):
    """d: id, event, at, commit, actual and the forecast column."""
    d = d.sort_values("commit"); early = (d.actual != "") & (d.commit < d["at"]); R = []
    for i, x in d.groupby("id", sort=False):
        at = x["at"].iloc[-1]; pre = x[x.commit < at]; fin = x.iloc[-1]
        if len(pre) and fin.actual != "" and fin[fc] != "":
            h = x[x.commit < at - pd.Timedelta("24h")]
            R.append((fin.event, pre[fc].iloc[-1], h[fc].iloc[-1] if len(h) else "", fin[fc], fin.actual))
    r = pd.DataFrame(R, columns="event pre h24 fin actual".split()); out = []
    for lab, z in (("all US events", r), ("main releases", r[r.event.str.contains(KEY)])):
        c = z[(z.pre != "") & (z.pre != z.fin)]; a = np.array([[num(v) for v in q] for q in c[["pre", "fin", "actual"]].values]).reshape(-1, 3)
        c1, c0 = np.abs(a[:, 1] - a[:, 2]), np.abs(a[:, 0] - a[:, 2])
        out.append(dict(archive=name, group=lab, events=len(z), first=str(d["at"].min().date()), last=str(d["at"].max().date()), final_equals_last_before_release_pct=round(100 * (z.pre == z.fin).mean(), 1),
                        final_equals_24h_before_pct=round(100 * (z.h24 == z.fin).mean(), 1), empty_before_pct=round(100 * (z.pre == "").mean(), 1), changed=len(c), change_moved_toward_actual=int((c1 < c0).sum()), change_moved_away=int((c1 > c0).sum()),
                        rows_with_actual_before_event=int(early.sum()), rows_before_event=int((d.commit < d["at"]).sum())))
    return out


def store(d, fc, sid, src, url):
    d = d[(d[fc] != "") & (d.commit < d["at"])].sort_values("commit"); d = d.assign(value=d[fc].map(num)).dropna(subset=["value"])
    d = d[d.groupby("id").value.shift() != d.value]
    d = d.assign(series_id=sid + "." + d.event.str.replace(r"(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC|Q\d)(/\d+)?$", "", regex=True).str.strip(), event_time=d["at"], release_time_utc=d.commit, vintage=d.commit.dt.strftime("%Y-%m-%dT%H:%MZ") + "|" + d.id.astype(str), scheduled_release=d["at"])
    d = pit.make(d[["series_id", "event_time", "release_time_utc", "vintage", "value", "sha256", "scheduled_release"]], unit="as printed", kind="forecast", source=src, source_url=url, stamp_quality="exact")
    return pit.write(d, f"{OUT}/{sid}.parquet", late="drop")


a = pd.read_parquet(f"{ROOT}/snap_a.parquet"); a = a[a.ccy == "USD"]
b = pd.read_parquet(f"{ROOT}/snap_b.parquet"); b["at"] = pd.to_datetime(b.day + " " + b.time, format="%B %d %Y %I:%M %p").dt.tz_localize("Etc/GMT+5").dt.tz_convert("UTC")
b = b[b["at"] < "2025-06-30"]; b["id"] = b.day + b.time + b.event
T = pd.DataFrame(stats("Forex Factory day pages, one save each midnight UTC", a, "forecast") + stats("Trading Economics, one save an hour", b, "consensus"))
T.to_csv(f"{HERE}/consensus_timing.csv", index=False); print(T.T.to_string())
print(len(store(a, "forecast", "ff_git", "Forex Factory via dated public repository", "https://github.com/pakonda/FxCalendar/tree/gh-pages")),
      len(store(b, "consensus", "te_git", "Trading Economics via dated public repository", "https://github.com/krishangguptafibonacciresearch/TradingEconomicsCalendar")))
# undated scrapes: stamp = midnight UTC of the release day (what the dated archive supports in 95 of 100 cases), marked inferred
c = pd.read_parquet(f"{ROOT}/cons.parquet")
for col, sid, src, url in (("ff", "ff_dump", "Forex Factory, scrape of April 2025", "https://huggingface.co/datasets/Ehsanrs2/Forex_Factory_Calendar"), ("te", "te_hist", "Trading Economics, scrape of Jan 2025", "https://github.com/krishangguptafibonacciresearch/TradingEconomicsCalendar")):
    d = c.dropna(subset=[col]); t = pd.to_datetime(d.date, utc=True)
    d = pit.make(pd.DataFrame(dict(series_id=sid + "." + d.key, event_time=t, release_time_utc=t, value=d[col], vintage="scrape")), unit="as printed", kind="forecast", source=src, source_url=url, stamp_quality="inferred", sha256="see log")
    print(sid, len(pit.write(d, f"{OUT}/{sid}.parquet")))
