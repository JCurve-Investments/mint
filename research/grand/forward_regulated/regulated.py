"""FWD-REGULATED. Rules in RULES.md.  regulated.py run -> saves new prices and adds the sessions up to the 20th to log/daily.csv.  look -> figures, only after 12, 24 or 36 periods.  check -> made-up markets with a known answer."""
import csv, hashlib, io, json, os, random, subprocess, sys, time
from datetime import date, datetime, timedelta, timezone
from statistics import NormalDist, mean, median, stdev
from zoneinfo import ZoneInfo
H = os.path.dirname(os.path.abspath(__file__)); LOG, PRICES, FROZEN = f"{H}/log/daily.csv", f"{H}/log/prices.csv", f"{H}/log/frozen.json"; START = date(2027, 1, 1); NY = ZoneInfo("America/New_York")
ENTER, W, COST, ROLL, FEE, NEED = .10, .50, .0015, .0005, .0025, .50; COINS = ("BTC", "ETH"); CODE = "FGHJKMNQUVXZ"; COLS = ["day", "reserve", "reserve_cost2", "tbill", "btc_in", "eth_in", "prev", "hash"]

def get(u):
    for i in range(4):
        o = subprocess.run(["curl", "-sf", "-m", "60", *(["-A", "Mozilla/5.0"] if "yahoo" in u else []), u], capture_output=True, text=True)
        if o.returncode == 0 and o.stdout: return o.stdout
        time.sleep(3 * 2 ** i)
    raise SystemExit(f"could not download {u}")
def expiry(y, m): e = date(y + m // 12, m % 12 + 1, 1) - timedelta(days=1); return e - timedelta(days=(e.weekday() - 4) % 7)
def after(ym): return (ym[0] + ym[1] // 12, ym[1] % 12 + 1)
def fetch(today):
    """Closes up to yesterday: this month's and the next two contracts, the coins at 16:00 New York, T-bills."""
    P = {}; first = today - timedelta(days=75); yms = [(today.year, today.month)]; yms += [after(yms[0])]; yms += [after(yms[1])]
    for c in COINS:
        for y, m in yms:
            if expiry(y, m) < today: continue
            r = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{c}{CODE[m - 1]}{y % 100:02d}.CME?range=3mo&interval=1d"))["chart"]["result"][0]
            for t, v in zip(r.get("timestamp") or [], r["indicators"]["quote"][0].get("close") or []):
                d = datetime.fromtimestamp(t, NY).date()
                if v and first <= d < today and d.weekday() < 5: P[c, f"{y}-{m:02d}", d] = float(v)
        a = datetime(first.year, first.month, first.day, tzinfo=timezone.utc); end = datetime(today.year, today.month, today.day, tzinfo=timezone.utc)
        while a < end:
            b = min(a + timedelta(hours=290), end)
            for q in json.loads(get(f"https://api.exchange.coinbase.com/products/{c}-USD/candles?granularity=3600&start={a:%Y-%m-%dT%H:%M:%SZ}&end={b:%Y-%m-%dT%H:%M:%SZ}")):
                t = datetime.fromtimestamp(q[0], NY)
                if t.hour == 15 and t.weekday() < 5 and t.date() < today: P[c, "coin", t.date()] = float(q[4])                      # the hour that ends at 16:00
            a = b; time.sleep(.3)
    o = get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd={first}&coed={today}")
    for r in csv.reader(io.StringIO(o)):
        if r and r[0][:1].isdigit() and r[1] not in ("", "."): P["TB", "rate", date.fromisoformat(r[0])] = float(r[1])
    return P
def rolls(days): o = {}; [o.__setitem__((d.year, d.month), d) for d in days if d.day <= 20]; return o                                      # last session on or before the 20th
def walk(P, c, start, last, k):
    """One coin's book, all money in T-bills at `start`. Yields day, return, T-bill return, in or out."""
    days = sorted(d for a, b, d in P if (a, b) == (c, "coin") and d <= last and any((c, f"{y}-{m:02d}", d) in P for y, m in ((d.year, d.month), after((d.year, d.month))))); R = rolls(days); tb = sorted((d, v) for (a, b, d), v in P.items() if a == "TB")
    S = lambda d: P[c, "coin", d]; name = lambda ym: f"{ym[0]}-{ym[1]:02d}"; use = lambda d: after((d.year, d.month)) if d >= R.get((d.year, d.month), date.max) else (d.year, d.month); rate = lambda d: [v for e, v in tb if e <= d][-1] / 100
    def F(ym, d):
        if (c, name(ym), d) not in P: raise SystemExit(f"STOP: no price for {c} {name(ym)} on {d}")
        return P[c, name(ym), d]
    sig, gaps, E, q, on, held, out, p = {}, [], 1., 0., False, None, [], None
    for d in days:
        ym = use(d)
        if (c, name(ym), d) in P: gaps.append((P[c, name(ym), d] / S(d) - 1) * 365 / (expiry(*ym) - d).days)
        elif d >= start: raise SystemExit(f"STOP: no price for {c} {name(ym)} on {d}")
        sig[d] = median(gaps[-5:]) if len(gaps) >= 5 else None
    for d in days:
        if d >= start and p:
            n = (d - max(p, start - timedelta(days=1))).days; E0 = E; t = rate(p) * n / 365; E += (E - q * S(p)) * t - q * S(p) * FEE * n / 365
            if q: E += q * (S(d) - S(p)) - q * (F(held, d) - F(held, p))
            a = sig[p]; new = on if a is None else (a > rate(p) if on else a > max(ENTER, rate(p)))
            if on and not new: E -= k * COST * q * S(d); q, held = 0., None
            elif new and not on: q = W * E / S(d); E -= k * COST * q * S(d); held = use(d)
            elif on and (held != use(d) or E / (q * S(d)) - 1 < NEED):
                z = W * E / S(d); E -= k * (COST * abs(z - q) + ROLL * z * (held != use(d))) * S(d); q, held = z, use(d)
            on = new; out.append((d, E / E0 - 1, t, on))
        p = d
    return out
def book(P, start, last, k): x = [walk(P, c, start, last, k) for c in COINS]; m = [{r[0]: r for r in y} for y in x]; assert set(m[0]) == set(m[1]), "the two coins have different sessions"; return [(d, sum(y[d][1] for y in m) / 2, m[0][d][2], [y[d][3] for y in m]) for d in sorted(m[0])]
def frozen(): return {f: hashlib.sha256(open(f"{H}/{f}", "rb").read()).hexdigest() for f in ("RULES.md", "regulated.py")}
def stamp(r): return hashlib.sha256("|".join(str(r[k]) for k in COLS[:-1]).encode()).hexdigest()[:16]
def add(f, cols, new, old):
    with open(f, "a", newline="") as h:
        w = csv.DictWriter(h, cols)
        if not old: w.writeheader()
        w.writerows(new)
def run(today=None):
    today = today or datetime.now(NY).date()
    if json.load(open(FROZEN)) != frozen(): raise SystemExit("STOP: the rules or the program were changed after registration")
    old = list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []; prev = "start"
    for r in old:
        if r["prev"] != prev or r["hash"] != stamp(r): raise SystemExit(f"STOP: the record was altered at {r['day']}")
        prev = r["hash"]
    if today <= date(2027, 1, 20): return print("nothing to add before 21 January 2027")
    P = {(r["what"], r["contract"], date.fromisoformat(r["day"])): float(r["price"]) for r in csv.DictReader(open(PRICES))} if os.path.exists(PRICES) else {}; N = fetch(today); add(PRICES, ["what", "contract", "day", "price"], [dict(what=a, contract=b, day=d, price=v) for (a, b, d), v in sorted(N.items()) if (a, b, d) not in P], P); P = N | P      # the first saved price counts
    m = date(today.year, today.month, 20); last = m if today > m else (m.replace(day=1) - timedelta(days=1)).replace(day=20); a, b = book(P, START, last, 1), book(P, START, last, 2); new = []
    for i, (x, y) in enumerate(zip(a, b)):
        r = dict(day=str(x[0]), reserve=f"{x[1]:.10f}", reserve_cost2=f"{y[1]:.10f}", tbill=f"{x[2]:.10f}", btc_in=int(x[3][0]), eth_in=int(x[3][1]))
        if i < len(old):
            if any(abs(float(old[i][k]) - float(r[k])) > 1e-9 for k in ("reserve", "tbill")) or old[i]["day"] != r["day"]: raise SystemExit(f"STOP: saved prices give another figure for {r['day']}")
            continue
        r["prev"] = prev; r["hash"] = prev = stamp(r); new.append(r)
    add(LOG, COLS, new, old); e = pk = 1.; worst = 0.
    for r in old + new: e *= 1 + float(r["reserve"]); pk = max(pk, e); worst = max(worst, 1 - e / pk)
    print(f"added {len(new)} sessions, record ends {(old + new)[-1]['day']}; rows {len(old) + len(new)}; worst fall so far {100 * worst:.2f}%" + ("  FAILED: early stop" if worst >= .03 else ""))
def look():
    m = {}
    for x in csv.DictReader(open(LOG)): d = date.fromisoformat(x["day"]); m.setdefault((d.year, d.month) if d.day <= 20 else after((d.year, d.month)), []).append(float(x["reserve"]) - float(x["tbill"]))
    if len(m) not in (12, 24, 36): raise SystemExit(f"{len(m)} periods recorded; looks are allowed only after 12, 24 and 36")
    s = [sum(v) for v in m.values()]; se = 1.5 * stdev(s) / len(s) ** .5; p = 1 - NormalDist().cdf(mean(s) / se); print(f"extra over T-bills {1200 * mean(s):+.2f} points a year (error {1200 * se:.2f}), p {p:.4f}: {'PASS' if p < .0167 else 'not proven' if len(m) == 36 else 'continue'}")
def check():
    for gap in (.15, .0, .06):                                                                                                                     # a constant yearly gap, T-bills 4%, coin price wandering 3% a day
        o = []
        for s in range(20):
            g = random.Random(s); P, d = {}, date(2026, 12, 1); v = {c: 100. for c in COINS}
            while d <= date(2028, 1, 20):
                P["TB", "rate", d] = 4.
                if d.weekday() < 5:
                    for c in COINS:
                        v[c] *= 2.718281828 ** g.gauss(0, .03); P[c, "coin", d] = v[c]; ym = (d.year, d.month)
                        for _ in range(3):
                            if expiry(*ym) >= d: P[c, f"{ym[0]}-{ym[1]:02d}", d] = v[c] * (1 + gap * (expiry(*ym) - d).days / 365)
                            ym = after(ym)
                d += timedelta(days=1)
            r = book(P, START, date(2028, 1, 20), 1); o.append(100 * sum(x[1] - x[2] for x in r) / ((r[-1][0] - START).days + 1) * 365)
        print(f"gap {100 * gap:.0f}%: extra {mean(o):+.2f} points a year (spread {stdev(o):.2f})")
if __name__ == "__main__": {"run": run, "look": look, "check": check, "freeze": lambda: json.dump(frozen(), open(FROZEN, "w"), indent=1)}[sys.argv[1]]()
