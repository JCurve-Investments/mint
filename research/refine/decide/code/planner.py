"""Which single planner does best when nobody knows the true setting? Settings drawn from the fit's redrawn years; the premium from a normal around the pooled mean. Old panel only."""
from model import *
import fit
J = json.load(open(f"{OUT}/fit.json"))
def draws(g, n, rng, mm, ms):
    o = []
    for _ in range(n):
        fam = "W" if rng.random() < .6 else "S"; D = np.array(J[g][fam]["draws"]); i, j = np.unravel_index(rng.choice(D.size, p=D.ravel() / D.sum()), D.shape); o.append((fam, fit.HL[i], fit.SP[j], float(rng.normal(mm, ms))))
    return o
def study(g, K, mm, ms, plans, floors, GA, n=60, yrs=20, paths=8):
    rng = np.random.default_rng(12); W = draws(g, n, rng, mm, ms); p = K["ppy"]; R = [world(K, f, H, s, m, yrs=yrs, n=paths, seed=100 + i)[0] for i, (f, H, s, m) in enumerate(W)]; r = np.concatenate(R, 1); v = vols(r); x = np.concatenate([stand(r[:, i * paths:(i + 1) * paths], v[:, i * paths:(i + 1) * paths]) for i in range(n)], 1)
    def sh(o): z = o[250:].reshape(len(o) - 250, n, paths); sd = z.std((0, 2)); return np.where(sd > 1e-9, z.mean((0, 2)) / np.maximum(sd, 1e-9), 0) * p ** .5
    base = sh(mintrule(r, v, K)[0]); hold = sh(mintrule(r, v, K, sig=np.ones_like(r), brake=(9., 1.))[0]); nob = sh(mintrule(r, v, K, brake=(9., 1.))[0]); s0 = signal(r, K); rows = []; row = lambda nm, a: rows.append(dict(rule=nm, sharpe=a.mean(), over_mint=(a - base).mean(), se=(a - base).std() / n ** .5, worst_tenth=np.quantile(a - base, .1), wins=(a > base).mean()))
    row("MINT", base); row("MINT without brake", nob); row("hold at constant risk", hold)
    for f in floors:
        for nm, br in (("", (.15, .5)), (" no brake", (9., 1.))): row(f"floor {f}{nm}", sh(mintrule(r, v, K, sig=f + (1 - f) * s0, brake=br)[0]))
    for (H, s, m) in plans:
        B = belief(x, p, "W", H, s, m); b = None
        for ga in GA:
            a = sh(policy(r, v, B, K, "W", H, s, m, ga)[0])
            if b is None or a.mean() > b[0].mean(): b = (a, ga)
        row(f"planner half-life {H} spread {s} premium {m} caution {b[1]}", b[0])
    T = pd.DataFrame(rows).sort_values("over_mint", ascending=False); print(g, mm, ms); print(T.head(12).round(3).to_string()); print(T[T.rule.str.contains("MINT|hold|floor")].round(3).to_string()); return T.to_dict("records")
if __name__ == "__main__":
    O = {}; import itertools as it
    O["coin"] = study("coin", COIN, .3, .4, list(it.product((20, 40, 80), (1., 1.5, 2.), (.15, .3, .6))), (.25, .5, .75), (.02, .04, .08, .16))
    O["other"] = study("other", GOLD, .3, .25, list(it.product((80, 160), (.25, .5, 1.), (.15, .3))), (.25, .5, .75), (.01, .02, .04, .08)); save("planner", O)
