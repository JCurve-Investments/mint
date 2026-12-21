"""ANT-1 data fetch (free public sources). Writes research/hybrid/anticipation/data/*.json.gz.
  cleveland  : Cleveland Fed daily inflation nowcasts per target month (archive file nowcast_month.json)
  alfred     : first prints + first-vintage dates for CPIAUCSL, CPILFESL, PAYEMS, ADPMNUSNERSA; latest GASREGW, ICSA
  kalshi     : hourly candles (last 4 days before close) for every strike of Kalshi CPI/core/payroll/Fed events
               released on or before 2025-06-30 (holdout locked: later events are not fetched)
Usage: python3 fetch.py [cleveland|alfred|kalshi ...]"""
import os, sys, re, io, csv, json, gzip, time, datetime as dt, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "data")
UA = {"User-Agent": "Mozilla/5.0 (research)"}
DEV_END = dt.datetime(2025, 6, 30, 23, 59, tzinfo=dt.timezone.utc)


def get(url, ua=True, tries=6):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA if ua else {}), timeout=90) as r:
                return r.read()
        except Exception as e:
            if k == tries - 1:
                raise
            time.sleep(2 * (k + 1) + (5 if "429" in str(e) else 0))


def dump(name, obj):
    os.makedirs(OUT, exist_ok=True)
    with gzip.open(os.path.join(OUT, name + ".json.gz"), "wt") as f:
        json.dump(obj, f)


def cleveland():
    d = json.loads(get("https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/nowcast_month.json?sc_lang=en"))
    rows = []
    for blk in d:
        ty, tm = map(int, blk["chart"]["subcaption"].split("-"))
        cats = blk["categories"][0]["category"]
        dates = []
        for c in cats:
            if c.get("vline"):
                continue
            mo, da = map(int, c["label"].split("/"))
            yr = ty + 1 if mo < tm - 6 else (ty - 1 if mo > tm + 6 else ty)
            dates.append(dt.date(yr, mo, da).isoformat())
        ser = {s["seriesname"]: [x.get("value", "") for x in s["data"]] for s in blk["dataset"]}
        for i, day in enumerate(dates):
            r = {"target": f"{ty:04d}-{tm:02d}", "date": day}
            for k, col in (("CPI Inflation", "cpi"), ("Core CPI Inflation", "core"), ("Actual CPI Inflation", "cpi_actual"),
                           ("Actual Core CPI Inflation", "core_actual")):
                v = ser.get(k, [""] * len(dates))
                v = v[i] if i < len(v) else ""
                r[col] = float(v) if v not in ("", None) else None
            rows.append(r)
    dump("cleveland_nowcast", {"fetched": dt.datetime.now(dt.timezone.utc).isoformat(), "comment": d[0]["chart"].get("_comment"), "rows": rows})
    print("cleveland", len(rows))


def alfred_first_prints(sid, start="2000-01-01"):
    page = get(f"https://alfred.stlouisfed.org/series/downloaddata?seid={sid}", ua=False).decode("utf-8", "replace")
    vint = sorted({v for v in re.findall(r'value="(\d{4}-\d\d-\d\d)">\1<', page) if v >= start})
    first = {}
    for k in range(0, len(vint), 10):
        chunk = vint[k:k + 10]
        url = (f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={','.join([sid] * len(chunk))}"
               f"&vintage_date={','.join(chunk)}&cosd={','.join(['1995-01-01'] * len(chunk))}")
        recs = list(csv.reader(io.StringIO(get(url, ua=False).decode())))
        head = recs[0]
        assert len(head) == len(chunk) + 1, (sid, chunk[0], len(head))
        prev = [None] * len(head)
        for row in recs[1:]:
            for c, val in enumerate(row[1:], 1):
                if val not in ("", "."):
                    v = dt.datetime.strptime(head[c].rsplit("_", 1)[1], "%Y%m%d").date().isoformat()
                    if row[0] not in first or v < first[row[0]][0]:
                        first[row[0]] = (v, float(val), prev[c])  # prev = previous observation in the SAME vintage
                    prev[c] = float(val)
                else:
                    prev[c] = None
        print("  ", sid, chunk[0], flush=True)
        time.sleep(0.3)
    print(" ", sid, len(vint), "vintages", flush=True)
    return {m: {"vintage": v, "value": x, "prev_same_vintage": pv} for m, (v, x, pv) in sorted(first.items())}


def alfred_latest(sid):
    recs = list(csv.reader(io.StringIO(get(f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={sid}", ua=False).decode())))
    return {r[0]: float(r[1]) for r in recs[1:] if r[1] not in ("", ".")}


def alfred():
    out = {}
    for sid, st in (("CPIAUCSL", "2000-01-01"), ("CPILFESL", "2000-01-01"), ("PAYEMS", "2000-01-01"), ("ADPMNUSNERSA", "2022-01-01")):
        out[sid] = alfred_first_prints(sid, st)
    for sid in ("GASREGW", "ICSA"):
        out[sid] = alfred_latest(sid)
    dump("alfred", out)
    print("alfred", {k: len(v) for k, v in out.items()})


KB = "https://api.elections.kalshi.com/trade-api/v2"
CUT = dt.datetime(2026, 10, 18, tzinfo=dt.timezone.utc)


def kget(p):
    for k in range(8):
        try:
            time.sleep(0.3)
            return json.loads(get(KB + p, tries=1))
        except Exception as e:
            if "429" in str(e) or "timed out" in str(e) or "Remote" in str(e):
                time.sleep(2 * (k + 1)); continue
            return {"err": str(e)[:200]}
    return {"err": "retries"}


def kalshi():
    src = json.load(open(os.path.join(HERE, "..", "..", "stage5", "kalshi.json")))
    path = os.path.join(OUT, "kalshi_candles.json.gz")
    out = json.load(gzip.open(path, "rt")) if os.path.exists(path) else {}
    for et, e in src.items():
        closes = [dt.datetime.fromisoformat(m["close"].replace("Z", "+00:00")) for m in e["markets"]]
        if not closes or min(closes) > DEV_END:  # holdout locked
            continue
        if et in out:
            continue
        rows = []
        for m in e["markets"]:
            ct = dt.datetime.fromisoformat(m["close"].replace("Z", "+00:00")); c = int(ct.timestamp())
            p = f"/historical/markets/{m['ticker']}/candlesticks" if ct < CUT else f"/series/{e['series']}/markets/{m['ticker']}/candlesticks"
            cs = kget(f"{p}?start_ts={c - 86400 * 4}&end_ts={c}&period_interval=60").get("candlesticks", [])
            keep = []
            for x in cs:
                g = lambda d: (d or {}).get("close", (d or {}).get("close_dollars"))
                keep.append([x["end_period_ts"], g(x.get("yes_bid")), g(x.get("yes_ask")), g(x.get("price")), x.get("volume")])
            rows.append({k: m.get(k) for k in ("ticker", "type", "floor", "cap", "label", "result", "value", "close", "p")} | {"candles": keep})
        out[et] = {"series": e["series"], "title": e.get("title"), "markets": rows}
        print(et, len(rows), sum(len(r["candles"]) for r in rows), flush=True)
        with gzip.open(path, "wt") as f:
            json.dump(out, f)
    print("kalshi events", len(out))


if __name__ == "__main__":
    for job in sys.argv[1:] or ["cleveland", "alfred", "kalshi"]:
        globals()[job]()
