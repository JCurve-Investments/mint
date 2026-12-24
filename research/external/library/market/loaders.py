"""Point-in-time loaders for market information (EXT-1). Free public sources, no keys, paper research only.

Every loader returns rows in the shared schema (../SCHEMA.md). Rows released from 1 July 2025 are dropped on load.
    python3 loaders.py demo      small proof run of every loader (a few MB)
Raw downloads are cached in $EXT_MARKET (default /tmp/ext/market/cache), never in the repo.

What "available" means. route="archive": when the file really appeared on Binance's public archive (the file list gives its
modified time). route="live": when the bar closed or the rate was fixed; the live page then showed it, but Binance's live
service refuses this server, so only the archive route can be used from here."""
import concurrent.futures as cf, datetime as dt, functools, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, zipfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import pit

RAW = os.environ.get("EXT_MARKET", "/tmp/ext/market/cache")
BV, S3 = "https://data.binance.vision/", "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
CFTC, KR = "https://publicreporting.cftc.gov/resource/", "https://futures.kraken.com/api/charts/v1/analytics/"
CM, DB = "https://community-api.coinmetrics.io/v4/timeseries/asset-metrics", "https://www.deribit.com/api/v2/public/"
H, D = pd.Timedelta(hours=1), pd.Timedelta(days=1)


class BadData(ValueError):
    """The file breaks a rule we rely on: repeated rows, a unit change, a row outside its day, a wrong checksum."""


def get(url, body=None, cache=True, tries=5, headers=None):
    """Bytes of a page; None for 404. A refusal (401, 403, 451) is raised at once and never worked around."""
    f = os.path.join(RAW, pit.sha(url + (json.dumps(body) if body else ""))[:24])
    if cache and os.path.exists(f):
        return open(f, "rb").read()
    h = {"User-Agent": "Mozilla/5.0", **({"Content-Type": "application/json"} if body else {}), **(headers or {})}
    for k in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, json.dumps(body).encode() if body else None, h), timeout=60).read()
            if cache:
                os.makedirs(RAW, exist_ok=True)
                tmp = f"{f}.{os.getpid()}.{time.monotonic_ns()}"; open(tmp, "wb").write(b); os.replace(tmp, f)
            return b
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            if e.code in (400, 401, 403, 451): raise
            err = e
        except Exception as e:
            err = e
        time.sleep(1.5 * 2 ** k)
    raise err


def js(url, **q):
    return json.loads(get(url + ("?" + urllib.parse.urlencode(q) if q else "")))


def ms(x):
    return pd.to_datetime(np.asarray(x, dtype="int64"), unit="ms", utc=True)


def days(a, b):
    return pd.date_range(a, b, freq="D", tz="UTC")


# ---- checks used by every loader; the planted-error tests attack these ---------------------------------------------------
def dedup(d, key, name=""):
    """Exact copies are dropped and counted; two different values for one time are refused."""
    n = len(d); d = d.drop_duplicates()
    if d.duplicated(key).any(): raise BadData(f"{name}: two different rows for one time")
    d = d.sort_values(key).reset_index(drop=True); d.attrs["dup"] = n - len(d)
    return d


def unit_ok(s, lo, hi, jump=None, name=""):
    """Refuse values outside the range the unit allows, or a lasting step of `jump` times between neighbouring blocks."""
    s = pd.Series(np.asarray(s, float)).dropna()
    if len(s) and (s.min() < lo or s.max() > hi): raise BadData(f"{name}: value outside {lo} to {hi}, unit change?")
    if jump and len(s) >= 6:
        m = s.rolling(3).median(); r = (m.shift(-3) / m).replace([np.inf, 0], np.nan).dropna()
        if len(r) and max(r.max(), 1 / r.min()) > jump: raise BadData(f"{name}: level moved more than {jump} times and stayed, unit change?")


def inside(t, a, b, name=""):
    if len(t) and (t.min() < a or t.max() > b): raise BadData(f"{name}: a row lies outside the period its file covers")


def rows(sid, event, release, value, avail=None, **k):
    d = pd.DataFrame(dict(series_id=sid, event_time=event, release_time_utc=release, value=np.asarray(value, float)))
    d["available_time_utc"] = d.release_time_utc if avail is None else avail
    for c, v in k.items(): d[c] = v
    if "vintage" not in d: d["vintage"] = pd.to_datetime(d.release_time_utc, utc=True).dt.strftime("%Y-%m-%d")
    d = pit.make(d.dropna(subset=["value"]))
    return d[(d.release_time_utc < pit.CUT) & (d.available_time_utc < pit.CUT)].reset_index(drop=True)


def join(L):
    return pit.check(pd.concat(L, ignore_index=True)) if L else None


# ---- Binance public archive ----------------------------------------------------------------------------------------------
@functools.lru_cache(None)
def listing(prefix):
    """{file name: time it was last written}. This is the proof of when a daily file really appeared."""
    out, mark = {}, ""
    while True:
        x = get(f"{S3}?delimiter=/&prefix={prefix}" + (f"&marker={mark}" if mark else ""), cache=False).decode()
        k = re.findall(r"<Key>([^<]*)</Key><LastModified>([^<]*)</LastModified>", x); out.update(k)
        if "<IsTruncated>true" not in x or not k: return out
        mark = k[-1][0]


def archive_time(end, written, fallback_h):
    """(available, stamp). A file written within a week of its period is taken as first written then. Older files were
    written again later, so their first time is unknown: we assume the slow case (95th percentile) of the prompt files."""
    end, w = pit.ts(end), pit.ts(written)
    return (w, "exact") if pd.Timedelta(0) <= w - end < 7 * D else (end + fallback_h * H, "inferred")


def bzip(key):
    """One archive file, checked against the checksum Binance publishes beside it. Returns (table, sha256)."""
    b = get(BV + key)
    if b is None: return None, None
    c = get(BV + key + ".CHECKSUM")
    if c and c.decode().split()[0] != pit.sha(b): raise BadData(f"{key}: checksum differs")
    z = zipfile.ZipFile(io.BytesIO(b)); t = z.read(z.namelist()[0]).decode()
    head = None if t[:1].isdigit() else 0
    return pd.read_csv(io.StringIO(t), header=head), pit.sha(b)


METRICS = {"sum_open_interest": ("oi", "BTC", 0, 1e6), "count_toptrader_long_short_ratio": ("top_accounts_ls", "ratio", 0, 50),
           "sum_toptrader_long_short_ratio": ("top_positions_ls", "ratio", 0, 50), "count_long_short_ratio": ("all_accounts_ls", "ratio", 0, 50),
           "sum_taker_long_short_vol_ratio": ("taker_ratio", "ratio", 0, 1000)}


def clean_metrics(a, day):
    """The file's time is the END of the 5 minutes described (checked against 5-minute bars). Files before 2022 hold every row
    twice and files from about 2024 are not in time order, so 'the last row' is not the latest one."""
    day = pit.ts(day); a = a.assign(t=pd.to_datetime(a.create_time, utc=True).dt.round("5min"))
    a = dedup(a.drop(columns=["create_time", "symbol"]), ["t"], "metrics"); inside(a.t, day, day + D, "metrics")
    a["sum_open_interest"] = a.sum_open_interest.where(a.sum_open_interest > 0)                                        # zeros are outages, 20 days
    for c, (_, _, lo, hi) in METRICS.items(): unit_ok(a[c], lo, hi, 20 if c == "sum_open_interest" else None, c)
    return a


def metrics(a, b, every="5min", route="archive"):
    """Open interest, top-trader and all-account long/short ratios, taker ratio. From 2020-09-01."""
    p = "data/futures/um/daily/metrics/BTCUSDT/"; ls = listing(p)
    def one(d):
        k = f"{p}BTCUSDT-metrics-{d:%Y-%m-%d}.zip"; t, h = bzip(k)
        if t is None: return []
        x = clean_metrics(t, d); x = x[x.t.dt.floor(every) == x.t]; av, q = archive_time(d + D, ls[k], 33)
        rel = x.t.values if route == "live" else pd.Series([av] * len(x)).values; q = "exact" if route == "live" else q
        return [rows(f"binance.btcusdt.{n}", (x.t - pd.Timedelta("5min")).values, rel, x[c].values, unit=u, kind="actual", source="Binance archive",
                     source_url=BV + k, stamp_quality=q, sha256=h, vintage=ls[k][:10]) for c, (n, u, _, _) in METRICS.items()]
    with cf.ThreadPoolExecutor(8) as ex: return join([r for q in ex.map(one, days(a, b)) for r in q if len(r)])


def depth(a, b, every="1h"):
    """Money resting within 1% and 5% of the price, each side, last reading in each `every`. From 2023-01-01."""
    p = "data/futures/um/daily/bookDepth/BTCUSDT/"; ls = listing(p)
    def one(d):
        k = f"{p}BTCUSDT-bookDepth-{d:%Y-%m-%d}.zip"; t, h = bzip(k)
        if t is None: return []
        t = dedup(t, ["timestamp", "percentage"], "bookDepth"); t["t"] = pd.to_datetime(t.timestamp, utc=True); inside(t.t, d, d + D, "bookDepth")
        av, q = archive_time(d + D, ls[k], 24); o = []
        for pc, n in {-1: "bid_1pct", 1: "ask_1pct", -5: "bid_5pct", 5: "ask_5pct"}.items():
            s = t[t.percentage == pc].groupby(t.t.dt.floor(every)).notional.last(); unit_ok(s, 1e4, 1e11, 50, "bookDepth")
            o.append(rows(f"binance.btcusdt.depth_{n}", s.index, av, s.values, unit="USD", kind="quote", source="Binance archive", source_url=BV + k,
                          stamp_quality=q, sha256=h, vintage=ls[k][:10]))
        return o
    with cf.ThreadPoolExecutor(4) as ex: return join([r for q in ex.map(one, days(a, b)) for r in q if len(r)])


def clean_minutes(t, day):
    """Spot files switch from milliseconds to microseconds on 1 January 2025. The size of the number tells which."""
    t = t.iloc[:, :6].copy(); t.columns = ["t", "o", "h", "l", "c", "v"]; t = dedup(t, ["t"], "minutes"); x = t.t.astype("int64")
    if x.min() < 1e12 or x.max() > 3e15 or (x.max() > 1e14) != (x.min() > 1e14): raise BadData("minutes: unknown time unit")
    t["t"] = pd.to_datetime(x, unit="us" if x.max() > 1e14 else "ms", utc=True)
    if (t.t.dt.second != 0).any(): raise BadData("minutes: time is not a whole minute")
    inside(t.t, day, day + D, "minutes"); unit_ok(t.c, 1e-9, 1e7, 3, "minutes"); return t


def minutes(events, market="um", symbol="BTCUSDT", before=30, after=120, route="live"):
    """One-minute closes from `before` to `after` minutes around official release times. market: um (futures) or spot.
    spot PAXGUSDT (gold token) trades on weekends, from 2020-08-28."""
    base = {"um": "data/futures/um/daily/klines", "spot": "data/spot/daily/klines"}[market]; p = f"{base}/{symbol}/1m/"; L = {}
    for e in map(pit.ts, events):
        if e + pd.Timedelta(minutes=after + 1) >= pit.CUT: raise pit.LateRow("event window reaches the locked period")
        for d in days((e - pd.Timedelta(minutes=before)).normalize(), (e + pd.Timedelta(minutes=after)).normalize()):
            L.setdefault(d, []).append(e)
    o = []
    for d, E in L.items():
        k = f"{p}{symbol}-1m-{d:%Y-%m-%d}.zip"; t, h = bzip(k)
        if t is None: raise BadData(f"{k}: missing")
        t = clean_minutes(t, d); keep = np.zeros(len(t), bool)
        for e in E: keep |= ((t.t >= e - pd.Timedelta(minutes=before)) & (t.t <= e + pd.Timedelta(minutes=after))).values
        t = t[keep]; close = t.t + pd.Timedelta(minutes=1)
        av, q = (close, "exact") if route == "live" else archive_time(d + D, listing(p)[k], 24)
        o.append(rows(f"binance.{market}.{symbol.lower()}.close_1m", t.t.values, close.values, t.c.values, avail=av if route != "live" else None, unit="USDT", kind="quote",
                      source="Binance archive", source_url=BV + k, stamp_quality=q, sha256=h))
    return join(o)


# ---- funding, five exchanges ---------------------------------------------------------------------------------------------
def fund_rows(name, t, r, url, every_h, avail=None, sha="", stamp="exact"):
    """Rates are per funding period, as a fraction. event_time is the start of the period, release is when the rate was fixed."""
    d = pd.DataFrame(dict(t=pd.DatetimeIndex(t).round("s"), r=np.asarray(r, float))); d = dedup(d, ["t"], name); unit_ok(d.r, -.05, .05, None, name)
    return rows(f"{name}.funding", (d.t - every_h * H).values, d.t.values, d.r.values, avail=avail, unit=f"fraction_per_{every_h}h", kind="actual", source=name.split(".")[0],
                source_url=url, stamp_quality=stamp, sha256=sha)


def funding_binance(a, b, symbol="BTCUSDT", route="archive"):
    o = []; p = f"data/futures/um/monthly/fundingRate/{symbol}/"; ls = listing(p)
    for m in pd.period_range(a, b, freq="M"):
        k = f"{p}{symbol}-fundingRate-{m}.zip"; t, h = bzip(k)
        if t is None: continue
        av, q = archive_time(pit.ts(m.end_time.ceil("D")), ls[k], 24 * 7); x = fund_rows(f"binance.{symbol.lower()}", ms(t.calc_time), t.last_funding_rate, BV + k, 8, sha=h)
        if route == "archive": x["available_time_utc"], x["stamp_quality"] = av, q; x = x[x.available_time_utc < pit.CUT]
        o.append(x)
    return join(o)


def _windows(a, b, step):
    a, b = pit.ts(a), min(pit.ts(b), pit.CUT - pd.Timedelta("1ms"))
    while a < b: yield int(a.timestamp() * 1000), int(min(a + step, b).timestamp() * 1000); a += step


def funding_deribit(a, b):
    u = DB + "get_funding_rate_history"; R = [r for x, y in _windows(a, b, 25 * D) for r in js(u, instrument_name="BTC-PERPETUAL", start_timestamp=x, end_timestamp=y)["result"]]
    d = pd.DataFrame(R)[["timestamp", "interest_1h", "interest_8h"]].drop_duplicates(); f = fund_rows("deribit.btc", ms(d.timestamp), d.interest_1h, u, 1)
    return join([f, fund_rows("deribit.btc8h", ms(d.timestamp), d.interest_8h, u, 8)])


def funding_kucoin(a, b):
    u = "https://api-futures.kucoin.com/api/v1/contract/funding-rates"; R = [r for x, y in _windows(a, b, 30 * D) for r in js(u, symbol="XBTUSDTM", **{"from": x, "to": y})["data"] or []]
    d = pd.DataFrame(R).drop_duplicates(); return fund_rows("kucoin.xbtusdtm", ms(d.timepoint), d.fundingRate, u, 8)


def funding_hyperliquid(a, b, coin="BTC"):
    u = "https://api.hyperliquid.xyz/info"; R = [r for x, y in _windows(a, b, 20 * D) for r in json.loads(get(u, dict(type="fundingHistory", coin=coin, startTime=x, endTime=y)))]
    d = pd.DataFrame(R)[["time", "fundingRate"]].drop_duplicates(); return fund_rows("hyperliquid." + coin.lower(), ms(d.time), d.fundingRate.astype(float), u, 1)


# ---- CFTC Commitments of Traders -----------------------------------------------------------------------------------------
from pandas.tseries.holiday import USFederalHolidayCalendar
HOL = set(USFederalHolidayCalendar().holidays("2006-01-01", "2026-12-31").strftime("%Y-%m-%d")) | {"2018-12-05", "2025-01-09"}   # two national days of mourning
# Catch-up after the shutdowns, from CFTC releases 7864-19 and 6745-13 (read as search extracts; cftc.gov refuses this server).
CATCH = {"2018-12-24": "2019-02-01", "2018-12-31": "2019-02-05", "2019-01-08": "2019-02-08", "2019-01-15": "2019-02-12", "2019-01-22": "2019-02-15", "2019-01-29": "2019-02-19",
         "2019-02-05": "2019-02-22", "2019-02-12": "2019-02-26", "2019-02-19": "2019-03-01", "2019-02-26": "2019-03-05", "2019-03-05": "2019-03-08",
         "2013-10-01": "2013-10-25", "2013-10-08": "2013-11-01", "2013-10-15": "2013-11-01", "2013-10-22": "2013-11-08", "2013-10-29": "2013-11-08"}


def cot_rule(report):
    """Planned release: Friday 15:30 New York, the next Monday when a federal holiday falls on Wednesday to Friday."""
    r = pd.Timestamp(report).tz_localize(None).normalize(); s = f"{r:%Y-%m-%d}"
    if s in CATCH: return pit.ny([CATCH[s]], "15:30")[0]
    mon = r - pd.Timedelta(days=r.dayofweek); f = mon + pd.Timedelta(days=4)
    if any(f"{mon + pd.Timedelta(days=i):%Y-%m-%d}" in HOL for i in (2, 3, 4)): f += pd.Timedelta(days=3)
    return pit.ny([f], "15:30")[0]


def cot(code="133741", dataset="gpe5-46if", fields=None, name="btc", since="2006-06-01"):
    """Weekly positions. The CFTC database records when each row was inserted. From 16 Sept 2022 that is the real publication time
    (exact). Older rows were loaded in one batch in 2022, so their time comes from cot_rule."""
    fields = fields or ["open_interest_all", "asset_mgr_positions_long", "asset_mgr_positions_short", "lev_money_positions_long", "lev_money_positions_short",
                        "dealer_positions_long_all", "dealer_positions_short_all"]
    q = {"$select": ",".join([":created_at", ":updated_at", "report_date_as_yyyy_mm_dd"] + fields), "$limit": 5000, "$order": "report_date_as_yyyy_mm_dd",
         "$where": f"cftc_contract_market_code='{code}' and report_date_as_yyyy_mm_dd<'2025-07-01' and report_date_as_yyyy_mm_dd>='{since}'"}
    b = get(CFTC + dataset + ".json?" + urllib.parse.urlencode(q)); return clean_cot(pd.DataFrame(json.loads(b)), fields, name, CFTC + dataset + ".json", pit.sha(b))


def clean_cot(d, fields, name, url, h):
    d = d.copy(); d["e"] = pd.to_datetime(d.report_date_as_yyyy_mm_dd, utc=True); d = dedup(d, ["e"], "cot"); c = pd.to_datetime(d[":created_at"], utc=True, format="ISO8601")
    real = c > pit.ts("2022-09-15"); rel = c.where(real, pd.to_datetime([cot_rule(x) for x in d.e], utc=True))
    if ((rel - d.e) < 2.5 * D).any(): raise BadData("cot: released less than 2.5 days after the report date")
    for f in fields: unit_ok(d[f].astype(float), 0, 5e6, 20 if f == "open_interest_all" else None, f)
    st = np.where(real, "exact", [("inferred" if f"{x:%Y-%m-%d}" in CATCH else "scheduled") for x in d.e])
    return join([rows(f"cftc.{name}.{f}", d.e.values, rel.values, d[f].astype(float).values, unit="contracts", kind="actual", source="CFTC", source_url=url, stamp_quality=st, sha256=h) for f in fields])


# ---- gold fund, issuer's own history -------------------------------------------------------------------------------------
def gld(path=None):
    """Ounces of gold in GLD every day since November 2004 (the money flowing in or out, free of the price). The figure for a day
    is published after the US close; we use 09:00 New York on the next business day (inferred). Licence: no redistribution."""
    import openpyxl
    u = "https://api.spdrgoldshares.com/api/v1/historical-archive?product=gld&exchange=NYSE&lang=en"; b = open(path, "rb").read() if path else get(u)
    w = openpyxl.load_workbook(io.BytesIO(b), read_only=True); r = list(next(s for s in w if "Archive" in s.title).iter_rows(values_only=True))
    d = pd.DataFrame(r[1:], columns=r[0]); d = d[d.Date.notna()]; return clean_gld(d, u, pit.sha(b))


def clean_gld(d, u, h):
    d = pd.DataFrame(dict(t=pd.to_datetime(d["Date"], format="%d-%b-%Y", utc=True), oz=pd.to_numeric(d["Total Ounces of Gold in the Trust"], errors="coerce"),
                          tonnes=pd.to_numeric(d["Tonnes of Gold"], errors="coerce"), nav=pd.to_numeric(d["Total Net Asset Value in the Trust"], errors="coerce")))
    d = dedup(d[d.t < pit.CUT].dropna(), ["t"], "gld"); r = d.oz / d.tonnes / 32150.7
    if ((r - 1).abs() > .02).mean() > .01: raise BadData("gld: ounces and tonnes disagree, unit change?")
    unit_ok(d.oz, 1e5, 1e8, 20, "gld ounces")
    px = d.nav / d.oz; d["nav"] = d.nav.where((px / px.rolling(11, center=True, min_periods=3).median() - 1).abs() < .3)    # one wrong value, 31 Dec 2004
    nxt = pit.ny((d.t.dt.tz_localize(None) + pd.offsets.BDay(1)), "09:00")
    k = dict(kind="flow", source="SPDR Gold Shares", source_url=u, stamp_quality="inferred", sha256=h)
    return join([rows("spdr.gld.ounces", d.t.values, nxt.values, d.oz.values, unit="ounce", **k), rows("spdr.gld.nav", d.t.values, nxt.values, d.nav.values, unit="USD", **k)])


# ---- Deribit volatility index --------------------------------------------------------------------------------------------
def dvol(a, b, cur="BTC", hours=1):
    """30-day expected volatility from Deribit options (close of each bar). From 2021-03-24."""
    u = DB + "get_volatility_index_data"; R = [r for x, y in _windows(a, b, 40 * D * hours) for r in js(u, currency=cur, start_timestamp=x, end_timestamp=y, resolution=3600 * hours)["result"]["data"]]
    d = dedup(pd.DataFrame(R, columns=list("tohlc")), ["t"], "dvol"); unit_ok(d.c, 5, 400, 5, "dvol"); t = ms(d.t)
    return rows(f"deribit.dvol_{cur.lower()}", t, t + hours * H, d.c.values, unit="pct_annual", kind="quote", source="Deribit", source_url=u, stamp_quality="exact", sha256="")


# ---- Kraken futures analytics --------------------------------------------------------------------------------------------
KFIELDS = {"liquidation-volume": {"": "liquidations"}, "cvd": {"buy_volume": "taker_buy", "sell_volume": "taker_sell"}, "long-short-info": {"longPercent": "accounts_long_pct"},
           "open-interest": {"": "oi"}, "future-basis": {"basis": "basis"},
           "orderbook": {"bid.liquidity01": "bid_1pct_btc", "ask.liquidity01": "ask_1pct_btc", "bid.liquidity10": "bid_10pct_btc", "ask.liquidity10": "ask_10pct_btc"}}


def kraken(kind, a, b, interval=86400, symbol="PF_XBTUSD"):
    """Liquidations, order book, buyers against sellers, open interest. A row is labelled with the START of its bar but book and
    open-interest values are those at its END (checked), so a row may be used only after start + interval."""
    a, b = pit.ts(a), min(pit.ts(b), pit.CUT); step = min(300 * interval, 86400 * 360); L = []; x = int(a.timestamp())
    while x < b.timestamp():
        u = f"{KR}{symbol}/{kind}?since={x}&to={int(min(x + step, b.timestamp()))}&interval={interval}"; r = json.loads(get(u))["result"]
        for k, n in KFIELDS[kind].items():
            v = r["data"]
            for q in filter(None, k.split(".")): v = v[q]
            v = [z[-1] if isinstance(z, list) else z for z in v]; L += [(n, t, float(z)) for t, z in zip(r["timestamp"], v) if z is not None]
        x += step
    d = dedup(pd.DataFrame(L, columns=["n", "t", "v"]), ["n", "t"], "kraken"); t = pd.to_datetime(d.t, unit="s", utc=True)
    if len(d) and ((d.t % interval) != 0).any(): raise BadData("kraken: bar does not start on the interval")
    un = {"future-basis": "fraction", "long-short-info": "pct"}.get(kind, "BTC"); unit_ok(d.v, *{"fraction": (-.5, .5), "pct": (0, 100), "BTC": (0, 1e6)}[un], None, kind)
    return rows("kraken." + symbol.lower() + "." + d.n, t.values, (t + pd.Timedelta(seconds=interval)).values, d.v.values, unit=un, kind="actual", source="Kraken futures",
                source_url=KR + symbol + "/" + kind, stamp_quality="exact", sha256="")


# ---- chain and stablecoins -----------------------------------------------------------------------------------------------
def chain(a, b, metrics=("FlowInExNtv", "FlowOutExNtv", "SplyExNtv", "AdrActCnt", "HashRate"), asset="btc"):
    """CoinMetrics community data. Release is the recorded end-of-day completion time where one was logged within four days, else
    six hours after the day (inferred). WARNING: exchange flows are recomputed later when addresses are relabelled; the vintage is
    the date of the version we got, so past flow values are NOT what a reader saw then."""
    q = dict(assets=asset, metrics=",".join(metrics) + ",AssetEODCompletionTime", start_time=str(pit.ts(a).date()), end_time=str(min(pit.ts(b), pit.CUT - D).date()), page_size=10000)
    url = CM + "?" + urllib.parse.urlencode(q); d = pd.DataFrame(json.loads(get(url))["data"]); t = pd.to_datetime(d.time, utc=True)
    done = pd.to_datetime(d.get("AssetEODCompletionTime", pd.Series(np.nan, d.index)).astype(float), unit="s", utc=True); ok = (done > t + D) & (done < t + 5 * D)
    rel = done.where(ok, t + D + 6 * H); now = f"{pd.Timestamp.now(tz='UTC'):%Y-%m-%d}"; o = []
    if t.duplicated().any(): raise BadData("chain: repeated day")
    for m in metrics:
        s = f"{m}-status-time"; v = pd.to_datetime(d[s], utc=True).dt.strftime("%Y-%m-%d").fillna(now) if s in d else now
        unit_ok(d[m].astype(float), 0, 1e13, 1000, m)
        o.append(rows(f"coinmetrics.{asset}.{m}", t.values, rel.values, d[m].astype(float).values, unit="native", kind="actual", source="CoinMetrics community", source_url=CM,
                      stamp_quality=np.where(ok, "exact", "inferred"), sha256="", vintage=v))
    return join(o)


def stable():
    """All dollar stablecoins in circulation, daily, DefiLlama. The page stamps a day 00:00 UTC; we allow one more day (inferred).
    New coins are added with their past, so old totals can change."""
    u = "https://stablecoins.llama.fi/stablecoincharts/all"; b = get(u)
    d = dedup(pd.DataFrame([(int(x["date"]), x["totalCirculatingUSD"].get("peggedUSD")) for x in json.loads(b)], columns=["t", "v"]).dropna(), ["t"], "stable")
    t = pd.to_datetime(d.t, unit="s", utc=True); k = ((t < pit.CUT) & (t >= pit.ts("2019-01-01"))).values; unit_ok(d.v[k], 1e8, 1e13, 20, "stable")   # tiny before 2019
    return rows("defillama.stablecoins_usd", t[k].values, (t[k] + D).values, d.v[k].values, unit="USD", kind="actual", source="DefiLlama", source_url=u, stamp_quality="inferred", sha256=pit.sha(b),
                vintage=f"{pd.Timestamp.now(tz='UTC'):%Y-%m-%d}")


def demo():
    P = {"metrics": lambda: metrics("2024-03-11", "2024-03-13"), "depth": lambda: depth("2024-03-11", "2024-03-12"), "funding_binance": lambda: funding_binance("2024-01", "2024-03"),
         "funding_deribit": lambda: funding_deribit("2024-01-01", "2024-02-01"), "funding_kucoin": lambda: funding_kucoin("2024-01-01", "2024-02-01"),
         "funding_hyperliquid": lambda: funding_hyperliquid("2024-01-01", "2024-02-01"), "cot_btc": cot, "gld": gld, "dvol": lambda: dvol("2024-03-01", "2024-03-10"),
         "kraken_book": lambda: kraken("orderbook", "2024-03-11", "2024-03-12", 60), "kraken_liquidations": lambda: kraken("liquidation-volume", "2024-03-01", "2024-03-10", 3600),
         "chain": lambda: chain("2024-01-01", "2024-02-01"), "stable": stable,
         "minutes_btc": lambda: minutes(["2024-03-12T12:30Z"]), "minutes_gold_token": lambda: minutes(["2025-01-15T13:30Z"], "spot", "PAXGUSDT")}
    os.makedirs("/tmp/ext/market/out", exist_ok=True)
    for n, f in P.items():
        t = time.time(); d = pit.write(f(), f"/tmp/ext/market/out/{n}.parquet"); g = (d.available_time_utc - d.event_time).median()
        print(f"{n:22s}{len(d):7d} rows {d.series_id.nunique():2d} series  {d.event_time.min().date()} to {d.event_time.max().date()}  median age when usable {g}  {dict(d.stamp_quality.value_counts())}  {time.time() - t:.0f}s")


if __name__ == "__main__":
    if sys.argv[1:] == ["demo"]: demo()
    else: print(__doc__)
