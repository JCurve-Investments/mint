"""FWD-ORDERS: paper test of cheaper orders with live prices. No order is ever sent; only public market data is read.
usage: orders.py snap [minutes]   take live order-book snapshots, one a minute (each is a pretend buy and a pretend sell)
       orders.py settle           work out what happened to pretend orders at least 35 minutes old, from the public list of trades
Rules: PREREG_ORDERS.md."""
import csv, datetime as dt, json, os, sys, time, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); SN, RE = f"{H}/log/snapshots.csv", f"{H}/log/results.csv"; WAIT = 30; SIZE = .02
FEES = {"deribit": (.00015, .00035), "kraken": (.0002, .0005)}                      # resting, immediate: published entry-level fees as of 23 Dec 2026
def get(u):
    for k in range(4):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read())
        except Exception as e: err = e; time.sleep(1 + 2 * k)
    raise RuntimeError(f"{u[:80]} {err}")
def book(v):
    """best bid, its size, best ask, its size (sizes in bitcoin)"""
    if v == "deribit": r = get("https://www.deribit.com/api/v2/public/get_order_book?instrument_name=BTC-PERPETUAL&depth=1")["result"]; return r["best_bid_price"], r["best_bid_amount"] / r["best_bid_price"], r["best_ask_price"], r["best_ask_amount"] / r["best_ask_price"]
    r = get("https://futures.kraken.com/derivatives/api/v3/orderbook?symbol=PF_XBTUSD")["orderBook"]; b, a = max(r["bids"], key=lambda x: x[0]), min(r["asks"], key=lambda x: x[0]); return b[0], b[1], a[0], a[1]
def day_move(): return get("https://www.deribit.com/api/v2/public/ticker?instrument_name=BTC-PERPETUAL")["result"]["stats"]["price_change"]   # last 24 hours, %
def trades(v, a, b):
    """(time ms, price, size in bitcoin, taker side) between a and b ms, oldest first"""
    O = {}
    if v == "deribit":
        s = a
        while True:
            r = get(f"https://www.deribit.com/api/v2/public/get_last_trades_by_instrument_and_time?instrument_name=BTC-PERPETUAL&start_timestamp={s}&end_timestamp={b}&count=1000&sorting=asc")["result"]
            for t in r["trades"]: O[t["trade_id"]] = (t["timestamp"], t["price"], t["amount"] / t["price"], t["direction"])
            if not r["has_more"] or not r["trades"] or r["trades"][-1]["timestamp"] <= s: break
            s = r["trades"][-1]["timestamp"]
    else:
        e = b
        for _ in range(400):
            q = get("https://futures.kraken.com/derivatives/api/v3/history?" + urllib.parse.urlencode(dict(symbol="PF_XBTUSD", lastTime=dt.datetime.fromtimestamp(e / 1000, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z")))["history"]
            if not q: break
            T = [int(dt.datetime.fromisoformat(t["time"][:23].rstrip("Z") + "+00:00").timestamp() * 1000) for t in q]
            for t, m in zip(q, T): O[t["uid"]] = (m, t["price"], t["size"], t["side"])
            if min(T) <= a or min(T) >= e: break
            e = min(T)
    return sorted(x for x in O.values() if a <= x[0] <= b)
def rows(f): return list(csv.DictReader(open(f))) if os.path.exists(f) else []
def add(f, R):
    if not R: return
    os.makedirs(os.path.dirname(f), exist_ok=True); new = not os.path.exists(f)
    with open(f, "a", newline="") as h: w = csv.DictWriter(h, list(R[0])); new and w.writeheader(); w.writerows(R)
def snap(n):
    run = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M")
    for k in range(n):
        t0 = time.time()
        try: mv = day_move()
        except Exception as e: print("missed the day's move", e); mv = ""
        for v in FEES:
            try: b, bs, a, as_ = book(v); add(SN, [dict(run=run, ms=int(time.time() * 1000), venue=v, bid=b, bid_size=round(bs, 5), ask=a, ask_size=round(as_, 5), day_move=mv)])
            except Exception as e: print("missed", v, e)
        if k < n - 1: time.sleep(max(0, 60 - (time.time() - t0)))
    print("snapshots", n)
def judge(s, T, side):
    """Cost of a pretend order against the middle price when it was placed, in hundredths of a percent."""
    g = 1 if side == "buy" else -1; v = s["venue"]; mk, tk = FEES[v]; t0 = int(s["ms"]); b, a = float(s["bid"]), float(s["ask"]); mid = (a + b) / 2; half = (a - b) / 2; px = b if g > 0 else a; ahead = float(s["bid_size"] if g > 0 else s["ask_size"]); now = 1e4 * (half / mid + tk); done = None; seen = 0.; last = mid
    for m, p, q, d in T:
        if m <= t0 + 1000: continue                                                      # a real order needs up to a second to arrive
        if m > t0 + WAIT * 60000: break
        last = p
        if g * (px - p) > 0: done = m; break                                       # traded through our price
        if p == px and d == ("sell" if g > 0 else "buy"):
            seen += q
            if seen >= ahead + SIZE: done = m; break                               # everyone in front was served first; nobody is assumed to cancel
    cost = 1e4 * (g * (px / mid - 1) + mk) if done else 1e4 * (g * (last / mid - 1) + half / mid + tk); after = [p for m, p, _, _ in T if done and m <= done + 300000]; return dict(run=s["run"], ms=t0, venue=v, side=side, with_move="" if s["day_move"] == "" else int(g * float(s["day_move"]) > 0), filled=int(bool(done)), minutes=round((done - t0) / 60000, 2) if done else WAIT, cost_now=round(now, 3), cost_resting=round(cost, 3), saving=round(now - cost, 3), move_5m_after_fill=round(1e4 * g * (after[-1] / px - 1), 3) if done and after else "")
def settle():
    have = {(r["venue"], r["ms"]) for r in rows(RE)}; S = [s for s in rows(SN) if (s["venue"], s["ms"]) not in have and int(s["ms"]) < (time.time() - 36 * 60) * 1000]; O = []; G = {}
    for s in S: G.setdefault((s["venue"], s["run"]), []).append(s)
    for (v, _), L in sorted(G.items()):
        a, b = int(L[0]["ms"]), int(L[-1]["ms"]) + (WAIT + 5) * 60000
        try: T = trades(v, a, b)
        except Exception as e: print("trades not read", v, e); continue
        if not T or T[0][0] > a + 600000: print("trades missing", v, L[0]["run"], len(T)); continue
        for s in L: O += [judge(s, T, x) for x in ("buy", "sell")]
    add(RE, O); print("settled", len(O))
if __name__ == "__main__": snap(int(sys.argv[2]) if len(sys.argv) > 2 else 9) if sys.argv[1] == "snap" else settle()
