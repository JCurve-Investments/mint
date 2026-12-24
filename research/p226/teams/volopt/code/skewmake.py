"""Daily 25-day at-the-money volatility and put/call skew from traded prices (EIGHT-1's formula, for either coin). index = midnight at which it is known."""
from opt import *
def make(A):
    f = f"{RAW}/skew.jsonl" if A == "BTC" else f"{VR}/skew_ETH.jsonl"; S = hourly(A).c; R = []
    for l in open(f):
        d, n, x = json.loads(l); _, e, K, cp = n.split("-"); R += [(d, e, float(K), cp, t, a, v) for t, a, v in x]
    o = pd.DataFrame(R, columns=["d", "e", "K", "cp", "t", "c", "v"]); o["u"] = pd.to_datetime(o.t, unit="ms") + pd.Timedelta(hours=1); o["d"] = pd.to_datetime(o.d); assert (o.u <= o.d).all() and o.d.max() <= END; o["S"] = S.reindex(o.u).values; o["T"] = ((pd.to_datetime(o.e, format="%d%b%y") + pd.Timedelta(hours=8)) - o.u) / (365 * D); o = o.dropna()
    a = o[(o.K / o.S - 1).abs() < .06]; m = a[a.cp == "C"].merge(a[a.cp == "P"], on=["d", "K", "u"]); m["b"] = m.K / (1 - (m.c_x - m.c_y)) / m.S_x; q = m.groupby("d").b.median(); q = q[(q > .95) & (q < 1.1)]; g = pd.date_range(o.d.min(), o.d.max()); q = q.reindex(g).fillna(q.reindex(g).rolling(5, min_periods=1).median()).fillna(1.)
    o["F"] = o.S * q.reindex(o.d).values; o["v0"] = biv((o.c * o.F).values, o.F.values, o.K.values, o["T"].values, o.cp.values); o = o.dropna(); k = o.K / o.F; f = lambda q: q.groupby("d")[["v0", "v"]].apply(wmed); r = pd.DataFrame(dict(atm=f(o[(k - 1).abs() < .06]), put=f(o[(o.cp == "P") & (k > .8) & (k < .96)]), call=f(o[(o.cp == "C") & (k > 1.04) & (k < 1.25)])), index=g); r["rr"] = (r.call - r.put) / r.atm; r.to_csv(f"{VR}/skew_{A}.csv"); print(A, len(r), r.notna().mean().round(2).to_dict(), r.index[0].date(), r.index[-1].date())
for A in sys.argv[1:]: make(A)
