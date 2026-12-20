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
Store: research/timemachine/data/store/<name>.csv.gz
"""
import csv, gzip, io, json, os, sys, time, urllib.request, datetime as dt
from urllib.parse import urlencode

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
    off = r["meta"].get("gmtoffset", 0)
    rows, today = {}, dt.datetime.now(UTC).date()
    for i, t in enumerate(ts):
        c = qd["close"][i]
        if c is None:
            continue
        d = (dt.datetime.fromtimestamp(t + off, UTC)).date()  # exchange-local trading date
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
        # Normal release Friday (D+3) 15:30 ET. Weeks with a US federal holiday Mon-Fri release later:
        # use D+7 for any week containing a holiday from the small fixed list below, else D+4 00:00 UTC.
        late = any(h in US_HOLIDAYS for h in (d + dt.timedelta(days=k) for k in range(-1, 4)))
        avail = dt.datetime.combine(d + dt.timedelta(days=7 if late else 4), dt.time(0, 0), UTC)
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
    for y in range(2005, 2028):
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
    if cmd == "fetch":
        bad = fetch_all()
        sys.exit(1 if bad else 0)
    coverage()
