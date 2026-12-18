#!/usr/bin/env python3
"""Patterns across the audited trades + comparison with the random controls. READ-ONLY."""
import json, sys, statistics as st, collections, random
D = sys.argv[1]; T = json.load(open(f"{D}/trades.json"))
R = [json.loads(l) for l in open(f"{D}/ledger.jsonl") if l.strip()]
m = lambda x: round(st.mean(x), 3) if x else None
out = {}
def grp(rows):
    w = [r for r in rows if r["net"] > 0]; l = [r for r in rows if r["net"] <= 0]
    aw = m([r["net"] for r in w]) or 0; al = m([-r["net"] for r in l]) or 0
    rr = m([r["target_pct"] / r["stop_pct"] for r in rows])
    return dict(n=len(rows), wins=len(w), win_rate=round(len(w) / len(rows), 2), net=round(sum(r["net"] for r in rows), 1),
        gross=round(sum(r["gross"] for r in rows), 1), costs=round(sum(r["costs"] for r in rows), 1), avg_win=aw, avg_loss=al,
        designed_reward_risk=rr, breakeven_win_rate=round(al / (aw + al), 2) if aw + al else None,
        forecast_right=sum(r["forecast_right"] for r in rows), side_right=sum(r["side_right_at_expiry"] for r in rows),
        exits=dict(collections.Counter(r["exit_reason"].split(" ")[0] for r in rows)))
out["by_strategy"] = {k: grp([r for r in T if r["portfolio"] == k]) for k in "ABCD"}
out["all"] = grp(T)
# distinct events (A-D share events, so trades are not independent)
ev = {}
for r in T: ev.setdefault(r["event"], r)
E = list(ev.values())
out["events"] = dict(n=len(E), forecast_right=sum(r["forecast_right"] for r in E), predicted_down=sum(r["predicted"] == "down" for r in E),
    always_down_right=sum((r["move_to_expiry_pct"] < 0) for r in E),
    news_age_h=sorted(r["news_age_h"] for r in E if r["news_age_h"] is not None),
    stale_over_2h=sum((r["news_age_h"] or 0) > 2 for r in E), moved_ge_half_before=sum(any(f.startswith("move largely") for f in r["flags"]) for r in E),
    within_noise=sum(abs(r["move_to_expiry_pct"]) < r["sigma_pct"] for r in E),
    move_over_sigma=sorted(round(abs(r["move_to_expiry_pct"]) / r["sigma_pct"], 2) for r in E))
# exit-rule alternatives: total net % of notional over all trades, and per strategy
rules = list(T[0]["alts"])
out["alternatives_sum_pct"] = {k: {s: round(sum(r["alts"][k] for r in T if r["portfolio"] == s), 2) for s in "ABCD"} | {"all": round(sum(r["alts"][k] for r in T), 2)} for k in rules}
out["alternatives_wins"] = {k: sum(r["alts"][k] > 0 for r in T) for k in rules}
# excursions: how far trades went for/against in R units while held
out["excursion"] = {g: dict(mfe=m([r["mfe_R_held"] for r in T if (r["net"] > 0) == (g == "win")]), mae=m([r["mae_R_held"] for r in T if (r["net"] > 0) == (g == "win")]),
    mfe_window=m([r["mfe_R_window"] for r in T if (r["net"] > 0) == (g == "win")])) for g in ("win", "loss")}
# flag frequency, winners vs losers
fl = collections.defaultdict(lambda: [0, 0])
for r in T:
    for f in r["flags"]: fl[f.split(" (")[0].split(":")[0]][r["net"] <= 0] += 1
out["flags_win_loss"] = dict(fl)
# feature means, winners vs losers
for k in ("prob", "news_age_h", "reaction_ratio", "trend_score", "cost_ratio", "mag_vs_vol", "reward_risk", "sources", "hold_min"):
    out.setdefault("features_win_vs_loss", {})[k] = (m([r[k] for r in T if r["net"] > 0 and r[k] is not None]), m([r[k] for r in T if r["net"] <= 0 and r[k] is not None]))
out["by_asset"] = {a: grp([r for r in T if r["asset"] == a]) for a in ("Bitcoin", "Gold")}
out["by_side"] = {s: grp([r for r in T if r["side"] == s]) for s in ("long", "short")}
# random controls (E random selector, F random entry) over the same period
tr = [r for r in R if r.get("type") == "trade"]
for g in "EF":
    x = [r for r in tr if r["portfolio"].startswith(g)]
    pct = [100 * r["net_pnl"] / r["notional"] for r in x]
    out[f"controls_{g}"] = dict(trades=len(x), win_rate=round(sum(p > 0 for p in pct) / len(pct), 2), mean_net_pct=m(pct),
        avg_win=m([r["net_pnl"] for r in x if r["net_pnl"] > 0]), avg_loss=m([-r["net_pnl"] for r in x if r["net_pnl"] <= 0]),
        net_per_portfolio=m([sum(r["net_pnl"] for r in x if r["portfolio"] == p) for p in {r["portfolio"] for r in x}]))
out["AD_mean_net_pct"] = m([100 * r["net"] / (r["net"] and r["net"] / r["alts"]["actual"] * 100 or 1) for r in T])
out["AD_mean_net_pct"] = m([r["alts"]["actual"] for r in T])
# permutation: is A-D mean net % distinguishable from F random-entry trades? (bootstrap the F pool, same n)
fp = [100 * r["net_pnl"] / r["notional"] for r in tr if r["portfolio"].startswith("F")]
random.seed(7); obs = st.mean(r["alts"]["actual"] for r in T)
sims = [st.mean(random.choices(fp, k=len(T))) for _ in range(20000)]
out["vs_random_entry"] = dict(obs_mean_pct=round(obs, 3), random_mean_pct=round(st.mean(fp), 3), share_random_below=round(sum(s < obs for s in sims) / len(sims), 3))
json.dump(out, open(f"{D}/summary.json", "w"), indent=1)
print(json.dumps(out, indent=None)[:6000])
