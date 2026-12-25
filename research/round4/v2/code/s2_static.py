"""Stage 2a: first instant jump that closes a short, at every past hour since Oct 2015 (closed form, checked in selftest). Assumed terms are labelled in the keys."""
import sys, json; sys.path.insert(0, "/home/user/mint/research/round4/v2/code"); from ledger import *
M = load(fund="real"); o = frame(M, run(M)[2]).iloc[1:]["2015-10-01":]; E = o.E; c = (o.cx1 + o.cx2) / E; d = (o.d1 + o.d2) / E; q = o.Qnet / E
def first(c, d, q, hc=.95, mm=.01, z=0., fund=0.):
    """instant move (fraction) at which the account at the exchanges is closed; z: mark above price; fund: funding already paid, share of the contract"""
    d = d - fund * q.clip(upper=0).abs(); a = d + hc * c - mm * q.abs(); s = q + hc * c - mm * q.abs(); j = np.where(s < 0, -a / np.minimum(s, -1e-12), np.inf); j = np.where(a <= 0, 0, j); return (1 + j) / (1 + z) - 1
def row(j, w="2015-10"): j = pd.Series(j, o.index)[w:]; r = dict(worst=float(100 * j.min()), p1=float(100 * j.quantile(.01)), p5=float(100 * j.quantile(.05)), median=float(min(100 * j.median(), 9999))); return {k: round(v, 1) for k, v in r.items()} | {f"hours_closed_by_{k}": round(float(100 * (j <= k / 100).mean()), 2) for k in (20, 30, 40, 50, 60, 80, 100)}
R = {}
R["base (95% value, 1% demand)"] = first(c, d, q)
for h in (.9, .8, .7, .6, .5): R[f"value of coins {h:.0%}"] = first(c, d, q, h)
for z in (.02, .05, .1): R[f"mark {z:.0%} above price"] = first(c, d, q, z=z)
for n in (1, 3, 7, 14): R[f"funding -.75% per 8 h for {n} days, no money sent"] = first(c, d, q, fund=.0225 * n)
R["demand 5%"] = first(c, d, q, mm=.05)
R["one exchange has failed: rule D1 done, coins there not yet refilled"] = first(c / 2, d / 2, (.5 * o.w - (o.S / E - c / 2)))
R["one exchange has failed and rule C4 rebuys coins in the funds before the refill arrives"] = first(c / 2, d / 2, .5 * o.w - .375)
R["one exchange only frozen (coins still counted), the other carries the whole contract"] = first(c / 2, d / 2, q)
R["same, value of coins 80%, mark 5% above"] = first(c / 2, d / 2, q, .8, z=.05)
R["value 80%, mark 5% above, funding -.75% for 3 days"] = first(c, d, q, .8, z=.05, fund=.0675)
R["value 50%, mark 10% above, demand 5%"] = first(c, d, q, .5, .05, z=.1)
def nom(S, C, Clo, dl, w=0.): return {"at rest": S - 0}
T = {k: dict(since2015=row(v), since2020=row(v, "2020")) for k, v in R.items()}
# what is the debt to an exchange at the closing moment, and the long side
x = first(c, d, q); debt = pd.Series(np.where(np.isfinite(x) & (x < 3), -(d + q * x) / 2, np.nan), o.index); T["debt per exchange (points of E) at the moment of closing, base"] = dict(median=round(100 * debt.median(), 1), at_the_worst_hour=round(100 * debt[int(np.argmin(x))], 1) if False else round(100 * float(debt.iloc[int(np.argmin(x))]), 1))
for j in (.1, .2, .3, .5): z = -(d + q * j) / 2; T[f"debt per exchange after an instant +{j:.0%} (points of E)"] = dict(median=round(100 * z.median(), 2), worst=round(100 * z.max(), 2), hours_over_2_5=round(100 * float((z > .025).mean()), 1))
long = q > 0; T["contract is long"] = dict(share_of_hours=round(100 * float(long.mean()), 1), largest=round(100 * float(q.max()), 1), worst_fall_that_closes=round(100 * float(o.cover_dn[long].max()), 1))
b = (o.bills + o.way) / E; need_buy = (.375 - (o.S / E - c / 2)) * (1 - c / 2 - d.clip(lower=0) / 2); wire = .24 * (1 - c / 2) - c / 2
T["cash after one exchange fails (points of E)"] = dict(tbills_mean=round(100 * float(b.mean()), 1), tbills_worst=round(100 * float(b.min()), 1), needed_to_rebuy_coins_mean=round(100 * float(need_buy.mean()), 1), needed_as_wire_mean=round(100 * float(wire.mean()), 1), hours_short_if_both_same_day=round(100 * float((need_buy + wire > b).mean()), 1), hours_short_for_wire_alone=round(100 * float((wire > b).mean()), 1), hours_short_for_rebuy_alone=round(100 * float((need_buy > b).mean()), 1), worst_gap_both=round(100 * float((need_buy + wire - b).max()), 1))
json.dump(T, open("/home/user/mint/research/round4/v2/out/s2_static.json", "w"), indent=1)
for k, v in T.items(): print(k, "|", v.get("since2015", v), "|", "" if "since2020" not in v else {a: v["since2020"][a] for a in ("worst", "p1", "p5", "median")})
i = o.cover_up.idxmin(); print("worst hour", i, o.loc[i].round(3).to_dict()); print(o.cover_up.groupby(o.index.normalize()).min().nsmallest(12))
