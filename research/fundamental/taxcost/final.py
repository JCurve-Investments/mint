"""Robustness of the main after-tax findings, control follow-up, then the deliverables."""
from led import *
import json, os, coins as C
import main as M_
T = "/tmp/work/taxcost"; J = lambda n: json.load(open(f"{T}/{n}.json")); R = J("main"); SL = J("slow"); EX = J("extra"); CO = J("coins"); rnd = lambda o: {k: rnd(v) for k, v in o.items()} if isinstance(o, dict) else [rnd(v) for v in o] if isinstance(o, list) else round(o, 4) if isinstance(o, float) else o
S = {"base": {}, "pair dropped, T-bills": dict(pair=False, tbb=1.), "spot fund, gold .10%": dict(pair=False, tbb=1., btc="etf", gy=.001), "lowest-cost combination": dict(cf=.0005, pf=.00035, gy=.001)}
RB = {}
for w, d in M_.WIN.items():
    for t in ("IN-VDA", "NET30"):
        for m in (1., 2.):
            b = after(t, **d, mult=m); RB[f"{w} {t} x{m:.0f}"] = {n: dict(cagr=after(t, **d, mult=m, **s)["cagr"], **diff(after(t, **d, mult=m, **s), b)) for n, s in S.items() if n != "base"} | dict(base=b["cagr"])
def fundvda(ev, per, when, last, f=[None]):
    if f[0] is None: f[0] = india("vda")
    e2 = [("coin" if e[0] == "etf" else e[0],) + tuple(e[1:]) for e in ev]; per = dict(per, fee={k: v for k, v in per["fee"].items() if k != "etf"}); return f[0](e2, per, when, last)
q = run(tax=fundvda, **S["spot fund, gold .10%"], **M_.WIN["2020"]); RB["if the spot fund itself were taxed like coins"] = dict(cagr=q["cagr"]) | diff(q, after("IN-VDA", **M_.WIN["2020"]))
for n in ("pair dropped, T-bills", "spot fund, gold .10%"):
    j = pd.concat([after("IN-VDA", **M_.WIN["2020"], **S[n])["after"], after("IN-VDA", **M_.WIN["2020"])["after"]], axis=1).dropna(); z = j.iloc[:, 0] - j.iloc[:, 1]; RB[f"IN-VDA by year: {n}"] = {int(y): 100 * float(v.sum()) for y, v in z.groupby(z.index.year)}
print(json.dumps(rnd(RB), indent=0)[:4500])
# control follow-up: is the 91-day error too small, and does C2 hold with a wider one?
P = C.load(); X = (P / P.shift(1) - 1).clip(-.95, 5).values; ok = np.isfinite(X); g = np.random.default_rng(3); A = []; se = []; A2 = []; se2 = []
for j in range(100):
    i = g.permutation(np.arange(1, len(X))); Y = np.full(X.shape, np.nan)
    for c in range(X.shape[1]): v = X[i, c]; v = v[np.isfinite(v)]; Y[np.flatnonzero(ok[:, c]), c] = v
    p, t, _ = C.compare(Y, 30, 90); b1, b2 = C.boot(t, B=500), C.boot(t - p, B=500); A.append(b1["est"]); se.append(b1["se"]); A2.append(b2["est"]); se2.append(b2["se"])
f1, f2 = np.std(A) / np.mean(se), np.std(A2) / np.mean(se2); from scipy.stats import norm
CO["error check on 100 no-trend worlds"] = dict(true_spread_C1=np.std(A), mean_block_error_C1=np.mean(se), true_spread_C2=np.std(A2), mean_block_error_C2=np.mean(se2), C1_p_with_wider_error=float(norm.sf(CO["C1"]["est"] / CO["C1"]["se"] / max(f1, 1.))), C2_p_with_wider_error=float(norm.sf(CO["C2"]["est"] / CO["C2"]["se"] / max(f2, 1.))), found_at_true_0_C1=float(np.mean((np.array(A) - np.mean(A)) / np.array(se) > 1.645)), found_at_true_0_C2=float(np.mean((np.array(A2) - np.mean(A2)) / np.array(se2) > 1.645)))
print(CO["error check on 100 no-trend worlds"])
# ---------------- csv
Q = dict(R["structures"]); Q["lowest-cost combination (.05% coins, .035% perpetual, gold fund .10%), chosen after looking"] = EX["low-cost combination, chosen after looking"]; rows = []
for n, o in Q.items():
    for w, v in o.items():
        for t, z in v["tax"].items(): rows.append(dict(structure=n, window=("2020-08" if "dated" in n else w) + " to 2025-06", tax_case=t, before_tax_after_cost=v["before"], before_tax_gain_vs_base=v["gain"]["est"], before_tax_error=v["gain"]["se"], before_tax_gain_double_costs=v["gain_double"], after_tax=z["cagr"], after_tax_gain_vs_base=z.get("est"), after_tax_error=z.get("se"), lo90=z.get("lo"), hi90=z.get("hi"), end_value_10000=z.get("end"), risk_multiplier=v["k"], largest_exposure=v["maxexp"]))
pd.DataFrame(rows).round(3).to_csv(f"{HERE}/after_tax.csv", index=False)
json.dump(rnd(json.loads(json.dumps(dict(headline=J("headline"), waterfall=R["waterfall"], structures=Q, slower=SL, extra={k: v for k, v in EX.items() if "chosen" not in k}, robustness=RB, coins=CO, confirmatory=dict(C1=dict(estimate=CO["C1"]["est"], error=CO["C1"]["se"], range90=[CO["C1"]["lo"], CO["C1"]["hi"]], p=CO["C1"]["p"], doubled_costs=CO["doubled costs"]["after"]["est"], window="2018-08 to 2025-06", verdict="no gain shown"), C2=dict(estimate=CO["C2"]["est"], error=CO["C2"]["se"], range90=[CO["C2"]["lo"], CO["C2"]["hi"]], p=CO["error check on 100 no-trend worlds"]["C2_p_with_wider_error"], p_block=CO["C2"]["p"], doubled_costs=CO["doubled costs"]["shift"]["est"], window="2018-08 to 2025-06", verdict="effect present, partly mechanical; not a profit"))), default=float))), open(f"{HERE}/results.json", "w"), indent=1)
os.makedirs("/tmp/e8/raw/fund1_taxcost", exist_ok=True)
for i, (n, s) in enumerate({"base_entry": {}} | {"nopair_tbill": S["pair dropped, T-bills"], "spotfund": S["spot fund, gold .10%"], "lowcost": S["lowest-cost combination"]}.items() if 0 else [("base_entry", {}), ("nopair_tbill", S["pair dropped, T-bills"]), ("spotfund", S["spot fund, gold .10%"]), ("lowcost", S["lowest-cost combination"])]):
    r = run(**M_.WIN["2016"], **s)["r"]; r.index = r.index - pd.Timedelta(days=1); r = r[:"2025-06-30"]; assert r.index.max() < MAXD; r.to_frame("r").to_parquet(f"/tmp/e8/raw/fund1_taxcost/{n}.parquet")
