"""Scores the 8 primary tests and all neighbours. usage: run.py [name ...]"""
import sys, time; sys.path.insert(0, "/home/user/mint/research/dd/teams/entry"); from cands import *
M = real(); c = rf(M); b = account(M, mint(M)); B0 = mint(M); EP = json.load(open(f"{HERE}/phase1/episodes.json"))["episodes"][:5]; PN = panel()
WORDS = {"SPREAD": ("Five neighbouring look-backs for Bitcoin and five neighbouring pairs of averages for gold, each a small book of its own, instead of one.", "Entries and exits no longer hang on one date."),
 "DEADZONE": ("Bitcoin's trend must clear a small zone, scaled by volatility, before MINT buys or sells.", "To stop repeated flipping when the price sits near the trend line."),
 "STRETCH": ("Size is cut by up to half when the price has run unusually far, and given back when it calms.", "Very stretched trends pay less and reverse harder."),
 "ASYM": ("Once a Bitcoin trade is well ahead, half is sold when the price breaks its 10-day low and bought back at a new 10-day high.", "Winners giving profit back is the largest cause of falls."),
 "CRASH": ("All Bitcoin is sold at the next 6-hour mark after a sudden very large fall, and bought back at the exit price or after 5 days.", "To act faster than each book's daily look."),
 "COOL": ("After three losing Bitcoin trades in a row, the next one starts at half size until it proves itself.", "Runs of false starts drove the falls of 2018 and 2022."),
 "LONGSTATE": ("Bitcoin is held at half size while its price is below its 200-day average.", "Rises inside long declines fail more often."),
 "SCALE2-RE": ("The old rule: buy Bitcoin in thirds as the trade gets ahead, with a stop. Scored again on return per point of worst fall.", "It once cut the worst fall from 16 to 12%.")}
def wealth(x, s, e): return 100 * float((1 + x[s:e]).prod() - 1)
def extra(n):
    """Saved in the five worst falls, at the rule's own size and at equal volatility (points of the account); error of the rpf gain."""
    r = c.reindex(b.index); a = pd.Series(scale(n.values, r.values, b.std() / n.std(), 0.), b.index); f = []
    for e in EP: s0 = e["start"]; f.append(dict(start=e["start"], bottom=e["bottom"], mint=wealth(b, s0, e["bottom"]), saved=wealth(n, s0, e["bottom"]) - wealth(b, s0, e["bottom"]), saved_equal_vol=wealth(a, s0, e["bottom"]) - wealth(b, s0, e["bottom"])))
    m = pd.Series(True, b.index)
    for e in EP: m[e["start"]:e["bottom"]] = False
    yrs = len(b) / 365; j = boot(len(b)); g = lambda x: 365 * (np.log1p(x[j]).mean(1) - np.log1p(r.values[j]).mean(1)) / mdd(x[j]); se = float((g(a.values) - g(b.values)).std())
    return dict(five_falls=f, points_a_year_in_five_falls=100 * float((n - b)[~m].sum()) / yrs, points_a_year_all_other_days=100 * float((n - b)[m].sum()) / yrs, rpf_gain_se=se, smallest_gain_found_80pct=2.49 * se)
if __name__ == "__main__":
    for k in sys.argv[1:] or CANDS:
        t = time.time(); o = full(CANDS[k]); n = account(M, CANDS[k](M)); o["panel"] = panel_test(PANEL[k], PN, B=300); o["detail"] = extra(n); N = {}
        for q, f in NEIGH[k].items(): x = account(M, f(M)); z = fair(x, b, c, B=1000); N[q] = {i: z[i] for i in ("rpf_gain", "p", "equal_vol_gain_pts", "at_equal_return_fall", "halves_rpf")} | dict(cagr=100 * float(cagr(x)), maxdd=100 * float(mdd(x)))
        o["neighbours"] = N; o["what"], o["why"] = WORDS[k]; put("entry", k, o); F = o["fair"]; d = o["detail"]; h = F["halves_rpf"]
        print(f"\n== {k} {time.time()-t:.0f}s cagr {o['metrics']['cagr']:.1f} dd {o['metrics']['maxdd']:.1f} hold {o['avg_hold']['btc']:.2f} turn {o['turnover']['btc']:.1f}/{o['turnover']['mint_btc']:.1f} | rpf {F['rpf_new']:.2f} vs {F['rpf_mint']:.2f} gain {F['rpf_gain']:+.3f} se {d['rpf_gain_se']:.2f} p {F['p']:.3f} | eqvol {F['equal_vol_gain_pts']:+.2f} ({F['equal_vol_se']:.2f}) | fall at eq ret {F['at_equal_return_fall']} | at10 {F['at_fall_10']} | typ {F['typical_fall_equal_vol']} | halves {h} | best {F['kept_best_months']:.0f} worst {F['worst_months_left']:.0f} | 2x {o['double_cost']['rpf_gain']:+.3f} late {o['late_6h']['rpf_gain']:+.3f}")
        for g, z in o["panel"].items(): print("  panel", g, z["markets"], f"{z['rpf_gain']:+.4f} ({z['se']:.4f}) p {z['p']:.2f} better {z['better_share']:.2f} eqvol {z['equal_vol_gain_pts']:+.2f} falls {z['avg_fall_equal_vol']}")
        print("  falls saved own/eqvol", [(e["start"][:7], round(e["mint"], 1), round(e["saved"], 1), round(e["saved_equal_vol"], 1)) for e in d["five_falls"]], f"in {d['points_a_year_in_five_falls']:+.2f} other {d['points_a_year_all_other_days']:+.2f}")
        for q, z in N.items(): print(f"   ~ {q}: rpf {z['rpf_gain']:+.3f} p {z['p']:.2f} eqvol {z['equal_vol_gain_pts']:+.2f} cagr {z['cagr']:.1f} dd {z['maxdd']:.1f} eqret {z['at_equal_return_fall'][0] if z['at_equal_return_fall'] else None}")
