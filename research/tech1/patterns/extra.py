"""TECH-1 descriptive tables after the exam: do conditions hold up, results by kind of market, a portfolio of all breakouts, smallest visible effects. usage: extra.py"""
from context import *
a, b = json.load(open("out/context_practice.json"))["by_pattern"], json.load(open("out/context_exam.json"))["by_pattern"]; O = {}; u, v, T = [], [], {}
for p in a:
    if p not in b: continue
    c = [k for k in a[p] if np.isfinite(a[p][k][0]) and np.isfinite(b[p][k][0])]; u += [a[p][k][0] for k in c]; v += [b[p][k][0] for k in c]; q = max(c, key=lambda k: abs(a[p][k][0] / a[p][k][1])); T[p] = dict(condition=q, practice=a[p][q], exam=b[p][q], same_sign=a[p][q][0] * b[p][q][0] > 0, exam_t=b[p][q][0] / b[p][q][1] * np.sign(a[p][q][0]))
u, v = np.array(u), np.array(v); O["conditions: likeness of practice and exam links"] = float(spearmanr(u, v)[0]); O["conditions: same sign"] = float((u * v > 0).mean()); O["best practice condition per formation"] = T
e, X = events("exam"); REG = {"group rising": e.g250 > .4, "group falling": e.g250 < -.2, "sideways": (e.g250 >= -.2) & (e.g250 <= .4), "fear low": e.fear < -.5, "fear high": e.fear > 1, "fear jumping": e.fear_change > .25, "with the market's own 60-day trend": X.r60 > .5, "against it": X.r60 < -.5, "high volume": e.volume > .5, "low volume": e.volume < -.2}
for n, f in (("bullish", e.dir > 0), ("bearish", e.dir < 0), ("reversal", ~e["pat"].isin([0, 1, 2, 3, 8, 9, 10, 11])), ("continuation", e["pat"].isin([0, 1, 2, 3, 8, 9, 10, 11]))): O[f"result: {n}"] = boot(e.win[f].values, e.mo[f].values)
O["results by condition"] = {n: boot(e.win[k.values].values, e.mo[k.values].values) | {"net_pct": float(100 * (e.dir * e.raw10 - 2 * e.cost)[k.values].mean())} for n, k in REG.items()}
P = pd.read_parquet(f"{R}/panel.parquet", columns=["m", "seg", "i", "c", "date", "kind"]); P["r"] = P.groupby(["m", "seg"]).c.diff().fillna(0).clip(-.7, .7); key = P.m + "|" + P.seg.astype(str); s0 = pd.Series(np.arange(len(P)), key).groupby(level=0).agg(["first", "last"]); z = s0.reindex(e.m + "|" + e.seg.astype(str)); i0 = (z["first"].values + e.i.values).astype(int); last = z["last"].values.astype(int); r, d = np.expm1(P.r.values), P.date.values; dd, ww, cc = [], [], []
w = np.minimum(.01 / e.vol.values, 1.)                                                      # each position: about 1% daily risk
for k in range(2, 12): j = i0 + k <= last; dd.append(d[(i0 + k)[j]]); ww.append((w * e.dir.values)[j] * r[(i0 + k)[j]]); cc.append(((w * e.cost.values) * (k in (2, 11)))[j])      # filled at the next close
x = pd.DataFrame(dict(d=np.concatenate(dd), p=np.concatenate(ww), c=np.concatenate(cc))).groupby("d").sum(); 
for n, y in (("before costs", x.p), ("after costs", x.p - x.c)): O[f"portfolio of all breakouts, yearly Sharpe, {n}"] = float(y.mean() / y.std() * 252 ** .5)
P2 = e.groupby("kind")
O["average 10-session volatility, %"] = {g: float(100 * (q.vol * 10 ** .5).median()) for g, q in P2}; X_ = json.load(open("out/exam.json")); O["smallest visible effect per formation (volatility units)"] = {n: 2.49 * X_[n]["se"] for n in NAMES}
save("extra", O); print(json.dumps(O, indent=0, default=lambda q: round(float(q), 4))[:6500])
