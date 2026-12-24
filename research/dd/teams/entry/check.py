"""Checks before any result: no rule may see the future; the books with a neutral rule equal MINT; speed; made-up market runs."""
import time, sys; sys.path.insert(0, "/home/user/mint/research/dd/teams/entry"); from cands import *
M = real(); b = mint(M); print("neutral equals MINT", np.abs(books(M, lambda p, s: np.ones(len(p))) - b["wb"]).max(), np.abs(gbook(M, lambda p, s: np.ones(len(p))) - b["wg"]).max())
rng = np.random.default_rng(3); C = {**CANDS, **{f"{a}/{k}": f for a, d in NEIGH.items() for k, f in d.items()}}; base = {k: f(M) for k, f in C.items()}; bad = 0
for d in rng.integers(150, M.n - 5, 6):
    for h in (0, 1, 2, 3):
        t = 4 * d + h; p = M.p6.copy(); p[t + 1:] *= np.exp(np.cumsum(rng.normal(0, .03, len(p) - t - 1))); g = M.pg.copy(); g[d + 1:] *= np.exp(np.cumsum(rng.normal(0, .01, M.n - d - 1))); N = make(p, M.t6, g, M.dec, M.ir, M.fund)
        for k, f in C.items() if h == 1 else CANDS.items(): x = f(N); bad += np.abs(x["wb"][:t + 1] - base[k]["wb"][:t + 1]).max() > 1e-12 or np.abs(x["wg"][:d + 1] - base[k]["wg"][:d + 1]).max() > 1e-12
print("rules that saw the future:", int(bad))
q = np.exp(np.cumsum(rng.normal(0, .03, 1500))); b2 = 0
for k, f in PANEL.items():
    for kind, ppy in (("coin", 365), ("fund", 252)):
        z = q.copy(); z[901:] *= np.exp(np.cumsum(rng.normal(0, .03, 599))); u, v = f(q, ppy, kind), f(z, ppy, kind); u, v = [np.nan_to_num(x["want"] if isinstance(x, dict) else x)[:901] for x in (u, v)]; b2 += np.abs(u - v).max() > 1e-12
print("panel rules that saw the future:", int(b2))
S = make(100 * np.exp(np.cumsum(rng.normal(0, .015, len(M.p6)))), M.t6, M.pg, M.dec, M.ir, name="made up")
for k, f in CANDS.items(): t = time.time(); x = f(S); y = account(S, x); a = time.time() - t; w = base[k]["wb"]; print(k, round(a, 2), "s; days with other holding than MINT", round(100 * float((np.abs(w - b["wb"]) > 1e-9).mean()), 1), "% finite", np.isfinite(y).all())
