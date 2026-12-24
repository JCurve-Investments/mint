"""Shadow Clones: made-up linked markets. (1) a clue whose meaning drifts; from which speed does learning beat its frozen twin? (2) false alarms with no clue; (3) chance to see a true gain. Method only, never evidence."""
from base import *; import lib, time
T, n = 1066, 20; lib.WED = pd.date_range("2005-01-05", periods=T, freq="W-WED"); FZ = str(lib.WED[416])[:10]; t0 = time.time(); O = {}
def world(seed, rho, H):
    """H: years after which half of the clue's old meaning is gone (None: it never changes)."""
    g = np.random.default_rng(seed); mem = g.uniform(.3, .95, K); c = np.sqrt(.3); e = c * g.standard_normal((T, 1, K)) + .7 ** .5 * g.standard_normal((T, n, K)); X = np.zeros((T, n, K)); X[0] = e[0]
    for t in range(1, T): X[t] = mem * X[t - 1] + (1 - mem ** 2) ** .5 * e[t]
    B = np.zeros((T, K)); q = g.standard_normal(K); a = .5 ** (1 / (52 * H)) if H else 1.
    for t in range(T): B[t] = q / np.linalg.norm(q); q = a * q + (1 - a * a) ** .5 * g.standard_normal(K)
    f = g.standard_t(4, T) / 2 ** .5; u = g.standard_t(4, (T, n)) / 2 ** .5; z = .5 * f[:, None] + .75 ** .5 * u + rho * np.einsum("tnk,tk->tn", X, B)
    for t in g.integers(0, T, 5): z[t] -= g.uniform(2, 6)
    lv = np.zeros(T)
    for t in range(1, T): lv[t] = .96 * lv[t - 1] + .12 * g.standard_normal()
    vol = .02 * np.exp(lv - .1)[:, None] * np.linspace(.6, 1.6, n)[None]; r = np.clip(z * vol * 5 ** .5, -.6, 1.); y = np.clip(z, -3, 3); y = (pd.DataFrame(y) - pd.DataFrame(y).expanding(26).mean().shift(2).fillna(0)).values; return dict(X=X.astype("float32"), y=y, ret=r, v=vol, live=np.ones((T, n), bool), cost=np.full(n, .0005), coin=False, h=5, m=np.arange(n), g=np.array(["w"] * n))
s0 = 468
def exam(rho, H, N, base):
    R = {}
    for w in range(N):
        p = world(base + w, rho, H); A, c = lib.moments(p, 5.); F = {"pooled frozen": lib.apply(p, lib.pooled(A, c, "frozen", freeze=FZ)), "pooled monthly": lib.apply(p, lib.pooled(A, c, "monthly")), "pooled forgetting": lib.apply(p, lib.pooled(A, c, "forget")), "own frozen": own(p, "frozen", years=8)[0], "own monthly": own(p, "monthly", years=8)[0]}; k = {m: book(p, standard(f))[s0:] for m, f in F.items()}
        for a, z in (("pooled monthly", "pooled frozen"), ("pooled forgetting", "pooled frozen"), ("own monthly", "own frozen")): q = compare(k[a], k[z]); R.setdefault(f"{a} minus frozen", []).append((q["gain"], q["se"], q["p"], q["hi"], SR(k[a])))
    return {m: dict(gain=float(np.mean([x[0] for x in v])), error=float(np.std([x[0] for x in v]) / len(v) ** .5), true_spread=float(np.std([x[0] for x in v])), claimed_error=float(np.mean([x[1] for x in v])), seen=float(np.mean([x[2] < .05 for x in v])), range_too_low=float(np.mean([x[3] < 0 for x in v])), learner_sr=float(np.mean([x[4] for x in v]))) for m, v in R.items()}
O["no clue"] = exam(0., None, 60, 8200001); print("no clue", {m: {a: round(b_, 2) for a, b_ in v.items()} for m, v in O["no clue"].items()}, round(time.time() - t0), flush=True)
for i, rho in enumerate((.03, .05, .08)):
    for j, H in enumerate((None, 10, 3, 1)): k = f"link {rho}, half gone after {H or 'never'} years"; O[k] = exam(rho, H, 16, 8210001 + 1000 * (4 * i + j)); print(k, {m.replace(" minus frozen", ""): f"{v['gain']:+.2f} ({v['error']:.2f}) seen {v['seen']:.0%} own SR {v['learner_sr']:.2f}" for m, v in O[k].items()}, round(time.time() - t0), flush=True)
save("shadow", O)
