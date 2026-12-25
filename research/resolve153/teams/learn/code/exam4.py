"""Daily rules: Q7-EXPERTS MI1-E-OTHERS MI1-E-DIST PLANNER-BTC ENGINE. Each version is a holding in units of risk, filled at the next close."""
from lib import *
sys.path.insert(0, "/home/user/mint/research/p226/teams/mind"); import run_b as RB
O = {}; NEW, COIN = daily("new"), daily("coin"); wk = lambda x: x.groupby(np.searchsorted(WED, x.index)).sum().reindex(range(len(WED))).values
def base(o, cols, start):
    L = np.log(o["P"][cols]).ffill(limit=5)[start:]; r = L.diff().where(o["P"][cols][start:].notna()).clip(-.8, .8); v = ((r ** 2).ewm(halflife=20, min_periods=60, ignore_na=True).mean() ** .5).clip(lower=.003); live = v.notna() & L.notna() & (r.abs().rolling(20, min_periods=10).median() > 0)
    if o["coin"]: live &= o["liq"][cols].reindex(L.index).fillna(False)
    return L, np.expm1(r.fillna(0)), v, live
def money(H, r, v, live, cost, cm=1., mk=None):
    """H: holding in risk units decided at the close of day t, earns from t+2 for shares (next close) and t+1 for coins (24-hour market)."""
    lag = 1 if len(r.index) and (r.index.dayofweek >= 5).any() else 2; w = (H * .10 / 365 ** .5 / v).clip(-1.5, 1.5).where(live).ffill(limit=5).fillna(0); w = w.where((w - w.shift(1)).abs() > 0, w); x = w.shift(lag).fillna(0) * r - w.diff().abs().shift(lag - 1).fillna(0) * cost.values * cm; ok = live.shift(lag, fill_value=False); n = ok.sum(axis=1); return (x.where(ok).sum(axis=1) / n.where(n >= 3))
def versions(tag, V_, r, v, live, cost, pairs):
    """pairs of (new, old): weekly sums compared."""
    o = {}
    for a, z in pairs:
        ok = V_[a].notna() & V_[z].notna() & live; q = {(k, cm): wk(money(V_[k].where(ok), r, v, ok, cost, cm)) for k in (a, z) for cm in (0., 1., 2.)}; c = compare(q[a, 1.], q[z, 1.]); c["gross"], c["doubled_costs"] = compare(q[a, 0.], q[z, 0.])["gain"], compare(q[a, 2.], q[z, 2.])["gain"]; y = WED.year; c["before_and_after_2015"] = [[round(u["gain"], 3), round(u["se"], 3)] for m in (y < 2015, y >= 2015) if np.isfinite(q[a, 1.][m]).sum() > 60 for u in [compare(np.where(m, q[a, 1.], np.nan), np.where(m, q[z, 1.], np.nan))]]; c["markets"] = int(ok.any().sum()); o[f"{a} minus {z}"] = c; print(f"  {tag}: {a} - {z} ({c['markets']})", sh(c), flush=True)
    return o
# ---------------------------------------------------------------- twelve speeds
SP = (5, 10, 20, 30, 40, 60, 90, 120, 180, 250, 375, 500)
def speeds(L, r, v, cost, share=1 / 250, mult=1.):
    P = np.stack([(L > L.shift(k)).astype(np.float32).where(L.shift(k).notna(), .5).values for k in SP], 2); T, n, K_ = P.shape; z = np.nan_to_num((r / v.shift(1)).values).clip(-5, 5); cz = np.nan_to_num((cost.values / v.shift(1)).values); w = np.full((n, K_), 1 / K_); F = np.zeros((T, n)); e = mult * (8 * np.log(12) / 1000) ** .5
    for t in range(T):
        if t > 3: a = P[t - 2] * z[t][:, None] - cz[t][:, None] * np.abs(P[t - 2] - P[t - 3]); w = w * np.exp(e * np.clip(a, -3, 3) / 6); w /= w.sum(1, keepdims=True); w = (1 - share) * w + share / K_
        F[t] = (w * P[t]).sum(1)
    d = lambda x: pd.DataFrame(x, L.index, L.columns).where(L.shift(500).notna()); return {"learned": d(F), "equal vote": d(P.mean(2)), **{f"{s} days": d(P[..., i]) for i, s in enumerate(SP) if s in (20, 60, 250)}}
for g, o, cols, st0 in (("all1", NEW, [m for m in NEW["P"] if not m.endswith("=F")], "1990-01-01"), ("miners", NEW, [m for m in NEW["P"] if NEW["g"][m] == "goldlike" and not m.endswith("=F")], "1990-01-01"), ("coins", COIN, list(COIN["P"].columns), "2017-08-01")):
    L, r, v, live = base(o, cols, st0); O["Q7 " + g] = versions("Q7 " + g, speeds(L, r, v, o["cost"][cols]), r, v, live, o["cost"][cols], [("learned", "250 days"), ("learned", "equal vote"), ("learned", "60 days"), ("learned", "20 days")])
# ---------------------------------------------------------------- expert mix of five rules against the 30-day rule
def five(L, r, v, cost, equal=False):
    P = np.exp(L); ma = lambda k: P.rolling(k, min_periods=k).mean(); E = np.stack([(L > L.shift(30)).values, (L > L.shift(91)).values, (ma(50) > ma(200)).values, np.ones(L.shape, bool), np.zeros(L.shape, bool)], 0).astype(float); T, n = L.shape; w = np.full((5, n), .2); eta = (8 * np.log(5) / 1000) ** .5; z = np.nan_to_num(r.values); vv = np.maximum(np.nan_to_num(v.shift(1).values, nan=1.), 1e-6); F = np.zeros((T, n))
    for t in range(T):
        F[t] = (w * E[:, t]).sum(0)
        if t >= 2 and not equal: g = (E[:, t - 1] * z[t] - cost.values * np.abs(E[:, t - 1] - E[:, t - 2])) / vv[t]; w = w * np.exp(eta * np.clip(g, -3, 3)); w /= w.sum(0); w = (1 - 1 / 250) * w + 1 / 250 / 5
    d = lambda x: pd.DataFrame(x, L.index, L.columns).where(L.shift(200).notna()); return {"mix": d(F), "30-day rule": d(E[0]), "50/200 rule": d(E[2]), "always in": d(E[3])}
for g, o, cols, st0 in (("coins", COIN, list(COIN["P"].columns), "2017-08-01"), ("all1", NEW, [m for m in NEW["P"] if not m.endswith("=F")], "1990-01-01")): L, r, v, live = base(o, cols, st0); O["OTHERS " + g] = versions("OTHERS " + g, five(L, r, v, o["cost"][cols]), r, v, live, o["cost"][cols], [("mix", "30-day rule"), ("mix", "always in")])
# ---------------------------------------------------------------- whole distribution and the planner, market by market
longest = COIN["P"].where(COIN["liq"]).notna().sum().nlargest(40).index.tolist(); miners = [m for m in NEW["P"] if NEW["g"][m] == "goldlike" and not m.endswith("=F")]
def per_market(o, cols, st0, kind):
    L, r, v, live = base(o, cols, st0); coin = o["coin"]; tgt, ppy = (.4, 365) if coin else (.12, 252); A, R_ = {}, {}
    for m in cols:
        l = L[m].dropna()
        if len(l) < (700 if coin else 1800): continue
        a = "btc" if coin else "gold"; rr = l.diff().fillna(0); vol = ((rr ** 2).ewm(halflife=20, min_periods=20).mean() ** .5).clip(lower=1e-4); sz = np.minimum(tgt / (vol * ppy ** .5), .85); on = (l > l.shift(30)) if coin else (np.exp(l).rolling(50).mean() > np.exp(l).rolling(200).mean())
        # both versions are turned into units of the same daily risk, so that money() can hold them
        u = lambda w: w * vol / (.10 / 365 ** .5)
        if kind == "dist": w = pd.Series(RB.edist(np.exp(l).values, a, o["cost"][m], tgt, ppy, 0 if coin else 1, fund=0., start=280 if coin else 1250), l.index)
        else:
            f0 = int(np.searchsorted(l.index, pd.Timestamp(f"{l.index[250].year + 1}-01-01"))); 
            if f0 >= len(l) - 60: continue
            pos = pd.Series(RB.plan(l.values, .0209, l.index.year, 0, first=f0, cost=o["cost"][m]), l.index); w = pos * sz
        A[m], R_[m] = u(w), u((sz * on)).where(w.notna())
    A, R_ = pd.DataFrame(A).reindex(L.index), pd.DataFrame(R_).reindex(L.index); c = list(A.columns); return versions(kind + (" coins" if coin else " miners"), {"idea": A, "plain rule": R_}, r[c], v[c], live[c], o["cost"][c], [("idea", "plain rule")])
O["DIST coins"] = per_market(COIN, longest, "2017-08-01", "dist"); O["PLANNER coins"] = per_market(COIN, longest, "2017-08-01", "plan"); O["DIST miners"] = per_market(NEW, miners, "1995-01-01", "dist")
# ---------------------------------------------------------------- eight streams in each of 15 countries
p = groups()["shares"]; X = {k: p["X"][..., i] for i, k in enumerate(CL)}; ev = lambda s: np.where(p["live"], s, np.nan); xs = lambda s: (lambda a: (a - np.nanmean(a, 1, keepdims=True)) / np.maximum(np.nanstd(a, 1, keepdims=True), 1e-6))(ev(s)); COMP = {}; W8 = {}
for u in np.unique(p["g"]):
    j = p["g"] == u; q = sub(p, j); y = lambda s: np.where(q["live"], s[:, j], np.nan); z = lambda s: (lambda a: (a - np.nanmean(a, 1, keepdims=True)) / np.maximum(np.nanstd(a, 1, keepdims=True), 1e-6))(y(s))
    S = [y((X["m12"] > 0) * 1.), y(np.sign(X["m3"])), z(-X["w1"]), z(-X["m1"]), z(X["m12"]), z(X["calm"]), y((X["m12"] > 0) & (X["w1"] < -1)) * 1., z(X["volume"])]; B8 = {cm: np.stack([np.nan_to_num(book(q, s, cm, direct=True)) for s in S], 1) for cm in (1., 2.)}; f0 = int(np.argmax(q["live"].sum(1) >= 5)); L_, E_ = {}, {}
    for cm, B in B8.items():
        d = pd.DataFrame(B).iloc[f0:]; s = d / d.rolling(156, min_periods=52).std().shift(1); s = s.replace([np.inf, -np.inf], np.nan); yr = WED.year[f0:]; w = pd.DataFrame(np.nan, s.index, s.columns)
        for yy in np.unique(yr)[2:]:
            h = s[yr < yy].iloc[:-1]; q_ = (h.mean() / h.std() * 52 ** .5).clip(lower=0).fillna(0); w[yr == yy] = (q_ / q_.sum() if q_.sum() > 0 else q_).values
        L_[cm] = (s * w).sum(axis=1, min_count=8).reindex(range(len(WED))).values; E_[cm] = (s / 8).where(w.notna()).sum(axis=1, min_count=8).reindex(range(len(WED))).values
    COMP[u] = (L_, E_)
m_ = lambda i, cm: np.nanmean(np.stack([c[i][cm] for c in COMP.values()], 1), 1); r = compare(m_(0, 1.), m_(1, 1.)); r["doubled_costs"] = compare(m_(0, 2.), m_(1, 2.))["gain"]; y = WED.year; r["before_and_after_2015"] = [[round(q["gain"], 3), round(q["se"], 3)] for m in (y < 2015, y >= 2015) for q in [compare(np.where(m, m_(0, 1.), np.nan), np.where(m, m_(1, 1.), np.nan))]]; r["each_country"] = {u: round(compare(c[0][1.], c[1][1.])["gain"], 2) for u, c in COMP.items()}; O["ENGINE"] = r; print("ENGINE learned - equal", sh(r), r["each_country"]); save("daily", O)
