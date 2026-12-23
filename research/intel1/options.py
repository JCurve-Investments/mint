"""INTEL-1 part 5, the one clone family: selling one-day options with bought protection. usage: options.py choose | exam | worlds"""
from perfect import *
from lib import biv
from scipy.stats import norm as Nm
def bs(F_, K_s, T, v, cp): s = v * np.sqrt(T); d = np.log(F_ / K_s) / s + s / 2; w = 1. if cp == "C" else -1.; return w * (F_ * Nm.cdf(w * d) - K_s * Nm.cdf(w * (d - s)))
def table(A):
    """One row a day: midnight price, settlement, and for each strike the price at midnight (last trade of the past 6 hours, moved to the midnight price at its own implied volatility)."""
    f = f"{RAW}/i1/optday_{A}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    m = pd.read_parquet(f"{RAW}/v2/m1_{A}.parquet", columns=["t", "c"]); lo = int(m.t.iloc[0]); px = np.full(int(m.t.iloc[-1]) - lo + 1, np.nan); px[m.t.values - lo] = m.c.values; R = []
    for g in ("2020-06-01", "2023-01-01"):
        for n, t, tr in json.load(open(f"{RAW}/i1/opt_{A}_{g}.json")):
            if not tr or tr == "failed": continue
            _, e, k, cp = n.split("-"); t0 = t // 60000 - lo; q = [x for x in tr if t - 7 * 3600000 <= x[0] <= t - 3600000]
            if q: x = q[-1]; h = x[0] // 60000 + 59 - lo; R.append((pd.Timestamp(t, unit="ms"), cp, float(k), px[t0], px[h], np.nanmean(px[t0 + 32 * 60 - 30:t0 + 32 * 60]), x[1], (32 * 60 + t0 - h) / 525600, sum(a[2] for a in q)))
    d = pd.DataFrame(R, columns="d cp k S Sx Z px T0 vol".split()).dropna(); cp = d.cp.values; d["v"] = biv((d.px * d.Sx).values, d.Sx.values, d.k.values, d["T0"].values, cp); d = d.dropna().reset_index(drop=True); w = np.where(d.cp == "C", 1., -1.); s_ = d.v * np.sqrt(32 / 8760); q = np.log(d.S / d.k) / s_ + s_ / 2; d["p"] = w * (Nm.cdf(w * q) - d.k / d.S * Nm.cdf(w * (q - s_))); d.to_pickle(f); return d
def leg(p): return np.maximum(.00025, .045 * p) + np.minimum(.0003, .125 * p)       # half the live bid-ask gap (seen 23 Dec 2026) plus the fee
def days(A, wing):
    """Result per day of selling one at-the-money straddle and buying protection `wing` away (0 = none), as a share of the coin's price."""
    O = []
    for d, g in table(A).groupby("d"):
        S, Z = g.S.iloc[0], g.Z.iloc[0]; c, p = (g[g.cp == x].set_index("k") for x in "CP"); ks = c.index.intersection(p.index)
        if not len(ks) or Z != Z: continue
        k = min(ks, key=lambda q: abs(q / S - 1))
        if abs(k / S - 1) > .025: continue
        pc, pp = c.p[k], p.p[k]; pay = lambda q, w: max((Z - q) if w == "C" else (q - Z), 0) / S; r = pc + pp - leg(pc) - leg(pp) - pay(k, "C") - pay(k, "P"); prem = pc + pp; ok = True; mx = np.nan
        fee = leg(pc) + leg(pp)
        if wing:
            cu, pl = [q for q in c.index if q > k * (1 + wing / 2)], [q for q in p.index if q < k * (1 - wing / 2)]
            if not cu or not pl: continue
            u, l = min(cu, key=lambda q: abs(q / S - 1 - wing)), min(pl, key=lambda q: abs(1 - q / S - wing)); r += pay(u, "C") + pay(l, "P") - c.p[u] - p.p[l] - leg(c.p[u]) - leg(p.p[l]); prem -= c.p[u] + p.p[l]; fee += leg(c.p[u]) + leg(p.p[l]); mx = max(u - k, k - l) / S - prem
        O.append((d, r, pc + pp, (c.v[k] + p.v[k]) / 2, abs(Z / S - 1), mx, fee))
    return pd.DataFrame(O, columns="d r prem iv move max_loss fee".split()).set_index("d")
def fore(A):
    """Forecast of the next 32 hours' volatility from past prices alone (yearly refits)."""
    m = pd.read_parquet(f"{RAW}/v2/m1_{A}.parquet", columns=["t", "c"]); c = pd.Series(m.c.values, pd.to_datetime(m.t.values.astype("int64") * 60, unit="s")); r = np.log(c[::5]).diff(); v = (r ** 2).resample("h", closed="right", label="right").sum(); H_ = pd.DataFrame({n: v.rolling(n).mean() for n in (6, 24, 120, 480)}); H_["y"] = v.rolling(32).mean().shift(-32); H_ = np.log(H_[H_.index.hour == 0] + 1e-9); o = pd.Series(np.nan, H_.index)
    for y in range(2020, 2026):
        cut = pd.Timestamp("2020-06-01") if y == 2020 else pd.Timestamp(f"{y}-01-01"); tr = H_[H_.index < cut - 2 * D].dropna(); te = H_[(H_.index >= cut) & (H_.index.year == y)].iloc[:, :4].dropna(); X = np.c_[np.ones(len(tr)), tr.iloc[:, :4]]; b = np.linalg.lstsq(X, tr.y, rcond=None)[0]; o[te.index] = np.exp((np.c_[np.ones(len(te)), te] @ b) / 2 + (tr.y - X @ b).var() / 8)
    return o * (24 * 365) ** .5
CL = [(w, f, e) for w in (0, .06, .10) for f in (0., 1., 1.2) for e in ("every day", "weekdays")]
def rule(A, w, f, e, cache={}):
    if (A, w) not in cache: cache[A, w] = days(A, w)
    if A not in cache: cache[A] = fore(A)
    x = cache[A, w].copy(); q = cache[A].reindex(x.index); x["take"] = (x.iv / q > f) & (True if e == "every day" else x.index.dayofweek < 5); return x
def summ(x, a, b):
    x = x[a:b]; r = (x.r * x["take"]).reindex(pd.date_range(x.index[0], x.index[-1])).fillna(0); return r, dict(days=len(x), trades=int(x["take"].sum()), per_year_pct_of_notional=36500 * r.mean(), sharpe=sh(r, 365), worst_day=100 * r.min(), before_costs=36500 / len(r) * float(((x.r + x.fee) * x["take"]).sum()), at_half_costs=36500 / len(r) * float(((x.r + x.fee / 2) * x["take"]).sum()), cost_a_trade_pct=100 * float(x.fee[x["take"]].mean()), by_year={y: round(36500 * float(g.mean()), 1) for y, g in r.groupby(r.index.year)})
def choose():
    O = {}
    for q in CL: _, O[str(q)] = summ(rule("BTC", *q), "2020-06-01", "2022-12-31")
    b = max(CL[6:], key=lambda q: O[str(q)]["sharpe"]); O["finalist"] = b; json.dump(b, open(f"{I_}/options_finalist.json", "w")); save("options_practice", O)
def exam():
    q = json.load(open(f"{I_}/options_finalist.json")); O = dict(finalist=q)
    for n, A, a, b in (("P1 Ethereum", "ETH", "2020-06-01", "2025-06-28"), ("P2 Bitcoin", "BTC", "2023-01-01", "2025-06-28")):
        r, s = summ(rule(A, *q), a, b); O[n] = dict(s, test=test(r, 365), every_day_no_filter=summ(rule(A, q[0], 0., "every day"), a, b)[1]); base = pd.Series(Bench("btc").b, Bench("btc").c.index).reindex(r.index).fillna(0); O[n]["link_with_trend_book"] = float(np.corrcoef(base, r)[0, 1])
        x = base + r * .5 * base.std() / r.std(); O[n]["gain_when_added_at_half_risk"] = 36500 * float((x * base.std() / x.std() - base).mean())
    save("options_exam", O)
def worlds():
    """Resampled two-week blocks of real Bitcoin practice days: as they were; with option prices made fair; with fair prices and three times the worst days; the rule's yearly result and how often it would pass."""
    q = json.load(open(f"{I_}/options_finalist.json")); x = rule("BTC", *q)[:"2022-12-31"]; r = (x.r * x["take"]).values; fair = np.where(x["take"], r - r[x["take"]].mean() + -.0012, 0); g = np.random.default_rng(950001); O = {}; n = len(r)
    for nm, v in (("as it was", r), ("fair prices, only costs", fair), ("fair prices, three times the crashes", fair)):
        p = np.ones(n)
        if "three" in nm: p[np.argsort(v)[:n // 100]] = 3.
        S, H_ = [], []
        for _ in range(1000): i = (g.choice(n - 14, 26 * 2, p=p[:n - 14] / p[:n - 14].sum())[:, None] + np.arange(14)).ravel(); y = v[i]; S.append(36500 * y.mean()); H_.append(y.mean() / y.std() * len(y) ** .5 > 1.645)
        O[nm] = dict(per_year=np.mean(S), spread=np.std(S), accepted=np.mean(H_))
    save("options_worlds", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
