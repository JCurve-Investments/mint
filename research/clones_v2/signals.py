"""V2 family 3, signals with their own long and short positions. usage: signals.py choose | exam | strength"""
from v2 import *
from volsize import MK
SPLIT = pd.Timestamp("2013-01-01"); COST = .0004
CL = "m1 m3 m12 w1 level change hedgers volchg dollar vix".split(); TB = dict(m1=1, m3=1, m12=1, w1=-1, level=1, change=-1)
def panel():
    px = pd.DataFrame({s: yh(s).close for s in MK}); px = px.where(px > 0)["1999-01-01":]; ok = px.notna().sum(axis=1) > 10; px = px[ok].ffill(limit=5); lr = np.log(px).diff().clip(-.25, .25); v = lr.ewm(halflife=40, min_periods=60).std(); wk = [g.index[0] for _, g in px.groupby(px.index.to_period("W"))]; s = lr.fillna(0).cumsum(); n = lambda k: (s - s.shift(k)) / (v * k ** .5)
    dx = yh("DX-Y.NYB").close.reindex(px.index).ffill(); vx = np.log(yh("VIX").close.reindex(px.index).ffill()); C = {"m1": n(21), "m3": n(63), "m12": n(252), "w1": n(5), "volchg": np.log(lr.rolling(10).std() / v)}; same = lambda a: pd.DataFrame(np.repeat(np.nan_to_num(a.values)[:, None], len(MK), 1), px.index, MK); C["dollar"] = same((np.log(dx / dx.shift(21)) / .025).clip(-3, 3)); C["vix"] = same(((vx - vx.rolling(252).mean()) / vx.rolling(252).std()).clip(-3, 3))
    c = pd.read_parquet(f"{RAW}/v2/cot.parquet"); num = lambda k: pd.to_numeric(c[k]); c["t"] = pd.to_datetime(c.report_date_as_yyyy_mm_dd); oi = num("open_interest_all"); c["n"] = (num("noncomm_positions_long_all") - num("noncomm_positions_short_all")) / oi; c["h"] = (num("comm_positions_short_all") - num("comm_positions_long_all")) / oi; W = pd.DatetimeIndex(wk); out = {}
    def cz(k, ch):
        p = c.pivot_table(index="t", columns="m", values=k).reindex(columns=MK); p = p if not ch else p.ffill(limit=2).diff(4); z = (p - p.rolling(156, min_periods=52).mean()) / p.rolling(156, min_periods=52).std(); z.index = z.index + 6 * D; return z.reindex(W, method="ffill", tolerance=9 * D)
    out = {k: x.reindex(W) for k, x in C.items()}; out |= dict(level=cz("n", 0), change=cz("n", 1), hedgers=cz("h", 0)); S = s.reindex(W); y = (S.shift(-1) - S) / (v.reindex(W) * 5 ** .5); mo = y.groupby([np.minimum(y.index.isocalendar().week.values.astype(int), 52)]); out["season"] = mo.transform(lambda q: q.shift(1).expanding(4).mean()) * 3; return {k: x.clip(-3, 3) for k, x in out.items()}, y, v.reindex(W) * 5 ** .5
def stack(P): return np.stack([P[k].fillna(0).values for k in CL], 2)                # weeks, markets, clues
def fit(X, Y, pen=300., orth=False, own=True):
    k = np.isfinite(Y) & (np.abs(X).sum(2) > 0); A_ = X[k]; y = np.clip(Y[k], -3, 3); return np.linalg.solve(A_.T @ A_ / 4 + pen * np.eye(A_.shape[1]), A_.T @ y / 4)    # 21 markets in a week count as about 5
def scores(name, P, Y, first=4):
    W = Y.index; y = Y.values; X = stack(P); T, n, m = X.shape; o = np.full((T, n), np.nan)
    if name == "trend votes": return np.sign(X[..., :3]).mean(2)
    if name == "all votes": return sum(TB[k] * np.clip(X[..., CL.index(k)], -1, 1) for k in TB) / 4
    if name == "fresh positions only": X = X.copy(); X[..., :4] = 0; X[..., 7:] = 0
    calm = (X[..., CL.index("vix")] <= 0)
    for yr in range(W[0].year + first, 2026):
        i = W.year == yr; tr = np.flatnonzero(W < pd.Timestamp(f"{yr}-01-01"))[:-1]
        if not i.any(): continue
        Z = X
        if name in ("overlap removed", "overlap removed, fading"):                          # each clue keeps only what trend and the clues before it do not say
            Z = X.copy(); F_ = X[tr].reshape(-1, m)
            for j in range(3, m): B = np.linalg.solve(F_[:, :j].T @ F_[:, :j] + 50 * np.eye(j), F_[:, :j].T @ F_[:, j]); Z[..., j] = X[..., j] - X[..., :j] @ B
        if name == "calm and wild apart":
            for c in (calm, ~calm): q = np.where(c[tr], y[tr], np.nan); o[i] = np.where(c[i], Z[i] @ fit(Z[tr], q), o[i])
            continue
        be = fit(Z[tr], y[tr])
        if name == "overlap removed, fading":                                               # a clue whose link over the last 3 years has turned loses its vote
            t3 = tr[-156:]; q = np.nan_to_num(np.clip(y[t3], -3, 3)); r3 = np.array([(Z[t3][..., j] * q).sum() * be[j] for j in range(m)]); be = be * (r3 > 0)
        o[i] = Z[i] @ be
    return o
def book(o, Y, V, a, b):
    """Weekly result at about 30% yearly risk (the scale does not affect the equal-risk test): each market gets risk by its score; costs on changes."""
    s = pd.DataFrame(o, Y.index, Y.columns); u = s.abs().stack().groupby(level=0).mean().expanding(26).mean().shift(1).reindex(s.index); w = (s.div(u, axis=0)).clip(-2, 2) * .1 / 52 ** .5 / 21 ** .5 * 1.6 / V; w = w.fillna(0); r = (w * Y * V).sum(axis=1) - COST * (w - w.shift(1).fillna(0)).abs().sum(axis=1); return r[a:b][:-1], s
NAMES = ["trend votes", "all votes", "all learned", "overlap removed", "overlap removed, fading", "calm and wild apart", "fresh positions only"]
def ic(s, Y, a, b): z = [st.spearmanr(x, y, nan_policy="omit")[0] for x, y in zip(s[a:b].values, Y[a:b].values) if np.isfinite(x).sum() > 10 and np.isfinite(y).sum() > 10 and np.nanstd(x) > 0]; z = np.array(z); return [float(np.nanmean(z)), float(np.nanstd(z) / len(z) ** .5)]
def tlink(s, Y, a, b): x, y = s[a:b], Y[a:b]; k = x.notna() & y.notna(); return float(np.corrcoef(np.clip(x.values[k.values], -9, 9), np.clip(y.values[k.values], -3, 3))[0, 1])
def look(names, a, b):
    P, Y, V = panel(); O = {}; B = {}
    for n in names: r, s = book(scores(n, P, Y), Y, V, a, b); B[n] = r; O[n] = dict(sharpe=sh(r, 52), per_year=5200 * r.mean(), rank_link=ic(s, Y, a, b), link=tlink(s, Y, a, b), after_vs_trend=5200 * scaled(B["trend votes"], r).mean())
    return O, B, P, Y
def choose():
    a, b = "2004-01-01", "2012-12-31"; O, B, P, Y = look(NAMES, a, b); O["clues_alone"] = {k: [ic(P[k], Y, a, b)[0] if k not in ("dollar", "vix") else 0., tlink(P[k], Y, a, b)] for k in CL}; X = pd.DataFrame({k: P[k][a:b].stack() for k in CL}); e = np.linalg.eigvalsh(X.corr().fillna(0)); O["separate_clues"] = float(e.sum() ** 2 / (e ** 2).sum()); f = max(NAMES[1:], key=lambda n: O[n]["sharpe"]); O["finalist"] = f; json.dump(dict(finalist=f), open("signals_finalist.json", "w")); save("signals_practice", O)
def exam(): f = json.load(open("signals_finalist.json"))["finalist"]; O, B, P, Y = look(["trend votes", f], "2013-01-01", "2025-06-30"); O["E5"] = test(scaled(B["trend votes"], B[f]), 52); O["finalist_alone"] = test(B[f], 52); save("signals_exam", O)
def strength():
    """Smallest link between a clue and the coming move (a) to pay its costs, (b) to be proved in 10 years (80% chance, one test at 5%). Checked by simulation."""
    g = np.random.default_rng(3); O = {}; need = (1.645 + .842) / 10 ** .5
    for nm, sd, c in (("Bitcoin", .033, .0006), ("Bitcoin, resting orders", .033, .0002), ("Gold", .0095, .0003), ("Shares or futures", .012, .0004)):
        for H in (1, 5, 21): yr = 365 if "Bitcoin" in nm else 252; O[f"{nm}, held {H} days"] = dict(to_pay_costs=1.128 * c / (sd * H ** .5), **{f"to_prove_with_{N}": 1.128 * c / (sd * H ** .5) + need / (N / (1 + .05 * (N - 1)) * yr / H) ** .5 for N in ((1, 21, 100) if nm.startswith("Shares") else (1,))})
    r = O["Shares or futures, held 5 days"]["to_prove_with_21"]; W = 500; hit = 0
    for _ in range(400): cm = g.standard_normal((W, 1)); x = .5 ** .5 * g.standard_normal((W, 1)) + .5 ** .5 * g.standard_normal((W, 21)); e = .1 ** .5 * cm + .9 ** .5 * g.standard_normal((W, 21)); y = r * x + (1 - r * r) ** .5 * e; q = (x * y * .012 * 5 ** .5).mean(1) - .0004 * np.abs(np.diff(x, axis=0, prepend=0)).mean(1); hit += q.mean() / q.std() * W ** .5 > 1.645
    O["simulated_chance_at_that_strength"] = hit / 400; save("strength", O)
if __name__ == "__main__": globals()[sys.argv[1]]()
