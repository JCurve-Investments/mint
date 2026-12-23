"""Hourly traded prices of Bitcoin options that were 1 to 3 days from expiry, for each day's one-day implied volatility. Same choice of options as MI-1 track D
(research/missing_intel/missing_info/fetch.py on claude/project-thread-2s4rjn). Nothing after 2025-06-30 is requested. usage: fetch_iv.py <raw folder>. Safe to rerun: it resumes."""
import datetime as dt, json, os, sys, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = sys.argv[1]; UTC = dt.timezone.utc; CUT = int(dt.datetime(2025, 7, 1, tzinfo=UTC).timestamp() * 1000)
ms = lambda d: int(d.timestamp() * 1000)


def get(u):
    for k in range(7):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read())["result"]
        except Exception as e: err = e; time.sleep(1.2 * 2 ** k)
    raise RuntimeError(f"{u}: {err}")


def main():
    r = get("https://history.deribit.com/api/v2/public/get_instruments?currency=BTC&kind=option&expired=true&include_old=true&count=10000")
    I = pd.DataFrame([(x["instrument_name"], x["expiration_timestamp"], x["creation_timestamp"], x["strike"]) for x in r if x["expiration_timestamp"] < CUT], columns=["name", "exp", "made", "K"]).drop_duplicates("name"); g = dict(tuple(I.groupby("exp"))); print("options listed", len(I), flush=True)
    S = pd.read_csv(f"{RAW}/btc_hourly.csv", index_col=0).iloc[:, 0]; jobs = []; d = dt.datetime(2020, 3, 1, tzinfo=UTC)
    while d < dt.datetime(2025, 6, 30, tzinfo=UTC):
        s = S.get(d.strftime("%Y-%m-%d %H:%M:%S")); e = next((x for x in (ms(d + dt.timedelta(hours=8 + 24 * k)) for k in (1, 2, 3)) if x in g), None)
        if s and e:
            x = g[e]; x = x[x.made < ms(d)]; ks = sorted(x.K.unique(), key=lambda k: abs(np.log(k / s)))[:3]; jobs += [(f"{d:%Y-%m-%d}", n, ms(d) - 6 * 3600000, ms(d)) for n in x[x.K.isin(ks)].name]
        d += dt.timedelta(days=1)
    F = f"{RAW}/iv_raw.jsonl"; done = {tuple(json.loads(l)[:2]) for l in open(F)} if os.path.exists(F) else set(); todo = [j for j in jobs if (j[0], j[1]) not in done]; print("requests", len(jobs), "left", len(todo), flush=True)

    def one(j):
        k, n, a, b = j; assert b <= CUT; r = get(f"https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name={n}&start_timestamp={a}&end_timestamp={b}&resolution=60")
        return [k, n, [[t, c, v] for t, c, v in zip(r["ticks"], r["close"], r["volume"]) if v > 0 and a <= t < b]]
    with ThreadPoolExecutor(5) as ex, open(F, "a") as f:
        for i, x in enumerate(ex.map(one, todo)):
            f.write(json.dumps(x) + "\n")
            if i % 1000 == 0: print(i, x[0], flush=True); f.flush()
    print("done", flush=True)


if __name__ == "__main__": main()
