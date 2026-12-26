"""Dry runs of the live program with made-up answers from the price source, in a scratch folder. usage: test_live.py"""
import datetime as dt, os, shutil, sys, tempfile
H = os.path.dirname(os.path.abspath(__file__)); T = tempfile.mkdtemp(); [shutil.copy(f"{H}/{f}", T) for f in ("monthend.py", "FWD_MONTHEND_PREREG.md")]; sys.path.insert(0, T); import monthend as m
assert m.HERE == T; at = lambda *a: dt.datetime(*a, tzinfo=m.NY); CLOSE = {dt.date(2026, 12, 24): 13}; SES = sum([m.sessions(y, k) for y, k in ((2026, 10), (2026, 11), (2026, 12), (2027, 1), (2027, 2))], []); NOW = [None]
def fake(s, rng=""):
    n = NOW[0]; d = max(x for x in SES if x <= n.date()); end = at(d.year, d.month, d.day, CLOSE.get(d, 16)); ds = [x for x in SES if x < d or (x == d and n >= at(d.year, d.month, d.day, 10))]; g = {"SPY": 1.002, "TLT": .999}.get(s, 1.001); v = [100 * g ** SES.index(x) for x in ds]
    if s == "^IRX": v = [4.] * len(ds)
    ts = [int(at(x.year, x.month, x.day, 9, 30).timestamp()) for x in ds]; adj = v[:-1] + [None]                     # newest bar empty, as Yahoo does
    return dict(meta=dict(exchangeTimezoneName="America/New_York", regularMarketTime=int(min(n, end).timestamp()), regularMarketPrice=v[-1], currentTradingPeriod=dict(regular=dict(start=int(at(d.year, d.month, d.day, 9, 30).timestamp()), end=int(end.timestamp())))), timestamp=ts, indicators=dict(quote=[dict(close=adj)], adjclose=[dict(adjclose=adj)]))
m.get = fake
def go(f, *a): NOW[0] = at(*a); print(a, end=" -> "); getattr(m, f)(NOW[0])
go("run", 2026, 12, 23, 15, 17); go("run", 2026, 12, 24, 10, 17); go("run", 2026, 12, 24, 12, 17); go("run", 2026, 12, 24, 12, 25); go("status", 2026, 12, 28, 9, 0); go("settle", 2027, 1, 5, 18, 0); go("settle", 2027, 1, 6, 18, 0)
go("run", 2027, 1, 25, 12, 17); print(m.sessions(2027, 1)[-5:]); go("run", 2027, 1, 26, 12, 17); go("run", 2027, 1, 26, 15, 17); go("settle", 2027, 2, 4, 18, 0); m.verdict()
r, w = m.rows(m.RES), m.rows(m.WLD); print(r[0]); print(len(w), w[0]); print(open(f"{T}/REPORT.md").read()); assert len(r) == 2 and len(w) == 11 and r[0]["buy"] == "TLT" and r[1]["late"] == "1" and m.rows(m.DEC)[1]["fill_day"] == "2027-01-26"
x = 100 * ((.999 ** 4 - 1) - (1.002 ** 4 - 1)); assert abs(float(r[0]["prices_pct"]) - x) < 2e-3; L = open(m.DEC).read(); open(m.DEC, "w").write(L.replace("TLT,SPY", "SPY,TLT", 1)); go("status", 2027, 2, 4, 18, 5); print("ALL PASSED")
