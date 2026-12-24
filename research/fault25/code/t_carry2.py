"""Test 11, last step: funding income on 30 coins inside MINT with no borrowing. x of the account is moved from all of MINT into the income book; MINT thinned with T-bills to the same swing is the rival."""
from t_carry import *
M = b.mint()["best"]; M = M[M.index.isin(Cx.index)]; tbd = tb.reindex(M.index); O = {}
def mixin(x, book): return (1 - x) * M + x * (book.reindex(M.index).fillna(0) + tbd)
def rival(m): k = float((m - 0).std() / M.std()); return k * M + (1 - k) * tbd, k
for nm, bk_ in (("normal costs", Cx), ("doubled costs", carry(full, 2.)), ("half the funding", None)):
    if bk_ is None:
        f0 = f.copy(); f *= .5; bk_ = carry(full); f *= 2.
    for x in (.1, .2, .3):
        m = mixin(x, bk_); q, k = rival(m); d = m - q; e = float(b._sums([d.values], 91, 4000, 5)[0].std()) * 36500; by = {int(y): round(100 * float(z.sum()), 2) for y, z in d.groupby(d.index.year)}
        O[f"{nm}, {x:.0%} moved"] = dict(gain_at_equal_risk=round(36500 * float(d.mean()), 3), se=round(e, 3), raw_change=round(36500 * float((m - M).mean()), 2), fall=round(100 * b.drawdown(m), 2), fall_rival=round(100 * b.drawdown(q), 2), fall_mint=round(100 * b.drawdown(M), 2), without_2021=round(36500 * float(d[d.index.year != 2021].mean()), 3), since_2022=round(36500 * float(d["2022":].mean()), 3), by_year=by)
save("carry_mint", O)
