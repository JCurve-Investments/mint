"""TECH-1 B4 and B6. A convolutional net reads 60-bar chart pictures; a number reader (trees on ordinary facts) is its rival; B6 = do all formations together add to trend facts.
usage: picture.py practice | exam (exam = the net and trees refitted on all practice data with practice's settings, scored once)"""
import time
from context import *
import jax, jax.numpy as jnp, optax
BW, BH, VB = 60, 40, 10                                                     # picture: 60 bars, 40 rows of price (high-low bar, close brighter), 10 rows of volume
def raw():
    f = f"{R}/bars.npz"
    if os.path.exists(f): return np.load(f)
    P = pd.read_parquet(f"{R}/panel.parquet", columns=["m", "seg", "i", "date", "c"]); d = load().drop_duplicates(["m", "date"])[["m", "date", "h", "l", "c", "turn"]].rename(columns={"c": "cc"}); q = P.merge(d, on=["m", "date"], how="left"); c = q.c.values; hi = np.fmax(np.log(q.h.clip(lower=1e-12)).values, c); lo = np.fmin(np.log(q.l.clip(lower=1e-12)).values, c); bad = ~(hi - lo < .5); hi[bad] = c[bad]; lo[bad] = c[bad]
    np.savez(f, c=c.astype("f4"), h=hi.astype("f4"), l=lo.astype("f4"), v=np.log1p(np.nan_to_num(q.turn.values)).astype("f4")); return np.load(f)
@njit(cache=True)
def paint(c, h, l, v, e, out):
    for q in range(len(e)):
        a = e[q] - 59; lo, hi = 1e9, -1e9; vm = 0.
        for t in range(a, e[q] + 1): lo = min(lo, l[t]); hi = max(hi, h[t]); vm = max(vm, v[t])
        s = 39 / max(hi - lo, 1e-9)
        vmin = 1e9
        for t in range(a, e[q] + 1): vmin = min(vmin, v[t])
        for j in range(60):
            t = a + j; y0, y1, yc = int((l[t] - lo) * s), int((h[t] - lo) * s), int((c[t] - lo) * s)
            for y in range(y0, y1 + 1): out[q, y, j] = 110
            out[q, yc, j] = 255
            if vm > vmin:
                for y in range(int(9 * (v[t] - vmin) / (vm - vmin)) + 1): out[q, 40 + y, j] = 180
def pics(Z, e): o = np.zeros((len(e), BH + VB, BW), np.uint8); paint(Z["c"], Z["h"], Z["l"], Z["v"], e, o); return o
def net(key):
    k = jax.random.split(key, 5); n = lambda k, s: jax.random.normal(k, s) * (2 / np.prod(s[:-1])) ** .5; return dict(a=n(k[0], (5, 3, 1, 12)), b=n(k[1], (5, 3, 12, 24)), c=n(k[2], (3, 3, 24, 32)), d=n(k[3], (32 * 4 * 8, 32)), e=n(k[4], (32, 1)) * .1, ba=jnp.zeros(12), bb=jnp.zeros(24), bc=jnp.zeros(32), bd=jnp.zeros(32), be=jnp.zeros(1))
def fwd(w, x, key=None):
    x = x[..., None].astype(jnp.float32) / 255
    for a, b, s in (("a", "ba", (2, 2)), ("b", "bb", (3, 2)), ("c", "bc", (2, 2))): x = jax.nn.leaky_relu(jax.lax.conv_general_dilated(x, w[a], s, "SAME", dimension_numbers=("NHWC", "HWIO", "NHWC")) + w[b], .01)
    x = x.reshape(len(x), -1)[:, :32 * 4 * 8]
    if x.shape[1] < 32 * 4 * 8: x = jnp.pad(x, ((0, 0), (0, 32 * 4 * 8 - x.shape[1])))
    x = jax.nn.leaky_relu(x @ w["d"] + w["bd"], .01)
    if key is not None: x = x * jax.random.bernoulli(key, .5, x.shape) * 2
    return (x @ w["e"] + w["be"])[:, 0]
def train(Z, e, y, ev=None, seed=0, ep=3, bs=256):
    w = net(jax.random.PRNGKey(seed)); op = optax.adamw(5e-4, weight_decay=1e-2); st = op.init(w); loss = lambda w, x, y, k: ((fwd(w, x, k) - y) ** 2).mean(); g = np.random.default_rng(seed); key = jax.random.PRNGKey(seed + 9)
    @jax.jit
    def step(w, st, x, y, k): l, d = jax.value_and_grad(loss)(w, x, y, k); u, st = op.update(d, st, w); return optax.apply_updates(w, u), st, l
    t0 = time.time()
    for q in range(ep):
        o = g.permutation(len(e)); L = []
        for b in range(0, len(o) - bs + 1, bs): j = o[b:b + bs]; key, k = jax.random.split(key); w, st, l = step(w, st, pics(Z, e[j]), y[j].astype(np.float32), k); L.append(l)
        print(f"epoch {q} loss {float(np.mean(L)):.4f} {time.time() - t0:.0f}s", flush=True)
    return w
def score(Z, e, w): f = jax.jit(fwd); return np.concatenate([np.asarray(f(w, pics(Z, e[b:b + 2048]))) for b in range(0, len(e), 2048)])
NUM = ["r5", "r20", "r60", "r250", "from_high", "from_low", "vol_ratio", "turn50", "vol", "vol_break"]
def data():
    P = pd.read_parquet(f"{R}/panel.parquet"); B = trend_fit(P); X = np.c_[np.ones(len(P)), P[FACTS].fillna(0).values]; P["ya"] = np.nan
    for g in ("share", "other", "coin"): j = (P.kind == g).values; P.loc[j, "ya"] = P.y10x.values[j] - X[j] @ B[g, "y10x"]
    E = pd.read_parquet(f"{R}/events.parquet"); E = E[E["pat"] < 16]; key = P.m + "|" + P.seg.astype(str); s0 = pd.Series(np.arange(len(P)), key).groupby(level=0).first(); F = np.zeros((len(P), 32), np.float32); base = s0.reindex(E.m + "|" + E.seg.astype(str)).values
    a = (E.keep1 == 1).values; F[(base[a] + E.t1.values[a]).astype(int), E["pat"].values[a].astype(int)] = 1; b = ((E.keep2 == 1) & (E.brk == 1)).values; F[(base[b] + E.t2.values[b]).astype(int), 16 + E["pat"].values[b].astype(int)] = 1; n = P.i.values; G = F.copy()
    for k in range(1, 5): Q = np.zeros_like(F); Q[k:] = F[:-k]; Q[n < k] = 0; G = np.maximum(G, Q)
    return P, G
def run(P, G, tr, te, seeds, ep):
    Z = {k: v for k, v in raw().items()}; ok = (P.i.values >= 260) & P.liquid.values & np.isfinite(P.ya.values); a = np.flatnonzero(tr & ok); b = np.flatnonzero(te & ok); g = np.random.default_rng(0); day = P.date.values.astype("datetime64[D]").astype(int); a = a[(day[a] + pd.factorize(P.m.values[a])[0]) % 5 == 0]; b = b[day[b] % 7 == 6]    # every fifth day to learn, Wednesdays to score
    y = P.ya.values.clip(-3, 3); print(len(a), len(b), flush=True); N = P[NUM].values; m2 = HR(max_iter=150, learning_rate=.04, max_leaf_nodes=16, min_samples_leaf=500, l2_regularization=20, random_state=0).fit(N[a], y[a]); s2 = m2.predict(N[b]); s1 = np.mean([score(Z, b, train(Z, a, y[a], seed=s, ep=ep)) for s in range(seeds)], 0)
    mo = P.date.dt.strftime("%Y%m").values[b]; Y = P.ya.values[b]; O = {}; O["B4 picture reader"] = link(s1, Y, mo); O["number reader"] = link(s2, Y, mo); r1, r2 = rankdata(s1), rankdata(s2); c = np.corrcoef(r1, r2)[0, 1]; O["likeness of the two readers"] = float(c); O["B4 picture beyond numbers"] = link(r1 - c * r2, Y, mo)
    for n, s in (("picture", s1), ("numbers", s2)):                                                                   # long best tenth, short worst tenth, by group and day, 10 sessions, after costs
        q = pd.DataFrame(dict(d=P.date.values[b], g=P.kind.values[b], s=s, r=100 * P.raw10.values[b], c=100 * P.kind.map(COST).values[b])); q = q.join(q.groupby(["d", "g"]).s.rank(pct=True).rename("k")); u = q[(q.k > .9) | (q.k <= .1)]; v = (np.where(u.k > .9, u.r, -u.r) - 2 * u.c); z = v.groupby([u.d, u.g]).mean().dropna(); O[f"{n}: best tenth against worst, % per trade after costs"] = {g: boot(x.values, pd.Series(x.index.get_level_values(0)).dt.strftime("%Y%m").values, 3000) for g, x in z.groupby(level=1)}
    A = np.flatnonzero(tr & ok); X = np.c_[np.ones(len(A)), G[A]]; k = P.kind.values; mu = X.T @ X; w = np.linalg.solve(mu + 200 * np.eye(33), X.T @ y[A]); T = np.flatnonzero(te & ok); T = T[G[T].sum(1) > 0]; O["B6 all formations beyond trend facts"] = link(G[T] @ w[1:], P.ya.values[T], P.date.dt.strftime("%Y%m").values[T]); O["B6 weights"] = dict(zip([f"{n}, shape" for n in NAMES] + [f"{n}, breakout" for n in NAMES], w[1:].round(4).tolist())); return O
def practice():
    P, G = data(); k = split(P, "practice").values; cut = np.where(P.kind == "coin", np.datetime64("2020-07-01"), np.datetime64("2009-01-01")); d = P.date.values; O = run(P, G, k & (d < cut - np.timedelta64(100, "D")), k & (d >= cut), 1, 3); save("picture_practice", O); [print(a, json.dumps(b, default=float)[:300]) for a, b in O.items()]
def exam(): P, G = data(); O = run(P, G, split(P, "practice").values, split(P, "exam").values, 2, 3); save("picture_exam", O); [print(a, json.dumps(b, default=float)[:300]) for a, b in O.items()]
if __name__ == "__main__": globals()[sys.argv[1]]()
