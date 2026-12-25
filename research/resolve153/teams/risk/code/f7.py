"""Reserve test of amendment 6, opened once."""
from common import *
from f6 import cal_
x = pd.read_parquet(f"{R_}/um1d.parquet"); m21 = [f[:-4] + "USDT" for f in os.listdir(f"{RAW}/early/metrics")]; CUT = pd.Timestamp("2021-12-01")
z_ = lambda s, n=90: ((s - s.shift(1).rolling(n, min_periods=60).mean()) / s.shift(1).rolling(n, min_periods=60).std()).clip(-3, 3)
P = {}
for s, g in x.groupby("s"):
    g = g.set_index("date").sort_index().asfreq("D"); r = g.c.pct_change(fill_method=None).clip(-.9, 1.5); sc = -z_(np.log((g.tb / (g.v - g.tb)).where((g.tb > 0) & (g.v > g.tb)))); l = np.log(g.c); hi = l > l.shift(1).rolling(10).max(); sd = np.sqrt((np.log(g.c).diff() ** 2).ewm(halflife=20, min_periods=20).mean()); P[s] = pd.DataFrame(dict(r=r, z=sc, hi=hi, sd=sd, y=(l.shift(-5) - l) / (sd * 5 ** .5)))
def period(s): return (lambda i: i < CUT) if s in m21 else (lambda i: i >= pd.Timestamp("1900"))      # the 21 seen coins only before December 2021
def bookof(s, w, cm=1., late=0, c=.0015):
    q = P[s]; on = q.hi.rolling(5, min_periods=1).max(); w = w.where(q.hi).ffill(limit=4); h = ((.1 / 365 ** .5 / q.sd).clip(upper=1.5) * w * on).where(q.z.notna(), 0).shift(1 + late).fillna(0); return (h * q.r.fillna(0) - h.diff().abs().fillna(0) * c * cm)[period(s)(q.index) & q.z.notna().shift(1 + late, fill_value=False).values] if s != "BTCUSDT" else h * q.r.fillna(0) - h.diff().abs().fillna(0) * .001 * cm
def test(ks, cm=1., late=0, shift=0, a=None, z=None):
    n = pd.concat([bookof(s, (1 + P[s].z.shift(shift)).clip(0, 2).fillna(1) if not shift else (1 + pd.Series(np.roll(P[s].z.values, shift), P[s].index)).clip(0, 2).fillna(1), cm, late).rename(s) for s in ks], axis=1).mean(axis=1)[a:z]; o = pd.concat([bookof(s, P[s].z * 0 + 1, cm, late).rename(s) for s in ks], axis=1).mean(axis=1)[a:z]; k = n.notna() & o.notna(); n, o = n[k], o[k]; o2 = o * n.std() / o.std(); d = n - o2; e = mean_se(d, 60); q = 365 ** .5 / n.std(); return dict(sr_new=b.sharpe(n), sr_old=b.sharpe(o), gain_sr=q * e["gain"], se=q * e["se"], p=e["p"], days=len(d), first=str(d.index[0])[:10], tilt_sr=b.sharpe(d)), d, n, o
ks = [s for s in P if s != "BTCUSDT"]; O = {}; O["PRIMARY, frozen"], d, n, o = test(ks); O["doubled cost"] = test(ks, 2.)[0]; O["one day later"] = test(ks, 1., 1)[0]
O["(a) 2020 to November 2021, all coins"] = test(ks, z="2021-11-30")[0]; O["(b) new coins from December 2021"] = test([s for s in ks if s not in m21], a="2021-12-01")[0]; O["Bitcoin, 2020 to November 2021"] = test(["BTCUSDT"], z="2021-11-30")[0]; O["Bitcoin, all"] = test(["BTCUSDT"])[0]
O["luck check: score moved in time by 150 to 700 days"] = [round(test(ks, shift=k)[0]["gain_sr"], 3) for k in range(150, 701, 50)]
def lk(kind, a=None, z=None):
    E = []
    for s in ks: q = P[s][period(s)(P[s].index)][a:z]; q = q[q.hi] if kind == "breakout" else q; q = q[["z", "y"]].dropna(); u = (q.rank(pct=True) - .5) * 12 ** .5; E.append((u.z * u.y).rename(s))
    e = mean_se(pd.concat(E, axis=1).mean(axis=1).dropna(), 30); return dict(link=e["gain"], se=e["se"], p=e["p"], n=e["n"], markets=len(E))
O["link, 5 days, every day (POKER-BTC)"] = lk("all"); O["same, (a)"] = lk("all", z="2021-11-30"); O["same, (b)"] = lk("all", "2021-12-01"); O["link at breakouts"] = lk("breakout"); O["by year, tilt %"] = {int(y): round(100 * float(v.sum()), 2) for y, v in d.groupby(d.index.year)}
d2 = test(ks, 2.)[1]; r = res.judge(cal_(d), cal_(d), cal_(d2), late=cal_(test(ks, 1., 1)[1])); r.pop("account").to_frame("r").to_parquet(f"{R_}/acc_POKER-TRUE_reserve.parquet"); O["beside MINT"] = r
sv("reserve", O)
