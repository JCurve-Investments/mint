"""Part 1b. How much smaller do the falls of MINT itself look when marked less often, and do real funds obey the formula?"""
import sys, json, glob, os, numpy as np, pandas as pd
from s1_drawdown import surv_cont, surv_disc
from scipy.optimize import brentq
d = pd.read_csv("/tmp/ext/series_daily.csv", index_col=0, parse_dates=True); assert d.index.max() < pd.Timestamp("2025-07-01")
def mdd(e): e = np.r_[1.0, e]; return float((e / np.maximum.accumulate(e) - 1).min())
out = {}
def mark(r):
    e = (1 + r).cumprod(); o = {"daily": round(100 * mdd(e.values), 2)}
    for lab, k in (("weekly", 7), ("monthly", 30), ("quarterly", 91)):
        v = [100 * mdd(e.values[i::k]) for i in range(k)]; o[lab] = dict(middle=round(float(np.median(v)), 2), smallest=round(max(v), 2), largest=round(min(v), 2))
    for lab, f in (("calendar months", "ME"), ("calendar quarters", "QE")): o[lab] = round(100 * mdd(e.resample(f).last().values), 2)
    x = e.resample("ME").last(); x = np.log(x).diff().fillna(np.log(x.iloc[0])); o["smoothed monthly"] = {}
    for th in (0, .3, .6, .9):
        y = x.ewm(alpha=1 - th, adjust=False).mean(); o["smoothed monthly"][th] = dict(fall=round(100 * mdd(np.exp(y.cumsum()).values), 2), sharpe=round(float(y.mean() / y.std() * 12**.5), 2))
    return o
for nm, w in (("2015-2025", ("2015-10-01", "2025-06-30")), ("2020-2025", ("2020-01-01", "2025-06-26"))):
    for c in ("best_mint", "rule200"): out[f"{c} {nm}"] = mark(d[c][w[0]:w[1]])
# funds: predicted middle worst fall from growth, swings and length alone, against the real one
def pred(m, s, T, per, p=.5):
    lo = s / per**.5 * .02; hi = lo * 2
    if surv_disc(T, m, s, lo, per) > p: return 0.0
    while surv_disc(T, m, s, hi, per) < p: lo, hi = hi, hi * 1.5
    return 1 - np.exp(-brentq(lambda D: surv_disc(T, m, s, D, per) - p, lo, hi))
rows = []
S = {}
for f in sorted(glob.glob("/tmp/ext/funds/yahoo/*.json")):
    j = json.load(open(f))["chart"]["result"][0]
    p = pd.Series(j["indicators"]["adjclose"][0]["adjclose"], pd.to_datetime(j["timestamp"], unit="s").normalize()).dropna(); S[os.path.basename(f)[:-5]] = p[p.index < "2025-07-01"]
for k in ("best_mint", "rule200"): S[k] = (1 + d[k]["2015-10-01":]).cumprod()
for k, p in S.items():
    p = p[p.index >= "2010-01-01"]; r = np.log(p).diff().dropna(); T = (p.index[-1] - p.index[0]).days / 365; per = len(r) / T; m, s = r.sum() / T, r.std() * per**.5
    mo = p.resample("ME").last(); a = 100 * mdd((p / p.iloc[0]).values)
    if s < .003 or T < 2: continue
    lo, md, hi = (100 * pred(m, s, T, per, q) for q in (.05, .5, .95)); rows.append(dict(name=k, years=round(T, 1), growth=round(100 * (np.exp(m) - 1), 1), vol=round(100 * s, 1), sharpe=round((m + s * s / 2) / s, 2), fall_daily=round(a, 1), fall_monthly=round(100 * mdd((mo / mo.iloc[0]).values), 1), predicted_5=round(-lo, 1), predicted_middle=round(-md, 1), predicted_95=round(-hi, 1)))
out["funds"] = rows
json.dump(out, open(sys.argv[1], "w"), indent=1)
for k, v in out.items(): print(k, v if k != "funds" else "\n" + pd.DataFrame(v).to_string())
