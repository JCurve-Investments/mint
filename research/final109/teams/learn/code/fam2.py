"""Test A, daily rules: Q7-EXPERTS MI1-E-OTHERS MI1-E-DIST ENGINE DIR-H6. The rule code is cut from RESOLVE-153's exam4.py, unchanged."""
from base import *
sys.path.insert(0, "/home/user/mint/research/p226/teams/mind"); import run_b as RB
src = open("/home/user/mint/research/resolve153/teams/learn/code/exam4.py").read(); cut_ = lambda a, z: exec(src[src.index(a):src.index(z, src.index(a))], globals())
wk = lambda x: x.groupby(np.searchsorted(WED, x.index)).sum(min_count=1).reindex(range(len(WED))).values
cut_("def base(", "def versions("); cut_("SP = (5,", "for g, o, cols"); cut_("def five(", "for g, o, cols"); B, X2 = {}, {}
def put(code, nm, V_, a, z, r, v, live, cost):
    ok = V_[a].notna() & V_[z].notna() & live
    for cm in (0., 1., 2.): B.setdefault(code, {}).setdefault(cm, {})[nm] = tuple(wk(money(V_[k].where(ok), r, v, ok, cost, cm)) for k in (a, z))
tz = lambda x, mp=250: ((x - x.rolling("730D", min_periods=mp, closed="left").mean()) / x.rolling("730D", min_periods=mp, closed="left").std()).clip(-3, 3); ts = lambda x: (x / x.rolling("730D", min_periods=250, closed="left").std()).clip(-3, 3); need = lambda L_, k: (lambda n: (sum(q.fillna(0) for q in L_) / n).where(n >= k))(sum(q.notna().astype(float) for q in L_))
def calls(s): a = s.abs(); m = a.rolling("365D", min_periods=120, closed="left").median(); return np.sign(s).where(a >= m, 0.).where(s.notna() & m.notna())
w5 = macro()[1]; risk = pd.concat([tz(np.log(w5["^GSPC"]).diff(5)), -tz(np.log(w5["^VIX"]).diff(5))], axis=1).mean(axis=1, skipna=False)
def h6(L, r, V, F=None, coin=False):
    """The combined score with its sit-out rule, and the same with its trend part alone."""
    s60 = L.diff().rolling(60, min_periods=60 if coin else 40).std(); q = (28, 91, 182) if coin else (20, 63, 126); H1 = sum(((L - L.shift(k)) / (s60 * k ** .5)).clip(-3, 3) for k in q) / 3; H2 = tz(np.log(V.rolling(q[0] // 4, min_periods=3).mean() / V.rolling(q[2], min_periods=q[2] // 2).mean()).replace([np.inf, -np.inf], np.nan)); H5 = pd.DataFrame(np.repeat(risk.reindex(L.index, method="ffill", tolerance=5 * D).values[:, None], L.shape[1], 1), L.index, L.columns)
    parts = [ts(H1), H2 / H2.rolling("730D", min_periods=250, closed="left").std().clip(lower=.3), ts(H5)] + ([ts(-tz(F))] if F is not None else []); rest = need(parts[1:], 1); return {"score": calls(need(parts, 2).where(H1.notna())), "trend": calls(H1), "rest": calls(rest.where(H1.notna()))}
for nm in SETS:
    o = daily(nm); cols = list(pan(nm)["m"]); L, r, v, live = base(o, cols, "1991-01-01"); c = o["cost"][cols]
    S = speeds(L, r, v, c); put("Q7-EXPERTS", nm, S, "learned", "equal vote", r, v, live, c); put("Q7 against 250 days", nm, S, "learned", "250 days", r, v, live, c); del S
    S = five(L, r, v, c); S["equal mix"] = five(L, r, v, c, equal=True)["mix"]; put("MI1-E-OTHERS", nm, S, "mix", "equal mix", r, v, live, c); put("OTHERS against 30 days", nm, S, "mix", "30-day rule", r, v, live, c); put("OTHERS against always in", nm, S, "mix", "always in", r, v, live, c); del S
    S = h6(L, r, o["V"][cols].reindex(L.index).where(lambda x: x > 0)); put("DIR-H6", nm, S, "score", "trend", r, v, live, c); put("DIR-H6 other parts alone", nm, S, "rest", "trend", r, v, live, c); print(nm, "done", flush=True)
o = COIN = daily("coin"); cols = list(o["P"].columns); L, r, v, live = base(o, cols, "2017-08-01"); f = pd.read_parquet(f"{RAW}/income/funding.parquet"); f = f[f.t < 1751328000]; f["d"] = pd.to_datetime(f.t - 1, unit="s").dt.normalize(); f = f.groupby(["d", "s"]).f.sum().unstack().reindex(index=L.index, columns=cols); S = h6(L, r, o["V"][cols].reindex(L.index), f.rolling(7, min_periods=6).mean(), True); C = {}
for a, z in (("score", "trend"), ("rest", "trend")):
    ok = S[a].notna() & S[z].notna() & live; x = {cm: [wk(money(S[k].where(ok), r, v, ok, o["cost"][cols], cm)) for k in (a, z)] for cm in (1., 2.)}; C[a] = dict(cmp=compare(*x[1.]), x2=compare(*x[2.])["gain"], alone=alone(x[1.][0]), twin=alone(x[1.][1])); print("coins DIR-H6", a, "minus", z, sh(C[a]["cmp"]), "x2", round(C[a]["x2"], 2))
S = five(L, r, v, o["cost"][cols]); S["equal mix"] = five(L, r, v, o["cost"][cols], equal=True)["mix"]; E = speeds(L, r, v, o["cost"][cols])
for t, Q, a, z in (("OTHERS", S, "mix", "equal mix"), ("Q7", E, "learned", "equal vote")): ok = Q[a].notna() & Q[z].notna() & live; C[t] = compare(*[wk(money(Q[k].where(ok), r, v, ok, o["cost"][cols], 1.)) for k in (a, z)]); print("coins", t, sh(C[t]))
# ---------------------------------------------------------------- whole-distribution holding against the plain rule, 120 longest new US shares, 60 longest elsewhere, gold's version of both
for nm, n in (("us", 120), ("land", 60), ("new4", 60)):
    o = daily(nm); cols = o["P"][list(pan(nm)["m"])].notna().sum().nlargest(n).index.tolist(); L, r, v, live = base(o, cols, "1988-01-01"); A, R_ = {}, {}
    for m in cols:
        l = L[m].dropna(); rr = l.diff().fillna(0); vol = ((rr ** 2).ewm(halflife=20, min_periods=20).mean() ** .5).clip(lower=1e-4); sz = np.minimum(.12 / (vol * 252 ** .5), .85); P_ = np.exp(l); onr = P_.rolling(50).mean() > P_.rolling(200).mean(); u = lambda w: w * vol / (.10 / 365 ** .5); w = pd.Series(RB.edist(P_.values, "gold", o["cost"][m], .12, 252, 1, fund=0., start=1250), l.index); A[m], R_[m] = u(w), u((sz * onr)).where(w.notna())
    A, R_ = pd.DataFrame(A).reindex(L.index), pd.DataFrame(R_).reindex(L.index); put("MI1-E-DIST", nm, {"idea": A, "rule": R_}, "idea", "rule", r[cols], v[cols], live[cols], o["cost"][cols]); print("dist", nm, flush=True)
# ---------------------------------------------------------------- eight books in each group, learned against equal parts
EN = {}; W0 = {}
for nm in SETS:
    p = pan(nm); X = {k: p["X"][..., i] for i, k in enumerate(CL)}; G_ = np.array([f"us{i % 6}" for i in range(len(p["m"]))]) if nm == "us" else p["g"]; L2 = {cm: [[], []] for cm in (0., 1., 2.)}
    for u in np.unique(G_):
        j = G_ == u
        if j.sum() < 8: continue
        q = sub(p, j); y = lambda s: np.where(q["live"], s[:, j], np.nan); z = lambda s: (lambda a: (a - np.nanmean(a, 1, keepdims=True)) / np.maximum(np.nanstd(a, 1, keepdims=True), 1e-6))(y(s)); S = [y((X["m12"] > 0) * 1.), y(np.sign(X["m3"])), z(-X["w1"]), z(-X["m1"]), z(X["m12"]), z(X["calm"]), y((X["m12"] > 0) & (X["w1"] < -1)) * 1., z(X["volume"])]; f0 = int(np.argmax(q["live"].sum(1) >= 5))
        for cm in L2:
            d = pd.DataFrame(np.stack([np.nan_to_num(book(q, s, cm, direct=True)) for s in S], 1)).iloc[f0:]; s = (d / d.rolling(156, min_periods=52).std().shift(1)).replace([np.inf, -np.inf], np.nan); yr = WED.year[f0:]; w = pd.DataFrame(np.nan, s.index, s.columns)
            for yy in np.unique(yr)[2:]:
                h = s[yr < yy].iloc[:-1]; q_ = (h.mean() / h.std() * 52 ** .5).clip(lower=0).fillna(0); w[yr == yy] = (q_ / q_.sum() if q_.sum() > 0 else q_).values
            L2[cm][0].append((s * w).sum(axis=1, min_count=8).reindex(range(len(WED))).values); L2[cm][1].append((s / 8).where(w.notna()).sum(axis=1, min_count=8).reindex(range(len(WED))).values)
    for cm in L2: B.setdefault("ENGINE", {}).setdefault(cm, {})[nm] = tuple(np.nanmean(np.stack(x, 1), 1) for x in L2[cm])
pd.to_pickle(B, f"{W_}/fam2.pkl"); O = {k: report(k, B[k][1.], B[k][2.]) for k in B}; O["ENGINE before costs"] = report("ENGINE gross", B["ENGINE"][0.]); O["coins"] = C
for k in ("ENGINE", "DIR-H6", "DIR-H6 other parts alone", "MI1-E-DIST"): O["books alone " + k] = {n: [alone(q) for q in joint(B[k][1.], s_, sp)] for n, s_, sp in (("new", ("us", "land"), "new years"), ("old years", SETS, "old years"), ("all 2005 on", SETS, "new years")) }; print(k, {n: [f"{q['sr']:+.2f} ({q['se']:.2f})" for q in v] for n, v in O["books alone " + k].items()})
save("fam2", O)
