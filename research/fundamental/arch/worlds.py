"""Every design in made-up worlds (10 years, 200 paths). Points a year against MINT's rule at equal risk; average over worlds and its error."""
from lib import *; sys.path.insert(0, '/home/user/mint/research/p226'); import bench as b
W0 = b.WARM
def fsd(r):
    v = np.zeros(len(r)) + 1e-4; S = np.zeros_like(r)
    for t in range(r.shape[1]): v = .966 * v + .034 * r[:, t] ** 2 if t else r[:, 0] ** 2 + 1e-6; S[:, t] = np.sqrt(v)
    return S
sh = lambda x, k=1: np.c_[np.zeros((len(x), k)), x[:, :-k]]
def zs(r, s, btc, sp=None):
    lp = np.cumsum(np.log1p(r), 1)
    if btc: L = sp or 30; z = np.zeros_like(r); z[:, L:] = (lp[:, L:] - lp[:, :-L]) / (s[:, L:] * L ** .5); return z
    a, c = sp or (50, 200); p = np.exp(lp); C = np.cumsum(np.c_[np.zeros(len(p)), p], 1); z = np.zeros_like(r); A_ = (C[:, c:] - C[:, c - a:-a if a else None][:, :C.shape[1] - c]) / a; B_ = (C[:, c:] - C[:, :-c]) / c; z[:, c - 1:] = (A_ / B_ - 1) / (s[:, c - 1:] * kgap(a, c)); return z
def abst(z): 
    o = np.zeros_like(z); s = np.zeros(len(z), bool)
    for t in range(z.shape[1]): s = np.where(s, z[:, t] > .25, z[:, t] > .5); o[:, t] = s
    return o
def leg(r, F, s, btc, cost, cap=.85):
    tv, pp = (.4, 365) if btc else (.12, 252); h = sh(np.minimum(np.minimum(tv / (s * pp ** .5), 1) * F, cap)); return h * r - np.abs(np.diff(h, axis=1, prepend=0)) * cost, h
def shock(r, k, hl=40):      # planted trend memory
    s = r.std(1); f = np.zeros(len(r)); r = r.copy(); ph = .5 ** (1 / hl)
    for t in range(1, r.shape[1]): f = ph * f + (1 - ph) * r[:, t - 1] / s; r[:, t] += k * f * s
    return np.clip(r, -.6, .6)
def pts(new, base, W=W0):
    n, o = new[:, W:], base[:, W:]; g = 36500 * (n.mean(1) / np.maximum(n.std(1), 1e-9) * o.std(1) - o.mean(1)); return [round(float(g.mean()), 2), round(float(g.std() / len(g) ** .5), 2), round(float((g > 0).mean()), 2)]
KIND = dict(none=(1, 0., 0.), drift=(1, 1., 0.), weak=(1, 1., .15), strong=(1, 1., .45), reverting=(1, 1., -.35), blocks=(2, 1., 0.))
def make(kind, seed, n=200):
    mode, mu, k = KIND[kind]; g = np.random.default_rng(seed); rb, rg = b.worlds('blocks' if mode == 2 else 'wild', n, seed); o = []
    for r in (rb, rg):
        if mode == 1: r = np.take_along_axis(r, np.argsort(g.random(r.shape), 1), 1); r = r - (1 - mu) * r.mean(1, keepdims=True)
        if mode == 1 and mu: r = r - r.mean(1, keepdims=True) + r.std(1, keepdims=True) * .5 / 19.1      # same modest drift everywhere: Sharpe .5
        o.append(shock(r, k) if k else r)
    return o
O = {}
for j, kind in enumerate(KIND):
    rb, rg = make(kind, 9100 + j); sb, sg = fsd(rb), fsd(rg); zb, zg = zs(rb, sb, 1), zs(rg, sg, 0); f = lambda Fb, Fg: (leg(rb, Fb, sb, 1, .001), leg(rg, Fg, sg, 0, .0005)); (lb, hb), (lg, hg) = f(zb > 0, zg > 0); base = .5 * lb + .5 * lg; D = {}
    two = lambda Fb, Fg: (lambda x: .5 * x[0][0] + .5 * x[1][0])(f(Fb, Fg)); D['always hold'] = two(np.ones_like(rb), np.ones_like(rg)); D['proportional (C1)'] = two(np.clip(zb, 0, 2), np.clip(zg, 0, 2)); D['abstain weak (C2)'] = two(abst(zb), abst(zg))
    Zb = [zs(rb, sb, 1, L) for L in (10, 30, 90, 180)]; Zg = [zs(rg, sg, 0, x) for x in ((25, 100), (50, 200), (100, 400))]; D['vote of speeds'] = two(np.mean([z > 0 for z in Zb], 0), np.mean([z > 0 for z in Zg], 0)); D['speeds, proportional'] = two(np.mean([np.clip(z, 0, 2) for z in Zb], 0), np.mean([np.clip(z, 0, 2) for z in Zg], 0))
    ob, og = hb > 0, hg > 0; D['idle budget'] = .5 * lb * np.where(ob & ~og, 1.5, 1) + .5 * lg * np.where(og & ~ob, 1.5, 1)
    roll = lambda x, n: pd.DataFrame(x.T).rolling(n, min_periods=60).std().shift(2).bfill().values.T; roll_m = lambda x, n: pd.DataFrame(x.T).rolling(n, min_periods=60).mean().shift(2).bfill().values.T
    i = np.arange(rb.shape[1]) // 21 * 21; vb, vg = roll(lb, 250)[:, i] + 1e-6, roll(lg, 250)[:, i] + 1e-6; w = np.clip((1 / vb) / (1 / vb + 1 / vg), .2, .8); D['equal risk split'] = w * lb + (1 - w) * lg; mb, mg = roll_m(lb, 1000)[:, i] / vb, roll_m(lg, 1000)[:, i] / vg; c = .75 * (mb + mg) / 2; mb, mg = np.maximum(c + .25 * mb, .002), np.maximum(c + .25 * mg, .002); w = np.clip((mb / vb) / (mb / vb + mg / vg), .2, .8); D['shrunken mean-variance'] = w * lb + (1 - w) * lg
    D['performance gate'] = .5 * lb * np.where(roll_m(lb, 180) < 0, .5, 1) + .5 * lg * np.where(roll_m(lg, 180) < 0, .5, 1)
    O[kind] = {k: pts(v, base) for k, v in D.items()}; O[kind]['MINT rule itself, points a year'] = round(36500 * base[:, W0:].mean(), 2)
    # many markets, equal risk units, gold-type rule. Links between markets .2 through a common move
    if kind != 'blocks':
        n, N = 60, 24; R = [make(kind, 9500 + 50 * j + m, n)[m % 2] for m in range(N)]; X = []
        for r in R: s = fsd(r); z = zs(r, s, 0); X.append((r, s, z))
        z = np.stack([x[2] for x in X]); s = np.stack([x[1] for x in X]); r = np.stack([x[0] for x in X]); wk = np.arange(z.shape[2]) // 5 * 5; z, s = z[:, :, wk], s[:, :, wk]
        def port(ms, how):
            q = z[ms]; on = q > 0; a = np.where(on, q, 0); nn = on.sum(0)
            if how == 'top': rk = np.argsort(np.argsort(-a, 0), 0); w = ((rk < np.ceil(nn / 3)) & on) * 1.
            else: w = on * 1. if how == 'eq' else np.minimum(a, 3)
            t = w.sum(0); w = np.where(t > 0, w / np.where(t > 0, t, 1) * nn, 0) / s[ms]; h = np.concatenate([np.zeros((*w.shape[:2], 2)), w[:, :, :-2]], 2); return (h * r[ms]).sum(0) - np.abs(np.diff(h, axis=2, prepend=0)).sum(0) * .0005
        srp = lambda x: round(float(np.mean(x[:, W0:].mean(1) / x[:, W0:].std(1)) * 365 ** .5), 3); O[kind]['many markets: Sharpe'] = dict({f'{k} equal': srp(port(np.arange(k), 'eq')) for k in (1, 2, 6, 12, 24)}, top_third_24=srp(port(np.arange(24), 'top')), proportional_24=srp(port(np.arange(24), 'prop')))
    print(kind, json.dumps(O[kind]), flush=True)
save('worlds', O)
