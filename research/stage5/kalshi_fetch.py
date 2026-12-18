"""Stage 5 data: Kalshi (free public API) settled markets for US CPI (headline MoM, core MoM), payrolls and Fed decisions.
For each event: every strike market's last pre-release probability (mid of yes bid/ask on the last hourly candle that ended
before the market closed; last trade if no quote), the official settled value, and the close time (1 minute before release)."""
import urllib.request, json, time, datetime as dt
B = "https://api.elections.kalshi.com/trade-api/v2"; CUT = dt.datetime(2026, 10, 18, tzinfo=dt.timezone.utc)
def g(p):
    for k in range(8):
        try:
            time.sleep(0.35); return json.load(urllib.request.urlopen(urllib.request.Request(B + p, headers={"User-Agent": "research"}), timeout=30))
        except Exception as e:
            if "429" in str(e) or "timed out" in str(e): time.sleep(2 * (k + 1)); continue
            return {"err": str(e)[:200]}
    return {"err": "retries"}
def f(x):
    try: return float(x)
    except (TypeError, ValueError): return None
import os
out = json.load(open('kalshi.json')) if os.path.exists('kalshi.json') else {}
for series in ("KXCPI", "KXCPICORE", "KXPAYROLLS", "KXFEDDECISION"):
    evs = g(f"/events?series_ticker={series}&limit=200&status=settled").get("events", [])
    for e in evs:
        et = e["event_ticker"]
        if et in out: continue
        ms = g(f"/historical/markets?event_ticker={et}&limit=200").get("markets", []) or g(f"/markets?event_ticker={et}&limit=200").get("markets", [])
        rows = []
        for m in ms:
            ct = dt.datetime.fromisoformat(m["close_time"].replace("Z", "+00:00")); c = int(ct.timestamp())
            path = f"/historical/markets/{m['ticker']}/candlesticks" if ct < CUT else f"/series/{series}/markets/{m['ticker']}/candlesticks"
            cs = g(f"{path}?start_ts={c - 86400 * 2}&end_ts={c}&period_interval=60").get("candlesticks", [])
            cs = [x for x in cs if x["end_period_ts"] <= c]
            p = None
            cl = lambda d: f((d or {}).get("close", (d or {}).get("close_dollars")))
            for x in reversed(cs):
                b, a = cl(x.get("yes_bid")), cl(x.get("yes_ask"))
                if b is not None and a is not None and a > 1: b, a = b / 100, a / 100          # cents -> dollars if needed
                if b is not None and a is not None and a > 0 and a - b <= 0.2: p = (a + b) / 2; break
                if cl(x.get("price")) is not None: p = cl(x.get("price")); p = p / 100 if p > 1 else p; break
            rows.append({"ticker": m["ticker"], "type": m.get("strike_type"), "floor": m.get("floor_strike"), "cap": m.get("cap_strike"),
                         "label": m.get("yes_sub_title"), "result": m["result"], "value": m.get("expiration_value"), "close": m["close_time"], "p": p,
                         "vol": f(m.get("volume_fp"))})
        out[et] = {"series": series, "title": e.get("title"), "markets": rows}
        print(et, len(rows), flush=True); json.dump(out, open("kalshi.json", "w"))
print("done", len(out))
