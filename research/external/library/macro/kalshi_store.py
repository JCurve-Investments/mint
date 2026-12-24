"""Kalshi quotes into the library. Reuses the hourly prices MINT already saved (ANT-1, last 4 days, CPI core, payrolls, Fed decision) and adds
what kalshi.py fetched (CPI, unemployment, core PCE, GDP; last 8 days). Usage: kalshi_store.py <kalshi_candles.json.gz from ANT-1>"""
import glob, gzip, json, os, sys
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import pit
from net import OUT, ROOT
if len(sys.argv) > 1:
    g = {}
    for t, e in json.load(gzip.open(sys.argv[1], "rt")).items():
        g.setdefault(e["series"], {})[t] = dict(title=e["title"], markets=[dict(ticker=m["ticker"], floor_strike=m["floor"], cap_strike=m["cap"], strike_type=m["type"], yes_sub_title=m["label"], result=m["result"], expiration_value=m["value"],
                                                                               close_time=m["close"], c=m["candles"]) for m in e["markets"]])
    for s, v in g.items():
        if s != "KXCPI":
            json.dump(v, open(f"{ROOT}/kalshi_{s}.json", "w"))
R = []
for p in sorted(glob.glob(f"{ROOT}/kalshi_*.json")):
    b = open(p, "rb").read(); h = pit.sha(b); s = os.path.basename(p)[7:-5]
    for t, e in json.loads(b).items():
        for m in e["markets"]:
            R += [(s, t, m["ticker"], m["floor_strike"], c[0], float(c[1]), float(c[2]), h) for c in m["c"] if c[1] is not None and c[2] is not None]
d = pd.DataFrame(R, columns=["series", "event", "ticker", "strike", "ts", "bid", "ask", "sha256"]); d = d[(d.ask >= d.bid) & (d.ask <= 1)]
r = pd.to_datetime(d.ts, unit="s", utc=True)
o = pit.make(pd.DataFrame(dict(series_id="kalshi." + d.ticker, event_time=r - pd.Timedelta("1h"), release_time_utc=r, value=(d.bid + d.ask) / 2, bid=d.bid, ask=d.ask, strike=d.strike.astype(float), event=d.event, contract=d.series, sha256=d.sha256, vintage="1")).drop_duplicates(["series_id", "event_time"]),
             unit="probability", kind="quote", source="Kalshi", source_url="https://api.elections.kalshi.com/trade-api/v2/historical/markets", stamp_quality="exact")
pit.write(o, f"{OUT}/kalshi.parquet", late="drop"); print(o.groupby("contract").agg(events=("event", "nunique"), quotes=("value", "size"), first=("release_time_utc", "min"), last=("release_time_utc", "max")).to_string())
