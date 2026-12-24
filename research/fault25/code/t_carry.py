"""Tests 11 CARRY-K6 and 12 CARRY-K7: funding income beside the 30-day trend on the 30 largest coins of each quarter, Bitcoin left out."""
from lib import *
W = coins(); A = "2020-07-01"; r, f, qv, c = W["r"], W["f"], W["qv"], W["c"]; pp = pd.read_parquet(f"{RAW}/income/perp.parquet", columns=["s", "date", "c"]); pp = pp[pp.date < END]; pp["k"] = base(pp.s) if PANEL else pp.s.str[:-4]; pp = pp.drop_duplicates(["date", "k"]); pc = pp[pp.k.isin(c.columns)].pivot(index="date", columns="k", values="c").reindex(c.index).reindex(columns=c.columns); rp = pc.pct_change(fill_method=None).clip(-.95, 2)
liq = qv.rolling(90, min_periods=60).median().where(f.notna() & pc.notna()); q = liq[liq.index.is_quarter_start]; U = (q.rank(axis=1, ascending=False) <= 30).reindex(c.index, method="ffill").fillna(False).astype(bool)
tb = pd.read_csv(f"{RAW}/t3/dtb3.csv", index_col=0, parse_dates=True).iloc[:, 0]; tb = (pd.to_numeric(tb, errors="coerce").ffill() / 36500).reindex(c.index, method="ffill")
N = 30; on = (np.log(c).diff(30) > 0) & U; w = (on * (.60 / 365 ** .5 / ewv(r)).clip(upper=1.)).where(U, 0.) / N         # trend: long or flat in spot, 60% yearly swing a coin, no borrowing
band = lambda T, b_: pd.DataFrame(_band(T.fillna(0).values, b_ / N), T.index, T.columns)
def _band(T, b_):
    o = np.zeros_like(T); h = np.zeros(T.shape[1])
    for i in range(len(T)): m = (np.abs(T[i] - h) > b_) | ((T[i] == 0) & (h != 0)); h = np.where(m, T[i], h); o[i] = h
    return o
wt = band(w, .2); FM = f.rolling(7, min_periods=5).mean() * 365
def state(hi=.08, lo=.0):
    x = FM.where(U).values; o = np.zeros_like(x); s = np.zeros(x.shape[1])
    for i in range(len(x)): s = np.where(x[i] > hi, 1., np.where((x[i] < lo) | np.isnan(x[i]), 0., s)); o[i] = s
    return pd.DataFrame(o, c.index, c.columns)
def trend(k=1.): h = wt.shift(1).fillna(0); return ((h * r.fillna(0) - h * 0).sum(1) - h.sum(1) * tb - k * .0015 * h.diff().abs().sum(1))[A:]
def carry(H, k=1.): h = H.shift(1).fillna(0); mv = (r - rp).fillna(0).clip(-.2, .2); return ((h * (mv + f.fillna(0))).sum(1) - 1.25 * h.sum(1) * tb - k * .0020 * h.diff().abs().sum(1))[A:]     # spot plus a quarter of margin; .15% spot and .05% perpetual a side
S = state(); full = S / N / 1.25; O = {}; T, Cx = trend(), carry(full); O["alone"] = dict(trend=sr(T), carry=sr(Cx), carry_pct_a_year=round(36500 * float(Cx.mean()), 2), trend_pct_a_year=round(36500 * float(T.mean()), 2), carry_doubled=sr(carry(full, 2.))["sr"], corr=round(float(T.corr(Cx)), 3), by_year={int(y): round(100 * float(x.sum()), 2) for y, x in Cx.groupby(Cx.index.year)}, money_used=round(float(full.sum(1)[A:].mean() * 1.25), 3))
v = lambda x: x.rolling(180, min_periods=60).std().shift(2)
def split(k=1., fixed=None): t, x = trend(k), carry(full, k); a = (1 / v(t)) / (1 / v(t) + 1 / v(x)) if fixed is None else pd.Series(fixed, t.index); a = a[a.index.day == 1].reindex(t.index).ffill(); return (a * t + (1 - a) * x).dropna(), a
def cash(t, m):                                                       # trend alone thinned with T-bills to the same swing: equal risk, nothing borrowed
    t = t.reindex(m.index); k = float(m.std() / t.std()); d = m - k * t; e = float(b._sums([d.values], 91, 4000, 5)[0].std()) * 36500; g = 36500 * float(d.mean()); return dict(gain=round(g, 3), se=round(e, 3), p=round(float(st.norm.sf(g / e)), 4), lo=round(g - 1.645 * e, 2), hi=round(g + 1.645 * e, 2), swing_pct=round(1910.5 * float(m.std()), 2), trend_share_for_same_swing=round(k, 3))
for nm, fx in (("PRIMARY by past risk", None), ("fixed halves", .5), ("trend 80, income 20", .8)):
    m, a = split(1., fx); m2, _ = split(2., fx); O["K6 " + nm] = dict(cash_only=cash(T, m), doubled=cash(trend(2.), m2)["gain"], share_in_trend=round(float(a.mean()), 3), sharpe=sr(m)["sr"], equal_risk_borrowing_allowed=eqgain(T.reindex(m.index), m, vol=1910.5 * float(T.std())), without_2021=cash(T[T.index.year != 2021], m[m.index.year != 2021])["gain"])
idle = (U / N - wt).clip(lower=0); want = idle * S / 1.25
for nm, bd in (("daily resizing (the old way)", 0.), ("PRIMARY band of a quarter", .25), ("band of a half", .5)):
    h = band(want, bd).clip(upper=(U / N - wt).clip(lower=0) / 1.25); x, x2 = carry(h), carry(h, 2.); e = float(b._sums([x.values], 91, 4000, 5)[0].std()) * 36500; g = 36500 * float(x.mean()); O["K7 " + nm] = dict(extra_points=round(g, 3), se=round(e, 3), p=round(float(st.norm.sf(g / e)), 4), doubled=round(36500 * float(x2.mean()), 3), idle_money=round(float(idle.sum(1)[A:].mean()), 3), sharpe=sr(x)["sr"], since_2023=round(36500 * float(x["2023":].mean()), 3), total_equal_risk=eqgain(T, T + x, vol=1910.5 * float(T.std())))
    if "PRIMARY" in nm: K7 = (carry(h, 0.), x, x2)
O["K6 beside MINT (the income book alone)"] = mint(carry(full, 0.), Cx, carry(full, 2.)); O["K7 beside MINT"] = mint(*K7); series("CARRY-K6", Cx); series("CARRY-K7", K7[1])
for hi in (.05, .12): O[f"entry above {hi:.0%} a year"] = sr(carry(state(hi) / N / 1.25))["sr"]
save("carry", O)
