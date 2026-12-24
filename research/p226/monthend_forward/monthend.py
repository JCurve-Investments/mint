"""FWD-MONTHEND (FWD_MONTHEND_PREREG.md): paper test of month-end rebalancing. Standard library only; public prices; no orders.
usage: monthend.py run (near the New York close) | settle (early next month) | status | verdict"""
import csv, datetime as dt, hashlib, json, math, os, statistics as st, sys, time, urllib.parse, urllib.request
from zoneinfo import ZoneInfo
HERE = os.path.dirname(os.path.abspath(__file__)); DEC, RES, WLD = (f"{HERE}/log/{x}.csv" for x in ("decisions", "results", "world")); NY, UTC, D = ZoneInfo("America/New_York"), dt.timezone.utc, dt.timedelta(days=1)
START, WORLD_START, LOOKS = "2026-12", "2027-01", {"2029-12": .02, "2031-12": .04}      # first month of the account, first month of the test, look -> p needed
SIDE, BORROW, MONEY = .0003, .005, 10000.                                           # cost a side for each fund, borrowing fee a year on the fund sold, paper dollars a side
SD_US, SD_WORLD, LIMIT, MISSED = .0295, .0172, .35, .10                                # past monthly swings used to put both parts on one scale; loss limit; missed months allowed
WORLD = "^AEX ^AXJO ^BFX ^FCHI ^FTSE ^GDAXI ^GSPTSE ^HSI ^N225 ^SSMI ^STOXX50E".split()
RULES = hashlib.sha256(b"".join(open(f"{HERE}/{f}", "rb").read() for f in ("monthend.py", "FWD_MONTHEND_PREREG.md"))).hexdigest()[:16]
def closed(y):
    """New York Stock Exchange holidays of a year."""
    nth = lambda m, wd, n: (lambda a: a + D * ((wd - a.weekday()) % 7 + 7 * (n - 1)))(dt.date(y, m, 1)); a, b, c = y % 19, y // 100, y % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30; l = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7; m = (a + 11 * h + 22 * l) // 451; easter = dt.date(y, (h + l - 7 * m + 114) // 31, (h + l - 7 * m + 114) % 31 + 1)
    out = {nth(1, 0, 3), nth(2, 0, 3), easter - 2 * D, nth(6, 0, 1) - 7 * D, nth(9, 0, 1), nth(11, 3, 4)}
    for x in [dt.date(y, 1, 1), dt.date(y, 7, 4), dt.date(y, 12, 25)] + ([dt.date(y, 6, 19)] if y >= 2022 else []):
        if x.weekday() == 6: out.add(x + D)
        elif x.weekday() < 5: out.add(x)
        elif x.month != 1: out.add(x - D)                                        # a Saturday New Year's Day is not moved
    return out
def sessions(y, m): h = closed(y); a = dt.date(y, m, 1); return [d for d in (a + i * D for i in range(31)) if d.month == m and d.weekday() < 5 and d not in h]
def get(s, rng="3mo"):
    for k in range(6):
        try: return json.loads(urllib.request.urlopen(urllib.request.Request(f"https://query{1 + k % 2}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?range={rng}&interval=1d", headers={"User-Agent": "Mozilla/5.0"}), timeout=25).read())["chart"]["result"][0]
        except Exception as e: err = e; time.sleep(2 * 2 ** min(k, 3))
    raise RuntimeError(f"{s}: {err}")
def closes(r, now):
    """Finished sessions only, dividends included where the source has them. Yahoo leaves the newest bar empty for some hours; its closing price is then in the header."""
    z = ZoneInfo(r["meta"]["exchangeTimezoneName"]); t = r["meta"]["currentTradingPeriod"]["regular"]; ind = r["indicators"]; v = ind["adjclose"][0]["adjclose"] if "adjclose" in ind else ind["quote"][0]["close"]; last = dt.datetime.fromtimestamp(r["meta"]["regularMarketTime"], z).date(); o = {}
    today = dt.datetime.fromtimestamp(t["start"], z).date(); live = now.timestamp() < t["end"] + 900                    # today's bar counts 15 minutes after the close
    for a, x in zip(r["timestamp"], v):
        d = dt.datetime.fromtimestamp(a, z).date()
        if live and d >= today: continue
        if x is None and d == last: x = r["meta"]["regularMarketPrice"]
        if x: o[d] = float(x)
    return o
def side(s, b, z, j): return 1 if s[z] / s[j] > b[z] / b[j] else -1                   # +1: buy bonds (TLT), sell shares (SPY); -1: the reverse
def rows(f): return list(csv.DictReader(open(f))) if os.path.exists(f) else []
def add(f, x, key):
    old = rows(f)
    if any(all(o[k] == str(x[k]) for k in key) for o in old): return False
    x = x | dict(rules=RULES, previous_hash=hashlib.sha256(open(f, "rb").read()).hexdigest()[:16] if old else "start"); new = not old; os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, "a", newline="") as h:
        w = csv.DictWriter(h, list(x))
        if new: w.writeheader()
        w.writerow(x)
    return True
def run(now=None):
    now = now or dt.datetime.now(UTC); n = now.astimezone(NY); S = sessions(n.year, n.month); z, nxt, e = S[-5], S[-4], S[-1]; mo = f"{n:%Y-%m}"
    if n.date() not in (z, nxt) or mo < START: print(f"NOT TODAY: the decision day of {mo} is {z}"); return
    if any(x["month"] == mo for x in rows(DEC)): print(f"ALREADY RECORDED for {mo}"); return
    q = {s: get(s) for s in ("SPY", "TLT")}; t = q["SPY"]["meta"]["currentTradingPeriod"]["regular"]; left = (t["end"] - now.timestamp()) / 60; P = {s: closes(r, now) for s, r in q.items()}; j = max(d for d in P["SPY"] if d < S[0])
    if dt.datetime.fromtimestamp(t["start"], NY).date() != n.date(): sys.exit("FAILED: the price source does not show today's session")
    if not 10 <= left <= 60: print(f"WAIT: {left:.0f} minutes to the close; decisions are taken 60 to 10 minutes before it"); return
    if n.date() == z:                                                                # on time: today's live prices stand in for the close
        for s, r in q.items():
            if now.timestamp() - r["meta"]["regularMarketTime"] > 1200: sys.exit(f"FAILED: the {s} price is more than 20 minutes old")
            P[s][z] = float(r["meta"]["regularMarketPrice"])
        late, fill = 0, z
    else: late, fill = 1, nxt                                                       # one session late: the signal of the decision day, filled at the next close
    g = side(P["SPY"], P["TLT"], z, j); x = dict(month=mo, logged=f"{now:%Y-%m-%dT%H:%M:%SZ}", decision_day=str(z), fill_day=str(fill), last_day=str(e), late=late, buy="TLT" if g > 0 else "SPY", sell="SPY" if g > 0 else "TLT", spy_month_pct=round(100 * (P["SPY"][z] / P["SPY"][j] - 1), 4), tlt_month_pct=round(100 * (P["TLT"][z] / P["TLT"][j] - 1), 4), spy_seen=P["SPY"][z], tlt_seen=P["TLT"][z], minutes_to_close=round(left))
    add(DEC, x, ["month"]); print(f"RECORDED {mo}: buy {x['buy']}, sell {x['sell']}, at the close of {fill}, until the close of {e}" + (" (one session late)" if late else ""))
def bill(now):
    c = closes(get("^IRX"), now); return lambda d: next((c[x] for x in (d - i * D for i in range(12)) if x in c), 0.) / 100
def us_month(x, S, B, rate):
    """Result of one month: prices only, after trading costs, after all identified costs."""
    f, e = (dt.date.fromisoformat(x[k]) for k in ("fill_day", "last_day")); g = 1 if x["buy"] == "TLT" else -1; p = g * ((B[e] / B[f] - 1) - (S[e] / S[f] - 1)); days = (e - f).days; c1 = 4 * SIDE; c2 = (BORROW + rate(f)) * days / 365
    return dict(prices_pct=round(100 * p, 4), after_trading_costs_pct=round(100 * (p - c1), 4), after_all_costs_pct=round(100 * (p - c1 - c2), 4), days=days, spy_fill=S[f], spy_end=S[e], tlt_fill=B[f], tlt_end=B[e])
def world_month(c, tlt, y, m):
    """A foreign share index: against its move relative to US long bonds, last 4 sessions and, as control, the 4 sessions ending 10 sessions earlier."""
    b = {}; k = sorted(tlt)
    for d in c:
        a = [x for x in k if x <= d][-1:]
        if a and (d - a[0]).days <= 5: b[d] = tlt[a[0]]
    ds = sorted(d for d in c if d in b); g = [i for i, d in enumerate(ds) if (d.year, d.month) == (y, m)]
    if len(g) < 16 or g[0] == 0: return None
    j, out = ds[g[0] - 1], []
    for back in (0, 10):
        z, e = ds[g[-1] - 4 - back], ds[g[-1] - back]; out.append(round(-100 * side(c, b, z, j) * (c[e] / c[z] - 1), 4))
    return out
def settle(now=None):
    now = now or dt.datetime.now(UTC); n = now.astimezone(NY).date(); bad = []; have = {x["month"] for x in rows(RES)}; todo = [x for x in rows(DEC) if x["month"] not in have and dt.date.fromisoformat(x["last_day"]) < n]
    if todo:
        S, B = (closes(get(s, "1y"), now) for s in ("SPY", "TLT")); rate = bill(now)
        for x in todo:
            f, e = (dt.date.fromisoformat(x[k]) for k in ("fill_day", "last_day"))
            if not all(d in P for P in (S, B) for d in (f, e)): print("NO PRICE for", x["month"], "on", f, "or", e, "- not settled"); continue
            add(RES, dict(month=x["month"], settled=str(n), late=x["late"], buy=x["buy"]) | us_month(x, S, B, rate), ["month"]); print("SETTLED", x["month"])
    p = n.replace(day=1) - D; mo = f"{p:%Y-%m}"
    if mo >= WORLD_START and n.day >= 3:
        done = {x["index"] for x in rows(WLD) if x["month"] == mo}; T = closes(get("TLT", "6mo"), now) if len(done) < len(WORLD) else None
        for s in WORLD:
            if s in done: continue
            try:
                v = world_month(closes(get(s, "6mo"), now), T, p.year, p.month)
                if v: add(WLD, dict(month=mo, index=s, settled=str(n), last_4_sessions_pct=v[0], mid_month_pct=v[1]), ["month", "index"])
                else: bad.append(f"{s}: too few sessions")
            except Exception as e: bad.append(f"{s}: {e}")
    print("indexes not saved:", bad or "none"); status(); report()
def path():
    v = {k: 0. for k in ("prices_pct", "after_trading_costs_pct", "after_all_costs_pct")}; top = low = 0.
    for x in rows(RES):
        for k in v: v[k] += MONEY * float(x[k]) / 100
        top = max(top, v["after_all_costs_pct"]); low = max(low, top - v["after_all_costs_pct"])
    return v, low / MONEY
def scores():
    """Months of the test: half US pair after trading costs, half average of at least 8 foreign indexes, each divided by its past swing."""
    u = {x["month"]: float(x["after_trading_costs_pct"]) / 100 / SD_US for x in rows(RES) if x["month"] >= WORLD_START}; w = {}
    for x in rows(WLD): w.setdefault(x["month"], []).append(float(x["last_4_sessions_pct"]) / 100)
    return {m: (u[m] + st.mean(w[m]) / SD_WORLD) / 2 for m in sorted(u) if len(w.get(m, [])) >= 8}
def t_p(r):
    """One-sided p that the average is above zero (Student's t, integrated numerically)."""
    n = len(r)
    if n < 3 or st.stdev(r) == 0: return 1.
    t, v = st.mean(r) / st.stdev(r) * n ** .5, n - 1; k = math.exp(math.lgamma((v + 1) / 2) - math.lgamma(v / 2)) / (v * math.pi) ** .5; f = lambda x: k * (1 + x * x / v) ** (-(v + 1) / 2); m = 2000; s = abs(t) / m; a = s * (f(0) / 2 + sum(f(s * i) for i in range(1, m)) + f(abs(t)) / 2); return .5 - a if t > 0 else .5 + a
def due(upto):
    y, m = map(int, START.split("-")); o = []
    while f"{y}-{m:02d}" <= upto: o.append(f"{y}-{m:02d}"); y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    return o
def status(now=None):
    n = (now or dt.datetime.now(UTC)).astimezone(NY); S = sessions(n.year, n.month); upto = f"{n:%Y-%m}" if n.date() > S[-4] else f"{S[0] - D:%Y-%m}"; q = rows(DEC); have = {x["month"] for x in q}; gone = [m for m in due(upto) if m not in have]; ok = True
    for f in (DEC, RES, WLD):
        L = open(f, "rb").read().splitlines(True) if os.path.exists(f) else []; R = rows(f)
        for i, x in enumerate(R): ok &= x["previous_hash"] == (hashlib.sha256(b"".join(L[:i + 1])).hexdigest()[:16] if i else "start") and x["rules"] == RULES
    print("records and rules unchanged" if ok else "RULES CHANGED OR RECORDS ALTERED", "| months decided", len(q), "late", sum(x["late"] == "1" for x in q), "missed", gone or "none", "| settled", len(rows(RES)))
    if path()[1] >= LIMIT: print("LOSS LIMIT REACHED: stop the test")
def report():
    v, low = path(); R = rows(RES); q = rows(DEC); open_ = [x for x in q if x["month"] not in {r["month"] for r in R}]; f = lambda x: f"{'-' if x < 0 else '+'}${abs(x):,.2f}"
    T = ["# Month-end rebalancing: paper test", "", f"Updated {dt.datetime.now(UTC):%d %B %Y}. Paper only: no real money, separate from every MINT portfolio.", "", f"Each month it buys ${MONEY:,.0f} of the fund that did worse (US shares, SPY, or long US government bonds, TLT) and sells ${MONEY:,.0f} of the other for the last four trading days.", "", "| | Profit since December 2026 |", "|---|---:|", f"| Recorded, prices only | {f(v['prices_pct'])} |", f"| After trading costs | {f(v['after_trading_costs_pct'])} |", f"| Estimated, after all identified costs | {f(v['after_all_costs_pct'])} |", f"| Largest fall so far, after all costs | {100 * low:.1f}% of ${MONEY:,.0f} |", "", "| Month | Bought | Prices only | After trading costs | After all identified costs |", "|---|---|---:|---:|---:|"]
    T += [f"| {x['month']} | {x['buy']}{' (one day late)' if x['late'] == '1' else ''} | {float(x['prices_pct']):+.2f}% | {float(x['after_trading_costs_pct']):+.2f}% | {float(x['after_all_costs_pct']):+.2f}% |" for x in reversed(R)] + [f"| {x['month']} | {x['buy']}, sold {x['sell']} | open | open | open |" for x in open_]
    T += ["", "All identified costs = 0.03% a side for each fund, a 0.5% a year borrowing fee and the T-bill interest given up. Tax is not included.", "", "One month says almost nothing: in the past an average month made 0.5% but swung by about 3%. The rules allow a verdict only after December 2029 and December 2031."]
    open(f"{HERE}/REPORT.md", "w").write("\n".join(T) + "\n")
def verdict():
    s = scores(); last = f"{dt.datetime.now(UTC).astimezone(NY).date().replace(day=1) - D:%Y-%m}"; looks = [m for m in LOOKS if m <= last]
    if not looks: print("no verdict before January 2030"); return
    look = looks[-1]; r = [v for m, v in s.items() if m <= look]; need = [m for m in due(look) if m >= WORLD_START]; miss = 1 - len(r) / len(need); us = sum(float(x["after_all_costs_pct"]) for x in rows(RES) if x["month"] <= look)
    if miss > MISSED: print(dict(look=look, verdict="invalid: too many missed months", missed=miss)); return
    p = t_p(r); w = [x for x in rows(WLD) if x["month"] <= look]; print(dict(look=look, verdict="PASS" if p < LOOKS[look] and us > 0 else "not proven", p=round(p, 4), p_needed=LOOKS[look], months=len(r), account_after_all_costs_pct=round(us, 2), foreign_last_4=round(st.mean(float(x["last_4_sessions_pct"]) for x in w), 3), foreign_mid_month=round(st.mean(float(x["mid_month_pct"]) for x in w), 3), missed=round(miss, 3)))
if __name__ == "__main__": dict(run=run, settle=settle, status=status, verdict=verdict)[sys.argv[1]]()
