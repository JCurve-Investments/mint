"""Nearly-profitable signals: the cost a side at which each breaks even, from saved results only (no re-optimising). hp = hundredths of a percent."""
import json, os, numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__)); L = lambda p: json.load(open(f"{H}/../../{p}")); O = {}
def add(n, gross, tested, src, note="", se=None, unit="a trade"): O[n] = dict(gross_pct=gross, se_pct=se, break_even_hp_a_side=None, cost_in_test_hp_a_side=tested, unit=unit, source=src, note=note); return O[n]
p = L("intel1/out/profit_exam.json")
for k in ("all votes", "trend votes"): add(f"21 futures, {k}", p[k]["before_costs"], 4., "intel1/out/profit_exam.json", f"turnover {p[k]['turnover']:.0f} times a year; per year after cost {p[k]['per_year']:.2f}; Sharpe before cost {p[k]['before_costs'] / p[k]['risk']:.2f}", None, "a year")["break_even_hp_a_side"] = 100 * p[k]["before_costs"] / p[k]["turnover"]
def dbl(n, f): a = L(f); bill = a["gain"] - a["gain_double_cost"]; g0 = a["gain"] + bill; add(n, g0, 1., f, "break-even given as a share of the assumed cost", a["se"], "a year")["break_even_share_of_assumed_cost"] = g0 / bill
dbl("gold miners' clue on gold (M1)", "bottleneck/out/M1.json"); dbl("trend-fund clue, 22 funds (M4e)", "bottleneck/out/M4e.json")
s = L("three/out/s3_jumps.json")["threshold 5, 5 min late"]; h1, h4, h24 = s["after_1h_4h_24h_pct"]
for nm, g in (("1 h", h1), ("4 h", h4), ("24 h", h24)): add(f"follow sudden Bitcoin moves, held {nm}", g, 5., "three/out/s3_jumps.json", "705 trades 2020-25; error known for 24 h only", s["se"] if nm == "24 h" else None)["break_even_hp_a_side"] = 50 * g
c = L("clones5/out/real_speed.json")["late 5 min"]["follow all (S0)"]; add("the same, CLONE-5's rebuild, held 4 h", c["mean_pct"] + .1, 5., "clones5/out/real_speed.json", f"{c['n']} trades", c["se"])["break_even_hp_a_side"] = 50 * (c["mean_pct"] + .1)
g = L("clones_v2/out/fast_laggards_exam.json"); a = g["0.5 60 no cost"]; add("coins that lag Bitcoin's jump, 60 min", a["mean_pct"], 6., "clones_v2/out/fast_laggards_exam.json", f"trades a resting order missed would have made {g['0.5 60 resting, missed trades would have made']['mean_pct']:.2f}% each", a["se"])["break_even_hp_a_side"] = 50 * a["mean_pct"]
d = L("three/out/o2.json"); add("Bitcoin dips (O2)", d["per_year_pct"] + 2 * d["trades_per_year"] * .05, 5., "three/out/o2.json", f"{d['trades_per_year']} trades a year, p {d['p']}: cost is not what holds it back", None, "a year")["break_even_hp_a_side"] = 100 * (d["per_year_pct"] / (2 * d["trades_per_year"]) + .05)
o = L("intel1/out/options_exam.json")
for k in ("P1 Ethereum", "P2 Bitcoin"): q = o[k]; bill = q["before_costs"] - q["per_year_pct_of_notional"]; x = add(f"sell dear one-day options, {k[3:]}", q["before_costs"], 100 * q["cost_a_trade_pct"], "intel1/out/options_exam.json", f"per year {q['per_year_pct_of_notional']:.1f}, at half cost {q['at_half_costs']:.1f}; costs here are for the whole four-leg trade", 36500 * q["test"]["se"], "a year, of notional"); x["break_even_hp_whole_trade"] = 100 * q["cost_a_trade_pct"] * q["before_costs"] / bill; x["break_even_share_of_assumed_cost"] = q["before_costs"] / bill
m = pd.read_parquet("/tmp/e8/raw/v2/m1_BTC.parquet", columns=["t", "c"]); m = m[(m.t * 60 >= 1577836800) & (m.t * 60 < 1751328000)]; l = np.log(m.c.values[::60]); sd = float(np.diff(l).std())
f = L("recovery/out/d2_flow.json")
for nm, w, k in (("spot buying 1h", 1, 1), ("spot buying 4h", 4, 4), ("perp buying 24h", 24, 120)): r = f[nm][f"next {k}h"]; add(f"Bitcoin {nm}: link with next {k} h", abs(r), 10., "recovery/out/d2_flow.json", f"link {r:+.3f} ({'against' if r < 0 else 'with'} the flow); found on the whole period 2020-25, no exam", None, "link")["break_even_hp_a_side"] = 1e4 * abs(r) * sd * k ** .5 / 1.128
n5 = L("bottleneck/out/N5.json"); x = n5["after_bp_high_funding_vs_rest"]; add("Bitcoin after high funding (N5)", (x[0] - x[1]) / 100, 10., "bottleneck/out/N5.json", "sign flips between halves")["break_even_hp_a_side"] = (x[0] - x[1]) / 2
mt = L("clones_v2/out/fast_monthend_exam.json")["TLT"]; add("month-end shares against long bonds", mt["mean_pct"] + .12, 3., "clones_v2/out/fast_monthend_exam.json", "four orders a trade; shares and bond funds, not measured here; 1970-2002 p .69", mt["se"])["break_even_hp_a_side"] = 100 * (mt["mean_pct"] + .12) / 4
if __name__ == "__main__":
    json.dump(O, open(f"{H}/out/near.json", "w"), indent=1, default=float)
    for k, v in O.items(): print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items() if b is not None and a != "source"})
