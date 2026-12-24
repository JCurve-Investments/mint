"""Kalshi settled markets on US releases: contracts, and hourly prices in the last 7 days before the release.
Only markets whose event was decided before 1 July 2025 are asked for. Usage: kalshi.py [SERIES ...]"""
import json, os, re, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from net import get, Refused, ROOT
B = "https://api.elections.kalshi.com/trade-api/v2"
SER = ["KXCPI", "KXCPICORE", "KXPAYROLLS", "KXU3", "KXFED", "KXCPIYOY", "KXCPICOREYOY", "KXPCECORE", "KXGDP", "KXFEDDECISION", "KXJOBLESSCLAIMS", "KXISMPMI", "KXUSRETAIL", "KXRETAIL", "RETAIL", "CPIYOY"]


def j(p):
    return json.loads(get(B + p, pause=0.4, tries=40))


def run(s):
    f = f"{ROOT}/kalshi_{s}.json"
    out = json.load(open(f)) if os.path.exists(f) else {}
    ev, cur = [], ""
    while True:
        r = j(f"/events?series_ticker={s}&limit=200&cursor={cur}"); ev += r["events"]; cur = r.get("cursor")
        if not cur:
            break
    n = 0
    for e in ev:
        t = e["event_ticker"]
        y = re.search(r"-(\d\d)(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)", t)
        if y and pit.ts(f"20{y[1]}-{y[2]}-01") > pit.ts("2025-06-01"):  # decided later than June 2025
            continue
        if t in out or (e.get("strike_date") or "") >= "2025-07-01":
            continue
        ms = j(f"/historical/markets?event_ticker={t}&limit=200").get("markets", [])
        ms = [m for m in ms if m["close_time"] < "2025-07-01"]
        rows = []
        for m in ms:
            if not float(m.get("volume_fp") or 0):  # never traded: a price would be only a standing quote
                continue
            c = int(pit.ts(m["close_time"]).timestamp())
            exp = min(c, int(pit.ts(m.get("expected_expiration_time") or m["close_time"]).timestamp()))
            try:
                cs = j(f"/historical/markets/{m['ticker']}/candlesticks?start_ts={exp - 86400 * 8}&end_ts={c}&period_interval=60").get("candlesticks", [])
            except Refused:
                cs = []
            g = lambda d: (d or {}).get("close", (d or {}).get("close_dollars"))
            rows.append({k: m.get(k) for k in ("ticker", "floor_strike", "cap_strike", "strike_type", "yes_sub_title", "result", "expiration_value", "open_time", "close_time", "expected_expiration_time", "volume_fp")}
                        | {"c": [[x["end_period_ts"], g(x.get("yes_bid")), g(x.get("yes_ask")), g(x.get("price")), x.get("volume_fp", x.get("volume"))] for x in cs]})
        out[t] = dict(title=e.get("title"), sub=e.get("sub_title"), markets=rows); n += 1
        json.dump(out, open(f, "w"))
    print(s, "events", len(ev), "kept", sum(bool(v["markets"]) for v in out.values()), "new", n, flush=True)


if __name__ == "__main__":
    for s in sys.argv[1:] or SER:
        try:
            run(s)
        except (Refused, RuntimeError) as e:
            print("FAILED", s, str(e)[:200], flush=True)
