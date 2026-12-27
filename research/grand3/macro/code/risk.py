"""A6: next week's swing on many markets: own past only, against own past + VIX + known release dates. usage: risk.py first|final"""
import sys, json, io, subprocess, warnings
from clues import *
warnings.filterwarnings("ignore"); mode = sys.argv[1]; END_ = "2007-12-31" if mode == "first" else "2025-06-30"; A = "2002-01-01" if mode == "first" else "2008-01-01"
RR = pd.read_parquet(RUN + "trades_R_mk.parquet"); RR = RR[[c for c in RR if "~" not in c]].loc[:END_]; q2 = RR.clip(-.25, .25) ** 2
ev = pd.Series(0., CAL)
for f in ("CPIAUCSL", "PAYEMS"): a = pit.load(L + f"alfred_{f}.parquet"); d = a[a.first_print].release_time_utc.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize(); ev = ev.add(pd.Series(1., pd.DatetimeIndex(d).unique()), fill_value=0)
s = pit.load(L + "fed_fomc.parquet"); s = s[s.series_id == "fed.fomc_statement"]; d = pd.DatetimeIndex(sorted(s.release_time_utc.dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize().unique())); d = d[pd.Series(d).diff().dt.days.fillna(99).gt(30).values & (d.dayofweek.isin([1, 2, 3])) & ~d.isin(pd.to_datetime(["2008-01-22", "2001-01-03", "2001-04-18", "2001-09-17", "2007-08-17"]))]; ev = ev.add(pd.Series(1., d), fill_value=0).reindex(CAL).fillna(0)
n5 = ev[::-1].rolling(5, min_periods=1).sum()[::-1].shift(-1)            # events in the next five sessions, dates known long before
vx = np.log(day("VIXCLS", 10).ffill()); F = [x for x in FRI if x <= pd.Timestamp(END_) - pd.Timedelta(days=9) and x >= pd.Timestamp("1991-06-01")]
m = lambda k, p: np.log(q2.rolling(k, min_periods=p).mean().clip(lower=1e-9)); base = m(252, 200); y = np.log(q2.rolling(5, min_periods=4).mean().shift(-5).clip(lower=1e-9)); yraw = q2.rolling(5, min_periods=4).mean().shift(-5)
feat = {"w": m(5, 4) - base, "m": m(21, 15) - base, "q": m(63, 45) - base, "ew": 2 * np.log(swing(RR)) - base}; bro = lambda s: pd.DataFrame(np.tile(s.values[:, None], (1, RR.shape[1])), s.index, RR.columns)
feat |= {"vix": bro(2 * (vx - vx.rolling(252).mean())).loc[:END_], "vixlev": bro(2 * (vx - np.log(20))).loc[:END_], "dvix": bro(2 * vx.diff(5)).loc[:END_], "ev": bro(n5).loc[:END_]}
P = pd.DataFrame({k: v.loc[F].stack(future_stack=True) for k, v in feat.items()}); P["y"] = (y - base).loc[F].stack(future_stack=True); P["raw"] = yraw.loc[F].stack(future_stack=True); P["b"] = base.loc[F].stack(future_stack=True); P = P.replace([np.inf, -np.inf], np.nan).dropna(); P = P[(P.b > np.log(1e-7)) & (P.y.abs() < 6)]; dt = P.index.get_level_values(0); SETS = {"base": ["w", "m", "q", "ew"], "withvix": ["w", "m", "q", "ew", "vix", "vixlev", "dvix"], "all": ["w", "m", "q", "ew", "vix", "vixlev", "dvix", "ev"]}
for n, cols in SETS.items():
    P[n] = np.nan
    for yr in range(int(A[:4]) - (0 if mode == "first" else 1), int(END_[:4]) + 1):
        tr, te = dt < pd.Timestamp(f"{yr-1}-12-20"), dt.year == yr; X = np.c_[np.ones(len(P)), P[cols].values]; w = np.linalg.lstsq(X[tr].T @ X[tr], X[tr].T @ P.y.values[tr], rcond=None)[0]; f = X @ w; sc = np.average(np.clip(P.raw.values[tr] / np.exp(f[tr] + P.b.values[tr]), 0, 30)); P.loc[te, n] = (np.exp(f + P.b.values) * sc)[te]
    if mode == "final" and yr == 2025 and n == "all": coef = dict(zip(["one", *cols], w.round(3)))
P["naive"] = np.exp(2 * np.log(swing(RR).loc[F].stack(future_stack=True).reindex(P.index))); Q = P[dt >= A].dropna(); ql = lambda h: np.clip(Q.raw / h, 1e-3, 50) - np.log(np.clip(Q.raw / h, 1e-3, 50)) - 1; O = {}
mon = Q.index.get_level_values(0).to_period("M"); L_ = pd.DataFrame({n: ql(Q[n]) for n in ("naive", "base", "withvix", "all")}).groupby(mon).mean(); L_.index = L_.index.astype(str); O["error"] = L_.mean().round(4).to_dict()
from scipy.stats import norm as nn
def nw(d): d = d.values; T = len(d); e = d - d.mean(); s = e @ e / T + 2 * sum((1 - k / 4) * (e[k:] @ e[:-k]) / T for k in (1, 2, 3)); return float(d.mean()), float((s / T) ** .5)
for a_, b_ in (("base", "naive"), ("withvix", "base"), ("all", "withvix"), ("all", "base")): mu, se = nw(L_[b_] - L_[a_]); O[f"{a_} better than {b_}"] = dict(gain=round(mu, 4), se=round(se, 4), p=float(nn.sf(mu / se)))
O["r2 of log swing within market"] = {n: round(float(np.corrcoef(np.log(Q[n]) - Q.b, Q.y)[0, 1] ** 2), 3) for n in ("naive", "base", "withvix", "all")}
# money: the same plain trend, sized by each forecast
l = np.log1p(RR.fillna(0)).cumsum(); Tm = sum(np.sign(l - l.shift(k)) for k in (21, 63, 252)) / 3; k = pd.Series({c: 2e-4 if c.endswith("=X") else 5e-4 for c in RR}); bk = {}
for n in ("naive", "base", "all"):
    v = (Q[n] ** .5 * 252 ** .5).unstack().reindex(columns=RR.columns); W = (Tm.loc[v.index] * .10 / v.clip(lower=.02)).fillna(0).reindex(CAL).ffill(limit=6).fillna(0); H = W.shift(2).fillna(0); nl = (H != 0).sum(axis=1).clip(lower=20)
    bk[n] = ((H * RR.reindex(CAL).fillna(0)).sum(axis=1) - (H.diff().abs() * k).sum(axis=1)) / nl; hd = (.10 / v.clip(lower=.02)).fillna(0).reindex(CAL).ffill(limit=6).fillna(0).shift(2).fillna(0); bk["hold " + n] = ((hd * RR.reindex(CAL).fillna(0)).sum(axis=1) - (hd.diff().abs() * k).sum(axis=1)) / nl
def port(b, h, hl): s = (b ** 2).ewm(halflife=hl, min_periods=60).mean() ** .5 * 252 ** .5; return b * (.10 / s).shift(2).clip(upper=100)
g = np.random.default_rng(2)
def diff(x, y): z = pd.concat([x, y], axis=1).loc[A:END_].dropna().values; f = lambda q: q.mean(-2) / q.std(-2) * 252 ** .5; B = 63; i = g.integers(0, len(z) - B, (2000, len(z) // B + 1)); s = f(z[(i[..., None] + np.arange(B)).reshape(2000, -1)]); d = f(z); se = (s[:, 0] - s[:, 1]).std(); return dict(sharpe=round(float(d[0]), 3), against=round(float(d[1]), 3), points=round(float(10 * (d[0] - d[1])), 2), se=round(float(10 * se), 2), p=round(float(nn.sf((d[0] - d[1]) / se)), 3))
O["trend sized by all, against base (A6m)"] = diff(bk["all"], bk["base"]); O["trend sized by base, against naive"] = diff(bk["base"], bk["naive"]); O["holding sized by all, against base"] = diff(bk["hold all"], bk["hold base"])
c = lambda x: x.loc[A:END_]; fatt = lambda x: dict(kurtosis=round(float(c(x).kurt()), 1), worst_month=round(float(c(x).resample("ME").sum().min() / c(x).std() / 21 ** .5), 2)); O["tails (daily)"] = {n: fatt(bk[n]) for n in bk}
def deep(x): x = c(x).dropna(); x = x * .10 / (x.std() * 252 ** .5); return round(float((1 - (1 + x).cumprod() / (1 + x).cumprod().cummax()).max() * 100), 1)
O["worst fall at a 10% swing"] = {n: deep(bk[n]) for n in bk}
if mode == "final": O["coefficients 2025"] = {a: float(b) for a, b in coef.items()}
json.dump(O, open(f"../out/risk_{mode}.json", "w"), indent=1); print(json.dumps(O))
