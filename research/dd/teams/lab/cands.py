"""Team lab's own clones. Settings: PLAN.md. Every rule uses prices up to the decision mark only."""
import sys, os, json, zlib; sys.path.insert(0, "/home/user/mint/research/dd")
from dd import *
HL = os.path.dirname(os.path.abspath(__file__))
def size70(M): c = mint(M); return dict(wb=.7 * c["wb"], wg=.7 * c["wg"])
def nobrake(M): return dict(wb=btc_hold(M, brake=(.15, 1.)), wg=gold_hold(M, brake=(.15, 1.)))
@njit(cache=True)
def _ddctl(wb, wg, r6, rg, D, lo, win, step):
    n = len(wg); m = np.ones(n); eq = np.ones(n + 1); cur = 1.; pg = 0.
    for i in range(n):
        pk = eq[max(0, i - win):i + 1].max(); t = max(lo, 1 - (1 - eq[i] / pk) / D)
        if abs(t - cur) >= step or (t == 1. and cur < 1): cur = t
        m[i] = cur; x = 0.
        for h in range(4): x += .5 * cur * wb[4 * i + h] * r6[4 * i + h]
        eq[i + 1] = eq[i] * (1 + x + .5 * pg * rg[i]); pg = cur * wg[i]
    return m
def _rg(M): return np.r_[0., M.pg[1:] / M.pg[:-1] - 1]
def ddctl(M, D=.20, lo=.25): c = mint(M); m = _ddctl(c["wb"], c["wg"], M.r6, _rg(M), D, lo, 365, .1); return dict(wb=c["wb"] * np.repeat(m, 4), wg=c["wg"] * m)
@njit(cache=True)
def _vt(wb, wg, b, g, lam, tgt, cap, step):
    n = len(wg); m = np.ones(n); vb = b[1] ** 2; vg = 1e-4; cv = 0.; cur = 1.
    for i in range(n):
        if i > 0: vb = lam * vb + (1 - lam) * b[i - 1] ** 2; vg = lam * vg + (1 - lam) * g[i - 1] ** 2; cv = lam * cv + (1 - lam) * b[i - 1] * g[i - 1]
        x, y = .5 * wb[4 * i], .5 * wg[max(i - 1, 0)]; v = (max(x * x * vb + y * y * vg + 2 * x * y * cv, 1e-12) * 365) ** .5; t = min(tgt / v, cap)
        if abs(t - cur) >= step: cur = t
        m[i] = cur
    return m
def voltgt(M, tgt=.12): c = mint(M); d = M.p6[4::4] / M.p6[:-1:4] - 1; m = _vt(c["wb"], c["wg"], d, _rg(M), .5 ** (1 / 20), tgt, 1.25, .1); return dict(wb=np.minimum(c["wb"] * np.repeat(m, 4), 1), wg=np.minimum(c["wg"] * m, 1))
@njit(cache=True)
def _cat(w, p, loss, wait):
    o = w.copy(); out = -1; px = 0.
    for t in range(4, len(w)):
        if out >= 0 and (p[t] > px or t - out >= wait): out = -1
        if w[t] > 0 and p[t] / p[t - 4] - 1 <= -loss: out = t; px = p[t]
        if out >= 0: o[t] = 0.
    return o
def catstop(M, loss=.12, wait=40): c = mint(M); return dict(wb=_cat(c["wb"], M.p6[:-1], loss, wait), wg=c["wg"])
def ensemble(M, looks=(20, 30, 45), av=((40, 160), (50, 200), (60, 240))): return dict(wb=btc_hold(M, sig=np.mean([btc_sig(M, k) for k in looks], 0)), wg=gold_hold(M, sig=np.mean([gold_sig(M, *a) for a in av], 0)))
def _size(M, tgt=.4): return np.minimum(tgt / (btc_vol(M) * 365 ** .5), 1)
def _trim(M, cut=.5):
    p = M.p6[:-1]; z = np.zeros(len(p)); z[120:] = np.log(p[120:] / p[:-120]) / (btc_vol(M)[120:] * 30 ** .5); return 1 - cut * np.clip((np.nan_to_num(z) - 1.5) / 1.5, 0, 1)
def stretch(M, cut=.5): return dict(wb=btc_hold(M, size=_size(M) * _trim(M, cut)), wg=gold_hold(M))
PL = json.load(open(f"{HL}/placebo.json")) if os.path.exists(f"{HL}/placebo.json") else dict(share=.3, days=5., level=.8)
@njit(cache=True)
def _chain(u, a, b, level):
    f = np.ones(len(u)); on = False
    for i in range(len(u)): on = (u[i] >= b) if on else (u[i] < a); f[i] = level if on else 1.
    return f
def placebo(M): b = 1 / (4 * PL["days"]); a = b * PL["share"] / (1 - PL["share"]); return dict(wb=btc_hold(M, size=_size(M) * _chain(np.random.default_rng([zlib.crc32(M.name.encode()), 5]).random(4 * M.n), a, b, PL["level"])), wg=gold_hold(M))
def param(v):
    dd_, cut, tgt, sp, tr = v
    def f(M): s = btc_sig(M) if sp < .02 else np.mean([btc_sig(M, k) for k in (max(5, round(30 / (1 + sp))), 30, round(30 * (1 + sp)))], 0); return dict(wb=btc_hold(M, sig=s, size=_size(M, tgt) * _trim(M, tr), brake=(dd_, cut)), wg=gold_hold(M, brake=(dd_, cut)))
    return f
CANDS = dict(SIZE70=size70, NOBRAKE=nobrake, DDCTL=ddctl, VOLTGT=voltgt, CATSTOP=catstop, ENSEMBLE=ensemble, STRETCH=stretch, PLACEBO=placebo)
if os.path.exists(f"{HL}/learned.json"): CANDS["LEARNED"] = param(json.load(open(f"{HL}/learned.json"))["best"])
