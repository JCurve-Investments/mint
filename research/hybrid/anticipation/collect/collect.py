"""ANT-1 forward collectors (PREREG_ANT1 section 7). Free public endpoints, no keys. Paper research only.
Writes research/hybrid/anticipation/forward/<YYYY-MM-DD>/<source>_<HHMM>Z.json.gz (UTC collection time).
  deribit   : every live BTC option (mark IV, bid/ask, OI, volume, underlying) + DVOL + index price
  kalshi    : open markets of KXCPI, KXCPICORE, KXPAYROLLS, KXFEDDECISION (full ladder, bid/ask, volume, OI)
  cleveland : latest Cleveland Fed daily inflation nowcasts (month, quarter files)
Usage: python3 collect.py [deribit kalshi cleveland]   (all three by default). Each source fails independently."""
import os, sys, json, gzip, time, datetime as dt, urllib.request, traceback
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "forward")
UA = {"User-Agent": "Mozilla/5.0 (research)"}


def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read())
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(3 * (k + 1))


def deribit(now):
    B = "https://www.deribit.com/api/v2/public"
    opts = get(f"{B}/get_book_summary_by_currency?currency=BTC&kind=option")["result"]
    fut = get(f"{B}/get_book_summary_by_currency?currency=BTC&kind=future")["result"]
    idx = get(f"{B}/get_index_price?index_name=btc_usd")["result"]
    t1 = int(now.timestamp() * 1000)
    dvol = get(f"{B}/get_volatility_index_data?currency=BTC&start_timestamp={t1 - 7200000}&end_timestamp={t1}&resolution=3600")["result"]
    return {"options": opts, "futures": fut, "index": idx, "dvol": dvol}


def kalshi(now):
    B = "https://api.elections.kalshi.com/trade-api/v2"
    out = {}
    for s in ("KXCPI", "KXCPICORE", "KXPAYROLLS", "KXFEDDECISION", "KXCPIYOY", "KXU3", "KXGDP"):
        try:
            out[s] = get(f"{B}/markets?series_ticker={s}&status=open&limit=500").get("markets", [])
        except Exception as e:
            out[s] = {"err": str(e)[:200]}
        time.sleep(0.4)
    return out


def cleveland(now):
    B = "https://www.clevelandfed.org/-/media/files/webcharts/inflationnowcasting/"
    out = {}
    for f in ("month", "quarter"):
        d = get(f"{B}nowcast_{f}.json?sc_lang=en")
        out[f] = d[-3:]  # current and two previous target periods
    return out


def main(jobs):
    now = dt.datetime.now(dt.timezone.utc)
    d = os.path.join(ROOT, now.strftime("%Y-%m-%d")); os.makedirs(d, exist_ok=True)
    ok = {}
    for j in jobs:
        try:
            data = globals()[j](now)
            p = os.path.join(d, f"{j}_{now.strftime('%H%M')}Z.json.gz")
            with gzip.open(p, "wt") as f:
                json.dump({"collected_at": now.isoformat(), "source": j, "data": data}, f)
            ok[j] = os.path.getsize(p)
        except Exception:
            ok[j] = "FAILED: " + traceback.format_exc(limit=1)[-300:]
    print(json.dumps(ok))
    return ok


if __name__ == "__main__":
    main(sys.argv[1:] or ["deribit", "kalshi", "cleveland"])
