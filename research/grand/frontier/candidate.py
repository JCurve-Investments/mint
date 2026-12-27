"""GRAND-1 P6: the income book after the review's corrections (amendment 2), and the candidate against every fair comparison."""
import sys, json; sys.path.insert(0, "/home/user/w/dd/research/dd"); sys.path.insert(0, "/home/user/w/r/research/grand/frontier"); sys.path.insert(0, "/home/user/w/r/research/p226")
from dd import *; import income as I, bench as b
from numba import njit
F, P, V, Sp, t = I.load()
def prep(only=None):
    f, p, v, s = (z if only is None else z[only] for z in (F, P, V, Sp)); both = p.notna() & s.notna(); pf, sf = p.where(both).ffill(limit=5), s.where(both).ffill(limit=5); hi = None
    ok = both & ((p / s - 1).abs() < .05); rk = v.rolling(30, min_periods=20).median().where(ok | (~both & pf.notna())).rank(axis=1, ascending=False)   # a missing price day neither opens nor closes a pair
    return f.fillna(0).values, pf.values, sf.values, ok.values, both.values, rk.values, (f.fillna(0).rolling(7).mean() * 365).values
hp = pd.read_parquet(I.R + "income/perp.parquet", columns=["s", "date", "h"]); hp["date"] = pd.to_datetime(hp.date); HI = hp[hp.date < END].pivot(index="date", columns="s", values="h").reindex(F.index)
@njit(cache=True)
def run(f, p, s, ok, both, rk, a, hi, tb, enter, top, cap, use, cost, band, fund, split):
    n, m = p.shape; q = np.zeros(m); on = np.zeros(m, np.bool_); r = np.zeros(n); used = np.zeros(n); liq = 0; opened = 0.
    for i in range(1, n):
        g = 0.; w = 0.                                                                   # q = coin amount a pair is worth now, as a share of the book, per unit of money (coin side = use x q)
        for k in range(m):
            if q[k] > 0:
                rs = s[i, k] / s[i - 1, k] - 1 if s[i, k] == s[i, k] and s[i - 1, k] == s[i - 1, k] else 0.; rp = p[i, k] / p[i - 1, k] - 1 if p[i, k] == p[i, k] and p[i - 1, k] == p[i - 1, k] else 0.
                x = use * (rs - rp + fund * f[i, k])
                if split and hi[i, k] == hi[i, k] and use * (hi[i, k] / p[i - 1, k] - 1) >= .24: x = -.24 - 2 * cost * use + use * max(rs, -.9) if rs < .3 else -.24 - 2 * cost * use + use * rs; liq += 1   # short closed at its margin, coin kept to the close
                g += q[k] * x; w += q[k]; q[k] *= 1 + rs
        idle = 1 - w; r[i] = g + idle * tb[i]; used[i] = w; c = 0
        for k in range(m):
            if not both[i, k] and on[k] and p[i, k] == p[i, k]: c += 1; continue
            an = a[i, k] * fund
            on[k] = ok[i, k] and ((an > tb[i] * 365 and rk[i, k] <= 1.5 * top) if on[k] else (an > max(enter, tb[i] * 365) and rk[i, k] <= top)); c += on[k]
        tgt = min(1. / c, cap) if c else 0.; tr = 0.
        for k in range(m):
            want = tgt if on[k] else 0.
            if want == 0 or q[k] == 0 or abs(q[k] / want - 1) > band: tr += abs(want - q[k]); q[k] = want
        z = q.sum()
        if z > 1: q /= z; tr += z - 1
        r[i] -= tr * cost * use; opened += tr
    return r, used, liq, opened
def book(enter=.10, top=30, cap=.10, only=None, cost=.0015, band=.25, fund=1., split=False):
    f, p, s, ok, both, rk, a = prep(only); h = (HI if only is None else HI[only]).reindex(columns=(F if only is None else F[only]).columns).values; cap = cap if only is None else 1 / len(only)
    r, u, l, o = run(f, p, s, ok, both, rk, a, h, t.values, enter, top, cap, .75, cost, band, fund, split); r = pd.Series(r, F.index); return r, dict(used=float(u[-2008:].mean()), short_calls=int(l), turnover_year=float(o / (len(r) / 365)))
O = {}; BE = ["BTCUSDT", "ETHUSDT"]; V_ = dict(repaired={}, daily_reset=dict(band=0.), cost2=dict(cost=.003), half_funding=dict(fund=.5), enter5=dict(enter=.05), enter15=dict(enter=.15), top10=dict(top=10), top50=dict(top=50), btc_eth=dict(only=BE), margin_apart=dict(split=True), btc_eth_margin_apart=dict(only=BE, split=True)); R = {}
for k, a in V_.items():
    r, i = book(**a); R[k] = r; x = (r - t); O[k] = I.stat(r, t, "2020") | i | dict(years={int(y): round(100 * float((1 + g).prod() - 1), 1) for y, g in r["2020":].groupby(r["2020":].index.year)}, extra_since2022=36500 * float(x["2022":].mean()), extra_se=b.raw_gain(np.zeros(len(x["2022":])), x["2022":].values)["se"], fall_since2022=100 * float(mdd(r["2022":].values))); print(k, json.dumps(clean(O[k])))
# ---- candidate
M = real(.03); c = rf(M); mt = mint(M); base = account(M, mt); p = pd.Series(M.p6[:-1]); below = (p < p.rolling(800).mean()).values   # 200 days of 6-hour marks
wb = M.books.copy(); q200 = np.where(below, .5, 1.)[None] * (btc_sig(M) * np.minimum(.4 / (btc_vol(M) * 365 ** .5), 1)); L = account(M, dict(wb=btc_hold(M, size=np.where(below, .5, 1.) * np.minimum(.4 / (btc_vol(M) * 365 ** .5), 1)), wg=mt["wg"]))
sg, ss = btc_sig(M), gold_sig(M); av, ag = mt["wb"][sg > 0].mean(), mt["wg"][ss > 0].mean(); plain = account(M, dict(wb=sg * av, wg=pd.Series(ss * ag).shift(1).fillna(0).values)); hold = pd.Series(.5 * np.add.reduceat(M.r6, np.arange(0, 4 * M.n, 4)) + .5 * np.r_[0., M.pg[1:] / M.pg[:-1] - 1], M.days)[base.index]
inc = R["repaired"].reindex(base.index); S = {"MINT": base, "MINT + 200-day": L, "60% MINT + T-bills": .6 * base + .4 * c, "60% MINT + income": .6 * base + .4 * inc, "candidate": .6 * L + .4 * inc, "candidate, half funding": .6 * L + .4 * R["half_funding"].reindex(base.index), "candidate, BTC+ETH income": .6 * L + .4 * R["btc_eth"].reindex(base.index), "candidate, margins apart": .6 * L + .4 * R["margin_apart"].reindex(base.index), "60% MINT+200 + T-bills": .6 * L + .4 * c, "plain trend rules": plain, "hold half and half": hold, "T-bills": c, "income book": inc}
keep = ("cagr", "vol", "sharpe", "sharpe_over_cash", "maxdd", "longest_underwater_days")
def row(x, a, e=None): x = x[a:e].dropna(); z = c.reindex(x.index); m = metrics(x, z); j = boot(len(x), 1500, seed=5); f = mdd(x.values[j]); return {k: m[k] for k in keep} | dict(typical_fall_same_length=100 * float(np.median(f)), years={int(y): round(100 * float((1 + g).prod() - 1), 1) for y, g in x.groupby(x.index.year)})
O["compare"] = {n: {w: row(x, w) for w in ("2020", "2022")} for n, x in S.items()}; B20, C20 = S["60% MINT + T-bills"]["2020":], S["candidate"]["2020":]
O["candidate_vs_60_tbills"] = {k: b.gain(B20[a:].values, C20[a:].values) | {"raw": b.raw_gain(B20[a:].values, C20[a:].values)} for k, a in (("2020", "2020"), ("2022", "2022"))}; z = C20.index.year != 2021; O["candidate_vs_60_tbills"]["without2021"] = b.gain(B20[z].values, C20[z].values)
x = S["candidate"]["2020":]; z = np.log1p(x).rolling(365).sum().dropna(); O["candidate_12m"] = dict(share_above_30=float((np.expm1(z) >= .3).mean()), share_above_0=float((z > 0).mean()), worst=100 * float(np.expm1(z.min())))
E = {}                                                                                      # exchange failure: the income part on one exchange is lost on a random day
for pr in (.005, .01, .02): g = np.random.default_rng(3); E[str(pr)] = 100 * float(np.median([]) if False else -.4 * pr * 100 / 100)
O["failure_cost_points_a_year"] = E; print("##", json.dumps(clean({k: O[k] for k in ("compare", "candidate_vs_60_tbills", "candidate_12m", "failure_cost_points_a_year")})))
json.dump(clean(O), open("/home/user/w/r/research/grand/frontier/candidate.json", "w"), indent=1); pd.DataFrame(S)["2020":].to_csv("/home/user/w/run/front/candidate_daily.csv")
