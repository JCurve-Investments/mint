#!/usr/bin/env python3
"""Price alarm, warning only (decision 22, approved by AP on 26 December 2026). Rules in README.md.

  alarm.py run     check every price not checked yet, add rows to log/checks.csv, print what a person must hear
  alarm.py show    the same for the last days, nothing is saved

It reads the prices MINT has already used and asks other companies what the price was at the same moment.
It changes no test, places no order and gives no price to any program. Its only output is its own log and its words. Standard library only."""
import csv, json, os, subprocess, sys, tempfile, time, urllib.request
from datetime import datetime, timedelta, timezone
from statistics import median
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = f"{HERE}/log/checks.csv"
UTC, NY, HOUR = timezone.utc, ZoneInfo("America/New_York"), 3600
START = "2026-12-26T00:00"                      # first price looked at
LIMIT = {"bitcoin": .02, "gold": .02}           # how far a used price may lie from the middle of the others
GIVE_UP = 2                                     # days a price waits for a second source
SILENT = {"bitcoin": 2, "gold": 6}              # days without a newer price before it is said (gold: weekends and holidays)
TESTS = {"Best MINT's paper test": ("claude/project-thread-1hg7pr", "research/ideal/forward/v14/data"),
         "the 200-day paper test": ("claude/project-thread-5ehhq1", "research/dd/forward200/data")}
LIVE = "the live program"
PAXG = ("PAXG Kraken", "PAXG Coinbase", "PAXG Hyperliquid")     # one token on three markets counts as ONE voice; CoinGecko's gold price is this token too
COLUMNS = ["moment", "asset", "used_by", "used", "others_say", "gap_percent", "others", "result"]


# ------------------------------------------------------------------ prices of other companies: {time in seconds: price}
def web(u, body=None):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, body, {"User-Agent": "Mozilla/5.0"} | ({"Content-Type": "application/json"} if body else {})), timeout=30) as r:
                return json.loads(r.read())
        except Exception:  # noqa: BLE001     a source that fails is only a missing answer
            if i == 2:
                raise
            time.sleep(4 * i + 2)


def kraken(pair):
    r = web(f"https://api.kraken.com/0/public/OHLC?pair={pair}&interval=60")["result"]
    return {int(x[0]) + HOUR: float(x[4]) for x in next(v for k, v in r.items() if k != "last")[:-1]}       # the last hour is not finished


def coinbase(pair, now):
    out = {}
    f = lambda t: datetime.fromtimestamp(t, UTC).strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
    r = web(f"https://api.exchange.coinbase.com/products/{pair}/candles?granularity=3600&start={f(now - 290 * HOUR)}&end={f(now)}")
    for x in r:
        if x[0] + HOUR <= now:
            out[int(x[0]) + HOUR] = float(x[4])
    return out


def deribit(name, now):
    r = web(f"https://www.deribit.com/api/v2/public/get_tradingview_chart_data?instrument_name={name}&resolution=60&start_timestamp={int(now - 290 * HOUR) * 1000}&end_timestamp={int(now) * 1000}")["result"]
    return {int(t) // 1000 + HOUR: float(c) for t, c in zip(r["ticks"], r["close"]) if t / 1000 + HOUR <= now}


def hyperliquid(coin, now):
    q = json.dumps(dict(type="candleSnapshot", req=dict(coin=coin, interval="1h", startTime=int(now - 290 * HOUR) * 1000, endTime=int(now) * 1000))).encode()
    return {int(x["t"]) // 1000 + HOUR: float(x["c"]) for x in web("https://api.hyperliquid.xyz/info", q) if x["t"] / 1000 + HOUR <= now}


def kraken_mark(sym, now):
    r = web(f"https://futures.kraken.com/api/charts/v1/mark/{sym}/1h?from={int(now - 290 * HOUR)}&to={int(now)}")["candles"]
    return {int(x["time"]) // 1000 + HOUR: float(x["close"]) for x in r if x["time"] / 1000 + HOUR <= now}


def yahoo_days(sym):
    r = web(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range=1mo&interval=1d")["chart"]["result"][0]
    return {str(datetime.fromtimestamp(t, NY).date()): float(c) for t, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]) if c}


def ask(sources):
    out = {}
    for name, f in sources.items():
        try:
            out[name] = {k: v for k, v in f().items() if v > 0}
        except Exception as e:  # noqa: BLE001
            print(f"note: {name} did not answer ({type(e).__name__})")
            out[name] = {}
    return out


# ------------------------------------------------------------------ prices MINT used
def saved(folder, branch, path):
    """Files of a branch, fetched into a folder of its own, so that this repository is not touched."""
    def git(*a, at=folder):
        r = subprocess.run(["git", "-C", at, *a], capture_output=True, text=True, timeout=300)
        if r.returncode:
            raise OSError(r.stderr.strip()[-150:])
        return r.stdout
    if not os.path.exists(f"{folder}/HEAD"):
        git("init", "-q", "--bare")
        git("remote", "add", "origin", git("remote", "get-url", "origin", at=HERE).strip())
    ref = "refs/alarm/" + branch.split("-")[-1]
    git("fetch", "-q", "--depth=1", "--filter=blob:none", "origin", f"+refs/heads/{branch}:{ref}")
    return lambda f: json.loads(git("show", f"{ref}:{path}/{f}"))


def used(since, now):
    """[(moment, asset, who, price, None or (session before, its price))], and what could not be read"""
    out, bad, tmp = [], [], tempfile.TemporaryDirectory()
    for who, (branch, path) in TESTS.items():
        try:
            get = saved(tmp.name, branch, path)
            for k, v in sorted(get("btc_6h.json").items()):
                if k[:16] >= since:
                    out.append((k[:16], "bitcoin", who, v, None))
            g = sorted(get("gold.json").items())
            for a, (d, b) in zip(g, g[1:]):
                if d >= since[:10]:
                    out.append((d, "gold", who, b, a))
        except Exception as e:  # noqa: BLE001
            bad.append(f"the prices of {who}: {type(e).__name__}")
    try:
        best, first = {}, None
        for r in saved(tmp.name, "main", "data")("prices.json"):               # one a 6-hour mark, the one saved nearest to it
            t = datetime.fromisoformat(r["time"]).timestamp()
            m = round(t / (6 * HOUR)) * 6 * HOUR
            first = first or m + 6 * HOUR
            if abs(t - m) <= 600 and (m not in best or abs(t - m) < best[m][0]):
                best[m] = (abs(t - m), r)
        for m in range(first, int(now) - 900, 6 * HOUR):
            r = best[m][1] if m in best else dict(Bitcoin="none saved", Gold="none saved")
            k = datetime.fromtimestamp(m, UTC).strftime("%Y-%m-%dT%H:%M")
            if k >= since:
                out += [(k, "bitcoin", LIVE, r.get("Bitcoin"), None), (k, "gold", LIVE, r.get("Gold"), None)]
    except Exception as e:  # noqa: BLE001
        bad.append(f"the prices of {LIVE}: {type(e).__name__}")
    tmp.cleanup()
    return out, bad


# ------------------------------------------------------------------ the check
def judge(price, others, limit):
    """(result, middle, gap in percent). others: {name: price}, never the company the price came from."""
    ok = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and 0 < x < float("inf")  # noqa: E731
    o = {k: v for k, v in others.items() if ok(v)}
    if not ok(price):
        return "WRONG", None, None                                            # no price at all was used as a price
    if len(o) < 2:
        return "one source" if o else "no source", None, None
    m = median(o.values())
    near = [v for v in o.values() if abs(v / m - 1) <= limit]
    if len(near) < 2 or len(near) <= len(o) / 2:
        return "UNCLEAR", m, 100 * (price / m - 1)
    m = median(near)
    return "WRONG" if abs(price / m - 1) > limit else "ok", m, 100 * (price / m - 1)


def gold_mark(day):
    """14:00 in New York, the full hour nearest to the futures' settlement at 13:30"""
    y, m, d = map(int, day.split("-"))
    return int(datetime(y, m, d, 14, tzinfo=NY).timestamp())


def gold_voices(get):
    p = [v for v in map(get, PAXG) if v]
    return {"PAXG": median(p) if p else None, "XAUT": get("XAUT"), "gold contract": get("gold contract")}


def others_for(u, S):
    moment, asset, who, _, prev = u
    if asset == "gold" and prev is not None:                                  # future, tokens and fund have different units: the move since the session before is compared
        d0, before = prev
        a, b, f = gold_mark(d0), gold_mark(moment), S["gold fund"]
        o = gold_voices(lambda n: before * S[n][b] / S[n][a] if S[n].get(a) and S[n].get(b) else None)
        return o | {"gold fund": before * f[moment] / f[d0] if f.get(d0) and f.get(moment) else None}
    t = int(datetime.fromisoformat(moment + "+00:00").timestamp())
    return gold_voices(lambda n: S[n].get(t)) if asset == "gold" else {n: S[n].get(t) for n in ("Kraken", "Deribit", "Hyperliquid")}


def read_rows():
    if not os.path.exists(LOG):
        return []
    with open(LOG, newline="") as f:
        return [r for r in csv.DictReader(f) if r["result"]]                  # a line cut off by a crash is checked again


def work(done, now):
    s = now.timestamp()
    U, bad = used(START, s)
    S = ask({"Kraken": lambda: kraken("XBTUSD"), "Deribit": lambda: deribit("BTC-PERPETUAL", s), "Hyperliquid": lambda: hyperliquid("BTC", s),
             "PAXG Kraken": lambda: kraken("PAXGUSD"), "PAXG Coinbase": lambda: coinbase("PAXG-USD", s), "PAXG Hyperliquid": lambda: hyperliquid("PAXG", s),
             "XAUT": lambda: kraken("XAUTUSD"), "gold contract": lambda: kraken_mark("PF_XAUUSD", s), "gold fund": lambda: yahoo_days("GLD")})
    out = []
    for u in U:
        moment, asset, who, price, _ = u
        if (moment, asset, who) in done:
            continue
        o, m, gap = {}, None, None
        try:
            age = s - (gold_mark(moment) if len(moment) == 10 else datetime.fromisoformat(moment + "+00:00").timestamp())
            if price == "none saved":
                res = "MISSING"
            else:
                o = others_for(u, S)
                res, m, gap = judge(price, o, LIMIT[asset])
            if res in ("one source", "no source"):
                if age < GIVE_UP * 86400:
                    continue                                                  # asked again at the next run
                res = "NOT CHECKED"
        except Exception:  # noqa: BLE001     one odd row must not silence the others
            res = "UNREADABLE"
        out.append(dict(moment=moment, asset=asset, used_by=who, used=price, others_say="" if m is None else f"{m:.2f}", gap_percent="" if gap is None else f"{gap:+.2f}",
                        others="; ".join(f"{k} {v:.2f}" for k, v in o.items() if v), result=res))
    return out, bad


def words(r):
    w = f"{r['asset']} at {r['moment']} UTC" if "T" in r["moment"] else f"{r['asset']} close of {r['moment']}"
    if r["result"] == "WRONG":
        return f"WARNING: {r['used_by']} used a {w} of {r['used']}, the other sources say {r['others_say'] or 'something else'} ({r['gap_percent'] or '?'}%)"
    if r["result"] == "UNCLEAR":
        return f"UNCLEAR: the sources disagree about {w} ({r['others']}); {r['used_by']} used {r['used']}"
    why = {"MISSING": "no price was saved within 10 minutes", "UNREADABLE": "the saved price can't be read"}.get(r["result"], "fewer than two other sources")
    return f"{r['result']}: {w}, {r['used_by']}: {why}"


def tell(old, new):
    """Each trouble once: silent again only while the same trouble goes on in the price before."""
    was, open_ = {}, set()
    for r in old:
        k = (r["asset"], r["used_by"])
        was[k] = r["result"]
        open_ = open_ | {k} if r["result"] in ("WRONG", "UNCLEAR") else open_ - {k} if r["result"] == "ok" else open_
    out = []
    for r in sorted(new, key=lambda r: r["moment"]):
        k = (r["asset"], r["used_by"])
        if r["result"] != "ok" and was.get(k) != r["result"]:
            out.append(words(r))
        if r["result"] in ("WRONG", "UNCLEAR"):
            open_.add(k)
        if r["result"] == "ok" and k in open_:
            open_.discard(k)
            out.append(f"OVER: {r['used_by']} uses a normal {r['asset']} price again at {r['moment']}")
        was[k] = r["result"]
    return out


def main(save, now=None):
    now = now or datetime.now(UTC)
    old = read_rows() if save else []
    new, bad = work({(r["moment"], r["asset"], r["used_by"]) for r in old}, now)
    if not save:
        for r in new:
            print(", ".join(str(v) for v in r.values()))
    for x in tell(old, new):                                                  # said before saved: a crash in between repeats a warning, it doesn't lose one
        print(x)
    for x in bad:
        print(f"note: can't read {x}")                                           # once is no trouble; if it lasts, STOPPED says it
    for who in [*TESTS, LIVE]:
        for asset, days in SILENT.items():
            newest = max((r["moment"] for r in old + new if (r["asset"], r["used_by"]) == (asset, who)), default=START)
            late = (now.date() - datetime.fromisoformat(newest[:10]).date()).days - days
            if late > 0 and late % 7 == 1 and now.hour >= 12:                 # said once, then once a week
                print(f"STOPPED: no newer {asset} price of {who} to check since {newest}")
    sys.stdout.flush()
    if save and new:
        os.makedirs(os.path.dirname(LOG), exist_ok=True)
        cut = False
        if os.path.exists(LOG):
            with open(LOG) as f:
                cut = not f.read().endswith("\n")
        with open(LOG, "a", newline="") as f:
            if cut:
                f.write("\n")
            w = csv.DictWriter(f, COLUMNS, lineterminator="\n")
            if not old and not cut:
                w.writeheader()
            w.writerows(new)
    print(f"CHECKED {len(new)} prices, {sum(r['result'] == 'ok' for r in new)} fine")


if __name__ == "__main__":
    try:
        main((sys.argv[1:] or ["show"])[0] == "run")
    except Exception as e:  # noqa: BLE001
        print(f"ALARM FAILED: {type(e).__name__}: {str(e)[:150]}")
        sys.exit(1)
