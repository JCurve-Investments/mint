"""GRAND-1 G2 and the candidate with a regulated reserve. Rules: PREREG.md, amendment 3. Descriptive."""
import sys, json; sys.path.insert(0, "/home/user/w/dd/research/dd"); sys.path.insert(0, "/home/user/w/r/research/p226")
import numpy as np, pandas as pd, bench as b
from dd import metrics, mdd, clean
S = pd.read_csv("/home/user/w/run/front/candidate_daily.csv", index_col=0, parse_dates=True); S = S[S.index < "2025-07-01"]; c = S["T-bills"]; G = {k: pd.read_csv(f"/home/user/w/run/g1/{k}_usd_spot.csv", index_col=0, parse_dates=True) for k in ("BTC", "ETH")}
g = lambda k: (G[k].r - G[k].t).reindex(S.index).fillna(0) + c; reg = g("BTC"); e0 = G["ETH"].index[0]; reg2 = pd.Series(np.where(S.index >= e0, .5 * g("BTC") + .5 * g("ETH"), g("BTC")), S.index)      # extra over T-bills added to the account's own T-bill line; Ethereum joins when its future starts
S["60% MINT+200 + regulated"] = .6 * S["MINT + 200-day"] + .4 * reg; S["60% MINT+200 + regulated BTC+ETH"] = .6 * S["MINT + 200-day"] + .4 * reg2; S["60% MINT + regulated"] = .6 * S["MINT"] + .4 * reg; S["regulated reserve"] = reg
N = ["MINT", "60% MINT + T-bills", "60% MINT+200 + T-bills", "candidate", "60% MINT + regulated", "60% MINT+200 + regulated", "60% MINT+200 + regulated BTC+ETH", "regulated reserve"]; O = {"rows": {}, "gain": {}, "failure": {}}
for n in N:
    O["rows"][n] = {a: {k: v for k, v in metrics(S[n][a:], c[a:]).items() if k in ("cagr", "maxdd", "sharpe_over_cash", "longest_underwater_days")} for a in ("2020", "2022")} | dict(years={int(y): round(100 * float((1 + x).prod() - 1), 1) for y, x in S[n].groupby(S.index.year)}); base = S["60% MINT + T-bills"]
    if n not in ("MINT", "60% MINT + T-bills", "regulated reserve"): O["gain"][n] = {a: {k: b.gain(base[a:].values, S[n][a:].values)[k] for k in ("gain", "se")} for a in ("2020", "2022")}
O["gain"]["regulated against T-bills, with the 200-day rule"] = {a: {k: b.gain(S["60% MINT+200 + T-bills"][a:].values, S["60% MINT+200 + regulated"][a:].values)[k] for k in ("gain", "se")} for a in ("2020", "2022")}
X = {"MINT": .5, "60% MINT + T-bills": .3, "60% MINT+200 + T-bills": .3, "candidate": .6, "60% MINT+200 + regulated": .3}                       # average share of the account in coins, margin and contracts on crypto exchanges (review2)
rng = np.random.default_rng(7); Y, B, L = 10, 4000, 91; D = Y * 365; m = D // L + 1
for a in ("2020", "2022"):
    n = len(S[a:]); st = rng.integers(0, n, (B, m)); J = ((st[:, :, None] + np.arange(L)) % n).reshape(B, -1)[:, :D]; U = rng.random((B, 3))                     # same histories and the same luck for all
    for s, x in X.items():
        r = np.log1p(S[s][a:].values)[J].astype("f4"); O["failure"].setdefault(a, {})[s] = q = {}
        for how, k, sh in (("one exchange", 1, x), ("three exchanges", 3, x), ("only margin on the exchange", 1, x * .25)):
            for p in (0., .005, .01, .02):
                T = np.floor(np.log(U[:, :k]) / np.log(1 - p / 365)) if p else np.full((B, k), 1e9); z = r.copy()
                for j in range(k): h = T[:, j] < D; z[np.where(h)[0], T[h, j].astype(int)] += np.log(1 - sh / k)
                e = np.cumsum(z, 1, dtype="f8"); pk = np.maximum(np.maximum.accumulate(e, 1), 0); f = 100 * (1 - np.exp((e - pk).min(1))); y = 100 * np.expm1(e[:, -1] / Y); q[f"{how}, {100 * p:g}% a year"] = dict(mean_growth=100 * float(np.expm1(e[:, -1].mean() / Y)), median_return=float(np.median(y)), median_fall=float(np.median(f)), fall_above_10=float((f > 10).mean()), fall_above_25=float((f > 25).mean()), failure_seen=float((T < D).any(1).mean()))
json.dump(clean(O), open("/home/user/w/r/research/grand/frontier/failure.json", "w"), indent=1); S[N].to_csv("/home/user/w/run/front/regulated_daily.csv")
print(json.dumps(clean({k: O[k] for k in ("rows", "gain")})))
for a in O["failure"]:
    for s, q in O["failure"][a].items():
        for k, v in q.items(): print(a, s, "|", k, {i: round(j, 2) for i, j in v.items()})
