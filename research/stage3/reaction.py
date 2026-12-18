"""Stage 3C: REACTION-BASED. Trade the market's own reaction to a shock, with or without news.
Shock: k-minute log return with |z| > q, z scaled by the trailing-24h volatility of 1-minute returns (no look-ahead).
Enter 1 minute after the shock, continuation or reversal, hold H minutes, one position per asset at a time.
Grid chosen on train, gated on validation, reported once on the untouched test.
C2 (news-conditioned, descriptive): in the period MINT has live events (from 2026-11-06), compare shocks that follow a MINT
event publication for the same asset within 120 min with shocks that do not."""
import numpy as np, json, itertools
from datetime import datetime
from common import *
def zscores(p, k):
    r1 = np.diff(np.log(p), prepend=np.nan); r1 = np.nan_to_num(r1)
    c1, c2 = np.cumsum(r1), np.cumsum(r1 ** 2); W = 1440
    var = np.full(len(p), np.nan); var[W:] = (c2[W:] - c2[:-W]) / W - ((c1[W:] - c1[:-W]) / W) ** 2
    sig = np.sqrt(np.roll(var, k) * k)                        # volatility known BEFORE the k-minute window
    rk = np.full(len(p), np.nan); rk[k:] = np.log(p[k:] / p[:-k])
    return rk / sig
A = {"BTC": "PF_XBTUSD", "Gold": "PF_PAXGUSD"}
Z = {(a, k): zscores(PX[s], k) for a, s in A.items() for k in (5, 15, 60)}
def run(a, k, q, H, dirn):
    z = Z[(a, k)]; cand = np.where(np.abs(np.nan_to_num(z)) > q)[0]; tr = []; busy = -1
    for i in cand:
        if i <= busy: continue
        x = trade(A[a], i + 1, H, int(np.sign(z[i])) * dirn)
        if x is not None: tr.append((int(i), x)); busy = i + 1 + H
    return tr
res = []
for a, k, q, H, dirn in itertools.product(A, (5, 15, 60), (3, 4, 6), (15, 60, 240, 1440), (1, -1)):
    tr = run(a, k, q, H, dirn)
    res.append({"cfg": (a, k, q, H, "cont" if dirn > 0 else "rev"), **{s: metrics([t for t in tr if split_of(t[0]) == s]) for s in SPLIT}})
ok = [r for r in res if r["train"]["n"] >= 30]
rank = sorted(ok, key=lambda r: -r["train"]["sharpe"])
gated = [r for r in rank if r["train"]["mean_bp"] > 0 and r["val"].get("mean_bp", -1) > 0][:3]   # must be positive on BOTH train and validation
per_asset = {a: max([r for r in ok if r["cfg"][0] == a], key=lambda r: r["train"]["sharpe"]) for a in A}
# C2 news-conditioned
EV = json.load(open("/home/user/work/mint/data/seen_events.json"))["events"]
pub = {a: sorted(idx(datetime.fromisoformat(e["earliest_report"])) for e in EV if not e.get("market_triggered") and e["asset"] == {"BTC": "Bitcoin", "Gold": "Gold"}[a]) for a in A}
start = idx(datetime.fromisoformat("2026-11-06T00:00:00+00:00"))
c2 = {}
for a in A:
    for k, q, H in ((15, 3, 60), (15, 3, 240), (60, 3, 240)):
        for dirn in (1, -1):
            tr = [t for t in run(a, k, q, H, dirn) if t[0] >= start]
            P = np.array(pub[a]); news = [t for t in tr if ((P <= t[0]) & (P >= t[0] - 120)).any()]; quiet = [t for t in tr if t not in news]
            c2[f"{a} k{k} q{q} H{H} {'cont' if dirn > 0 else 'rev'}"] = {"news": metrics(news), "no_news": metrics(quiet)}
GROSS = {sp: sum(1 for r in res if r[sp].get("n", 0) >= 10 and r[sp]["mean_bp"] + (COST + FUND_H * r["cfg"][3] / 60) * 1e4 > 0) for sp in SPLIT}   # before costs
NCFG = {sp: sum(1 for r in res if r[sp].get("n", 0) >= 10) for sp in SPLIT}
GG = [[r[sp]["mean_bp"] + (COST + FUND_H * r["cfg"][3] / 60) * 1e4 if r[sp].get("n", 0) >= 10 else None for sp in SPLIT] for r in res if r["cfg"][4] == "cont"]
GG = [g for g in GG if None not in g]
PERSIST = {"cont_configs": len(GG), "same_sign_train_val": sum((a > 0) == (b > 0) for a, b, c in GG), "same_sign_train_test": sum((a > 0) == (c > 0) for a, b, c in GG),
           "corr_train_test": round(float(np.corrcoef([g[0] for g in GG], [g[2] for g in GG])[0, 1]), 2)}
out = {"persistence_gross": PERSIST, "gross_positive_configs": GROSS, "configs_with_10_trades": NCFG, "grid_size": len(res), "top_gated_on_val": gated, "best_train_per_asset": per_asset,
       "configs_positive_val": sum(r["val"].get("mean_bp", -1) > 0 for r in res), "configs_positive_test": sum(r["test"].get("mean_bp", -1) > 0 for r in res),
       "news_conditioned": c2}
json.dump(out, open(D + "reaction.json", "w"), indent=1, default=str)
for r in gated: print("GATED", r["cfg"], "train", r["train"]["mean_bp"], r["train"]["sharpe"], "| val", r["val"].get("mean_bp"), r["val"].get("sharpe"), "| TEST", r["test"])
for a, r in per_asset.items(): print("BEST", r["cfg"], "train", r["train"]["mean_bp"], "| val", r["val"].get("mean_bp"), "| TEST", r["test"].get("mean_bp"), r["test"].get("ci_bp"), r["test"].get("n"))
print("positive val/test of", len(res), ":", out["configs_positive_val"], out["configs_positive_test"])
for k, v in c2.items(): print("C2", k, "news", v["news"].get("n"), v["news"].get("mean_bp"), v["news"].get("ci_bp"), "| no-news", v["no_news"].get("n"), v["no_news"].get("mean_bp"), v["no_news"].get("ci_bp"))
