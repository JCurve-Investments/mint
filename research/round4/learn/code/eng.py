"""LEARN part 1 engine: MINT's account for any wished Bitcoin and gold holding, fast. Clues hold the future on purpose and never leave these files."""
import os, sys, json, time
os.environ.setdefault("E8_RAW", "/tmp/e8/raw"); sys.dont_write_bytecode = True; sys.path.insert(0, "/home/user/mint/research/refine/bench")
from dd import *
OUT = "/home/user/mint/research/round4/learn/out"
def save(n, o): json.dump(clean(o), open(f"{OUT}/{n}.json", "w"), indent=1)
@njit(cache=True)
def books(px, want, nb=.2, cap=.85, dd=.15, cut=.5):
    """four books on the 6-hour grid from one wish array; average holding"""
    T = len(want); W = np.zeros(T)
    for h in range(4):
        eq = pk = 1.; w = 0.; last = -1
        for i in range(T):
            if i % 4 == h:
                if last >= 0: eq *= 1 + w * (px[i] / px[last] - 1); pk = max(pk, eq)
                t = min(want[i] * (cut if eq < (1 - dd) * pk else 1.), cap); last = i
                if abs(t - w) > nb or (t == 0 and w > 0): w = t
            W[i] += w / 4
    return W
@njit(cache=True)
def acct(wb, wg, r6, rg, f6, irn, sb, sg, dec, mult, cb0, n, cg0=.0032):
    out = np.zeros(n); pb = 0.; pgw = 0.
    for d in range(n):
        e = 1.; R1 = 0.; wd = wb[4 * d]; pw = wg[d - 1] if d else 0.
        for q in range(4):
            i = 4 * d + q; w = wb[i]; c = (cb0 + .02 * sb[i]) * mult; s = .5 * w * r6[i] - .5 * abs(w - pb) * c + .5 * (-(w - .75) * f6[d] - .01 / 1460); R1 += r6[i]; pb = w
            if q == 3:
                cg = (cg0 + .02 * sg[d]) * mult; R = .5 * wd * R1 + .5 * pw * rg[d]
                s += .5 * pw * rg[d] - .5 * abs(wg[d] - pgw) * cg + .5 * ((1 - pw) * irn[d] - pw * .004 / 365) - .5 * abs(wd * (R1 - R)) * (.0008 + .02 * sb[4 * d]) * mult - .5 * abs(pw * (rg[d] - R)) * cg * dec[d]; pgw = wg[d]
            e *= 1 + s
        out[d] = e - 1
    return out
@njit(cache=True)
def fallmed(a, r, k, starts, L, spread):
    """middle worst fall over histories made of blocks"""
    B, m = starts.shape; o = np.zeros(B); x = r + k * (a - r) - max(k - 1, 0) * spread / 365; l = np.log1p(np.maximum(x, -.99))
    for b in range(B):
        e = 0.; pk = 0.; w = 0.
        for j in range(m):
            for t in range(starts[b, j], starts[b, j] + L):
                e += l[t]
                if e > pk: pk = e
                elif pk - e > w: w = pk - e
        o[b] = 1 - np.exp(-w)
    return np.median(o)
class Sim:
    """level: None = past; number = MINT's planned growth a year (reward lowered with risk while its signals are on)"""
    def __init__(s, M, level=None, B=240, start=START):
        s.M = M; s.n = M.n; s.sb = np.nan_to_num(btc_vol(M), nan=.04); s.sg = np.nan_to_num(gold_vol(M), nan=.01); s.sig = btc_sig(M); s.size = np.minimum(.4 / (s.sb * 365 ** .5), 1); s.gsig = np.nan_to_num(gold_sig(M)); s.gsize = np.minimum(.12 / (s.sg * 252 ** .5), 1)
        s.S = np.asarray(M.days >= start); s.rg0 = np.r_[0., M.pg[1:] / M.pg[:-1] - 1]; s.f6 = M.fund / 1460; s.irn = np.maximum(M.ir, 0); s.cash = s.irn[s.S]; N = s.S.sum(); g = np.random.default_rng(11); s.st = g.integers(0, N - 91 + 1, (B, 2008 // 91)); s.r6, s.rg = M.r6.copy(), s.rg0.copy(); s.px = M.p6[:-1]
        s.wg0 = gold_hold(M); s.wb0 = books(s.px, s.sig * s.size)
        s.cut = 0.
        if level is not None:
            off = np.repeat(s.S, 4) & (s.sig == 0); k = s.sb / 2; a0 = s.M.r6 - off * k * (s.M.r6[off] / k[off]).mean(); go_ = s.S & np.r_[False, s.wg0[:-1] == 0] & s.M.dec; q = np.maximum(np.r_[s.sg[0], s.sg[:-1]], 1e-6); b0 = s.rg0 - go_ * q * (s.rg0[go_] / q[go_]).mean()     # no reward left outside MINT's own signals: a clue must not be paid for merely holding more
            on = s.sig * s.sb / 2; go = np.r_[0., (s.wg0[:-1] > 0) * s.sg[:-1]] * M.dec                # risk of 6 hours; risk of a session
            def f(k): s.r6 = a0 - k * on; s.rg = b0 - k * go; return cagr(s.run())
            lo, hi = 0., .5
            for _ in range(30): m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) > level else (lo, m)
            f(lo); s.cut = lo
        s.base = s.run(); s.sd0 = s.base.std(); s.f0 = fallmed(s.base, s.cash, 1., s.st, 91, .015); s.g0 = cagr(s.base)
    def run(s, wb=None, wg=None, mult=1., cb0=.0008): return acct(s.wb0 if wb is None else wb, s.wg0 if wg is None else wg, s.r6, s.rg, s.f6, s.irn, s.sb, s.sg, s.M.dec.astype(np.float64), mult, cb0, s.n, getattr(s, 'cg0', .0032))[s.S]
    def btc(s, want, b=.2): return books(s.px, np.clip(np.nan_to_num(want), 0, 1.5), b)
    def gold(s, want, b=.2): return gold_hold(s.M, sig=np.ones(s.n), size=np.nan_to_num(np.maximum(want, 0)), band=b)
    def size_for_fall(s, x, F, hi=3.):
        lo = .02
        if fallmed(x, s.cash, hi, s.st, 91, .015) < F: return hi
        for _ in range(14): m = (lo + hi) / 2; lo, hi = (m, hi) if fallmed(x, s.cash, m, s.st, 91, .015) < F else (lo, m)
        return lo
    def score(s, x):
        """gain a year at the same middle fall and at the same swing, information ratio a year, own return, own middle fall, Sharpe above cash, return at falls of 10, 5, 1%"""
        k = s.size_for_fall(x, s.f0); g = 100 * (cagr(scale(x, s.cash, k)) - s.g0); kv = s.sd0 / x.std(); y = scale(x, s.cash, kv, 0.); d = y - s.base; ex = x - s.cash
        return [g, 36500 * d.mean(), d.mean() / max(d.std(), 1e-9) * 365 ** .5, 100 * cagr(x), 100 * fallmed(x, s.cash, 1., s.st, 91, .015), ex.mean() / ex.std() * 365 ** .5] + [100 * cagr(scale(x, s.cash, s.size_for_fall(x, F))) for F in (.10, .05, .01)]
COL = "gain_fall gain_swing ir ret fall sharpe ret_at10 ret_at5 ret_at1".split()
def nrank(y):
    from scipy import stats as st
    k = np.isfinite(y); o = np.zeros(len(y)); o[k] = st.norm.ppf((st.rankdata(y[k]) - .5) / k.sum()); return o
def sticky(g, n, w):
    e = g.standard_normal(n + w); c = np.cumsum(e); return (c[w:] - c[:-w]) / w ** .5
