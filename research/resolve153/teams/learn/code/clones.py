"""Shadow Clones: the same learner code on 20 linked made-up markets. How much real signal would each design have needed? Seeds from 8,100,001."""
from lib import *; import lib
T, n, NW = 1066, 20, 40; RHO = (0., .01, .02, .03, .05, .08, .12); lib.WED = pd.date_range("2005-01-05", periods=T, freq="W-WED"); FZ = str(lib.WED[416])[:10]
def world(seed, rho):
    g = np.random.default_rng(seed); mem = g.uniform(.3, .95, K); X = np.zeros((T, n, K)); c = np.sqrt(.3)
    e = c * g.standard_normal((T, 1, K)) + (1 - .3) ** .5 * g.standard_normal((T, n, K)); X[0] = e[0]
    for t in range(1, T): X[t] = mem * X[t - 1] + (1 - mem ** 2) ** .5 * e[t]
    lv = np.zeros(T); d = g.standard_normal(n)
    for t in range(1, T): lv[t] = .96 * lv[t - 1] + .12 * g.standard_normal()
    f = g.standard_t(4, T) / 2 ** .5; u = g.standard_t(4, (T, n)) / 2 ** .5; z = .5 * f[:, None] + .75 ** .5 * u + .08 * np.repeat(g.choice([1, -.5], T // 60 + 1), 60)[:T][:, None]      # common factor, own noise, slowly changing drift
    on = np.repeat(g.random(T // 26 + 1) < .7, 26)[:T]; z[1:] += 0; z += rho / .7 * X[..., 0] * on[:, None]                          # the real clue is asleep three tenths of the time
    for j in (1, 2, 3): z[:208] += .08 * X[:208, :, j] * (1 if j != 2 else -1)                                                       # false early signals that die after four years
    for t in g.integers(0, T, 5): z[t] -= g.uniform(2, 6)                                                                              # crashes, all markets together
    vol = .02 * np.exp(lv - .1)[:, None] * np.linspace(.6, 1.6, n)[None]; r = np.clip(z * vol * 5 ** .5, -.6, 1.); y = np.clip(z, -3, 3); y = (pd.DataFrame(y) - pd.DataFrame(y).expanding(26).mean().shift(2).fillna(0)).values
    X[..., CL.index("calm")] = X[..., CL.index("calm")]; return dict(X=X.astype("float32"), y=y, ret=r, v=vol, live=np.ones((T, n), bool), cost=np.where(np.arange(n) % 2 == 0, .001, .0005), coin=False, h=5, m=np.arange(n), g=np.array(["w"] * n))
O = {}; two = [0, 1]
for q, rho in enumerate(RHO):
    S = {}
    for w in range(NW):
        p = world(8100001 + 1000 * q + w, rho); A, c = lib.moments(p, 5.); F = {"pooled frozen": lib.apply(p, lib.pooled(A, c, "frozen", freeze=FZ)), "pooled monthly": lib.apply(p, lib.pooled(A, c, "monthly")), "pooled forgetting": lib.apply(p, lib.pooled(A, c, "forget")), "equal vote": p["X"].mean(2).astype(float), "real clue known": p["X"][..., 0].astype(float)} | {"own " + m: own(p, m, years=8)[0] for m in ("frozen", "monthly", "rls", "regime")}
        for m, f in F.items():
            z = standard(f); s0 = 416 + 52; a = book(p, z)[s0:]; p2 = {**sub(p, np.arange(n) < 2)}; k = np.where(np.isfinite(z[:, :2]), z[:, :2], np.nan); b2 = np.nanmean(book(p2, k, per_market=True), 1)[s0:]; S.setdefault(m, []).append((SR(a), SR(b2), np.nanmean(a) / np.nanstd(a) * np.sqrt(np.isfinite(a).sum()), np.nanmean(b2) / np.nanstd(b2) * np.sqrt(np.isfinite(b2).sum())))
    O[str(rho)] = {m: dict(sr_20_markets=float(np.mean([x[0] for x in v])), sr_2_markets=float(np.mean([x[1] for x in v])), se20=float(np.std([x[0] for x in v]) / NW ** .5), se2=float(np.std([x[1] for x in v]) / NW ** .5), seen_20=float(np.mean([x[2] > 1.645 for x in v])), seen_2=float(np.mean([x[3] > 1.645 for x in v]))) for m, v in S.items()}
    base = {"pooled monthly": "pooled frozen", "pooled forgetting": "pooled frozen", "own monthly": "own frozen", "own rls": "own frozen", "own regime": "own monthly"}
    for m, z in base.items(): d = np.array([x[0] for x in S[m]]) - np.array([x[0] for x in S[z]]); O[str(rho)][m]["gain_over_copy_points"] = [2.8 * float(d.mean()), 2.8 * float(d.std() / NW ** .5)]; O[str(rho)][m]["copy"] = z
    print("link", rho, {m: f"20m {v['sr_20_markets']:+.2f} seen {v['seen_20']:.2f} | 2m {v['sr_2_markets']:+.2f} seen {v['seen_2']:.2f}" + (f" | over copy {v['gain_over_copy_points'][0]:+.2f} ({v['gain_over_copy_points'][1]:.2f})" if "copy" in v else "") for m, v in O[str(rho)].items()}, flush=True)
N_ = {}
for m in O["0.0"]:
    f = lambda k, tgt: (lambda v: next((RHO[i - 1] + (tgt - v[i - 1]) / max(v[i] - v[i - 1], 1e-9) * (RHO[i] - RHO[i - 1]) for i in range(1, len(RHO)) if v[i] >= tgt > v[i - 1]), 0. if v[0] >= tgt else None))([O[str(r)][m][k] for r in RHO]); N_[m] = dict(pays_20=f("sr_20_markets", 0.), pays_2=f("sr_2_markets", 0.), seen80_20=f("seen_20", .8), seen80_2=f("seen_2", .8))
O["needed_link"] = N_; print({m: {k: None if v is None else round(v, 3) for k, v in q.items()} for m, q in N_.items()}); save("clones", O)
