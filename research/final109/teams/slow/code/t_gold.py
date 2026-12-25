"""Test G: gold 1973 to August 2000, monthly averages."""
from common import *
P = pd.read_csv(f"{F}/gold_m_part.csv"); P = P[(P.Date.str.len() == 7) & (P.Date >= "1968-04") & (P.Date <= "2000-12")]; p = pd.Series(P.Price.values.astype(float), pd.PeriodIndex(P.Date, freq="M")); m = p.index
me = lambda s: s.groupby(s.index.to_period("M")).last().reindex(m); lp = np.log(p); tb = (fr("TB3MS").pipe(lambda s: s.set_axis(s.index.to_period("M"))).reindex(m) / 1200)
cpi = fr("CPIAUCNS").pipe(lambda s: s.set_axis(s.index.to_period("M"))); inf = (100 * (cpi / cpi.shift(12) - 1)).shift(2).reindex(m)      # the figure two months old: surely published
real = me(fr("DGS10")) - inf; usd = me(fr("DTWEXM")); sp = yy("^GSPC").c; sv = me(np.log(sp).diff().rolling(21).std() * 252 ** .5 * 100); vx = me(fr("VXOCLS")).fillna(sv)
r1 = lp.diff(); vol = r1.rolling(6).std(); X = pd.DataFrame(index=m)
X["ma"] = np.sign(p.rolling(2).mean() - p.rolling(10).mean()); X["calm"] = -np.log(vol / vol.rolling(24, min_periods=12).median()).clip(-2, 2) * 2; X["vixcalm"] = -np.tanh((20 - vx) / 8)
X["dollar3m"] = -np.tanh((usd / usd.shift(3) - 1) / .08); X["real3m"] = -np.tanh((real - real.shift(3)) / .5)
c = pd.read_csv(f"{STORE}/c_gold_cot_legacy_lh.csv.gz"); c = c[c.t < "2001"]; av = pd.to_datetime(c.available_at.str[:10]); x = pd.Series(((c.nc_long - c.nc_short) / c.open_interest).values, av); x = x[~x.index.duplicated()]; x = me(x); X["crowding"] = -((x - x.rolling(36, min_periods=12).mean()) / x.rolling(36, min_periods=12).std()).clip(-3, 3)
X["sg"] = pd.DataFrame({k: np.sign(lp - lp.shift(k)) for k in (1, 3, 12)}).mean(axis=1).where(lp.shift(12).notna())
two = lambda a: a.where(X.dollar3m.notna() & X.real3m.notna())
Z = {"GOLD-MACRO": (X.dollar3m + X.real3m) / 2, "TM-GOLDFAC": two((X[["calm", "vixcalm", "dollar3m", "real3m", "crowding"]] / X[["calm", "vixcalm", "dollar3m", "real3m", "crowding"]].expanding(24).std()).mean(axis=1)), "GOLD-G7": two(pd.concat([X.sg, X.ma, np.sign(X.real3m), np.sign(X.dollar3m), np.sign(X.crowding), np.sign(X.calm)], axis=1).mean(axis=1))}
sd = lambda z: ((z - z.shift(1).rolling(24, min_periods=9).mean()) / z.shift(1).rolling(24, min_periods=9).std()).clip(-2.5, 2.5)           # own past of two years, as before
y = (p.shift(-2) / p.shift(-1) - 1 - tb.shift(-1)); v = r1.rolling(12, min_periods=6).std()                                                   # result of a position decided at the end of month t
def bk_(z, cost=.0002): w = (z * .10 / 12 ** .5 / v).clip(-1.5, 1.5); w = w[w.first_valid_index():].fillna(0); t = w.diff().abs().fillna(w.abs()); return [(w * y - k * t * cost).loc["1973-06":"2000-06"].dropna() for k in (0, 1, 2)]
if __name__ == "__main__":
    D_ = {}
    for k, z in Z.items():
        g, n, n2 = bk_(sd(z)); D_[k] = dict(gross=res.sr(g, 12, 365), net=show(k, n, 12, 365), x2=res.sr(n2, 12, 365), first=str(n.index[0]), halves=[res.sr(n[:"1986"], 12, 365)["sr"], res.sr(n["1987":], 12, 365)["sr"]]); print("    halves", D_[k]["halves"], "x2", round(D_[k]["x2"]["sr"], 3), D_[k]["first"])
    for k in ("real3m", "dollar3m", "calm", "vixcalm", "crowding", "sg", "ma"): D_["part " + k] = show("   part " + k, bk_(sd(X[k]) if k not in ("sg", "ma") else X[k])[1], 12, 365)
    hold = lambda on: (lambda w: (w * y - w.diff().abs().fillna(0) * .0002, w * y - 2 * w.diff().abs().fillna(0) * .0002))((on.astype(float) * .10 / 12 ** .5 / v).clip(0, 1.5))
    a, a2 = (q.loc["1973-06":"2000-06"].dropna() for q in hold(lp > lp.shift(12))); o, o2 = (q.loc["1973-06":"2000-06"].dropna() for q in hold(X.ma > 0))
    def dsr(a, o, B=4000): s = b._sums([a, a * a, o, o * o], 12, B, 3); f = lambda m1, q1, m2, q2: (m1 / np.sqrt(q1 - m1 ** 2) - m2 / np.sqrt(q2 - m2 ** 2)) * 12 ** .5; d = f(a.mean(), (a * a).mean(), o.mean(), (o * o).mean()); e = f(*s).std(); return dict(sr=float(d), se=float(e), p=float(st.norm.sf(d / e)))
    D_["GOLD-MOM12"] = dict(net=dsr(a.values, o.values), x2=dsr(a2.values, o2.values), new_rule=show("12-month rule", a, 12, 365), old_rule=show("average rule", o, 12, 365), same_position=float(((lp > lp.shift(12)) == (X.ma > 0)).loc["1973-06":].mean())); print("  MOM12 less average", D_["GOLD-MOM12"]["net"], D_["GOLD-MOM12"]["same_position"])
    # made-up check of the method: daily prices, clue of true SR .5 or 0, monthly averages, one month skipped
    g_ = np.random.default_rng(5); T = 325; out = {}
    for tr in (0., .5):
        R = []
        for _ in range(400):
            z = np.zeros(T); e = g_.standard_normal(T)
            for t in range(1, T): z[t] = .6 * z[t - 1] + .8 * e[t]
            d = .01 * g_.standard_normal((T, 21)); d[1:] += (tr / 12 ** .5 * z[:-1] * .01 * 21 ** .5 / 21)[:, None]; q = np.log(np.exp(np.cumsum(d.ravel())).reshape(T, 21).mean(1)); w = z[:-2] * (q[2:] - q[1:-1]); R.append((w.mean() / w.std() * 12 ** .5, res.sr(w, 12, 365, B=300)["se"]))
        R = np.array(R); out[tr] = dict(seen=float(R[:, 0].mean()), spread=float(R[:, 0].std()), claimed_error=float(R[:, 1].mean()), found=float((R[:, 0] / R[:, 1] > 1.645).mean()))
    D_["made_up"] = out; print(out); dump("G", D_)
