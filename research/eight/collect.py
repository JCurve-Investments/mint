"""EIGHT-1 forward collector (running daily since 23 Dec 2026, approved by AP on a decision card). Collection only, nothing is scored.
usage: collect.py <output folder> | collect.py test   (test: endpoints answer and development dates parse; no value is printed or kept)
Saves one JSON line per run with the time it was fetched, so later tests know what was visible when. Only things that cannot be downloaded honestly later:
 - exchange_flows: Coin Metrics relabels exchange addresses, so past values change; we keep the last 10 days as seen today
 - book: Kraken perpetual and spot order book, coins within 0.5, 1, 2 and 5% of the mid price
 - funds: shares outstanding of the Bitcoin and gold funds; the daily change is money flowing in or out
Binance depth and Kraken liquidations are kept by the exchanges and can be fetched later (fetch.py). Option skew is already saved twice a day by ANT-1."""
import datetime as dt, http.cookiejar, json, os, sys, urllib.request
UA = {"User-Agent": "Mozilla/5.0"}; now = lambda: dt.datetime.now(dt.timezone.utc)
def get(u, op=None): return (op.open if op else urllib.request.urlopen)(urllib.request.Request(u, headers=UA), timeout=30).read()
def flows(a, b): return [[r["time"][:10], r["FlowInExNtv"], r["FlowOutExNtv"], r["SplyExNtv"]] for r in json.loads(get(f"https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=FlowInExNtv,FlowOutExNtv,SplyExNtv&start_time={a}&end_time={b}"))["data"]]
def book():
    b = json.loads(get("https://futures.kraken.com/derivatives/api/v3/orderbook?symbol=PF_XBTUSD"))["orderBook"]; B, A = ([(float(p), float(q)) for p, q in b[k]] for k in ("bids", "asks")); m = (max(B)[0] + min(A)[0]) / 2
    return dict(mid=m, reach=[min(B)[0] / m - 1, max(A)[0] / m - 1], bids={k: sum(q for p, q in B if p >= m * (1 - k)) for k in (.005, .01, .02, .05)}, asks={k: sum(q for p, q in A if p <= m * (1 + k)) for k in (.005, .01, .02, .05)})
def funds():
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
    try: get("https://fc.yahoo.com", op)
    except Exception: pass
    c = get("https://query1.finance.yahoo.com/v1/test/getcrumb", op).decode(); q = json.loads(get(f"https://query1.finance.yahoo.com/v7/finance/quote?symbols=IBIT,FBTC,GBTC,ARKB,BITB,GLD,IAU,GLDM&crumb={urllib.request.quote(c)}", op))["quoteResponse"]["result"]
    return {x["symbol"]: dict(shares=x.get("sharesOutstanding"), nav_assets=x.get("netAssets"), price=x.get("regularMarketPrice"), time=x.get("regularMarketTime")) for x in q}
if __name__ == "__main__":
    t = now(); P = dict(exchange_flows=lambda: flows((t - dt.timedelta(days=10)).date(), t.date()), book=book, funds=funds)
    if sys.argv[1] == "test":
        print("flows, development dates:", len(flows("2025-06-01", "2025-06-10")), "days"); b = book(); print("book fields", list(b), "reaches at least 1%:", b["reach"][0] < -.01 and b["reach"][1] > .01); f = funds(); print("funds with share counts:", [k for k, v in f.items() if v["shares"]], "with assets:", [k for k, v in f.items() if v["nav_assets"]]); sys.exit()
    r = {"fetched": t.isoformat()}
    for k, f in P.items():
        try: r[k] = f()
        except Exception as e: r[k] = {"error": repr(e)[:200]}
    os.makedirs(sys.argv[1], exist_ok=True); open(f"{sys.argv[1]}/{t:%Y-%m}.jsonl", "a").write(json.dumps(r) + "\n")
