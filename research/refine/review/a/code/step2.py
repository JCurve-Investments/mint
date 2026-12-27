"""Step 2: where the gap comes from; step 3a: what is a real saving."""
import sys; sys.path[:0] = ["/home/user/mint/research/refine/review/a/code", "/home/user/mint/research/refine/cost"]
from ledger import *; import costlib as K
O = {}; M = dd.real(); MA = dd.real("actual"); c = dd.mint(M); b = dd.account(M, c); A = dd.account(MA, c)
for f, m, base in (("3%", M, b), ("real", MA, A)):
    # their program, my ruler, one setting changed at a time
    B = K.VARIANTS["best"]
    for n, v in (("their best", B), ("their best, coins reset at 2% instead of 3.75%", B | dict(pair_band=.02)), ("their best, gold slippage .02 x volatility", B | dict(gold_vol_slip=.02)), ("their own custody", K.VARIANTS["best_outside"])): O[f"{f} | {n}"] = pair(K.ledger(m, c["wb"], c["wg"], v).total, base)
    O[f"{f} | their best against their own recorded"] = pair(K.ledger(m, c["wb"], c["wg"], B).total, K.ledger(m, c["wb"], c["wg"], "recorded").total)
    O[f"{f} | their best against their own recorded, double cost"] = pair(K.ledger(m, c["wb"], c["wg"], B | dict(mult=2.)).total, K.ledger(m, c["wb"], c["wg"], "recorded", ).total if 0 else K.ledger(m, c["wb"], c["wg"], dict(mult=2.)).total)
    # step 3a: ladder from what the ORIGINAL instructions would truly have cost: daily resets of net position and gold, coins kept in a 2% zone, GLD, idle quarter
    real0 = dict(dead=.125, ter=.004)
    def go(**k): return refined(m, c, **k)
    r0, _, B0 = go(**real0, band=0.); r1 = go(**real0)[0]; r2 = go(dead=.125)[0]; r3, _, B3 = go()
    O[f"{f} | original instructions at true costs, against the record"] = pair(r0, base); O[f"{f} | AP 1: 2% zone"] = pair(r1, r0); O[f"{f} | AP 2: GLD to GLDM"] = pair(r2, r1); O[f"{f} | AP 3: coins as collateral"] = pair(r3, r2); O[f"{f} | AP all three"] = pair(r3, r0)
    d = (B3 - B0)["2020":"2025-06-26"].mean() * 36500; O[f"{f} | sure part of AP all three (costs, fees, interest, funding), 2020"] = d.to_dict() | dict(sum=float(d.sum()))
# GROWTH and CORE of alloc section 4
g = pd.read_csv(dd.RAW + "/rest/y_GLD.csv", index_col=0, parse_dates=True); g = g[g.index < CUT]; print(g.tail(2)); col = [x for x in g.columns if x.lower() in ("adj", "adjclose", "c", "close")][0]; s = g[col].dropna().astype(float); s.index = s.index.normalize()
s = s * np.exp(.004 / 365 * (s.index - s.index[0]).days.values); G = dd.real(); G.pg = s.reindex(G.days, method="ffill").values; G.dec = np.asarray(G.days.isin(s.index)); G.name = "gld"
c2 = mint200(G); dl = pd.read_csv("/home/user/mint/research/grand3/portfolio/out/daily.csv", index_col=0, parse_dates=True); dl = dl[dl.index < CUT]; kc = dl["crash orders cautious"]
mine = refined(G, c2)[0]; rec = dd.account(G, c2)
P = pd.read_csv("/home/user/mint/research/refine/alloc/out/candidates_daily.csv", index_col=0, parse_dates=True); ix = P.index
full = lambda x: dict(growth=growth(x), fall=fall(x))
O["GROWTH mine: .9 of 200-day on GLD + crash orders, refined"] = full((.9 * mine).reindex(ix) + kc.reindex(ix)); O["same, recorded costs"] = full((.9 * rec).reindex(ix) + kc.reindex(ix))
O["same, refined, GC gold"] = full((.9 * refined(M, mint200(M))[0]).reindex(ix) + kc.reindex(ix)); O["crash orders alone, points"] = 36500 * float(kc.reindex(ix).mean())
O["alloc files"] = {k: full(P[k].values) for k in P}
# CORE: coin trend in a fund (no pair), same bets; only the saving is rebuilt
def core(goldfee, ter, band, gsl): r = refined(G, c2, pair=0., coinfee=0., goldfee=goldfee, ter=ter, band=band, gslip=gsl)[0]; return r
x, y = core(.0005, .001, .02, False), core(.0032, .004, 0., True); O["CORE saving, .6 of a book without a pair"] = {w: .6 * v["gain"] for w, v in pair(x, y).items()}
O["CORE saving, alloc file"] = {w: 36500 * float((P["CORE refined"] - P["CORE original"])[s_:e_].mean()) for w, (s_, e_) in W.items()}; O["GROWTH saving, alloc file"] = {w: 36500 * float((P["GROWTH refined"] - P["GROWTH original"])[s_:e_].mean()) for w, (s_, e_) in W.items()}; O["GROWTH saving, mine"] = {w: 36500 * .9 * float((mine - rec)[s_:e_].mean()) for w, (s_, e_) in W.items()}
save("step2", O)
for k, v in O.items(): print(k, rnd(v))
