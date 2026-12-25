"""Second looks, labelled so: ENGINE at MINT-like costs and against plain arithmetic; what the ranking judge knows beyond last week's move; what U3-LEARN's chance is made of on Bitcoin; the family estimate."""
from base import *; from base import _s
O = {}; M = pd.read_pickle(f"{W_}/models.pkl"); W = M["W"]
# ------------------------------------------------ family estimate with shared errors
B1, B2 = pd.read_pickle(f"{W_}/fam1.pkl"), pd.read_pickle(f"{W_}/fam2.pkl"); BB = B1 | B2; FAM = "V2-LEARN HYB1-REGIME TRANSFER-ADAPT U-MIND U3-LEARN Q7-EXPERTS MI1-E-OTHERS MI1-E-DIST FULLMODEL-GOLD FULLMODEL-BTC ENGINE DIR-H6 V2-SIGNALS".split()
def famrun(names, sets):
    G = {}
    for sp, st_ in (("new years", sets), ("old years", SETS)):
        J = {c: joint(BB[c][1.], st_, sp) for c in names}; n = len(next(iter(J.values()))[0]); g = np.random.default_rng(5); L = 13; i = g.integers(0, n - L + 1, (3000, n // L)); idx = (i[..., None] + np.arange(L)).reshape(3000, -1)
        def sr(x): z = x[idx]; return np.nanmean(z, 1) / np.nanstd(z, 1) * 52 ** .5
        G[sp] = {c: (2.8 * (SR(a) - SR(z)), 2.8 * (sr(a) - sr(z))) for c, (a, z) in J.items()}
    e = np.zeros(len(names)); D_ = np.zeros((3000, len(names)))
    for k, c in enumerate(names): q = [G[s][c] for s in G]; w = np.array([1 / x[1].var() for x in q]); w /= w.sum(); e[k] = sum(a * x[0] for a, x in zip(w, q)); D_[:, k] = sum(a * (x[1] - x[1].mean()) for a, x in zip(w, q))
    V = np.cov(D_.T); s2 = np.diag(V); lo, hi = 0., 9.
    def Q(t): w = 1 / (s2 + t); m = (w * e).sum() / w.sum(); return (w * (e - m) ** 2).sum() - (len(e) - 1)
    if Q(0.) <= 0: t2 = 0.
    else:
        for _ in range(60): mid = (lo + hi) / 2; lo, hi = (mid, hi) if Q(mid) > 0 else (lo, mid)
        t2 = (lo + hi) / 2
    w = 1 / (s2 + t2); w /= w.sum(); m = float(w @ e); se = float(np.sqrt(w @ V @ w + t2 * (w ** 2).sum())); r = dict(mean=m, se=se, hi=m + 1.645 * se, spread_between_ideas=float(t2 ** .5), each={})
    for k, c in enumerate(names): b_ = t2 / (t2 + s2[k]); pm = m + b_ * (e[k] - m); ps = np.sqrt(b_ * s2[k] + (1 - b_) ** 2 * se ** 2); r["each"][c] = dict(own=float(e[k]), own_se=float(s2[k] ** .5), read=float(pm), read_se=float(ps), read_hi=float(pm + 1.645 * ps))
    return r
for t, nm, s_ in (("registered family, new sets and old years", FAM, ("us", "land")), ("registered family, all sets", FAM, SETS), ("without ENGINE (costs only)", [c for c in FAM if c != "ENGINE"], SETS), ("pure learning against its frozen copy", "V2-LEARN HYB1-REGIME TRANSFER-ADAPT U3-LEARN Q7-EXPERTS MI1-E-OTHERS".split(), SETS)): r = O[t] = famrun(nm, s_); print(f"\nFAMILY {t}: {r['mean']:+.3f} ({r['se']:.3f}) hi {r['hi']:+.3f} spread {r['spread_between_ideas']:.2f}", {c: f"{q['own']:+.2f} ({q['own_se']:.2f}) -> {q['read']:+.2f} hi {q['read_hi']:+.2f}" for c, q in r["each"].items()})
# ------------------------------------------------ ENGINE
E = {k: {"all": [], "new": []} for k in ("learned", "equal", "arithmetic")}; cheap = {"learned": [], "equal": []}
def engine(cost):
    out = {}
    for nm in SETS:
        p = pan(nm); p = dict(p, cost=np.full(len(p["m"]), cost) if cost is not None else p["cost"]); X = {k: p["X"][..., i] for i, k in enumerate(CL)}; G_ = np.array([f"us{i % 6}" for i in range(len(p["m"]))]) if nm == "us" else p["g"]; Lx = [[], [], []]
        for u in np.unique(G_):
            j = G_ == u
            if j.sum() < 8: continue
            q = sub(p, j); y = lambda s: np.where(q["live"], s[:, j], np.nan); z = lambda s: (lambda a: (a - np.nanmean(a, 1, keepdims=True)) / np.maximum(np.nanstd(a, 1, keepdims=True), 1e-6))(y(s)); S = [y((X["m12"] > 0) * 1.), y(np.sign(X["m3"])), z(-X["w1"]), z(-X["m1"]), z(X["m12"]), z(X["calm"]), y((X["m12"] > 0) & (X["w1"] < -1)) * 1., z(X["volume"])]; f0 = int(np.argmax(q["live"].sum(1) >= 5)); N1 = np.stack([np.nan_to_num(book(q, s, 1., direct=True)) for s in S], 1); G0 = np.stack([np.nan_to_num(book(q, s, 0., direct=True)) for s in S], 1); d = pd.DataFrame(N1).iloc[f0:]; sd = d.rolling(156, min_periods=52).std().shift(1); s = (d / sd).replace([np.inf, -np.inf], np.nan); c = ((pd.DataFrame(G0 - N1).iloc[f0:]) / sd).replace([np.inf, -np.inf], np.nan); yr = WED.year[f0:]; w = pd.DataFrame(np.nan, s.index, s.columns); w2 = w.copy()
            for yy in np.unique(yr)[2:]:
                h = s[yr < yy].iloc[:-1]; q_ = (h.mean() / h.std() * 52 ** .5).clip(lower=0).fillna(0); w[yr == yy] = (q_ / q_.sum() if q_.sum() > 0 else q_).values; cs = c[yr < yy].iloc[:-1].mean() * 52 ** .5; keep = (cs < .3).astype(float); w2[yr == yy] = (keep / max(keep.sum(), 1)).values
            for a, x in zip(Lx, ((s * w), (s / 8).where(w.notna()), (s * w2))): a.append(x.sum(axis=1, min_count=8).reindex(range(len(WED))).values)
        out[nm] = [np.nanmean(np.stack(x, 1), 1) for x in Lx]
    return out
for t, c in (("real costs", None), ("MINT-like cost of .02% a side", .0002)):
    R = engine(c)
    for a, (i, j) in {"learned minus equal": (0, 1), "learned minus dropping dear books by arithmetic": (0, 2), "arithmetic minus equal": (2, 1)}.items(): O[f"ENGINE {t}: {a}"] = q = report("ENGINE", {n: (R[n][i], R[n][j]) for n in SETS}); print("      ^", t, a)
# ------------------------------------------------ judge beyond last week's move
def res_(F, X):
    o = np.full(F.shape, np.nan)
    for t in range(len(F)):
        k = np.isfinite(F[t]) & np.isfinite(X[t])
        if k.sum() > 8: a, b_ = F[t][k], X[t][k]; b_ = b_ - b_.mean(); o[t, k] = a - a.mean() - b_ * (a @ b_) / max(b_ @ b_, 1e-9)
    return o
O["judge without last week and last month"] = {}
for nm in SETS:
    p = pan(nm); F = apply(p, W["monthly"]); yy = p["y"] - pd.DataFrame(p["y"]).T.groupby(p["g"]).transform("mean").T.values; H = np.full(F.shape, np.nan)
    for u in np.unique(p["g"]): j = p["g"] == u; H[:, j] = res_(res_(F[:, j], p["X"][:, j, CL.index("w1")].astype(float)), p["X"][:, j, CL.index("m1")].astype(float))
    q = O["judge without last week and last month"][nm] = link(H, yy, start=T0("1995-01-04")); print("judge, last week and month taken out", nm, sl(q))
# joint p of the ranking forecasts on the new sets and the old years: mean link by block
save("checks", O)
