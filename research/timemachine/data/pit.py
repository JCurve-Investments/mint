#!/usr/bin/env python3
"""MINT Time Machine - point-in-time (PIT) data store.

Every stored row carries `available_at` (UTC, ISO 8601): the earliest moment a
trader could have known that value. Features and simulations must read data
only through `load(name, as_of)`, which never returns a row whose
available_at is later than as_of.

Decision clock used by the simulator: once a day at 00:00 UTC. Availability
rules (conservative by design):
  * Yahoo daily bars for date D (crypto and US markets alike): D+1 00:00 UTC.
    US markets close 20:00-22:00 UTC, crypto closes at 24:00 UTC.
  * Kraken Futures daily candles opening at t: t + 1 day.
  * Kraken open interest daily point at t: t + 1 day.
  * Kraken funding rate stamped t: t (it is published for the hour that starts at t).
  * FRED daily series for D: D+1 22:00 UTC (H.15/Treasury post the next business
    day; weekends handled by using the next business day).
  * CFTC COT, position as of Tuesday D: D+4 00:00 UTC (normal release is Friday
    15:30 ET; holiday weeks release Monday, so those weeks get D+7 00:00 UTC).

Usage:
  python3 research/timemachine/data/pit.py fetch      # (re)download everything
  python3 research/timemachine/data/pit.py coverage   # print the coverage table
  python3 research/timemachine/data/pit.py fetch-phase1 [jk.csv]  # Phase 1 free sources (21 Dec 2026)
  python3 research/timemachine/data/pit.py repair-dates  # one-off DST/COT date repair of stored files (21 Dec 2026)
Store: research/timemachine/data/store/<name>.csv.gz
"""
import csv, gzip, io, json, os, sys, time, urllib.request, datetime as dt
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(HERE, "store")
UTC = dt.timezone.utc
UA = {"User-Agent": "Mozilla/5.0 (research client)"}

YAHOO = {  # name -> (ticker, what it is)
    "y_btc": ("BTC-USD", "Bitcoin spot, USD (Yahoo, UTC day)"),
    "y_paxg": ("PAXG-USD", "PAX Gold token, USD"),
    "y_gold_fut": ("GC=F", "COMEX gold front-month future"),
    "y_gld": ("GLD", "SPDR gold ETF"),
    "y_tip": ("TIP", "TIPS ETF"),
    "y_dxy": ("DX-Y.NYB", "US dollar index"),
    "y_tnx": ("^TNX", "US 10y yield x10"),
    "y_irx": ("^IRX", "US 13-week bill yield"),
    "y_vix": ("^VIX", "VIX"),
    "y_spy": ("SPY", "S&P 500 ETF"),
    "y_ibit": ("IBIT", "iShares Bitcoin ETF (2024-01 onward)"),
}
FRED = {"f_dfii10": "DFII10", "f_t10yie": "T10YIE", "f_dgs10": "DGS10"}
KRAKEN = {"BTC": "PF_XBTUSD", "PAXG": "PF_PAXGUSD"}


def iso(t):
    return t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def yahoo_trade_date(ts, meta):
    """Exchange-local trading date of a Yahoo daily bar.

    Yahoo stamps futures/index daily bars (GC=F, DX-Y.NYB) at 00:00 exchange time. The old code added the
    fetch-time `gmtoffset` (EST, -5 h) to every bar, so during US daylight saving time (EDT, -4 h) each bar
    was dated ONE DAY EARLY (Sunday bars, no Friday bars): a look-ahead leak. Fixed 21 Dec 2026 (Phase 0):
    use the exchange's own time zone, DST-aware, for every timestamp."""
    tz = meta.get("exchangeTimezoneName")
    if tz:
        return dt.datetime.fromtimestamp(ts, ZoneInfo(tz)).date()
    return dt.datetime.fromtimestamp(ts + meta.get("gmtoffset", 0), UTC).date()  # no zone given: old behaviour


def get(url, tries=4, ua=True):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA if ua else {}), timeout=60) as r:
                return r.read()
        except Exception as e:  # network hiccup: back off and retry
            if k == tries - 1:
                raise
            time.sleep(2 * (k + 1))


def save(name, fields, rows, meta):
    os.makedirs(STORE, exist_ok=True)
    rows = sorted(rows, key=lambda r: (r["t"], r["available_at"]))
    with gzip.open(os.path.join(STORE, name + ".csv.gz"), "wt", newline="") as f:
        w = csv.DictWriter(f, ["t", "available_at"] + fields)
        w.writeheader()
        w.writerows(rows)
    meta = dict(meta, name=name, rows=len(rows), first=rows[0]["t"] if rows else None,
                last=rows[-1]["t"] if rows else None, fetched_at=iso(dt.datetime.now(UTC)))
    with open(os.path.join(STORE, name + ".meta.json"), "w") as f:
        json.dump(meta, f, indent=1)
    print(f"{name:14s} {len(rows):6d} rows  {meta['first']} .. {meta['last']}")


# ---------------------------------------------------------------- fetchers
def fetch_yahoo(name, ticker, desc):
    q = urlencode({"period1": 1388534400, "period2": int(time.time()) + 86400, "interval": "1d",
                   "events": "div,splits", "includeAdjustedClose": "true"})
    j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(ticker)}?{q}"))
    r = j["chart"]["result"][0]
    ts, qd = r.get("timestamp") or [], r["indicators"]["quote"][0]
    adj = (r["indicators"].get("adjclose") or [{}])[0].get("adjclose") or [None] * len(ts)
    rows, today = {}, dt.datetime.now(UTC).date()
    for i, t in enumerate(ts):
        c = qd["close"][i]
        if c is None:
            continue
        d = yahoo_trade_date(t, r["meta"])  # exchange-local trading date (DST-aware)
        if d >= today:  # today's bar is still forming: not a finished daily close
            continue
        avail = dt.datetime.combine(d + dt.timedelta(days=1), dt.time(0, 0), UTC)
        rows[d] = {"t": d.isoformat() + "T00:00:00Z", "available_at": iso(avail),
                   "open": qd["open"][i], "high": qd["high"][i], "low": qd["low"][i], "close": c,
                   "adjclose": adj[i], "volume": qd["volume"][i]}
    save(name, ["open", "high", "low", "close", "adjclose", "volume"], rows.values(),
         {"source": "Yahoo Finance chart API", "ticker": ticker, "desc": desc,
          "rule": "daily bar for date D available D+1 00:00 UTC; forming bar excluded",
          "caveat": "adjclose is back-adjusted by Yahoo (uses later dividends) - use close for signals, adjclose only for total-return P&L"})


def fetch_kraken_candles(asset, sym):
    for kind in ("trade", "spot"):
        j = json.loads(get(f"https://futures.kraken.com/api/charts/v1/{kind}/{sym}/1d?from=1500000000&to={int(time.time())}"))
        rows, now = [], dt.datetime.now(UTC)
        for c in j["candles"]:
            t = dt.datetime.fromtimestamp(c["time"] / 1000, UTC)
            if t + dt.timedelta(days=1) > now:
                continue
            rows.append({"t": iso(t), "available_at": iso(t + dt.timedelta(days=1)),
                         "open": c["open"], "high": c["high"], "low": c["low"], "close": c["close"],
                         "volume": c.get("volume")})
        save(f"k_{asset.lower()}_{'perp' if kind == 'trade' else 'index'}_1d",
             ["open", "high", "low", "close", "volume"], rows,
             {"source": "Kraken Futures charts API", "symbol": sym, "tick": kind,
              "rule": "candle opening at t available t+1d"})


def fetch_kraken_funding(asset, sym):
    j = json.loads(get(f"https://futures.kraken.com/derivatives/api/v4/historicalfundingrates?symbol={sym}"))
    rows = []
    for x in j["rates"]:
        t = dt.datetime.strptime(x["timestamp"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=UTC)
        rows.append({"t": iso(t), "available_at": iso(t), "funding_rate": x["fundingRate"],
                     "relative_funding_rate": x["relativeFundingRate"]})
    save(f"k_{asset.lower()}_funding_1h", ["funding_rate", "relative_funding_rate"], rows,
         {"source": "Kraken Futures historicalfundingrates", "symbol": sym,
          "rule": "rate stamped t available at t", "caveat": "API returns only about the last year"})


def fetch_kraken_oi(asset, sym):
    j = json.loads(get(f"https://futures.kraken.com/api/charts/v1/analytics/{sym}/open-interest?interval=86400&since=1500000000"))
    r = j["result"]
    rows, now = [], dt.datetime.now(UTC)
    for i, ts in enumerate(r["timestamp"]):
        t = dt.datetime.fromtimestamp(ts, UTC)
        if t + dt.timedelta(days=1) > now:
            continue
        v = r["data"][i] if not isinstance(r["data"], dict) else None
        if isinstance(v, list):
            v = v[-1]
        rows.append({"t": iso(t), "available_at": iso(t + dt.timedelta(days=1)), "open_interest": v})
    save(f"k_{asset.lower()}_oi_1d", ["open_interest"], rows,
         {"source": "Kraken Futures analytics open-interest", "symbol": sym, "rule": "point at t available t+1d"})


def next_bday(d):
    d += dt.timedelta(days=1)
    while d.weekday() >= 5:
        d += dt.timedelta(days=1)
    return d


def fetch_fred(name, sid):
    txt = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", ua=False).decode()  # FRED rejects browser-like UAs
    rows = []
    for rec in csv.DictReader(io.StringIO(txt)):
        k = [c for c in rec if c != "observation_date" and c != "DATE"][0]
        v = rec[k]
        if v in (".", ""):
            continue
        d = dt.date.fromisoformat(rec.get("observation_date") or rec.get("DATE"))
        avail = dt.datetime.combine(next_bday(d), dt.time(22, 0), UTC)
        rows.append({"t": d.isoformat() + "T00:00:00Z", "available_at": iso(avail), "value": float(v)})
    save(name, ["value"], rows, {"source": "FRED fredgraph.csv", "series": sid,
                                 "rule": "value for D available next business day 22:00 UTC",
                                 "caveat": "latest vintage only (ALFRED not reachable); these Treasury-derived daily series are rarely revised"})


def fetch_cot_gold():
    base = "https://publicreporting.cftc.gov/resource/72hh-3qpy.json"
    q = urlencode({"$where": "cftc_contract_market_code='088691'", "$order": "report_date_as_yyyy_mm_dd",
                   "$limit": 5000, "$select": "report_date_as_yyyy_mm_dd,open_interest_all,m_money_positions_long_all,"
                   "m_money_positions_short_all,prod_merc_positions_long,prod_merc_positions_short,swap_positions_long_all,swap__positions_short_all"})
    data = json.loads(get(base + "?" + q))
    rows = []
    for x in data:
        d = dt.date.fromisoformat(x["report_date_as_yyyy_mm_dd"][:10])
        avail = cot_available(d)
        g = lambda k: float(x.get(k) or 0)
        rows.append({"t": d.isoformat() + "T00:00:00Z", "available_at": iso(avail),
                     "open_interest": g("open_interest_all"),
                     "mm_long": g("m_money_positions_long_all"), "mm_short": g("m_money_positions_short_all"),
                     "prod_long": g("prod_merc_positions_long"), "prod_short": g("prod_merc_positions_short"),
                     "swap_long": g("swap_positions_long_all"), "swap_short": g("swap__positions_short_all")})
    save("c_gold_cot", ["open_interest", "mm_long", "mm_short", "prod_long", "prod_short", "swap_long", "swap_short"],
         rows, {"source": "CFTC disaggregated futures-only (72hh-3qpy)", "contract": "088691 gold COMEX",
                "rule": "Tuesday position available Saturday 00:00 UTC (holiday weeks: next Tuesday)"})


def fetch_binance_funding_hf():
    """Binance BTCUSDT perp funding (8h), May 2021 - Feb 2026, from a public Hugging Face mirror (MIT).
    Third-party copy: cross-checked against Kraken over the overlap (Dec 2025 - Feb 2026: corr 0.71, mean 3.3% vs 4.4%/yr)."""
    import pandas as pd  # needs pyarrow
    url = "https://huggingface.co/datasets/Torch-Trade/btcusdt_perp_funding_8h_05_2021_to_02_2026/resolve/main/data/train-00000-of-00001.parquet"
    df = pd.read_parquet(io.BytesIO(get(url)))
    rows = []
    for t, r in zip(df["timestamp"], df["funding_rate"]):
        t = t.to_pydatetime().replace(tzinfo=UTC, microsecond=0)
        rows.append({"t": iso(t), "available_at": iso(t), "funding_rate_8h": float(r)})
    save("b_btc_funding_8h", ["funding_rate_8h"], rows,
         {"source": "Hugging Face Torch-Trade/btcusdt_perp_funding_8h_05_2021_to_02_2026 (mirror of Binance public data)",
          "rule": "rate settled at t available at t",
          "caveat": "third-party mirror, Binance not Kraken; used only as a funding proxy where Kraken history is missing"})


def _holidays():
    out = set()
    for y in range(1986, 2031):
        out |= {dt.date(y, 1, 1), dt.date(y, 7, 4), dt.date(y, 12, 25), dt.date(y, 11, 11)}
        # Monday holidays: MLK (3rd Mon Jan), Presidents (3rd Mon Feb), Memorial (last Mon May), Labor (1st Mon Sep), Columbus (2nd Mon Oct)
        def nth(month, n, wd=0):
            d = dt.date(y, month, 1)
            d += dt.timedelta(days=(wd - d.weekday()) % 7)
            return d + dt.timedelta(weeks=n - 1)
        out |= {nth(1, 3), nth(2, 3), nth(9, 1), nth(10, 2), nth(11, 4, 3)}  # Thanksgiving = 4th Thu Nov
        last = dt.date(y, 5, 31)
        out.add(last - dt.timedelta(days=last.weekday()))
        if y >= 2021:
            out.add(dt.date(y, 6, 19))
    return out


US_HOLIDAYS = _holidays()


def cot_available(d):
    """When a COT report with position date D could first be used (00:00 UTC on the returned day).
    Normal: Tuesday position, released Friday 15:30 ET -> D+4 (Saturday 00:00 UTC).
    Weeks with a US federal holiday release later -> D+7.
    Non-Tuesday position dates (holiday schedules, e.g. Mon 2020-12-21 released Mon 28 Dec) -> D+8,
    conservative; the old rule let a few of these through up to 3 days early (Phase 0 audit, 21 Dec 2026).
    Position dates before 2001 -> D+14 (the 1990s release schedule was not always the Friday one)."""
    if d < dt.date(2001, 1, 1):
        k = 14
    elif d.weekday() != 1:
        k = 8
    else:
        k = 7 if any(h in US_HOLIDAYS for h in (d + dt.timedelta(days=j) for j in range(-1, 4))) else 4
    return dt.datetime.combine(d + dt.timedelta(days=k), dt.time(0, 0), UTC)


def dst_shift(d):
    """Map a date written by the OLD Yahoo fetcher (fixed EST offset) to the true New York trading date:
    +1 day whenever New York is on EDT at 00:00 of that next day. Used only by repair_dates()."""
    n = d + dt.timedelta(days=1)
    return n if dt.datetime(n.year, n.month, n.day, tzinfo=ZoneInfo("America/New_York")).utcoffset() == dt.timedelta(hours=-4) else d


# Series written by the old fetcher with bars stamped 00:00 New York time (checked: weekday counts by DST state).
DST_BUGGED = ("y_gold_fut", "y_dxy", "y_gold_fut_lh", "y_dxy_lh")
COT_SERIES = ("c_gold_cot", "c_gold_cot_legacy_lh")


def _write_raw(name, rows, meta_update):
    fields = list(rows[0].keys())
    rows = sorted(rows, key=lambda r: (r["t"], r["available_at"]))
    with gzip.open(os.path.join(STORE, name + ".csv.gz"), "wt", newline="") as f:
        w = csv.DictWriter(f, fields)
        w.writeheader()
        w.writerows(rows)
    mp = os.path.join(STORE, name + ".meta.json")
    meta = json.load(open(mp))
    meta.update(meta_update, rows=len(rows), first=rows[0]["t"], last=rows[-1]["t"])
    json.dump(meta, open(mp, "w"), indent=1)


def repair_dates():
    """One-off, idempotent repair of the stored files (no network needed). Originals are kept in store_legacy_dstbug/.
    * DST_BUGGED Yahoo series: re-date each bar to its New York trading date; available_at = date + 1 day.
    * COT series: recompute available_at with cot_available()."""
    for name in DST_BUGGED:
        with gzip.open(os.path.join(STORE, name + ".csv.gz"), "rt") as f:
            rows = list(csv.DictReader(f))
        if not any(dt.date.fromisoformat(r["t"][:10]).weekday() == 6 for r in rows):
            print(f"{name}: no Sunday bars, already repaired")
            continue
        out = {}
        old_days = {dt.date.fromisoformat(r["t"][:10]) for r in rows}
        kept = 0
        for r in rows:
            d0 = dt.date.fromisoformat(r["t"][:10])
            d = dst_shift(d0)
            # 3 July half-day bars are stamped 09:30 New York, not 00:00, so the old fetcher dated them right.
            # Signature in the old file: a weekday 3 July with no bar on 2 July (a midnight-stamped 3 July bar
            # would have been written as 2 July). Found by re-downloading with the fixed fetcher (21 Dec 2026).
            if (d0.month, d0.day) == (7, 3) and d0.weekday() < 5 and d0 - dt.timedelta(days=1) not in old_days:
                d, kept = d0, kept + 1
            # Verified exception (fresh download, 21 Dec 2026): the old file's only bar near 4 July 2025 was the
            # 4 July bar mislabelled 3 July; its 3 July bar was missing. Holdout period: cannot affect development results.
            if name == "y_gold_fut" and d0 == dt.date(2025, 7, 3):
                d = dt.date(2025, 7, 4)
            r = dict(r, t=d.isoformat() + "T00:00:00Z",
                     available_at=iso(dt.datetime.combine(d + dt.timedelta(days=1), dt.time(0, 0), UTC)))
            assert d not in out, (name, d)
            if name.endswith("_lh") and d >= dt.date(2025, 7, 1):
                continue  # long-history files stop before the holdout; the bug had let the 2025-07-01 bar in as "2025-06-30"
            out[d] = r
        _write_raw(name, list(out.values()), {"date_fix": "2026-12-21: re-dated to New York trading date (DST bug); originals in store_legacy_dstbug/"})
        print(f"{name}: {len(out)} bars re-dated ({kept} half-day 3 July bars kept as stored)")
    for name in COT_SERIES:
        with gzip.open(os.path.join(STORE, name + ".csv.gz"), "rt") as f:
            rows = list(csv.DictReader(f))
        n = 0
        for r in rows:
            a = iso(cot_available(dt.date.fromisoformat(r["t"][:10])))
            n += a != r["available_at"]
            r["available_at"] = a
        _write_raw(name, rows, {"date_fix": "2026-12-21: non-Tuesday position dates available D+8 (was D+4/D+7)"})
        print(f"{name}: {n} availability times changed")
    _CACHE.clear()


def fetch_all():
    jobs = [(fetch_yahoo, (n, t, d)) for n, (t, d) in YAHOO.items()]
    for a, s in KRAKEN.items():
        jobs += [(fetch_kraken_candles, (a, s)), (fetch_kraken_funding, (a, s)), (fetch_kraken_oi, (a, s))]
    jobs += [(fetch_fred, (n, s)) for n, s in FRED.items()] + [(fetch_cot_gold, ()), (fetch_binance_funding_hf, ())]
    failed = []
    for fn, args in jobs:
        try:
            fn(*args)
        except Exception as e:
            failed.append(f"{fn.__name__}{args[:2]}: {e}")
            print("FAILED", failed[-1])
    return failed


# ---------------------------------------------------------------- Phase 1 ingestion (V2-P1 prereg section 0, 21 Dec 2026)
# Free sources only, no keys. Long-history files (suffix _lh) drop every row dated in the locked holdout (>= 2025-07-01).
HOLDOUT = dt.date(2025, 7, 1)
NY = ZoneInfo("America/New_York")
EVENT_START = dt.date(2000, 8, 1)  # release-date files cover 2000-08 .. 2025-06 (prereg section 0)


def fetch_yahoo_lh(name, ticker, desc, start=dt.date(2000, 1, 1)):
    """Yahoo daily bars from `start` to 2025-06-30, dated by exchange-local trading date; available D+1 00:00 UTC."""
    q = urlencode({"period1": int(dt.datetime.combine(start, dt.time(0), UTC).timestamp()),
                   "period2": int(dt.datetime(2025, 7, 2, tzinfo=UTC).timestamp()), "interval": "1d"})
    j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(ticker)}?{q}"))
    r = j["chart"]["result"][0]
    ts, qd = r.get("timestamp") or [], r["indicators"]["quote"][0]
    rows = {}
    for i, t in enumerate(ts):
        c = qd["close"][i]
        if c is None:
            continue
        d = yahoo_trade_date(t, r["meta"])
        if d >= HOLDOUT:
            continue
        rows[d] = {"t": d.isoformat() + "T00:00:00Z", "available_at": iso(dt.datetime.combine(d + dt.timedelta(days=1), dt.time(0), UTC)),
                   "open": qd["open"][i], "high": qd["high"][i], "low": qd["low"][i], "close": c, "volume": qd["volume"][i]}
    save(name, ["open", "high", "low", "close", "volume"], rows.values(),
         {"source": "Yahoo Finance chart API", "ticker": ticker, "desc": desc,
          "rule": "daily bar for New York trading date D available D+1 00:00 UTC; rows on/after 2025-07-01 dropped (holdout)"})


def fetch_fred_lh(name, sid):
    """FRED daily series to 2025-06-30; value for D available next business day 22:00 UTC (same rule as f_dfii10_lh)."""
    txt = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}", ua=False).decode()
    rows = []
    for rec in csv.DictReader(io.StringIO(txt)):
        k = [c for c in rec if c not in ("observation_date", "DATE")][0]
        if rec[k] in (".", ""):
            continue
        d = dt.date.fromisoformat(rec.get("observation_date") or rec.get("DATE"))
        if d >= HOLDOUT:
            continue
        rows.append({"t": d.isoformat() + "T00:00:00Z", "available_at": iso(dt.datetime.combine(next_bday(d), dt.time(22, 0), UTC)),
                     "value": float(rec[k])})
    save(name, ["value"], rows, {"source": "FRED fredgraph.csv", "series": sid,
                                 "rule": "value for D available next business day 22:00 UTC; rows on/after 2025-07-01 dropped",
                                 "caveat": "latest vintage (Treasury market yields are not revised)"})


def alfred_release_dates(sid):
    """{observation month (date, day 1): first ALFRED vintage date containing it}. The first vintage of a month's value is the
    day it was published (BLS release day). Vintages are read in batches of 10 from alfredgraph.csv (every column checked)."""
    import re
    page = get(f"https://alfred.stlouisfed.org/series/downloaddata?seid={sid}", ua=False).decode("utf-8", "replace")
    vint = sorted({dt.date.fromisoformat(v) for v in re.findall(r'value="(\d{4}-\d\d-\d\d)">\1<', page)})
    vint = [v for v in vint if dt.date(2000, 7, 1) <= v <= dt.date(2025, 7, 31)]
    first = {}
    for k in range(0, len(vint), 10):  # the server silently drops columns past about 12 vintages per request
        chunk = vint[k:k + 10]
        url = (f"https://alfred.stlouisfed.org/graph/alfredgraph.csv?id={','.join([sid] * len(chunk))}"
               f"&vintage_date={','.join(v.isoformat() for v in chunk)}&cosd={','.join(['1999-01-01'] * len(chunk))}")
        recs = list(csv.reader(io.StringIO(get(url, ua=False).decode())))
        print(f"  {sid} vintages {chunk[0]}..{chunk[-1]}", flush=True)
        head = recs[0]
        assert len(head) == len(chunk) + 1, (sid, chunk[0], len(head))
        for row in recs[1:]:
            m = dt.date.fromisoformat(row[0])
            for c, val in enumerate(row[1:], 1):
                if val not in ("", "."):
                    v = dt.datetime.strptime(head[c].rsplit("_", 1)[1], "%Y%m%d").date()
                    if m not in first or v < first[m]:
                        first[m] = v
        time.sleep(1)
    return first, vint


def fetch_release_dates(name, sid, what):
    first, vint = alfred_release_dates(sid)
    rows = []
    for m, v in sorted(first.items()):
        if not (EVENT_START <= v < HOLDOUT) or m < dt.date(2000, 7, 1):
            continue
        t = dt.datetime.combine(v, dt.time(8, 30), NY)
        rows.append({"t": iso(t), "available_at": iso(t), "ref_month": m.year * 100 + m.month})
    save(name, ["ref_month"], rows,
         {"source": "ALFRED (alfred.stlouisfed.org) vintage dates of " + sid, "series": sid, "desc": what,
          "rule": "release date = first ALFRED vintage containing the reference month; t = 08:30 New York time on that date; "
                  "available_at = t (the BLS release calendar is published in advance)",
          "fields": "ref_month = reference month as YYYYMM (numeric, the loader reads every field as a number)",
          "vintages_read": len(vint), "caveat": "08:30 ET assumed for every release (BLS standard time for CPI and the Employment Situation)"})


def fetch_fomc_dates(src_csv):
    """Scheduled FOMC decisions 2000-08 .. 2025-06 from the Jarocinski-Karadi surprise file (times in New York time).
    The 3 Mar 2020 emergency cut is excluded (prereg)."""
    rows = []
    with open(src_csv, newline="") as f:
        for rec in csv.DictReader(f):
            if rec["Event"].strip() != "FOMC Rate Decision (Scheduled)":
                continue
            loc = dt.datetime.strptime(rec["start"], "%Y-%m-%d %H:%M:%S")
            if not (EVENT_START <= loc.date() < HOLDOUT) or loc.date() == dt.date(2020, 3, 3):
                continue
            t = loc.replace(tzinfo=NY)
            rows.append({"t": iso(t), "available_at": iso(t), "hhmm_ny": loc.hour * 100 + loc.minute})
    save("e_fomc_release", ["hhmm_ny"], rows,
         {"source": "Jarocinski-Karadi fomc_surprises_jk.csv (github.com/marekjarocinski/jkshocks_update_fed), copy in "
                    "research/causal_pilot/data on branch claude/project-thread-kbd9og",
          "rule": "scheduled FOMC announcement time (New York) converted to UTC; available_at = t (meeting calendar is public in advance); "
                  "2020-03-03 emergency cut and unscheduled events excluded"})


def fetch_deribit_dvol(name="d_btc_dvol_1d", ccy="BTC"):
    """Deribit DVOL (30-day implied volatility index), daily candles; candle opening at t (00:00 UTC) available t+1d."""
    start, now, out = 1609459200000, dt.datetime.now(UTC), {}
    end = int(now.timestamp() * 1000)
    while True:
        j = json.loads(get(f"https://www.deribit.com/api/v2/public/get_volatility_index_data?currency={ccy}"
                           f"&start_timestamp={start}&end_timestamp={end}&resolution=1D"))["result"]
        for ms, o, h, l, c in j["data"]:
            t = dt.datetime.fromtimestamp(ms / 1000, UTC)
            if t + dt.timedelta(days=1) <= now:
                out[t] = {"t": iso(t), "available_at": iso(t + dt.timedelta(days=1)), "open": o, "high": h, "low": l, "close": c}
        if not j.get("continuation"):
            break
        end = j["continuation"]
        time.sleep(0.5)
    save(name, ["open", "high", "low", "close"], out.values(),
         {"source": "Deribit public get_volatility_index_data", "currency": ccy, "resolution": "1D",
          "rule": "daily candle opening at t (00:00 UTC) available t+1d", "caveat": "index starts 2021-03-24"})


BV = "https://data.binance.vision/data/futures/um"


def _bv_csv(url):
    import zipfile
    z = zipfile.ZipFile(io.BytesIO(get(url, ua=False)))
    return list(csv.reader(io.StringIO(z.read(z.namelist()[0]).decode())))


def _bv_keys(prefix):
    import re
    keys, marker = [], ""
    while True:
        x = get(f"https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?prefix={prefix}&marker={marker}", ua=False).decode()
        ks = re.findall(r"<Key>([^<]+\.zip)</Key>", x)
        keys += ks
        if "<IsTruncated>true</IsTruncated>" not in x or not ks:
            return keys
        marker = re.findall(r"<Key>([^<]+)</Key>", x)[-1]


def fetch_binance_vision_funding(name="b_btc_funding_8h_v", sym="BTCUSDT"):
    """Binance USDT-M perp funding from the official bulk files (monthly), from 2020-01. Rate settled at t available at t."""
    rows = {}
    for k in _bv_keys(f"data/futures/um/monthly/fundingRate/{sym}/"):
        for r in _bv_csv("https://data.binance.vision/" + k):
            if not r or not r[0].isdigit():
                continue
            t = dt.datetime.fromtimestamp(int(r[0]) / 1000, UTC).replace(microsecond=0)
            rows[t] = {"t": iso(t), "available_at": iso(t), "funding_rate_8h": float(r[2]), "interval_h": float(r[1])}
        time.sleep(0.2)
    save(name, ["funding_rate_8h", "interval_h"], rows.values(),
         {"source": "Binance Vision bulk files data/futures/um/monthly/fundingRate/" + sym, "symbol": sym,
          "rule": "rate settled at t (calc_time) available at t",
          "caveat": "monthly files only: the current month appears when Binance publishes it"})


def fetch_binance_vision_oi(name="b_btc_oi_1d", sym="BTCUSDT"):
    """Daily open interest from Binance Vision 5-minute `metrics` files (from 2020-09-01): the LAST 5-minute record of UTC day D
    (about 23:55) is the day's value, available D+1 00:00 UTC. Also stores the top-trader / global long-short ratios and taker
    buy/sell ratio at that record."""
    rows, now = {}, dt.datetime.now(UTC)
    for k in _bv_keys(f"data/futures/um/daily/metrics/{sym}/"):
        d = dt.date.fromisoformat(k[-14:-4])
        if dt.datetime.combine(d + dt.timedelta(days=1), dt.time(0), UTC) > now:
            continue
        recs = [r for r in _bv_csv("https://data.binance.vision/" + k)[1:] if r and r[0][:10] == d.isoformat()]
        if not recs:
            continue
        r = max(recs, key=lambda x: x[0])
        f = lambda v: float(v) if v not in ("", None) and float(v) != 0 else None  # a few records carry 0 = missing
        rows[d] = {"t": d.isoformat() + "T00:00:00Z", "available_at": iso(dt.datetime.combine(d + dt.timedelta(days=1), dt.time(0), UTC)),
                   "last_record_min": int(r[0][11:13]) * 60 + int(r[0][14:16]), "open_interest": f(r[2]), "open_interest_usd": f(r[3]),
                   "top_ls_count_ratio": f(r[4]), "top_ls_position_ratio": f(r[5]), "global_ls_ratio": f(r[6]), "taker_buy_sell_ratio": f(r[7])}
    save(name, ["last_record_min", "open_interest", "open_interest_usd", "top_ls_count_ratio", "top_ls_position_ratio",
                "global_ls_ratio", "taker_buy_sell_ratio"], rows.values(),
         {"source": "Binance Vision bulk files data/futures/um/daily/metrics/" + sym, "symbol": sym,
          "rule": "last 5-minute record of UTC day D (about 23:55) available D+1 00:00 UTC",
          "caveat": "open_interest in BTC, open_interest_usd in USDT; last_record_min = minutes after 00:00 UTC of the record used"})


GPR_LAG_DAYS = 14


def fetch_gpr_daily(name="g_gpr_1d"):
    """Caldara-Iacoviello daily geopolitical risk index (needs xlrd). Updated weekly; on 21 Dec 2026 the file ended on 14 Dec
    (7-day lag), so a day's value is treated as available D + 14 days 00:00 UTC (twice the observed lag)."""
    import pandas as pd
    x = pd.read_excel(io.BytesIO(get("https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls")), engine="xlrd")
    rows = []
    for _, r in x.iterrows():
        if pd.isna(r["DAY"]) or pd.isna(r["GPRD"]):
            continue
        d = dt.datetime.strptime(str(int(r["DAY"])), "%Y%m%d").date()
        g = lambda k: float(r[k]) if k in r and not pd.isna(r[k]) else None
        rows.append({"t": d.isoformat() + "T00:00:00Z", "available_at": iso(dt.datetime.combine(d + dt.timedelta(days=GPR_LAG_DAYS), dt.time(0), UTC)),
                     "gprd": g("GPRD"), "gprd_act": g("GPRD_ACT"), "gprd_threat": g("GPRD_THREAT"), "n10d": g("N10D")})
    save(name, ["gprd", "gprd_act", "gprd_threat", "n10d"], rows,
         {"source": "matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls (Caldara and Iacoviello, AER 2022)",
          "rule": f"value for day D available D+{GPR_LAG_DAYS}d 00:00 UTC (weekly updates; observed lag 7 days on 2026-12-21)",
          "caveat": "latest-vintage file; GPRD is a newspaper-count index normalised to its 1985-2019 mean, so small revisions are possible"})


def fetch_phase1(jk_csv=None):
    jobs = [(fetch_yahoo_lh, ("y_spx_lh", "^GSPC", "S&P 500 index, long history")), (fetch_fred_lh, ("f_dgs2_lh", "DGS2")),
            (fetch_release_dates, ("e_cpi_release", "CPIAUCSL", "CPI release dates")),
            (fetch_release_dates, ("e_nfp_release", "PAYEMS", "Employment Situation (payrolls) release dates")),
            (fetch_deribit_dvol, ()), (fetch_binance_vision_funding, ()), (fetch_binance_vision_oi, ()), (fetch_gpr_daily, ())]
    if jk_csv:
        jobs.append((fetch_fomc_dates, (jk_csv,)))
    failed = []
    for fn, args in jobs:
        try:
            fn(*args)
        except Exception as e:
            failed.append(f"{fn.__name__}{args[:1]}: {e}")
            print("FAILED", failed[-1])
    return failed


# ---------------------------------------------------------------- loader
_CACHE = {}


def _read(name):
    if name not in _CACHE:
        with gzip.open(os.path.join(STORE, name + ".csv.gz"), "rt") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            for k, v in r.items():
                if k not in ("t", "available_at"):
                    r[k] = float(v) if v not in ("", "None") else None
        _CACHE[name] = rows
    return _CACHE[name]


def load(name, as_of):
    """Rows of `name` known at `as_of` (datetime or ISO string). Never returns a row with available_at > as_of."""
    cut = iso(as_of) if isinstance(as_of, dt.datetime) else as_of
    return [r for r in _read(name) if r["available_at"] <= cut]


def series(name):
    """Full stored series (for building a PIT panel). Callers MUST index by available_at, see panel()."""
    return _read(name)


def panel(names, field="close", start="2014-01-01", end=None, stamp=False):
    """Daily panel on the 00:00 UTC decision clock: value[name][day] = latest `field` with available_at <= day 00:00Z.
    Returns (days, {name: [values]}). stamp=True returns the observation date (t) of that value instead.
    This is the only sanctioned way to align series of different calendars."""
    end = end or iso(dt.datetime.now(UTC))[:10]
    d0, d1 = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    days = [d0 + dt.timedelta(days=k) for k in range((d1 - d0).days + 1)]
    out = {}
    for n in names:
        f = field if isinstance(field, str) else field[n]
        rows, j, last, vals = series(n), 0, None, []
        for d in days:
            cut = d.isoformat() + "T00:00:00Z"
            while j < len(rows) and rows[j]["available_at"] <= cut:
                if rows[j].get(f) is not None:
                    last = rows[j]["t"][:10] if stamp else rows[j][f]
                j += 1
            vals.append(last)
        out[n] = vals
    return days, out


def coverage():
    print(f"{'series':16s} {'rows':>6s}  {'first':10s}  {'last':10s}  source")
    for fn in sorted(os.listdir(STORE)):
        if fn.endswith(".meta.json"):
            m = json.load(open(os.path.join(STORE, fn)))
            print(f"{m['name']:16s} {m['rows']:6d}  {(m['first'] or '')[:10]}  {(m['last'] or '')[:10]}  {m['source']}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "coverage"
    if cmd == "repair-dates":
        repair_dates()
        sys.exit(0)
    if cmd == "fetch-phase1":  # python3 pit.py fetch-phase1 [path/to/fomc_surprises_jk.csv]
        bad = fetch_phase1(sys.argv[2] if len(sys.argv) > 2 else None)
        sys.exit(1 if bad else 0)
    if cmd == "fetch":
        bad = fetch_all()
        sys.exit(1 if bad else 0)
    coverage()
