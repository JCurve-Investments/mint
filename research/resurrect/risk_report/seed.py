"""Freezes weights, level ratios and loss shapes from data to 30 June 2025. Run once, before launch. usage: seed.py"""
import json, os, sys
HERE0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f"{HERE0}/../news_vol")
from nv import *
S = dict(made_from="data to 30 June 2025", assets={}); Z = {}
for s, a in (("BTC", "btc"), ("GOLD", "gold")):
    d = daily(s); X = feats(d); k = X.notna().all(axis=1) & d.rv.notna(); b = ols(X[k].values, np.log(d.rv[k]).values)
    F = {"MINT today": ewma(d), "three-day": d.v_1.ewm(halflife=3, min_periods=30).mean(), "improved": pd.Series(lin(X.values, b), d.index)}; R = {}
    for n, f in F.items(): q = (d.rv / f).dropna(); R[n] = [round(float(v), 6) for v in q[-250:]]; z = d.ret / level(f, d.rv) ** .5; z.index = d.index if a == "btc" else d.index.to_series().shift(-1).values; Z[a, n] = z[z.index.notna()]
    S["assets"][a] = dict(weights=[float(v) for v in b], ratios=R)
P = pd.DataFrame(Z).dropna()[-500:]; S["pairs"] = {n: [[round(float(x), 5), round(float(y), 5)] for x, y in zip(P["btc", n], P["gold", n])] for n in F}; S["pairs_from"], S["pairs_to"] = str(P.index[0])[:10], str(P.index[-1])[:10]; assert P.index[-1] < END
if __name__ == "__main__": json.dump(S, open(f"{HERE0}/seed.json", "w")); print(S["pairs_from"], S["pairs_to"], {a: v["weights"] for a, v in S["assets"].items()}, {n: np.mean(v) for n, v in S["assets"]["btc"]["ratios"].items()})
