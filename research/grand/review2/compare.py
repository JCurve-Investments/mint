"""Second step: open the other side's daily series, find where and why it differs."""
import sys, json; sys.path.insert(0, "/home/user/w/r/research/grand/review2"); from engine import *; import engine as E
T = pd.read_csv("/home/user/w/run/front/candidate_daily.csv", index_col=0, parse_dates=True); assert T.index.max() < END; F0 = pd.read_csv("/home/user/w/run/review2/first.csv", index_col=0, parse_dates=True); tb = tbill(); O = {}
O["theirs"] = {k: line(T[k]) for k in ("MINT", "MINT + 200-day", "60% MINT + T-bills", "candidate", "income book", "60% MINT+200 + T-bills", "candidate, margins apart", "60% MINT + income", "candidate, half funding", "candidate, BTC+ETH income")}
pd.set_option("display.width", 220)
for a, b in (("mint", "MINT"), ("mint200", "MINT + 200-day"), ("income", "income book"), ("cand", "candidate")):
    d = (F0[a] - T[b]) * 100; O["diff_" + a] = dict(corr=float(F0[a].corr(T[b])), abs_mean=float(d.abs().mean()), by_year={int(y): float(v) for y, v in d.groupby(d.index.year).sum().items()}, biggest={str(k.date()): float(v) for k, v in d.reindex(d.abs().nlargest(12).index).items()}); print(a, json.dumps(O["diff_" + a], default=lambda x: round(x, 3)))
# switches, one at a time and then together
t0 = T["T-bills"]; print("their bill minus mine, points a year", (t0 - tb["2020":]).mean() * 36500); O["bill_gap"] = float((t0 - tb["2020":]).mean() * 36500)
W0 = btc_hold(); g1, g2 = gold_hold(), gold_hold(rule="decided")
def cmp(n, r, ref): r = r["2020":]; l = line(r); O["sw_" + n] = l | dict(corr=float(r.corr(T[ref]))); print(f"{n:42s} {l['ret']:.2f} {l['fall']:.2f} | {l['ret22']:.2f} {l['fall22']:.2f} corr {r.corr(T[ref]):.5f} sumdiff {((r-T[ref]).sum()*100):.2f}")
cmp("mint first", mint(W0, g1), "MINT"); cmp("mint gold brake on decided size", mint(W0, g2), "MINT"); cmp("mint pair=.75-w", mint(W0, g1, pair="net"), "MINT"); cmp("mint both", mint(W0, g2, pair="net"), "MINT")
def ma_books(immediate, marks):  # 200-day average of all 6-hour marks instead of the book's own daily price; band only
    p = btc().values; b6 = p < pd.Series(p).rolling(800).mean().values; W = np.zeros((4, len(p)))
    for h in range(4):
        q = p[h::4]; x = np.full(len(p), np.nan); vol = ew(np.r_[np.nan, q[1:] / q[:-1] - 1]) * 365 ** .5; bl = b6[h::4] if marks else q < pd.Series(q).rolling(200).mean().values; hh = 0.; i = pk = 1.; o = []; l0 = False
        for t in range(len(q)):
            if t: i *= 1 + hh * (q[t] / q[t - 1] - 1); pk = max(pk, i)
            w = 0.
            if t >= 30 and q[t] > q[t - 30]: w = min(min(.4 / vol[t], 1) * (.5 if bl[t] else 1) * (.5 if i < .85 * pk else 1), .85)
            if (w == 0 and hh > 0) or abs(w - hh) > .2 or (immediate and bl[t] != l0): hh = w
            l0 = bl[t]; o.append(hh)
        x[h::4] = o; W[h] = pd.Series(x).ffill().fillna(0)
    return W
for im in (True, False):
    for mk in (False, True): cmp(f"200: at once={im} 6h-average={mk}", mint(ma_books(im, mk), g1), "MINT + 200-day")
cmp("200: as theirs", mint(ma_books(False, True), g2, pair="net"), "MINT + 200-day")
json.dump(O, open("/home/user/w/run/review2/compare.json", "w"), default=float)
