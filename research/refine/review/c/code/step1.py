import sys; sys.path.insert(0, "/home/user/mint/research/refine/review/c/code")
from ledger import *
o = {}
for f in (.03, "actual"):
    M, m, R = go(f); r = ret(R); b = dd.account(M, m); c = dd.rf(M); q = {}
    for s in ("2015-10-01", "2020-01-01", "2022-01-01"):
        w = slice(s, "2025-06-26"); k = dd.metrics(r[w], c[w]); kb = dd.metrics(b[w], c[w]); q[s] = dict(growth=k["cagr"], fall=k["maxdd"], rec_growth=kb["cagr"], rec_fall=kb["maxdd"], gain=gain(r, b, s))
    o[str(f)] = q
M, m, R = go(.03)
for s in ("2015-10-01", "2020-01-01"):
    x = R[s:"2025-06-30"]; eqx = (x.cx + x.D) / x.E / 2; hd = eqx + .25 * (-x.q).clip(lower=0) / x.E / 2; o["fail_" + s] = dict(avg_equity=100 * eqx.mean(), worst_equity=100 * eqx.max(), avg_with25=100 * hd.mean(), worst_with25=100 * hd.max(), worst_day=str(hd.idxmax())[:10], keeper_avg=50 * (x.ck / x.E).mean(), keeper_max=50 * (x.ck / x.E).max(), gold_fund_max=50 * (x.g / x.E).max(), moves_a_year=(x.moves.iloc[-1] - x.moves.iloc[0]) / len(x) * 365, cost_a_year=100 * (x.cost.diff() / x.E).mean() * 365, both_at_exch_avg=100 * ((x.cx + x.D) / x.E).mean(), cash_avg=100 * (x.cash / x.E).mean(), cash_min=100 * (x.cash / x.E).min())
H = {}
for h in range(24):
    M, m, R = go(.03, hour=h); x = R["2015-10-01":]; H[h] = (int(x.closed.iloc[-1] - x.closed.iloc[0]), round(x.cover.min(), 3), str(x.cover.idxmin())[:10], round(x["2020":].cover.min(), 3))
o["hours"] = H; o["closings_total"] = sum(v[0] for v in H.values()); save("step1", o)
