"""Replay on days before July 2025: the live rule must give the research positions exactly, and later prices must not change earlier decisions."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, f"{HERE}/..")
import dips, partd, numpy as np
T = partd.T; bad = n = 0
for name, c in [("BTC", T.btcdays())] + [(s, partd.yj(s).adj["2001-01-01":]) for s in partd.FUNDS]:
    w = T.dip(c.shift(1), c, 0)[2].values; g = np.array([x[4] for x in dips.signals(list(c.values))]); k = np.arange(len(c)) >= 205; bad += int((w[k] != g[k]).sum()); n += int(k.sum())
    cut = len(c) - 400; z = c.values.copy(); z[cut:] *= 3; g2 = np.array([x[4] for x in dips.signals(list(z))]); assert (g2[:cut] == g[:cut]).all(); s3 = np.array([x[4] for x in dips.signals(list(c.values[-520:]))]); assert (s3[-200:] == g[-200:]).all(), name
print("decisions compared", n, "different", bad, "| future prices change nothing | short history gives the same recent answers")
# the judging code on a made-up log from old days must give the research result
import datetime as dt, evaluate as ev, pandas as pd
def row(slot, a, d, c, s): return dict(slot=str(slot), asset=a, last_close_day=str(d), close=c, above_average=int(s[0]), position=s[4], late="0", fill_quote=f"{c}/{c}")
f0 = lambda d: 0.
c = T.btcdays()["2017-01-01":"2019-12-31"]; g = dips.signals(list(c.values)); R = [row((i + pd.Timedelta(days=1)).date(), "BTC", (i + pd.Timedelta(days=1)).date(), v, s) for (i, v), s in zip(c.items(), g)][210:]; a = ev.bitcoin(R, f0, dt.date.fromisoformat(R[-1]["slot"]))
T.TB = T.TB * 0; m = T.dip(c.shift(1), c, .0005, lag=0)[0]; x = pd.Series(a["r"], pd.to_datetime(a["days"]) - pd.Timedelta(days=1)); print("Bitcoin sum: judge", round(x.sum(), 5), "research", round(m.reindex(x.index).sum(), 5), "largest daily gap", float((x - m.reindex(x.index)).abs().max()))
F = {s: partd.yj(s)["2009-06-01":"2012-12-31"] for s in partd.FUNDS}; F["SPY"] = F["IWM"]; P = {s: {i.date(): (o * k / cc, k) for i, o, cc, k in q.itertuples()} for s, q in F.items()}; R = []
for s, q in F.items(): R += [row((i + pd.Timedelta(days=1)).date(), s, i.date(), v, z) for (i, v), z in zip(q.adj.items(), dips.signals(list(q.adj.values)))][250:]
b = ev.funds(R, f0, P); tot = 0
for q in F.values(): w = T.dip(q.open * q.adj / q.close, q.adj, 0)[2]; w.iloc[:250] = 0; o = q.open * q.adj / q.close; tot += (w.shift(2) * (o / q.adj.shift(1) - 1) + w.shift(1) * (q.adj / o - 1) - .0003 * w.shift(1).diff().abs()).sum()
print("funds sum: judge", round(sum(b["r"]), 6), "direct", round(float(tot / 12), 6)); print(ev.verdict(a, "A"), ev.verdict(b, "B"))
g = np.random.default_rng(0); print("useless records that pass the t-test:", np.mean([ev.t_p(list(v)) < .025 for v in g.normal(size=(1500, 731))]))
late = [dict(r) for r in R]; late[5]["late"] = "1"; print("one late row counted as missed:", round(ev.funds(late, f0, P)["missed"] * 12 * (len(b["w"][0])), 2))
