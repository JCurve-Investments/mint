#!/usr/bin/env python3
"""Gold long-history point-in-time series (2000 onward), stored in the Time Machine PIT store.

All series written here end on 2025-06-30: rows dated in the locked holdout (2025-07-01 onward)
are DROPPED before saving, so these files cannot leak holdout data even by accident.
Names carry the suffix `_lh` (long history) and never overwrite the existing series.

Availability rules (same as research/timemachine/data/pit.py):
  * Yahoo daily bar for date D: D+1 00:00 UTC.
  * FRED daily value for D: next business day 22:00 UTC.
  * CFTC legacy COT, Tuesday position D: D+4 00:00 UTC; weeks with a US federal holiday: D+7.
    Report dates before 2001-01-01: D+14 (conservative; the 1990s release schedule was not
    always the Friday one).

Run: python3 research/gold/data_gold.py
"""
import os, sys, json, time, datetime as dt, urllib.request
from urllib.parse import urlencode

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "timemachine", "data"))
import pit

CUTOFF = dt.date(2025, 7, 1)  # first holdout day: nothing on or after it is stored
P1 = 946684800  # 2000-01-01 00:00 UTC
YAHOO_LH = {
    "y_gold_fut_lh": ("GC=F", "COMEX gold front-month future (continuous, unadjusted), long history"),
    "y_dxy_lh": ("DX-Y.NYB", "US dollar index, long history"),
    "y_vix_lh": ("^VIX", "VIX, long history"),
    "y_irx_lh": ("^IRX", "US 13-week bill yield, long history (funding sensitivity)"),
}


def fetch_yahoo_lh(name, ticker, desc):
    q = urlencode({"period1": P1, "period2": int(dt.datetime(2025, 7, 2, tzinfo=pit.UTC).timestamp()), "interval": "1d",
                   "events": "div,splits", "includeAdjustedClose": "true"})
    j = json.loads(pit.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(ticker)}?{q}"))
    r = j["chart"]["result"][0]
    ts, qd = r.get("timestamp") or [], r["indicators"]["quote"][0]
    adj = (r["indicators"].get("adjclose") or [{}])[0].get("adjclose") or [None] * len(ts)
    off = r["meta"].get("gmtoffset", 0)
    rows = {}
    for i, t in enumerate(ts):
        c = qd["close"][i]
        if c is None:
            continue
        d = dt.datetime.fromtimestamp(t + off, pit.UTC).date()
        if d >= CUTOFF:
            continue
        avail = dt.datetime.combine(d + dt.timedelta(days=1), dt.time(0, 0), pit.UTC)
        rows[d] = {"t": d.isoformat() + "T00:00:00Z", "available_at": pit.iso(avail),
                   "open": qd["open"][i], "high": qd["high"][i], "low": qd["low"][i], "close": c,
                   "adjclose": adj[i], "volume": qd["volume"][i]}
    pit.save(name, ["open", "high", "low", "close", "adjclose", "volume"], rows.values(),
             {"source": "Yahoo Finance chart API", "ticker": ticker, "desc": desc,
              "rule": "daily bar for date D available D+1 00:00 UTC; rows on/after 2025-07-01 dropped (holdout)",
              "caveat": "use close for signals; GC=F is an unadjusted continuous front-month series (roll jumps included)"})


def fetch_fred_lh(name, sid):
    import csv, io
    txt = pit.get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", ua=False).decode()
    rows = []
    for rec in csv.DictReader(io.StringIO(txt)):
        k = [c for c in rec if c not in ("observation_date", "DATE")][0]
        v = rec[k]
        if v in (".", ""):
            continue
        d = dt.date.fromisoformat(rec.get("observation_date") or rec.get("DATE"))
        if d >= CUTOFF:
            continue
        avail = dt.datetime.combine(pit.next_bday(d), dt.time(22, 0), pit.UTC)
        rows.append({"t": d.isoformat() + "T00:00:00Z", "available_at": pit.iso(avail), "value": float(v)})
    pit.save(name, ["value"], rows, {"source": "FRED fredgraph.csv", "series": sid,
                                     "rule": "value for D available next business day 22:00 UTC; rows on/after 2025-07-01 dropped",
                                     "caveat": "latest vintage only (rarely revised Treasury series)"})


def holidays(y0=1986, y1=2026):
    out = set()
    for y in range(y0, y1 + 1):
        out |= {dt.date(y, 1, 1), dt.date(y, 7, 4), dt.date(y, 12, 25), dt.date(y, 11, 11)}

        def nth(month, n, wd=0):
            d = dt.date(y, month, 1)
            d += dt.timedelta(days=(wd - d.weekday()) % 7)
            return d + dt.timedelta(weeks=n - 1)
        out |= {nth(1, 3), nth(2, 3), nth(9, 1), nth(10, 2), nth(11, 4, 3)}
        last = dt.date(y, 5, 31)
        out.add(last - dt.timedelta(days=last.weekday()))
        if y >= 2021:
            out.add(dt.date(y, 6, 19))
    return out


HOL = holidays()


def cot_available(d):
    if d < dt.date(2001, 1, 1):
        return dt.datetime.combine(d + dt.timedelta(days=14), dt.time(0, 0), pit.UTC)
    late = any(h in HOL for h in (d + dt.timedelta(days=k) for k in range(-1, 4)))
    return dt.datetime.combine(d + dt.timedelta(days=7 if late else 4), dt.time(0, 0), pit.UTC)


def fetch_cot_legacy_lh():
    base = "https://publicreporting.cftc.gov/resource/6dca-aqww.json"
    q = urlencode({"$where": "cftc_contract_market_code='088691' AND report_date_as_yyyy_mm_dd < '2025-07-01'",
                   "$order": "report_date_as_yyyy_mm_dd", "$limit": 5000,
                   "$select": "report_date_as_yyyy_mm_dd,open_interest_all,noncomm_positions_long_all,noncomm_positions_short_all,"
                              "comm_positions_long_all,comm_positions_short_all"})
    data = json.loads(pit.get(base + "?" + q))
    rows = {}
    for x in data:
        d = dt.date.fromisoformat(x["report_date_as_yyyy_mm_dd"][:10])
        if d >= CUTOFF:
            continue
        g = lambda k: float(x.get(k) or 0)
        rows[d] = {"t": d.isoformat() + "T00:00:00Z", "available_at": pit.iso(cot_available(d)),
                   "open_interest": g("open_interest_all"),
                   "nc_long": g("noncomm_positions_long_all"), "nc_short": g("noncomm_positions_short_all"),
                   "comm_long": g("comm_positions_long_all"), "comm_short": g("comm_positions_short_all")}
    pit.save("c_gold_cot_legacy_lh", ["open_interest", "nc_long", "nc_short", "comm_long", "comm_short"], rows.values(),
             {"source": "CFTC legacy futures-only (6dca-aqww)", "contract": "088691 gold COMEX",
              "rule": "Tuesday position available D+4 00:00 UTC (holiday weeks D+7; report dates before 2001: D+14); rows on/after 2025-07-01 dropped"})


def fetch_all():
    failed = []
    jobs = [(fetch_yahoo_lh, a) for a in ((n, t, d) for n, (t, d) in YAHOO_LH.items())]
    jobs += [(fetch_fred_lh, ("f_dfii10_lh", "DFII10")), (fetch_cot_legacy_lh, ())]
    for fn, args in jobs:
        try:
            fn(*args)
        except Exception as e:
            failed.append(f"{fn.__name__}{args[:1]}: {e}")
            print("FAILED", failed[-1])
        time.sleep(1)
    return failed


if __name__ == "__main__":
    sys.exit(1 if fetch_all() else 0)
