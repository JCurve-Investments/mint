"""Cycle 2: MINT's rule without its brake, on every unused market (and the neighbours)."""
from test import *
import unused
def go(MK, name):
    PP = dict(coin=365, other=252); V = {"NO BRAKE": (9., 1.), "cut .25": (.15, .25), "cut .75": (.15, .75), "at .10": (.10, .5), "at .20": (.20, .5), "at .30": (.30, .5)}; D = {(k, q): {} for k in V for q in (1., 2.)}; F = {k: [] for k in V}; U = {}
    for n, (s, g, sb) in MK.items():
        r = s.values[:, None].astype(float); v = np.maximum(vols(r), 1e-6); p = PP[g]
        for q in (1., 2.):
            b = rule(r, v, g, 0., q)[0][250:, 0]
            if b.std() < 1e-9: break
            for k, br in V.items():
                a = rule(r, v, g, 0., q, br)[0][250:, 0]; D[k, q][n] = (pd.Series(a / a.std() - b / b.std(), s.index[250:]), g); t = .10 / p ** .5
                if q == 1.: F[k].append((g, 100 * float(mdd(a / a.std() * t)), 100 * float(mdd(b / b.std() * t)), a.mean() / a.std() * p ** .5, b.mean() / b.std() * p ** .5)); U[n] = sb
    w = dict(coin=.5, other=.5); O = {}
    for k in V: O[k] = {"cost x1": block(D[k, 1.], PP, w), "cost x2": block(D[k, 2.], PP, w), "fall_equal_risk": {g: [float(np.mean([f[i] for f in F[k] if f[0] == g])) for i in (1, 2)] for g in PP}, "sharpe": {g: [float(np.mean([f[i] for f in F[k] if f[0] == g])) for i in (3, 4)] for g in PP}, "better": float(np.mean([f[3] > f[4] for f in F[k] if abs(f[3] - f[4]) > 1e-9]))}; print(k, json.dumps(clean(O[k])))
    O["by kind"] = {u: [float(np.mean([x[0].mean() * PP[x[1]] ** .5 for n, x in D["NO BRAKE", 1.].items() if U[n] == u])), sum(U[n] == u for n in U)] for u in set(U.values())}; print(clean(O["by kind"])); save("brake_" + name, O)
if __name__ == "__main__": go(unused.load()[0], "unused")
