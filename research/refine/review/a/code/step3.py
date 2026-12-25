"""Step 3 a, c: what AP would really gain, and what breaks it. Same bets always."""
import sys; sys.path.insert(0, "/home/user/mint/research/refine/review/a/code")
from ledger import *
O = {}; M = dd.real(); MA = dd.real("actual"); c = dd.mint(M); b = dd.account(M, c); q = lambda B, s: float(B[W[s][0]:W[s][1]].values.sum(1).mean() * 36500)
d = dd.account(M, c, parts=True); rc = d[["btc_cost", "funding", "gold_cost", "gold_cash", "resets"]]
def g(**k): return refined(M, c, **k)
def sm(x, y): return {w: [v["gain"], v["err"]] for w, v in pair(x, y).items()}
# a. sure part (costs, fees, interest, funding) against price luck of the zone
for n, k in (("collateral", {}), ("own custody", OWN)): r, _, B = g(**k); O[f"a sure part | {n}"] = {s: q(B, s) - q(rc, s) for s in W}; O[f"a total | {n}"] = sm(r, b)
base = dict(dead=.125, ter=.004, nband=0.); r0, _, B0 = g(**base); O["a original instructions at true cost against record"] = sm(r0, b); O["a sure"] = {s: q(B0, s) - q(rc, s) for s in W}
for f, fee in (("coin .10", .001), ("coin .40", .004), ("coin .80", .008)):
    r0, _, B0 = g(**base, coinfee=fee)
    for n, k in (("zone", dict(dead=.125, ter=.004)), ("zone + GLDM", dict(dead=.125)), ("zone + GLDM + collateral", {})): r, _, B = g(**k, coinfee=fee); O[f"a AP against original at true cost, {f} | {n}"] = dict(total=sm(r, r0), sure={s: q(B, s) - q(B0, s) for s in W})
# c. breaking it, gain against the RECORD
def T(name, **k):
    r = g(**k)[0]; O["c " + name] = sm(r, b)
T("coin fee .40", coinfee=.004); T("coin fee .80", coinfee=.008); T("coin fee 1.20 (Coinbase intro)", coinfee=.012); T("no interest on the freed cash", dead=.125); T("no interest on any cash", earn=0.)
T("own custody, coin .40", coinfee=.004, **OWN); T("own custody, coin .80", coinfee=.008, **OWN); T("own custody, no interest at all", earn=0., **OWN); T("slippage on every trade, coin .40", coinfee=.004, slip_all=True); T("slippage on every trade, coin .40, own custody", coinfee=.004, slip_all=True, **OWN); T("slippage on every trade, coin .80, own custody", coinfee=.008, slip_all=True, **OWN); T("Kraken now: coin .80, slippage on every trade, collateral", coinfee=.008, slip_all=True); T("token gold .40 a side, no fund", goldfee=.004, ter=0.); T("gold .25 a side", goldfee=.0025); T("GLD kept", ter=.004); T("all bad: coin .80, own custody, no interest, slippage on all", coinfee=.008, slip_all=True, earn=0., **OWN); T("band 0", band=0.); T("band 0, coin .80", band=0., coinfee=.008)
T("Coinbase intro 1.20, own custody, slippage on all", coinfee=.012, slip_all=True, **OWN)
# funding: the pair against no pair (contracts for the trend, T-bills behind), growth a year; one-year shocks in 2023
for f in (.05, .03, .0, -.05, -.12):
    r, _, _ = refined(dd.real(f), c); nb, _, _ = refined(dd.real(f), c, pair=0.); o = {}
    # trend in plain coins: no funding, but the coins use up cash, so the T-bill rate is charged on them (a first version forgot this)
    Z = dd.real(0.); Z.fund = np.maximum(Z.ir, 0) * 365; coins, _, _ = refined(Z, c, pair=0., perpfee=.001, dead=0.)
    for y in ("2023", "2024"): o[y] = dict(record=growth(dd.account(dd.real(f), c)[y]), refined=growth(r[y]), contracts_no_pair=growth(nb[y]), coins_no_pair=growth(coins[y]))
    O[f"c funding {f:+.0%} all year"] = o
# real funding against T-bills, by year; needed information, no trading rule
fu = pd.Series(MA.fund, MA.days); O["funding by year, % a year"] = {str(y): 100 * float(v) for y, v in fu["2020":].groupby(fu["2020":].index.year).mean().items()}
for w, (s, e) in W.items():
    r = refined(MA, c)[0][s:e]; Z = dd.real(0.); Z.fund = np.maximum(Z.ir, 0) * 365; coins = refined(Z, c, pair=0., perpfee=.001, dead=0.)[0][s:e]; O[f"real funding, refined less coins + T-bills {w}"] = 36500 * float((r - coins).mean()), se((r - coins).values)
# planning cases since 2022 and 2020 against the original instructions run at the same venue, true costs
for n, fee in (("Binance-type .10", .001), ("Kraken old .40", .004), ("Kraken/Coinbase entry .80", .008)):
    for sa_ in (False, True):
        x = refined(M, c, dead=.125, ter=.004, nband=0., coinfee=fee, slip_all=sa_)[0]
        for v, k in (("collateral", {}), ("own custody", OWN)): y = refined(M, c, coinfee=fee, slip_all=sa_, **k)[0]; O[f"plan | {n} | slippage on all {sa_} | {v}"] = dict(against_record=sm(y, b), against_true_cost=sm(y, x), growth=growth(y["2020":"2025-06-26"]))
# coin fee at which the refined account equals the record
for v, k in (("collateral", {}), ("own custody", OWN)):
    for sa_ in (False, True):
        O[f"break-even coin fee % | {v} | slippage on all {sa_}"] = {w: float(np.interp(0, [pair(refined(M, c, coinfee=x, slip_all=sa_, **k)[0], b)[w]["gain"] for x in (.02, .012, .008, .004, .001)], [2, 1.2, .8, .4, .1])) for w in W}
save("step3", O)
for k, v in O.items(): print(k, rnd(v))
