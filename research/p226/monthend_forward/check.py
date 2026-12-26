"""Before the start: the live rule against the Project 226 research, on prices before July 2025 (needs numpy, pandas and the stored research prices). usage: check.py <folder with y_*.csv>"""
import datetime as dt, sys; import numpy as np, pandas as pd, monthend as m
Y = lambda s: pd.read_csv(f"{sys.argv[1]}/y_{s}.csv", index_col=0, parse_dates=True)
ser = lambda s: (lambda a: (a.adj if "adj" in a else a.c).dropna()[:"2025-06-30"])(Y(s)); dic = lambda s: {i.date(): float(v) for i, v in s.items()}
S, B = ser("SPY"), ser("TLT"); a = pd.concat([S, B], axis=1).dropna(); S, B = dic(a.iloc[:, 0]), dic(a.iloc[:, 1]); days = sorted(S)
bad = [str(d) for y in range(2003, 2025) for d in set(sum([m.sessions(y, k) for k in range(1, 13)], [])) ^ {d for d in days if d.year == y}]; print("calendar differs from real sessions 2003-2024 on:", sorted(bad))
old = {dt.date.fromisoformat(x) for x in "2026-12-25 2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 2027-07-05 2027-09-06 2027-11-25 2027-12-24 2028-01-17 2028-02-21 2028-04-14 2028-05-29 2028-06-19 2028-07-04 2028-09-04 2028-11-23 2028-12-25".split()}; new = {d for y in (2026, 2027, 2028) for d in m.closed(y) if d >= dt.date(2026, 12, 25)}; print("calendar against the FWD-DIPS list 2026-28:", sorted(map(str, old ^ new)) or "same")
R, L = {}, {}
for k, g in pd.Series(days).groupby([f"{d:%Y-%m}" for d in days]):
    i0, e = days.index(g.iloc[0]), days.index(g.iloc[-1])
    if len(g) < 15 or i0 == 0: continue
    for late, O in ((0, R), (1, L)):
        s = m.side(S, B, days[e - 4], days[i0 - 1]); O[k] = m.us_month(dict(fill_day=str(days[e - 4 + late]), last_day=str(days[e]), buy="TLT" if s > 0 else "SPY"), S, B, lambda d: .0)
r = pd.Series({k: v["after_trading_costs_pct"] for k, v in R.items()}); f = lambda x: f"{x.mean():.3f}% ({x.std() / len(x) ** .5:.3f}), swing {x.std():.2f}, months {len(x)}"
print("US pair after trading costs:", f(r), "| research .53495 (.17773), 275 months"); print("2014 on:", f(r["2014":]), "| one session late:", f(pd.Series({k: v["after_trading_costs_pct"] for k, v in L.items()}))); c = r.cumsum(); print("worst month", r.min(), r.idxmin(), "largest fall", round(float((c.cummax() - c).max()), 1), "% of one side; 2014 on", round(float((r["2014":].cumsum().cummax() - r["2014":].cumsum()).max()), 1))
T = dic(ser("TLT")); W = {}
for s in m.WORLD:
    c = {d: v for d, v in dic(ser(s[1:])).items() if d >= dt.date(2002, 7, 15)}
    for k in r.index:
        y, q = map(int, k.split("-")); lo, hi = dt.date(y, q, 1) - 12 * m.D, dt.date(y, q, 28) + 4 * m.D; v = m.world_month({d: x for d, x in c.items() if lo <= d < hi}, {d: x for d, x in T.items() if lo <= d < hi}, y, q)
        if v: W.setdefault(k, []).append(v)
E_, M_ = (pd.Series({k: np.mean([x[i] for x in v]) for k, v in W.items() if len(v) >= 8}) for i in (0, 1)); print("foreign last 4:", f(E_), "| research .42256 (.10410); mid-month:", f(M_), "| research .00479")
z = ((r / 100 / m.SD_US + E_ / 100 / m.SD_WORLD) / 2).dropna(); print("link of the two parts", round(np.corrcoef(r.reindex(z.index), E_.reindex(z.index))[0, 1], 2), "| score all:", round(z.mean() / z.std(), 3), "2014 on:", round(z["2014":].mean() / z["2014":].std(), 3))
g = np.random.default_rng(226)
def odds(z, shift=0., draws=4000):
    x = z.values - z.mean() + z.mean() * shift; a = b = 0
    for _ in range(draws):
        q = g.choice(x, 60); p = m.t_p(list(q[:36])) < .02; a += p; b += p or m.t_p(list(q)) < .04
    return a / draws, b / draws
print("chance to pass by Dec 2029, by Dec 2031: past average", odds(z, 1.), "| 2014 on", odds(z["2014":], 1.), "| nothing there", odds(z, 0.))
c = {}
for y in range(2027, 2032):
    for k in range(1, 13): q = m.sessions(y, k); c.setdefault(q[-5].day, []).append(f"{q[-5]} {q[-4].day}")
print("decision days fall on day", min(c), "to", max(c), "; next session at most day", max(int(x.split()[1]) for v in c.values() for x in v))
print("early closes on a decision day or the day after:", [str(d) for y in range(2026, 2032) for k in (7, 11, 12) for d in m.sessions(y, k)[-5:-3] if (d.month == 12 and d.day == 24) or (d.month == 11 and d - m.D in m.closed(y))])
