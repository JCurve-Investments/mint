"""Laboratory LV: MINT's rule on the bench's exam worlds (same maker as bench 'wild' and 'shock'), sized with a hidden volatility clue of rising quality. Says what a forecast improvement of a given size would be worth, never that the market contains it."""
from vl import *
def make(n, seed, shock=False, T=3650):
    g = np.random.default_rng(seed); N = T + b.WARM; R, S = [], []
    for base, sr, lev in ((.036, .85, .1), (.0082, .45, 0.)):
        a = np.zeros(n); d = g.standard_normal(n); r = np.zeros((n, N)); s = np.zeros((n, N)); e = g.standard_t(4, (n, N)) / 2 ** .5; u = g.standard_normal((n, N, 2))
        for t in range(N): a = .975 * a + .16 * u[:, t, 0]; d = .992 * d + .126 * u[:, t, 1]; s[:, t] = base * np.exp(a - .32); r[:, t] = s[:, t] * (e[:, t] + (sr + 1.3 * d) / 19.1)
        if shock:
            for i in range(n):
                for t in g.integers(b.WARM, N - 5, 4): r[i, t:t + 1 + g.integers(0, 3)] += (-g.uniform(.12, .3) if base > .02 else -g.uniform(.02, .06))
        R.append(np.clip(r, -.6, .6)); S.append(s)
    return R, S
def old(r): v = np.zeros_like(r); v[:, 1] = r[:, 0] ** 2 + 1e-6; return np.stack([v[:, 1]] * 2, 1) if 0 else _ew(r)
def _ew(r):
    v = np.full_like(r, 1e-4); v[:, 1] = r[:, 0] ** 2 + 1e-6
    for t in range(2, r.shape[1]): v[:, t] = .966 * v[:, t - 1] + .034 * r[:, t - 1] ** 2
    return v
def run(g, n=150, seed=7000001, shock=False, late=0, cm=1.):
    """g: share of the way (in logs) from today's average to the true volatility of that day."""
    (rb, rg), (sb, sg) = make(n, seed, shock); hb, hg = b.rule(rb, rg); base = new = 0.; Q = []
    for h, r, s, c in ((hb, rb, sb, b.COST["btc"]), (hg, rg, sg, b.COST["gold"])):
        v = _ew(r); tr = np.log(np.c_[np.repeat(s[:, :1], late, 1), s[:, :s.shape[1] - late]] ** 2); f = np.exp((1 - g) * np.log(v) + g * tr); m = np.clip(np.sqrt(v / f), 0, 2); w = np.minimum(h * m, .85); t_ = lambda x: np.abs(np.diff(x, axis=1, prepend=0)); base = base + .5 * (h * r - t_(h) * c); new = new + .5 * (w * r - t_(w) * c * cm)
        y = (s ** 2)[:, b.WARM:]; q = lambda z: (y / z - np.log(y / z) - 1).mean(); k = lambda z: z * (y / z).mean(); Q.append(q(k(v[:, b.WARM:])) - q(k(f[:, b.WARM:])))
    base, new = base[:, b.WARM:], new[:, b.WARM:]; k = base.std(1) / new.std(1); G = 36500 * (new.mean(1) * k - base.mean(1)); d = new * k[:, None] - base; T = d.shape[1]; bl = d[:, :T // 91 * 91].reshape(n, -1, 91).mean(2); tt = bl.mean(1) / bl.std(1).clip(1e-12) * bl.shape[1] ** .5; o = np.argsort(-base[:, :3630].reshape(n, -1, 30).sum(2), 1)[:, :24]; p = lambda x: np.take_along_axis(x[:, :3630].reshape(n, -1, 30).sum(2), o, 1).sum()
    return dict(gain=round(float(G.mean()), 2), se=round(float(G.std() / n ** .5), 2), worlds_better=round(float((G > 0).mean()), 2), found=round(float((tt > 1.67).mean()), 2), kept_best_months=round(100 * float(p(new * k[:, None]) / p(base)), 0), qlike_gain=round(float(np.mean(Q)), 4))
if __name__ == "__main__":
    O = {}
    for nm, g, kw in (("none", 0., {}), ("weak", .1, {}), ("moderate", .25, {}), ("strong", .5, {}), ("perfect", 1., {}), ("perfect_late", 1., dict(late=1)), ("perfect_double_cost", 1., dict(cm=2.)), ("perfect_in_crashes", 1., dict(shock=True))): O[nm] = run(g, **kw); print(nm, O[nm], flush=True)
    save("lab_vol", dict(format="size (hidden volatility clue; LV, team extension of lab_clue)", asset="btc and gold", horizon_days=1, worlds=150, maker="wild/shock (final exam)", seed=7000001, results=O))
