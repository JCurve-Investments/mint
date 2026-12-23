"""Send the clones into the futures and combine what they learn. Writes out/trained.json. Training weeks only."""
import json, sys, time
import numpy as np
import worlds as Wd, policy as Po
POP, GENS, PER, STARTS = 128, 40, 500, 3            # clones per generation, generations, futures of each kind per generation, restarts
SRC = Wd.source(0)
util = lambda o: o[:, 0] - .5 * o[:, 1]             # log growth minus half the worst fall


def batch(n, seed):
    P = Wd.futures(SRC, n, seed); return {a: (Po.prep(a, *Wd.asset(P, a)), P["kind"][a]) for a in ("btc", "gold")}


def adv(Q, k, th, base): u = util(Po.run(Q, th)) - base; return np.array([u[k == j].mean() for j in range(4)])
def allround(A): return float((A + np.minimum(A, 0)).mean())


def part(Q, k, j): m = k == j; return {q: (v[m] if isinstance(v, np.ndarray) and len(v) == len(k) and q not in 'ac' else v) for q, v in Q.items()}


def search(a, score, start, only=None):
    rng = np.random.default_rng([11, start]); u0 = (Po.OLD - Po.LO) / (Po.HI - Po.LO); mu, sd = u0.copy(), np.full(len(u0), .3)
    for g in range(GENS):
        Q, k = B[(start, g)][a]
        if only is not None: Q, k = part(Q, k, only), k[k == only]
        base = util(Po.run(Q, Po.OLD))
        X = np.clip(mu + sd * rng.standard_normal((POP, len(mu))), 0, 1); X[0], X[1] = u0, np.clip(mu, 0, 1)
        f = (lambda th: float((util(Po.run(Q, th)) - base).mean())) if only is not None else (lambda th: score(adv(Q, k, th, base)))
        s = np.array([f(Po.LO + x * (Po.HI - Po.LO)) for x in X]); el = X[np.argsort(-s)[:16]]
        mu = .3 * mu + .7 * el.mean(0); sd = np.maximum(.3 * sd + .7 * el.std(0), .02)
    return Po.LO + np.clip(mu, 0, 1) * (Po.HI - Po.LO)


R = {}; t0 = time.time(); V = batch(8000, 900001); cand = {a: {} for a in ("btc", "gold")}
for st in range(STARTS):
    B = {(st, g): batch(4 * PER, 1000 * (st + 1) + g) for g in range(GENS)}; print("futures ready", round(time.time() - t0), flush=True)
    for a in ("btc", "gold"):
        for nm, sc, j in [(f"only {k}", (lambda A, j=j: A[j]), j) for j, k in enumerate(Wd.KINDS)] + [("all at once", allround, None)]:
            cand[a].setdefault(nm, []).append((search(a, sc, st, j), sc))
        print(st, a, round(time.time() - t0), flush=True)
for a in ("btc", "gold"):
    Q, k = V[a]; base = util(Po.run(Q, Po.OLD)); R[a] = {}
    for nm, L in cand[a].items():                   # best restart, judged on fresh validation futures
        val = [sc(adv(Q, k, th, base)) for th, sc in L]; b = int(np.argmax(val)); A = adv(Q, k, L[b][0], base)
        R[a][nm] = dict(settings=dict(zip(Po.NAMES, map(float, L[b][0]))), val_gain=dict(zip(Wd.KINDS, (100 * A).round(2))), restarts=[round(100 * v, 2) for v in val],
                        restart_settings=[np.round(x[0], 3).tolist() for x in L])
    H = np.mean([Po.run(Q, list(R[a][f"only {k_}"]["settings"].values()), full=True)[1] for k_ in Wd.KINDS], 0)
    _, net = Po.run_held(Q, H); e = np.log1p(net[:, Wd.W0:]).cumsum(1); dd = 1 - np.exp((e - np.maximum(np.maximum.accumulate(e, 1), 0)).min(1))
    u = e[:, -1] - .5 * dd - base; A1 = np.array([u[k == j].mean() for j in range(4)])
    A2 = np.array(list(R[a]["all at once"]["val_gain"].values())) / 100
    R[a]["M1 merged"] = dict(val_gain=dict(zip(Wd.KINDS, (100 * A1).round(2))), score=100 * allround(A1)); R[a]["M2 score"] = 100 * allround(A2)
R["nominee"] = "M1" if sum(R[a]["M1 merged"]["score"] for a in ("btc", "gold")) > sum(R[a]["M2 score"] for a in ("btc", "gold")) else "M2"
json.dump(R, open(f"{Wd.HERE}/out/trained.json", "w"), indent=1, default=float)
print("nominee", R["nominee"], round(time.time() - t0))
for a in ("btc", "gold"):
    for nm, r in R[a].items(): print(a, nm, r if not isinstance(r, dict) else {**{k: round(v, 2) for k, v in r.get("settings", {}).items()}, **{"VAL": r["val_gain"], "restarts": r.get("restarts"), "score": r.get("score")}})
