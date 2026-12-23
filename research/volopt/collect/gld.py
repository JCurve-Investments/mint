#!/usr/bin/env python3
"""Forward-only GLD option snapshot (Yahoo, free, no key). Data collection only: no trades, no scoring.
Saves research/volopt/forward/gld_<YYYY-MM-DD>_<HHMM>Z.json.gz: every expiry up to 100 days, strikes within 20% of spot, bid/ask/last/OI/IV.
Only saves while the US market is open, because Yahoo's closing quotes are often empty. Holidays: prints CLOSED, exit 0.
Usage: gld.py [--test]   (--test prints the counts at any hour and saves nothing)"""
import datetime as dt, gzip, http.cookiejar, json, os, sys, time, urllib.error, urllib.parse, urllib.request
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "forward")
API = "https://query1.finance.yahoo.com"
KEEP = ("contractSymbol", "strike", "bid", "ask", "lastPrice", "lastTradeDate", "volume", "openInterest", "impliedVolatility")
op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
op.addheaders = [("User-Agent", "Mozilla/5.0")]


def get(url, tries=4):
    for k in range(tries):
        try:
            return op.open(url, timeout=30).read().decode()
        except Exception:
            if k == tries - 1:
                raise
            time.sleep(5 * (k + 1))


def main():
    test = "--test" in sys.argv
    try:
        op.open("https://fc.yahoo.com", timeout=30)
    except urllib.error.HTTPError:
        pass  # answers 404 but sets the cookie
    crumb = urllib.parse.quote(get(API + "/v1/test/getcrumb"))
    chain = lambda e=None: json.loads(get(f"{API}/v7/finance/options/GLD?crumb={crumb}" + (f"&date={e}" if e else "")))["optionChain"]["result"][0]
    first = chain(); q = first["quote"]; S = q["regularMarketPrice"]; now = dt.datetime.now(dt.timezone.utc)
    if q["marketState"] != "REGULAR" and not test:
        print("CLOSED", q["marketState"]); return 0
    exps = [e for e in first["expirationDates"] if e - now.timestamp() < 100 * 86400]
    rows = []
    for e in exps:
        o = chain(e)["options"][0]; time.sleep(0.5)
        for side in ("calls", "puts"):
            rows += [dict({k: c.get(k) for k in KEEP}, type=side[0].upper(), expiration=e) for c in o[side] if abs(c["strike"] / S - 1) <= .2]
    two = sum(1 for r in rows if r["bid"] and r["ask"]); print(f"spot {S} expiries {len(exps)} contracts {len(rows)} two-sided {two}")
    if test:
        return 0
    if len(rows) < 200 or two < len(rows) / 2:
        print("FAILED: too few usable quotes, nothing saved"); return 1
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, f"gld_{now:%Y-%m-%d_%H%M}Z.json.gz")
    with gzip.open(p, "wt") as f:
        json.dump(dict(collected_at=now.isoformat(), quote={k: q.get(k) for k in ("regularMarketPrice", "regularMarketTime", "bid", "ask", "marketState")}, options=rows), f)
    print("saved", os.path.normpath(p), os.path.getsize(p)); return 0


if __name__ == "__main__":
    sys.exit(main())
