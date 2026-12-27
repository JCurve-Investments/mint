"""FWD-RESERVE2. Rules in RULES.md. The program of ../forward_reserve/reserve.py with one change: BAND is .10 of the target size, not .25.  reserve.py check  -> replays Sep 2024 to June 2025 and compares with the research series.  reserve.py run -> adds every complete month from January 2027 to log/daily.csv.  reserve.py look -> figures, only after 12, 24 or 36 months."""
import csv, hashlib, io, json, os, subprocess, sys, time, urllib.error, urllib.request, zipfile
from datetime import date, datetime, timedelta, timezone
H = os.path.dirname(os.path.abspath(__file__)); LOG = f"{H}/log/daily.csv"; FROZEN = f"{H}/log/frozen.json"; COINS = ("BTCUSDT", "ETHUSDT"); START = date(2027, 1, 1)
ENTER, USE, COST, BAND = .10, .75, .0015, .10; B = "https://data.binance.vision/data/"
COLS = ["day", "reserve", "reserve_cost2", "tbill", "btc_in", "eth_in", "margin_hit", "prev", "hash"]

def get(u):
    for i in range(4):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "python"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: raise SystemExit(f"not published yet: {u}")
            time.sleep(2 ** i)
        except OSError: time.sleep(2 ** i)
    raise SystemExit(f"could not download {u}")
def fred(a, b):
    o = subprocess.run(["curl", "-sf", "-m", "60", "--retry", "3", f"https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd={a}&coed={b}"], capture_output=True, text=True).stdout     # FRED answers curl, not Python's own client
    if "DTB3" not in o: raise SystemExit("T-bill rates could not be downloaded")
    return o
def rows(u): z = zipfile.ZipFile(io.BytesIO(get(B + u))); return [r for r in csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r and r[0].isdigit()]
def day(t): t = int(t); t = t / 1e6 if t > 1e14 else t / 1e3; return datetime.fromtimestamp(t, timezone.utc).date()
def month(c, m):
    s = {day(r[0]): float(r[4]) for r in rows(f"spot/monthly/klines/{c}/1d/{c}-1d-{m}.zip")}; p = {day(r[0]): (float(r[4]), float(r[2])) for r in rows(f"futures/um/monthly/klines/{c}/1d/{c}-1d-{m}.zip")}; f = {}
    for r in rows(f"futures/um/monthly/fundingRate/{c}/{c}-fundingRate-{m}.zip"): d = day(r[0]); f[d] = f.get(d, 0.) + float(r[2])
    return s, p, f
def months(a, b):
    o = []
    while (a.year, a.month) <= (b.year, b.month): o.append(f"{a:%Y-%m}"); a = (a.replace(day=1) + timedelta(days=32)).replace(day=1)
    return o
def data(first, last):
    """Prices, funding and T-bills from the month before `first` (warm-up only) to `last`."""
    a = (first.replace(day=1) - timedelta(days=1)).replace(day=1); D = {c: ({}, {}, {}) for c in COINS}
    for c in COINS:
        for m in months(a, last):
            for x, y in zip(D[c], month(c, m)): x.update(y)
    t, v, T = [r for r in csv.reader(io.StringIO(fred(a - timedelta(days=10), last))) if r[0][:1].isdigit()], None, {}
    q = {r[0]: float(r[1]) for r in t if r[1] not in ("", ".")}; d = a - timedelta(days=10)
    while d <= last: v = q.get(str(d), v); T[d] = v / 36500 if v is not None else None; d += timedelta(days=1)
    return D, T
def walk(D, T, first, last, cost):
    """Starts in T-bills on `first`; decisions at the end of day d-1 act on day d. Yields day, return, T-bill, state."""
    on, q, d = dict.fromkeys(COINS, False), dict.fromkeys(COINS, 0.), first - timedelta(days=1)
    def decide(d):
        paid = 0.
        for c in COINS:
            f = D[c][2]; a = sum(f[d - timedelta(days=i)] for i in range(7)) / 7 * 365; tb = T[d] * 365; on[c] = a > tb if on[c] else a > max(ENTER, tb); want = .5 if on[c] else 0.
            if want == 0 or q[c] == 0 or abs(q[c] / want - 1) > BAND: paid += abs(want - q[c]); q[c] = want
        return paid * cost * USE
    fee = decide(d); out = []
    while d < last:
        d += timedelta(days=1); g, w, hit = 0., 0., False; state = dict(on)
        for c in COINS:
            s, p, f = D[c]; y = d - timedelta(days=1); rs, rp = s[d] / s[y] - 1, p[d][0] / p[y][0] - 1
            k = USE * q[c] / .5; hit |= k > 0 and k * (p[d][1] / p[y][0] - 1) >= 1 - k - .01        # the margin left shrinks as the pair grows since it was last sized
            if q[c]: g += q[c] * USE * (rs - rp + f[d]); w += q[c]; q[c] *= 1 + rs
        r = g + max(1 - w, 0.) * T[d]; r -= fee; fee = decide(d); out.append((d, r, T[d], state, hit))
    return out
def frozen(): return {f: hashlib.sha256(open(f"{H}/{f}", "rb").read()).hexdigest() for f in ("RULES.md", "reserve.py")}
def last_complete(): t = datetime.now(timezone.utc).date(); return t.replace(day=1) - timedelta(days=1)
def run():
    if json.load(open(FROZEN)) != frozen(): raise SystemExit("STOP: the rules or the program were changed after registration")
    old = list(csv.DictReader(open(LOG))) if os.path.exists(LOG) else []; last = last_complete(); prev = "start"
    for r in old:
        if r["prev"] != prev or r["hash"] != stamp(r): raise SystemExit(f"STOP: the record was altered at {r['day']}")
        prev = r["hash"]
    if last < START: return print("nothing to add before February 2027")
    D, T = data(START, last); a, b = walk(D, T, START, last, COST), walk(D, T, START, last, 2 * COST); new = []
    for i, (x, y) in enumerate(zip(a, b)):
        r = dict(day=str(x[0]), reserve=f"{x[1]:.10f}", reserve_cost2=f"{y[1]:.10f}", tbill=f"{x[2]:.10f}", btc_in=int(x[3]["BTCUSDT"]), eth_in=int(x[3]["ETHUSDT"]), margin_hit=int(x[4]))
        if i < len(old):
            if any(abs(float(old[i][k]) - float(r[k])) > 1e-7 for k in ("reserve", "tbill")): print("WARNING: the public data now give another figure for", r["day"], old[i]["reserve"], r["reserve"])
            continue
        r["prev"] = prev; r["hash"] = prev = stamp(r); new.append(r)
    with open(LOG, "a", newline="") as f:
        w = csv.DictWriter(f, COLS)
        if not old: w.writeheader()
        w.writerows(new)
    e = pk = 1.; worst = 0.
    for r in old + new: e *= 1 + float(r["reserve"]); pk = max(pk, e); worst = max(worst, 1 - e / pk)
    print(f"added {len(new)} days, record ends {last}; rows {len(old) + len(new)}; worst fall so far {100 * worst:.2f}%; margin hits {sum(int(r['margin_hit']) for r in old + new)}" + ("  FAILED: early stop" if worst >= .03 or any(int(r["margin_hit"]) for r in old + new) else ""))
def stamp(r): return hashlib.sha256("|".join(str(r[k]) for k in COLS[:-1]).encode()).hexdigest()[:16]
def look():
    r = list(csv.DictReader(open(LOG))); m = {}
    for x in r: m.setdefault(x["day"][:7], []).append(float(x["reserve"]) - float(x["tbill"]))
    if len(m) not in (12, 24, 36): raise SystemExit(f"{len(m)} months recorded; looks are allowed only after 12, 24 and 36")
    from statistics import NormalDist, mean, stdev
    s = [sum(v) for v in m.values()]; se = 1.5 * stdev(s) / len(s) ** .5; p = 1 - NormalDist().cdf(mean(s) / se); print(f"extra over T-bills {1200 * mean(s):+.2f} points a year (error {1200 * se:.2f}), p {p:.4f}: {'PASS' if p < .0167 else 'not proven' if len(m) == 36 else 'continue'}")
def check():
    import pandas as pd
    a, z = date(2024, 9, 1), date(2025, 6, 30); D, T = data(a, z); x = walk(D, T, a, z, COST); s = pd.Series([v[1] for v in x], pd.to_datetime([v[0] for v in x])); q = pd.read_csv(sys.argv[2], index_col=0, parse_dates=True).iloc[:, 0].reindex(s.index)
    print("days that differ by more than .0001%:", [(str(k)[:10], round(float(v), 7)) for k, v in (s - q)[(s - q).abs() > 1e-6].items()], "sum", s.sum(), q.sum(), "days in", sum(v[3]["BTCUSDT"] for v in x), sum(v[3]["ETHUSDT"] for v in x))
if __name__ == "__main__": {"run": run, "look": look, "check": check, "freeze": lambda: json.dump(frozen(), open(FROZEN, "w"), indent=1)}[sys.argv[1]]()
