"""FWD-DIPS (FWD_DIPS_PREREG.md): paper tracking of two dip rules. usage: dips.py run | status"""
import csv, datetime as dt, hashlib, json, math, os, sys, time, urllib.parse, urllib.request
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); LOG = f"{HERE}/log/decisions.csv"; UTC, NY = dt.timezone.utc, ZoneInfo("America/New_York")
FUNDS = "SPY IWM EFA EEM QQQ EWG EWU EWJ EWH EWA XLF XLK".split(); COLS = "slot logged asset last_close_day close above_average fall_in_normal_moves signal hold_days_left position fill_quote late rules previous_hash".split()
CLOSED = {dt.date.fromisoformat(x) for x in "2026-12-25 2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 2027-07-05 2027-09-06 2027-11-25 2027-12-24 2028-01-17 2028-02-21 2028-04-14 2028-05-29 2028-06-19 2028-07-04 2028-09-04 2028-11-23 2028-12-25".split()}  # New York Stock Exchange holidays
RULES = hashlib.sha256(b"".join(open(f"{HERE}/{f}", "rb").read() for f in ("dips.py", "evaluate.py", "FWD_DIPS_PREREG.md"))).hexdigest()[:16]
def last_session(now):
    """Date of the newest finished New York session."""
    n = now.astimezone(NY); d = n.date() if n.hour >= 17 else n.date() - dt.timedelta(days=1)
    while d.weekday() > 4 or d in CLOSED: d -= dt.timedelta(days=1)
    return d
def signals(c):
    """c: closes, oldest first. For each day: above the 200-day average, 5-day fall in normal moves, sign, days still to hold, position."""
    l = [math.log(x) for x in c]; r = [None] + [b - a for a, b in zip(l, l[1:])]; out = []; left = 0
    for i in range(len(c)):
        ok = i >= 199; w = [x for x in r[max(0, i - 59):i + 1] if x is not None]
        if len(w) >= 40: m = sum(w) / len(w); s = math.sqrt(sum((x - m) ** 2 for x in w) / (len(w) - 1))
        else: s = None
        up = ok and c[i] > sum(c[i - 199:i + 1]) / 200; f = (l[i] - l[i - 5]) / (s * 5 ** .5) if s and i >= 5 else None; g = bool(up and f is not None and f < -1)
        if g: left = 5
        out.append((up, f, g, max(left, 0), 1 if left > 0 else 0)); left -= 1
    return out
def get(u):
    for k in range(5):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read())
        except Exception as e: err = e; time.sleep(2 * 2 ** k)
    raise RuntimeError(f"{u.split('?')[0]}: {err}")
def bitcoin(slot, days=560):
    """Closes at 00:00 UTC up to the slot (Coinbase daily candles)."""
    o = {}; e = slot
    while e > slot - dt.timedelta(days=days):
        a = e - dt.timedelta(days=299)
        for x in get(f"https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=86400&start={a:%Y-%m-%dT%H:%M:%SZ}&end={e - dt.timedelta(days=1):%Y-%m-%dT%H:%M:%SZ}"):
            t = dt.datetime.fromtimestamp(x[0], UTC) + dt.timedelta(days=1)
            if t <= slot: o[t] = float(x[4])
        e = a
    if slot not in o: raise RuntimeError("today's Bitcoin close is not out yet")
    return [(t, o[t]) for t in sorted(o)]
def fund(s, now):
    """Finished sessions only, dividends included in the closes (as in the past test)."""
    r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=5y&interval=1d")["chart"]["result"][0]; z = ZoneInfo(r["meta"]["exchangeTimezoneName"]); want = last_session(now); o = {}
    for t, a in zip(r["timestamp"], r["indicators"]["adjclose"][0]["adjclose"]):
        d = dt.datetime.fromtimestamp(t, z).date()
        if a is None and d == dt.datetime.fromtimestamp(r["meta"]["regularMarketTime"], z).date(): a = r["meta"]["regularMarketPrice"]     # Yahoo leaves the newest bar empty for some hours; its closing price is in the header
        if a and d <= want: o[d] = a
    if want not in o: raise RuntimeError(f"the {want} close is not out yet")
    return sorted(o.items())
def rows(): return list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []
def add(R, now):
    old = rows(); have = {(x["slot"], x["asset"]) for x in old}; h = hashlib.sha256(open(LOG, "rb").read()).hexdigest()[:16] if old else "start"; new = not os.path.exists(LOG); os.makedirs(os.path.dirname(LOG), exist_ok=True); n = 0
    with open(LOG, "a", newline="") as f:
        w = csv.DictWriter(f, COLS)
        if new: w.writeheader()
        for x in R:
            if (x["slot"], x["asset"]) not in have: w.writerow(x | dict(logged=f"{now:%Y-%m-%dT%H:%M:%SZ}", rules=RULES, previous_hash=h)); n += 1
    return n
def run():
    now = dt.datetime.now(UTC); slot = now.replace(hour=0, minute=0, second=0, microsecond=0); R, bad = [], []
    if slot < dt.datetime(2026, 12, 24, tzinfo=UTC): print("starts 24 Dec 2026, 00:00 UTC"); return
    pack = lambda a, day, c, late, q: (lambda s: dict(slot=str(slot.date()), asset=a, last_close_day=str(day), close=round(c[-1], 4), above_average=int(s[0]), fall_in_normal_moves=round(s[1], 4), signal=int(s[2]), hold_days_left=s[3], position=s[4], fill_quote=q, late=int(late)))(signals(c)[-1])
    try: b = bitcoin(slot); q = get("https://api.exchange.coinbase.com/products/BTC-USD/ticker"); R.append(pack("BTC", b[-1][0].date(), [x[1] for x in b], now - slot > dt.timedelta(minutes=60), f"{q['bid']}/{q['ask']}"))
    except Exception as e: bad.append(f"BTC: {e}")
    n = now.astimezone(NY); late = n.weekday() < 5 and (n.hour, n.minute) >= (9, 30) and n.hour < 17
    for s in FUNDS:
        try: a = fund(s, now); R.append(pack(s, a[-1][0], [x[1] for x in a], late, ""))
        except Exception as e: bad.append(f"{s}: {e}")
    k = add(R, now); print("new rows saved:", k, "of", len(R), "; invested:", [x["asset"] for x in R if x["position"]], "| failed:", bad); sys.exit(bool(bad))
def status():
    r = rows(); print(len(r), "rows,", len({x["slot"] for x in r}), "days; late", sum(int(x["late"]) for x in r), "; rules changed:", len({x["rules"] for x in r}) > 1)
if __name__ == "__main__": {"run": run, "status": status}[sys.argv[1]]()
