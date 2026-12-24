"""What MINT's idle money should do (exploratory): size x MINT + the rest in T-bills, in real income funds, or in several. Funds are bought with money that is not in MINT, so nothing is borrowed. Daily weights, no cost for moving money. Last column: a resized MINT + T-bills with the same return."""
from c3 import *
MG = pd.concat([R["MERFX"], R["ARBFX"], R["MNA"]], axis=1)["2013-02-02":"2025-06-26"].mean(axis=1); CAT = pd.concat([R["SHRIX"], R["SRRIX"]], axis=1)["2013-02-02":"2025-06-26"].mean(axis=1); FL = pd.concat([R["FLOT"], R["JAAA"]], axis=1)["2013-02-02":"2025-06-26"].mean(axis=1)
S = {"T-bills": c, "catastrophe": R["SHRIX"], "catastrophe, two funds": CAT, "merger": MG, "floating credit": FL}; S = {k: v.reindex(b.index).fillna(0) for k, v in S.items()}; S["all three"] = (S["catastrophe"] + S["merger"] + S["floating credit"]) / 3
i = b.index <= "2025-06-26"; B0, C0 = b[i], c[i]; S = {k: v[i] for k, v in S.items()}; J = boot(3650 if len(B0) > 3650 else len(B0), 4000); J = np.random.default_rng(3).integers(0, len(B0) - 91, (4000, 41))[..., None] + np.arange(91); J = J.reshape(4000, -1)[:, :3650]
rule = account(M, dict(wb=__import__("cands").longstate(M)["wb"], wg=gold_hold(M)))[i]
def line(x):
    m = metrics(x, C0); y = x.values[J]; f = mdd(y); g = cagr(y); return dict(ret=m["cagr"], fall=m["maxdd"], sharpe_above_bills=m["sharpe_over_cash"], under=m["longest_underwater_days"], typical=100 * float(np.median(f)), bad=100 * float(np.quantile(f, .95)), A=100 * float(((g >= .25) & (f < .10)).mean()), under10=100 * float((f < .10).mean()))
W = {}
for core, z in (("MINT", B0), ("MINT with 200-day rule", rule)):
    for plan in ("past", "14% a year"):
        cut = 0. if plan == "past" else solve(lambda k: -cagr(B0 - k), -.14, lo=0., hi=.002); z1 = z - cut
        for w in (1., .7, .6, .5):
            for k, v in S.items():
                if w == 1. and k != "T-bills": continue
                for half in ((0, 1) if k != "T-bills" and w == .6 else (0,)):
                    v1 = v - half * .5 * (v - C0).mean(); r_ = w * z1 + (1 - w) * v1; W[f"{core} | {plan} | {w:g} | {k}{' (reward halved)' if half else ''}"] = line(r_)
base = {(q, p): z for q, z in (("MINT", B0), ("MINT with 200-day rule", rule)) for p in ("past", "14% a year")}
for k, o in W.items():
    q, p = k.split(" | ")[:2]; z = base[q, p]; z = z if p == "past" else z - solve(lambda k: -cagr(B0 - k), -.14, lo=0., hi=.002); n = solve(lambda n: cagr(scale(z, C0, n)), o["ret"] / 100); x = scale(z, C0, n); o["same_return_mint"] = [n, 100 * float(mdd(x)), 100 * float(np.median(mdd(x[J])))]
for k, v in W.items(): print(f"{k:75s}", {a: np.round(x, 2) if a != 'same_return_mint' else np.round(x, 2).tolist() for a, x in v.items()})
json.dump(clean(W), open(f"{OUT}/idle.json", "w"), indent=1)
