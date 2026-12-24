"""365-day blocks (PLAN.md, amendment 3), then the plain words and the class of each entry."""
import sys; sys.path.insert(0, "/home/user/mint/research/dd/teams/entry"); from cands import *; import dd
M = real(); c = rf(M); b = account(M, mint(M)); old = dd.boot; dd.boot = lambda n, B=2000, L=91, seed=11: old(n, B, 365, seed)
W = {"SPREAD": ("unproven", "Smaller falls in 2018, 2017 and 2024, a bigger one in 2022. The gain is inside the error, comes all from Bitcoin, and does not repeat on other markets."),
 "DEADZONE": ("unproven", "Trades almost halve and return rises a little, but half and double the zone both lose, and other markets show nothing. Likely luck of the setting."),
 "STRETCH": ("only holds less", "It trims steady income, not falls. At equal risk the worst months get worse."),
 "ASYM": ("only holds less", "Selling half after a break of the 10-day low does not save the winners' profit: MINT's own exit comes soon after, and the buy-back is dearer."),
 "CRASH": ("harmful", "It acts rarely, sells near the bottom and buys back higher. Every setting loses."),
 "COOL": ("unproven", "It saves 2.2 points in 2018 and 0.8 in 2022 and costs almost as much elsewhere. Close to zero, but on the right side with every setting."),
 "LONGSTATE": ("promising", "The best lead. Worst fall 11.1% instead of 16.3% with no loss of return, thanks to 2018 and 2022. Other markets show almost exactly zero and Bitcoin before 2015 is negative, so it may be the luck of two bear markets."),
 "SCALE2-RE": ("unproven", "The smaller fall is not only from holding less, and it repeats on one account of 356 coins, but it costs 1 point of return a year and the error is larger than the gain.")}
for k in CANDS:
    f = f"{HERE}/teams/entry/results/{k}.json"; r = json.load(open(f)); z = fair(account(M, CANDS[k](M)), b, c); r["after_looking"]["blocks_of_365_days"] = {q: z[q] for q in ("rpf_new", "rpf_mint", "rpf_gain", "p", "typical_fall_equal_vol", "bad_fall_equal_vol")}; r["class_by_script"], r["in_short"] = W[k]; put("entry", k, r); F = r["fair"]; x, y = F["halves_rpf"]; P = [v["rpf_gain"] for v in r["panel"].values()]
    # the class written above must follow from PREREG.md
    g, p = F["rpf_gain"], F["p"]; cl = "promising" if g > 0 and p < .2 and r["double_cost"]["rpf_gain"] > 0 and x[0] >= x[1] and y[0] >= y[1] and min(P) > 0 else "harmful" if g < 0 and 1 - p < .2 else "only holds less" if g <= 0 and r["metrics"]["maxdd"] < 16.267 else "unproven"
    print(k, "|", W[k][0], "|", cl, "|", clean(r["after_looking"]["blocks_of_365_days"]), "| MDE", r["detail"]["smallest_gain_found_80pct"], "| cagr dd sh", r["metrics"]["cagr"], r["metrics"]["maxdd"], r["metrics"]["sharpe"], r["metrics"]["longest_underwater_days"])
