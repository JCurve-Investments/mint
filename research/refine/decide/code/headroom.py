from model import *
GA = [.005, .01, .02, .04, .08, .16, .32]
def one(K, fam, H, s, m, avg, seed=1, n=60):
    """all policies in one world; avg = (fam, H, s, m) of the average setting for the ignorant planner"""
    r, D = world(K, fam, H, s, m, seed=seed, n=n); v = vols(r); x = stand(r, v); p = K["ppy"]; A = p ** .5; ob, Wb = mintrule(r, v, K); oc, _ = mintrule(r, v, K, sig=np.ones_like(r), brake=(9., 1.)); o = dict(mint=sharpe(ob, p), hold=sharpe(oc, p), vol_mint=float(ob[250:].std() * A)); sd0 = ob[250:].std()
    nb, _ = mintrule(r, v, K, brake=(9., 1.)); o["mint_no_brake"] = sharpe(nb, p)
    def bestof(B, st, known=False):
        z = [policy(r, v, B, K, *st, g, known) for g in GA]; S = [sharpe(q[0], p) if q[0][250:].std() > 1e-6 else 0. for q in z]; j = int(np.argmax(S)); d = z[j][0]; k = sd0 / max(d[250:].std(), 1e-9); w = z[j][1]; return S[j], 100 * p * float((k * d[250:] - ob[250:]).mean()), float(np.abs(np.diff(w[250:], axis=0)).sum() / w[250:].sum() * p), d
    b = belief(x, p, fam, H, s, m); o["best"], o["best_pts"], o["best_turn"], d = bestof(b, (fam, H, s, m)); q = [(sharpe(d[:, i::6], p) - sharpe(ob[:, i::6], p)) for i in range(6)]; o["best_minus_mint"] = [o["best"] - o["mint"], float(np.std(q) / 6 ** .5)]
    a = avg; o["ignorant"], o["ignorant_pts"], _, _ = bestof(belief(x, p, *a), a); o["ignorant_minus_mint"] = o["ignorant"] - o["mint"]
    o["mint_turn"] = float(np.abs(np.diff(Wb[250:], axis=0)).sum() / Wb[250:].sum() * p)
    if s > 0: o["sight"], o["sight_pts"], _, _ = bestof((D - m) / A, (fam, H, s, m), True)
    return o
if __name__ == "__main__":
    O = {}; t = {"coin": (COIN, ("W", 20, 1., .5), [("W", 20, 0.), ("W", 20, .5), ("W", 20, 1.), ("W", 20, 1.5), ("W", 20, 2.), ("W", 10, 1.5), ("W", 40, 1.), ("W", 40, 2.), ("W", 80, .75), ("W", 80, 1.5), ("S", 40, 1.), ("S", 80, 1.), ("S", 40, 2.), ("S", 80, 2.)], (0., .5, 1.)),
               "gold": (GOLD, ("W", 80, .25, .3), [("W", 80, 0.), ("W", 80, .25), ("W", 80, .5), ("W", 80, 1.), ("W", 20, .5), ("W", 320, .5), ("W", 320, 1.), ("S", 160, .25), ("S", 160, .5), ("S", 160, 1.)], (0., .3, .6))}
    for g, (K, avg, sets, ms) in t.items():
        for m in ms:
            for st in sets:
                o = one(K, *st, m, avg); O[f"{g} {st[0]} half-life {st[1]} spread {st[2]} mean {m}"] = o; print(g, st, m, " ".join(f"{k} {o[k]:.2f}" for k in ("mint", "mint_no_brake", "hold", "best", "ignorant", "best_pts", "ignorant_pts", "best_turn", "mint_turn")), f"sight {o.get('sight', 0):.2f} se {o['best_minus_mint'][1]:.3f}", flush=True)
    save("headroom", O)
