"""US releases, nowcasts and surveys from ALFRED vintages. One row for every value that was new or changed in a vintage.
Usage: python3 alfred.py [SERIES ...]   -> <out>/alfred_<SERIES>.parquet"""
import csv, io, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from net import get, OUT, Refused
CUTD = "2025-06-30"
# id: (unit, publisher, official New York time or None, years looked back per vintage, first vintage, kind)
S = {
 "CPIAUCSL": ("index", "BLS", "08:30", 6, "1994", "actual"), "CPILFESL": ("index", "BLS", "08:30", 6, "1996", "actual"),
 "CPIAUCNS": ("index", "BLS", "08:30", 2, "1996", "actual"), "CPILFENS": ("index", "BLS", "08:30", 2, "1996", "actual"),
 "PAYEMS": ("thousand", "BLS", "08:30", 6, "1994", "actual"), "UNRATE": ("pct", "BLS", "08:30", 6, "1994", "actual"),
 "CES0500000003": ("USD/hour", "BLS", "08:30", 6, "2006", "actual"), "PPIFIS": ("index", "BLS", "08:30", 6, "2014", "actual"),
 "ICSA": ("claims", "DOL", "08:30", 1, "2009", "actual"),
 "PCEPI": ("index", "BEA", "08:30", 6, "2000", "actual"), "PCEPILFE": ("index", "BEA", "08:30", 6, "2000", "actual"),
 "GDPC1": ("bn chained USD", "BEA", "08:30", 6, "1994", "actual"), "A191RL1Q225SBEA": ("pct saar", "BEA", "08:30", 6, "2010", "actual"),
 "RSAFS": ("mn USD", "Census", "08:30", 6, "2001", "actual"), "RSFSXMV": ("mn USD", "Census", "08:30", 6, "2001", "actual"),
 "INDPRO": ("index", "Fed G.17", "09:15", 6, "1997", "actual"), "HOUST": ("thousand", "Census", "08:30", 6, "1999", "actual"),
 "DGORDER": ("mn USD", "Census", "08:30", 6, "1999", "actual"),
 "JTSJOL": ("thousand", "BLS", "10:00", 6, "2010", "actual"), "NAPM": ("index", "ISM", "10:00", 6, "1997", "actual"),
 "MICH": ("pct", "University of Michigan", None, 2, "1998", "forecast"), "UMCSENT": ("index", "University of Michigan", None, 2, "1998", "actual"),
 "GDPNOW": ("pct saar", "Atlanta Fed", None, 2, "2014", "forecast"), "STLENI": ("pct saar", "St. Louis Fed", None, 2, "2013", "forecast"),
 "EXPINF1YR": ("pct", "Cleveland Fed", None, 1, "2010", "forecast"),
 "FEDTARMD": ("pct", "FOMC projections", None, 9, "2012", "forecast"), "PCECTPICTM": ("pct", "FOMC projections", None, 9, "2012", "forecast"),
}

# Personal income (PCE prices) came out at 10:00, not 08:30, on these days (embargo line of the release itself, 2010 to June 2025)
TEN = {"PCEPI", "PCEPILFE"}, {"2014-12-23", "2016-02-26", "2016-12-22", "2018-12-21", "2019-11-27", "2019-12-20", "2020-11-25", "2021-11-24", "2024-11-27", "2025-04-30"}


def vintages(sid):
    page = get(f"https://alfred.stlouisfed.org/series/downloaddata?seid={sid}").decode("utf-8", "replace")
    return sorted(set(re.findall(r'value="(\d{4}-\d\d-\d\d)">\s*\1', page)))


def load_series(sid):
    unit, src, hhmm, back, start, kind = S[sid]
    vin = [v for v in vintages(sid) if start <= v <= CUTD]
    last, rows, newest = {}, [], ""
    # the site answers at most 12 vintages per request and takes about 10 seconds each: three requests at a time
    chunks = [vin[k:k + 12] for k in range(0, len(vin), 12)]
    cos = [[f"{int(v[:4]) - back}-01-01" for v in ch] for ch in chunks]
    urls = [f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={','.join([sid] * len(ch))}&vintage_date={','.join(ch)}&cosd={','.join(co)}"
            for ch, co in zip(chunks, cos)]
    with ThreadPoolExecutor(3) as ex:
        list(ex.map(get, urls))
    for ch, co, url in zip(chunks, cos, urls):
        b = get(url); h = pit.sha(b); r = list(csv.reader(io.StringIO(b.decode())))
        vd = [x.rsplit("_", 1)[1] for x in r[0][1:]]
        assert [v.replace("-", "") for v in ch] == vd, (sid, ch, vd)
        for c, v in enumerate(ch, 1):
            for x in r[1:]:
                if x[c] in ("", ".") or x[0] < co[c - 1]:
                    continue
                val = float(x[c])
                if last.get(x[0]) != val:
                    rows.append((x[0], v, val, h, x[0] > newest))
                    last[x[0]] = val
            newest = max([newest] + list(last))
    d = pd.DataFrame(rows, columns=["event_time", "vintage", "value", "sha256", "first_print"])
    # first_print: a period newer than anything in earlier vintages. The first vintage held counts only for its newest period.
    d.loc[(d.vintage == vin[0]) & (d.event_time < d[d.vintage == vin[0]].event_time.max()), "first_print"] = False
    # hhmm known: official fixed hour. Otherwise the day only, usable from the end of the New York day.
    d["release_time_utc"] = pit.ny(d.vintage, hhmm or "00:00")
    if sid in TEN[0]:
        d["release_time_utc"] = d.release_time_utc.where(~d.vintage.isin(TEN[1]), pit.ny(d.vintage, "10:00"))
    if hhmm is None:
        d["available_time_utc"] = pit.ny(d.vintage, "23:59")
    d = pit.make(d, series_id=f"alfred.{sid}", unit=unit, kind=kind, source=src,
                 source_url=f"https://alfred.stlouisfed.org/series?seid={sid}", stamp_quality="scheduled" if hhmm else "day_only")
    pit.write(d, f"{OUT}/alfred_{sid}.parquet")
    print(sid, "vintages", len(vin), "rows", len(d), "first prints", int(d.first_print.sum()), vin[0], vin[-1], flush=True)


if __name__ == "__main__":
    ORDER = ["CPIAUCSL", "GDPNOW", "PAYEMS", "UNRATE", "CPILFESL", "GDPC1", "A191RL1Q225SBEA", "PCEPILFE", "RSAFS", "ICSA", "MICH", "STLENI"]
    for s in sys.argv[1:] or ORDER + [x for x in S if x not in ORDER]:
        try:
            load_series(s)
        except (Refused, RuntimeError, AssertionError, IndexError) as e:
            print("FAILED", s, repr(e)[:200], flush=True)
