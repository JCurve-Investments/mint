"""M3 structural: the same hidden clue in every use. What share of its value reaches the account?"""
from mlib import *
from m1 import base
def run(world, n, seed, h, hl):
    rb, rg, hb, hg, ba, legb = base(world, n, seed); N, T = rb.shape; g = np.random.default_rng(seed + h); v = pd.DataFrame(rb.T).ewm(halflife=20, min_periods=5).std().shift(1).bfill().values.T; y = np.clip(rb / v, -6, 6); cs = np.c_[np.zeros(N), np.cumsum(y, 1)]; F = np.zeros((N, T)); F[:, :T - h] = (cs[:, h + 1:] - cs[:, 1:T - h + 1]) / h ** .5; F = (F - F.mean(1, keepdims=True)) / F.std(1, keepdims=True); X, _ = b._clue(g, N, T, hl, 1.); O = {}; vb = ba.std(1, keepdims=True)
    eq = lambda new: float((36500 * (new.mean(1) / new.std(1) * vb[:, 0] - ba.mean(1))).mean()); sr = lambda x: float((x.mean(1) / x.std(1)).mean() * 365 ** .5)
    for k in (0., .03, .07, .15):
        z = np.clip(k * F + (1 - k * k) ** .5 * X, -2.5, 2.5); lag = lambda q, l=1: np.c_[np.zeros((N, l)), q[:, :-l]]; zz = lag(z); r = {}; r["ideal_sr"] = sr(zz * y)
        def book(q, cm=1.):
            w = np.clip(q * .10 / 365 ** .5 / np.maximum(v, 1e-4), -1.5, 1.5); return w * rb - np.abs(np.diff(w, axis=1, prepend=0)) * .001 * cm
        sm = pd.DataFrame(z.T).ewm(halflife=2).mean().values.T; ho = pd.DataFrame(z.T).rolling(max(1, h // 3), min_periods=1).mean().values.T; q_ = max(1, h // 3); ho = ho[:, np.arange(T) // q_ * q_]
        thr = np.zeros_like(z); p = np.zeros(N)
        for t in range(T): p = np.where(np.abs(z[:, t] - p) > 1.0, z[:, t], p); thr[:, t] = p                           # no-trade band
        for nm, q in (("direction", sm), ("t1_hold", ho), ("band", thr)):
            s = book(lag(q)); s0 = book(lag(q), 0.); r[nm + "_gross_sr"] = sr(s0); r[nm + "_net_sr"] = sr(s); r[nm] = eq(ba + s * .2 * vb / s.std(1, keepdims=True)); m, sd = s.mean(1) / s.std(1) * 365 ** .5, 1; S = ba.mean(1) / ba.std(1) * 365 ** .5; r[nm + "_best_size"] = float((vb[:, 0] * 100 * 365 ** .5 * (np.sqrt(S ** 2 + np.maximum(m, 0).mean() ** 2) - S)).mean()) if m.mean() > 0 else 0.
        for f in ("size", "filter", "derisk", "boost"):
            w = np.minimum(hb * b.policy(zz, f), .85); q = np.where(hb > 1e-9, w / np.maximum(hb, 1e-9), 1.); tr = np.abs(np.diff(w - hb, axis=1, prepend=0)); d = .5 * legb * (q - 1); r[f + "_gross"] = eq(ba + d); r[f] = eq(ba + d - .5 * tr * .001); a = d - .5 * tr * .001; r[f + "_added_risk"] = float((a.std(1) / vb[:, 0]).mean())
        O[f"{k:.2f}"] = r
    return O
R = {}
for w in ("real", "wild"):
    for h, hl in ((1, 1), (5, 5), (20, 20)): R[f"{w}_h{h}"] = run(w, 200, dict(real=41, wild=51)[w], h, hl); print(w, h); print(pd.DataFrame(R[f"{w}_h{h}"]).round(2).to_string(), flush=True)
save("M3_structural", R)
