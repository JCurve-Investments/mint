"""All five primary tests, neighbours, other markets, and what each saved in MINT's five worst falls."""
from cands import *
import time
M = real(); c = rf(M); b = account(M, mint(M)); P = panel(); ep = json.load(open("/home/user/mint/research/dd/phase1/episodes.json"))["episodes"][:5]
bp = account(M, mint(M), parts=True)
for k in (sys.argv[1:] or CANDS):
    t = time.time(); fn = CANDS[k]; r = full(fn, M); d = fn(M); n = account(M, d); q = b.std() / n.std(); nv = pd.Series(scale(n.values, c.values, q, 0.), n.index)
    r["five_worst_falls"] = [dict(start=e["start"], bottom=e["bottom"], mint=100 * float(np.prod(1 + b[e["start"]:e["bottom"]]) - 1), own_size=100 * float(np.prod(1 + n[e["start"]:e["bottom"]]) - 1), equal_vol=100 * float(np.prod(1 + nv[e["start"]:e["bottom"]]) - 1)) for e in ep]
    jx = boot(len(b), 2000); A, Q, C = nv.values[jx], b.values[jx], c.values[jx]; x = (np.log1p(A) - np.log1p(C)).mean(1) * 365 / mdd(A) - (np.log1p(Q) - np.log1p(C)).mean(1) * 365 / mdd(Q); r["rpf_se"] = float(x.std()); r["smallest_detectable_rpf"] = 2.49 * r["rpf_se"]     # 80% power, one-sided 5%
    pp = account(M, d, parts=True); r["points_a_year_vs_mint"] = {z: 36500 * float((pp[z] - bp[z]).mean()) for z in ("btc", "btc_cost", "funding", "gold", "gold_cost", "gold_cash", "resets")}
    r["neighbours"] = {m: {z: f[z] for z in ("rpf_gain", "p", "equal_vol_gain_pts", "at_equal_return_fall", "typical_fall_equal_vol")} for m, g in NEIGH[k].items() for f in [fair(account(M, g(M)), b, c)]}
    r["panel"] = panel_test(PANEL[k], P, B=300) if k in PANEL else pair_test(k == "CONTRA"); r["secs"] = time.time() - t
    json.dump(clean(r), open(f"/tmp/work/quant/{k}.json", "w")); f = r["fair"]
    print("\n##", k, round(r["secs"])); show({z: f[z] for z in ("rpf_new", "rpf_mint", "rpf_gain", "p", "equal_vol_gain_pts", "equal_vol_se", "at_equal_return_fall", "at_fall_10", "typical_fall_equal_vol", "bad_fall_equal_vol", "halves_rpf", "kept_best_months", "worst_months_left")}); show({z: r[z] for z in ("rpf_se", "smallest_detectable_rpf", "avg_hold", "turnover", "double_cost", "late_6h", "five_worst_falls", "points_a_year_vs_mint", "neighbours", "panel")}); show(r["metrics"])
