"""The candidate with the regulated reserve as corrected by the third review: half the money as margin, refilled, dollar prices. Descriptive."""
import sys, json; sys.dont_write_bytecode = True; sys.path[:0] = ["/home/user/w/r/research/grand/review3", "/home/user/w/dd/research/dd", "/home/user/w/r/research/p226"]
from engine2 import *; import bench as B; from dd import metrics, clean
S = pd.read_csv("/home/user/w/run/front/candidate_daily.csv", index_col=0, parse_dates=True); S = S[S.index < "2025-07-01"]; c = S["T-bills"]; O = {}
for n, k in (("costs once", 1), ("costs double", 2)):
    x = {}
    for coin in ("BTC", "ETH"):
        p = panel(coin); r = real(p, heldof(p, signal(p)), w=.5, need=.5, cost=.0015 * k, roll=.0005 * k).ex; r.index = pd.DatetimeIndex(r.index).tz_localize(None).normalize(); x[coin] = r.reindex(S.index).fillna(0.)
    s = {"Bitcoin only": x["BTC"], "Bitcoin and Ethereum": np.where(S.index >= "2021-02-05", (x["BTC"] + x["ETH"]) / 2, x["BTC"])}
    for m, e in s.items():
        for base in ("MINT", "MINT + 200-day"):
            v = .6 * S[base] + .4 * (c + e); O[f"60% {base} + regulated, {m}, {n}"] = {a: {q: w for q, w in metrics(v[a:], c[a:]).items() if q in ("cagr", "maxdd", "sharpe_over_cash")} | {f"gain over {z}": {q: B.gain(y[a:].values, v[a:].values)[q] for q in ("gain", "se")} for z, y in (("60% MINT + T-bills", S["60% MINT + T-bills"]), ("same with T-bills", .6 * S[base] + .4 * c))} for a in ("2020", "2022")} | dict(years={int(y): round(100 * float((1 + g).prod() - 1), 1) for y, g in v.groupby(v.index.year)})
json.dump(clean(O), open("/home/user/w/r/research/grand/frontier/corrected.json", "w"), indent=1)
for k, v in O.items(): print(k, json.dumps(clean(v)))
