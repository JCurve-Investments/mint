import sys; sys.path.insert(0, "/home/user/mint/research/refine/review/c/code")
from ledger import *
o = {}; M, m, R = go(.03); r = ret(R)
_, _, Z = go(.03, X=.375); z = ret(Z); o["safe_minus_all_coins_at_exchange"] = {s: gain(r, z, s) for s in ("2015-10-01", "2020-01-01", "2022-01-01")}
_, _, Z2 = go(.03, X=.375, ffee=0.); o["same_no_fund_fee_anywhere"] = gain(r, ret(Z2), "2020-01-01")
wb = np.asarray(m["wb"])[::4]; short = np.clip(.375 - .5 * wb, 0, None)[M.days >= "2020-01-01"]; o["record_one_company"] = dict(avg=50., with25_avg=50 + 25 * short.mean(), with25_max=50 + 25 * short.max())
x = R["2020":"2025-06-30"]; o["one_exchange_all_coins_worst"] = 100 * float(((Z.cx + Z.D) / Z.E + .25 * (-Z.q).clip(lower=0) / Z.E)["2020":].max())
for v in ("coinbase",):
    H = {}
    for h in range(24): _, _, Q = go(.03, venue=v, hour=h); y = Q["2015-10-01":]; H[h] = [int(y.closed.iloc[-1] - y.closed.iloc[0]), round(y.cover.min(), 3)]
    o["hours_" + v] = H
D = go(.03, hour=3)[2]; k = D.closed.diff(); o["closed_days_hour3"] = [str(t)[:10] for t in k[k > 0].index]; D = go(.03, hour=5)[2]; k = D.closed.diff(); o["closed_days_hour5"] = [str(t)[:10] for t in k[k > 0].index]
save("step1b", o)
