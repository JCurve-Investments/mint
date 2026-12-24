"""Return against worst fall: MINT resized, MINT + LONGSTATE, and what a given Sharpe ratio allows."""
import sys; sys.path.insert(0, "/home/user/mint/research/dd"); from dd import *; from multiprocessing import Pool
M = real(); c = rf(M); V = pd.read_parquet(f"{RAW}/dd/versions.parquet"); c = c.reindex(V.index); r = c.values; O = {}; j = boot(len(V), 4000, seed=21)
def row(x, k): y = scale(x, r, k); Y = scale(x[j], r[j], k); f = mdd(Y); g = cagr(Y); return dict(size=k, cagr=100 * cagr(y), past_fall=100 * mdd(y), typical_fall=100 * np.median(f), fall_1_in_20=100 * np.quantile(f, .95), cagr_range90=[100 * np.quantile(g, .05), 100 * np.quantile(g, .95)], p_under10=(f < .10).mean(), p_under7_5=(f < .075).mean(), p_under5=(f < .05).mean(), p_A=((f < .10) & (g >= .25)).mean(), p_B=((f < .075) & (g >= .25)).mean(), p_C=((f < .05) & (g >= .25)).mean())
J = j[:1000]
def one(n): x = V[n].values; return dict(sizes=[row(x, k) for k in (.2, .3, .4, .5, .6, .7, .8, .9, 1., 1.2)], at_past={f"{100*f:g}": 100 * cagr(scale(x, r, solve(lambda k: mdd(scale(x, r, k)), f))) for f in (.05, .075, .1, .15)}, at_typical={f"{100*f:g}": 100 * cagr(scale(x, r, solve(lambda k: np.median(mdd(scale(x[J], r[J], k))), f))) for f in (.05, .075, .1, .15)}, size25=row(x, solve(lambda k: cagr(scale(x, r, k)), .25)))
with Pool(4) as p: O = dict(zip(V, p.map(one, list(V))))
for n in O:
    print(n, clean(O[n]["at_past"]), clean(O[n]["at_typical"])); print("  sized for 25%", clean(O[n]["size25"]))
for z in O["MINT"]["sizes"]: print(clean(z))
s = 1.737; T = json.load(open(HERE + "/teams/quant/results/theory.json"))["mint_days_in_blocks"]["sharpe_needed_for_25pct"]; O["streams_needed"] = {k: {str(q): max(0, (v["typical (1 in 2 do better)"] ** 2 - s ** 2)) / q ** 2 for q in (.3, .5, .8)} for k, v in T.items()}; print(clean(O["streams_needed"]))
json.dump(clean(O), open(HERE + "/out/frontier.json", "w"), indent=1)
