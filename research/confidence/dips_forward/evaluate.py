"""FWD-DIPS judging (FWD_DIPS_PREREG.md). usage: evaluate.py limit (daily, says only whether a loss limit was reached) | verdict (24 Dec 2028 or later)"""
import datetime as dt, math, random, statistics as st, sys, urllib.request
from dips import CLOSED, FUNDS, NY, UTC, get, rows
from zoneinfo import ZoneInfo
COST = dict(A=.0005, B=.0003); LIMIT = dict(A=.55, B=.15); D = dt.timedelta(days=1); day = dt.date.fromisoformat
def held(want, days):
    """want: {day: position from an on-time row}. A day without one keeps the old position."""
    h, o = 0, []
    for d in days: h = want.get(d, h); o.append(h)
    return o
def bitcoin(R, tb, end):
    R = {day(x["slot"]): x for x in R if x["asset"] == "BTC"}
    if not R: return None
    a = min(R); days = [a + i * D for i in range((end - a).days + 1)]; ok = {d: int(x["position"]) for d, x in R.items() if x["late"] == "0"}; h = held(ok, days); c, last = [], None
    for d in days: last = float(R[d]["close"]) if d in R else last; c.append(last)
    out, prev = [], 0
    for i, d in enumerate(days[:-1]):
        k = COST["A"] * abs(h[i] - prev)
        if h[i] != prev and d in R: b, s = map(float, R[d]["fill_quote"].split("/")); k += max(0., (s / c[i] - 1) if h[i] else (1 - b / c[i]))
        out.append(h[i] * (c[i + 1] / c[i] - 1 - tb(d)) - k); prev = h[i]
    up = [int(R[d]["above_average"]) if d in R else 0 for d in days]; return dict(days=days[1:], r=out, missed=sum(d not in ok for d in days) / len(days), w=[h[:-1]], up=[up[:-1]], ret=[[c[i + 1] / c[i] - 1 for i in range(len(c) - 1)]])
def funds(R, tb, P):
    """P: {fund: {session: (open, close)}} with dividends included. A row for session d is filled at the open of the next session."""
    R = [x for x in R if x["asset"] != "BTC"]
    if not R: return None
    a = min(day(x["last_close_day"]) for x in R); S = sorted(d for d in set.intersection(*(set(P[f]) for f in FUNDS)) if d >= a)
    if len(S) < 2: return None
    tot = [0.] * (len(S) - 1); W, U, X, miss = [], [], [], 0
    for f in FUNDS:
        q = [x for x in R if x["asset"] == f]; want, up = {}, {}
        for x in sorted(q, key=lambda x: x["slot"]):
            d = day(x["last_close_day"]); up[d] = int(x["above_average"])
            if x["late"] == "0": want.setdefault(d, int(x["position"]))
        h = held(want, S); miss += sum(d not in want for d in S[:-1]); ret = []
        for i in range(len(S) - 1):
            o, c = P[f][S[i + 1]]; c0 = P[f][S[i]][1]; old = h[i - 1] if i else 0; g = (S[i + 1] - S[i]).days
            tot[i] += (old * (o / c0 - 1) + h[i] * (c / o - 1) - COST["B"] * abs(h[i] - old) - h[i] * tb(S[i]) * g) / len(FUNDS); ret.append(c / c0 - 1)
        W.append(h[:-1]); U.append([up.get(d, 0) for d in S[:-1]]); X.append(ret)
    e, k = [], {d: v for d, v in zip(S[1:], tot)}; d = S[0] + D
    while d <= S[-1]: e.append(k.get(d, 0.)); d += D
    return dict(days=[S[0] + D * (i + 1) for i in range(len(e))], r=e, missed=miss / (len(FUNDS) * (len(S) - 1)), w=W, up=U, ret=X)
def fall(r):
    v = p = 1.; m = 0.
    for x in r: v *= 1 + x; p = max(p, v); m = max(m, 1 - v / p)
    return m
def t_p(r):
    """One-sided p that the average is above zero, from 28-day averages (Student's t, integrated numerically)."""
    b = [sum(r[i:i + 28]) / 28 for i in range(0, len(r) - 27, 28)]; n = len(b)
    if n < 3 or st.stdev(b) == 0: return 1.
    t, v = st.mean(b) / st.stdev(b) * n ** .5, n - 1; k = math.exp(math.lgamma((v + 1) / 2) - math.lgamma(v / 2)) / (v * math.pi) ** .5; f = lambda x: k * (1 + x * x / v) ** (-(v + 1) / 2); m = 2000; s = abs(t) / m; area = s * (f(0) / 2 + sum(f(s * i) for i in range(1, m)) + f(abs(t)) / 2); return .5 - area if t > 0 else .5 + area
def beats(a, draws=2000):
    """Share of random timings (all assets shifted together, up-trend days only) with a lower average on held days."""
    n = len(a["w"][0]); g = random.Random(0)
    def avg(s):
        x = [r for w, u, q in zip(a["w"], a["up"], a["ret"]) for i, r in enumerate(q) if w[(i - s) % n] and (s == 0 or u[i])]; return sum(x) / len(x) if x else 0.
    if n < 40: return 0.
    m = avg(0); return sum(avg(g.randrange(10, n - 10)) < m for _ in range(draws)) / draws
def verdict(a, name):
    """PASS or not, with the figures."""
    if a["missed"] > .05: return dict(account=name, verdict="invalid: too many missed days", missed=a["missed"])
    if fall(a["r"]) >= LIMIT[name]: return dict(account=name, verdict="failed: loss limit")
    p, b = t_p(a["r"]), beats(a); return dict(account=name, verdict="PASS" if p < .025 and b >= .95 else "not proven", per_year_pct=36500 * st.mean(a["r"]), p=p, beats_random=b, worst_fall=fall(a["r"]), missed=a["missed"])
def bills():
    """3-month T-bill rate a day; 0 if the source is down (only the daily loss check may use that)."""
    try: L = [x.split(",") for x in urllib.request.urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&cosd=2026-12-01", timeout=25).read().decode().split()[1:]]; v = {day(a): float(b) for a, b in L if b not in ("", ".")}
    except Exception as e:
        if sys.argv[1] == "verdict": raise
        v = {}
    def f(d):
        for i in range(12):
            if d - i * D in v: return v[d - i * D] / 36500
        return 0.
    return f
def prices(now):
    P = {}
    for s in FUNDS:
        r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{s}?range=5y&interval=1d")["chart"]["result"][0]; z = ZoneInfo(r["meta"]["exchangeTimezoneName"]); q = r["indicators"]["quote"][0]; n = now.astimezone(NY)
        P[s] = {d: (o * a / c, a) for t, o, c, a in zip(r["timestamp"], q["open"], q["close"], r["indicators"]["adjclose"][0]["adjclose"]) if o and c and a for d in [dt.datetime.fromtimestamp(t, z).date()] if dt.date(2026, 12, 22) <= d and (d < n.date() or n.hour >= 17)}
    return P
if __name__ == "__main__":
    now = dt.datetime.now(UTC); R = rows(); tb = bills(); A = bitcoin(R, tb, now.date()); B = funds(R, tb, prices(now))
    for n, a in (("A", A), ("B", B)):
        if not a or not a["r"]: print(n, "no finished day yet"); continue
        if sys.argv[1] == "limit": print(n, "LOSS LIMIT REACHED: stop this account" if fall(a["r"]) >= LIMIT[n] else "within its loss limit", "| missed", f"{a['missed']:.1%}")
        elif now.date() < dt.date(2028, 12, 24): print("no verdict before 24 Dec 2028")
        else: print(verdict(a, n))
