"""The one gap over .15: gain at a dear coin fee. Their coin zone is 3.75% of the account (10% of the pair), the words given to me say 2%."""
import sys; sys.path[:0] = ["/home/user/mint/research/refine/review/a/code", "/home/user/mint/research/refine/cost"]
from ledger import *; import costlib as K
M = dd.real(); c = dd.mint(M); b = dd.account(M, c); O = {}; V = K.VARIANTS["best"]
for fee, ven in ((.001, "binance"), (.004, "kraken40"), (.008, "kraken80")):
    for z in (.02, .0375):
        for n, r in (("theirs", K.ledger(M, c["wb"], c["wg"], V | dict(venue=ven, pair_band=z)).total), ("mine", refined(M, c, coinfee=fee, band=z, nband=.02, gslip=False)[0]), ("mine, own custody, slippage on all", refined(M, c, coinfee=fee, band=z, nband=.02, slip_all=True, **OWN)[0])): O[f"coin fee {fee:.2%} | coin zone {z:.2%} | {n}"] = {w: [v["gain"], v["err"]] for w, v in pair(r, b).items()}
save("trace80", O)
for k, v in O.items(): print(k, rnd(v))
