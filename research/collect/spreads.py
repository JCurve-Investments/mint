#!/usr/bin/env python3
"""Daily record of real trading costs for the funding gap between exchanges (approved by AP, 24 Dec 2026).

  python3 -B research/collect/spreads.py run      # append today's rows to research/collect/spreads/
  python3 -B research/collect/spreads.py status   # days and rows saved so far, no costs shown

Collection only: public pages, no account, no order, no profit worked out. It answers one open question from
research/dd/track3/REPORT_TRACK3.md (branch claude/project-thread-5ehhq1): the test assumed .15% to open a pair and .15%
to close it. What does it really cost?

What is saved
  <YYYY-MM>_book.csv     KuCoin and Hyperliquid, live order books. Every coin that traded above $5m in the last 24 hours on
                         that exchange and also has a Binance contract. Three readings about a minute apart. Cost of
                         buying and of selling $1,000, $5,000 and $25,000 at once, in hundredths of a percent (bp) from
                         the middle price, before exchange fees. Empty = the visible book was too thin.
  <YYYY-MM>_binance.csv  Binance, the same coins. Binance's live service refuses this server's region and is not used.
                         Its public archive (data.binance.vision) is read instead, two or three days later: the money
                         waiting within .2% of the price (median and worst tenth of the day), and the gap between
                         buyers' and sellers' trades in the same second. The largest files are skipped (reason "large").
  <YYYY-MM>_runs.csv     one line for each run: coins, rows and errors.
Fees are not in the costs. Rows are only added, never changed, and a missed day is never filled in for the live books.
"""
import concurrent.futures as cf, csv, datetime as dt, io, json, os, re, statistics as st, sys, time, urllib.error, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "spreads")
UTC = dt.timezone.utc
MIN_USD, SIZES, PASSES = 5e6, (1000, 5000, 25000), 3
KC, HL = "https://api-futures.kucoin.com/api/v1/", "https://api.hyperliquid.xyz/info"
BV = "https://data.binance.vision/data/futures/um/daily/"
LIST = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/daily/bookDepth/"
MAX_TRADES_ZIP = 25_000_000
COSTS = [f"{side}_{s}" for s in SIZES for side in ("buy", "sell")]
BOOK = ["date", "read_at", "exchange", "coin", "binance_symbol", "usd_24h", "mid", "spread_bp"] + COSTS
BIN = ["date", "saved_at", "coin", "binance_symbol", "within_02pct_usd_median", "within_02pct_usd_low_tenth", "trade_gap_bp_median", "trade_gaps", "reason"]
RUNS = ["date", "run_at", "exchange", "coins", "rows", "errors"]


def get(url, body=None, tries=4):
    for k in range(tries):
        try:
            data = None if body is None else json.dumps(body).encode()
            req = urllib.request.Request(url, data, {"User-Agent": "Mozilla/5.0", "Content-Type": "application/json"})
            return urllib.request.urlopen(req, timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code == 404 or k == tries - 1:
                raise
        except Exception:  # noqa: BLE001
            if k == tries - 1:
                raise
        time.sleep(2 * 2 ** k)


def cost(levels, usd, mid):
    """bp from the middle price paid for trading `usd` at once against [(price, coins)], best price first."""
    left, coins = usd, 0.0
    for px, sz in levels:
        take = min(left, px * sz)
        coins += take / px
        left -= take
        if left <= 1e-9:
            return round(abs(usd / coins / mid - 1) * 1e4, 3)
    return ""


def book_row(bids, asks):
    mid = (bids[0][0] + asks[0][0]) / 2
    r = dict(mid=mid, spread_bp=round((asks[0][0] - bids[0][0]) / mid * 1e4, 3))
    for s in SIZES:
        r[f"buy_{s}"], r[f"sell_{s}"] = cost(asks, s, mid), cost(bids, s, mid)
    return r


def binance_symbols():
    out, mark = set(), ""
    while True:
        x = get(LIST + (f"&marker={mark}" if mark else "")).decode()
        out |= set(re.findall(r"bookDepth/([A-Z0-9]+USDT)/<", x))
        m = re.search(r"<NextMarker>([^<]+)</NextMarker>", x)
        if not m:
            return out
        mark = m.group(1)


def match(coin, have):
    c = "BTC" if coin == "XBT" else coin
    if re.fullmatch(r"k[A-Z0-9]+", c):          # Hyperliquid writes 1,000 PEPE as kPEPE
        c = "1000" + c[1:]
    return next((s for s in (c + "USDT", "1000" + c + "USDT") if s in have), None)


def kucoin(have):
    L = [c for c in json.loads(get(KC + "contracts/active"))["data"]
         if c.get("quoteCurrency") == "USDT" and not c.get("isInverse") and c.get("status") == "Open" and not c.get("expireDate")]

    def read(c):
        d = json.loads(get(KC + "level2/depth100?symbol=" + c["symbol"]))["data"]
        m = float(c["multiplier"])
        return [(float(p), float(q) * m) for p, q in d["bids"]], [(float(p), float(q) * m) for p, q in d["asks"]]
    return [(c["baseCurrency"], match(c["baseCurrency"], have), float(c["turnoverOf24h"]), c) for c in L], read


def hyperliquid(have):
    meta, ctx = json.loads(get(HL, {"type": "metaAndAssetCtxs"}))

    def read(name):
        b, a = json.loads(get(HL, {"type": "l2Book", "coin": name}))["levels"]
        return [(float(x["px"]), float(x["sz"])) for x in b], [(float(x["px"]), float(x["sz"])) for x in a]
    return [(u["name"], match(u["name"], have), float(c["dayNtlVlm"]), u["name"]) for u, c in zip(meta["universe"], ctx) if not u.get("isDelisted")], read


def binance_day(sym, day):
    r = dict(reason="")
    raw = get(f"{BV}bookDepth/{sym}/{sym}-bookDepth-{day}.zip")
    z = zipfile.ZipFile(io.BytesIO(raw))
    side = {}
    for x in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))):
        if abs(float(x["percentage"])) == 0.2:
            side.setdefault(x["timestamp"], []).append(float(x["notional"]))
    thin = sorted(min(v) for v in side.values() if len(v) == 2)      # the thinner side, both sides needed
    if thin:
        r.update(within_02pct_usd_median=round(st.median(thin)), within_02pct_usd_low_tenth=round(thin[len(thin) // 10]))
    url = f"{BV}trades/{sym}/{sym}-trades-{day}.zip"
    head = urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=40)
    if int(head.headers["Content-Length"]) > MAX_TRADES_ZIP:
        return dict(r, reason="large")
    z = zipfile.ZipFile(io.BytesIO(get(url)))
    gaps, sec, last = [], None, {}
    f = io.TextIOWrapper(z.open(z.namelist()[0]))
    for x in csv.reader(f):
        if not x[0].isdigit():
            continue
        t, px, seller_hit = int(x[4]) // 1000, float(x[1]), x[5].lower() == "true"     # true = a seller hit the best buy order
        if t != sec:
            if len(last) == 2:
                gaps.append((last[False] / last[True] - 1) * 1e4)
            sec, last = t, {}
        last[seller_hit] = px
    if gaps:
        r.update(trade_gap_bp_median=round(st.median(gaps), 3), trade_gaps=len(gaps))
    return r


def append(name, fields, rows):
    p = os.path.join(OUT, name)
    new = not os.path.exists(p)
    with open(p, "a", newline="") as f:
        w = csv.DictWriter(f, fields)
        if new:
            w.writeheader()
        w.writerows(rows)


def cmd_run():
    os.makedirs(OUT, exist_ok=True)
    now = dt.datetime.now(UTC)
    day, month = now.date().isoformat(), now.strftime("%Y-%m")
    stamp = lambda: dt.datetime.now(UTC).isoformat(timespec="seconds")  # noqa: E731
    p = os.path.join(OUT, f"{month}_runs.csv")
    ok = {(r["date"], r["exchange"]) for r in csv.DictReader(open(p)) if r["rows"] != "0"} if os.path.exists(p) else set()
    try:
        have = binance_symbols()
    except Exception as e:  # noqa: BLE001
        print("FAILED: Binance's public list could not be read:", e)
        sys.exit(1)
    failed = []
    for ex, fn in (("kucoin", kucoin), ("hyperliquid", hyperliquid)):
        if (day, ex) in ok:
            print(ex, "already saved today")
            continue
        rows, errs, coins = [], [], []
        try:
            L, read = fn(have)
            coins = [x for x in L if x[1] and x[2] > MIN_USD]
            for k in range(PASSES):
                if k:
                    time.sleep(60)
                for coin, sym, usd, key in coins:
                    try:
                        b, a = read(key)
                        rows.append(dict(date=day, read_at=stamp(), exchange=ex, coin=coin, binance_symbol=sym, usd_24h=round(usd), **book_row(b, a)))
                    except Exception as e:  # noqa: BLE001
                        errs.append(f"{coin}: {type(e).__name__}")
                    time.sleep(0.1)
        except Exception as e:  # noqa: BLE001
            errs.append(f"list: {type(e).__name__} {e}"[:200])
        if rows:
            append(f"{month}_book.csv", BOOK, rows)
        append(f"{month}_runs.csv", RUNS, [dict(date=day, run_at=stamp(), exchange=ex, coins=len(coins), rows=len(rows), errors="; ".join(errs[:20]))])
        print(f"{ex}: {len(coins)} coins, {len(rows)} rows, {len(errs)} errors")
        if not rows or len(errs) > len(rows) / 5:
            failed.append(ex)
    # Binance archive: every day from two to five days ago that is not saved yet, for the live-book coins of that day (or of
    # the first day after it, at the start). A day is usually published about a day and a half after it ends.
    for back in range(5, 1, -1):
        d2 = (now.date() - dt.timedelta(days=back)).isoformat()
        q = os.path.join(OUT, f"{d2[:7]}_runs.csv")
        if d2 < "2026-12-22" or os.path.exists(q) and any(r["date"] == d2 and r["exchange"] == "binance" and r["rows"] != "0" for r in csv.DictReader(open(q))):
            continue
        want = {}
        for m in sorted({d2[:7], month}):
            q = os.path.join(OUT, f"{m}_book.csv")
            for r in csv.DictReader(open(q)) if os.path.exists(q) else []:
                want.setdefault(r["date"], {})[r["binance_symbol"]] = r["coin"]
        src = want.get(d2) or (want[min(want)] if want else {})

        def one(s):
            try:
                return dict(date=d2, saved_at=stamp(), coin=src[s], binance_symbol=s, **binance_day(s, d2)), None
            except Exception as e:  # noqa: BLE001
                return None, f"{s}: {getattr(e, 'code', type(e).__name__)}"
        if "BTCUSDT" in src and one("BTCUSDT")[1] == "BTCUSDT: 404":
            print(f"binance {d2}: not published yet")
            if back > 3:
                failed.append(f"binance {d2}")
            continue
        with cf.ThreadPoolExecutor(3) as ex_:
            res = list(ex_.map(one, sorted(src)))
        rows, errs = [r for r, _ in res if r], [e for _, e in res if e]
        if rows:
            append(f"{d2[:7]}_binance.csv", BIN, rows)
        append(f"{d2[:7]}_runs.csv", RUNS, [dict(date=d2, run_at=stamp(), exchange="binance", coins=len(src), rows=len(rows), errors="; ".join(errs[:20]))])
        print(f"binance {d2}: {len(src)} coins, {len(rows)} rows, {len(errs)} errors")
        if not rows:
            failed.append(f"binance {d2}")
    print("FAILED: " + ", ".join(failed) if failed else "all saved")
    sys.exit(1 if failed else 0)


def cmd_status():
    for f in sorted(os.listdir(OUT)):
        if f.endswith("_runs.csv"):
            for r in csv.DictReader(open(os.path.join(OUT, f))):
                print(r["date"], r["exchange"], r["coins"], "coins", r["rows"], "rows", "errors: " + (r["errors"] or "none"))


if __name__ == "__main__":
    {"run": cmd_run, "status": cmd_status}[sys.argv[1] if len(sys.argv) > 1 else "run"]()
