"""Own engine against the bench; lock-out fix at doubled cost and six hours late; power."""
from lockout import *
M = real(); mint(M); W0 = M.books; p = M.p6[:-1]; O = {}
for h in range(4):
    q = p[h::4]; r = np.r_[0., q[1:] / q[:-1] - 1][:, None]; v = vols(r); W = runR(r, v, signal(r, COIN), .4 / 365 ** .5, .85, 0., 0., 0., 0, .2, .15, .5)[1][:, 0]; w = np.r_[W[1:], 0]; b = W0[h][h::4][:len(w)]; i = np.arange(300, len(w) - 2); O[f"book {h}"] = [float(np.abs(w[i] - b[i]).max()), float((np.abs(w[i] - b[i]) > 1e-9).mean())]
print("largest difference in holding, share of days different", O)
import dd
@njit
def _b(px, want, band, cap, dd_, cut):
    n = len(px); w = np.zeros(n); eq = pk = 1.; h = 0.
    for i in range(n):
        if i: eq *= 1 + h * (px[i] / px[i - 1] - 1); pk = max(pk, eq)
        t = min(want[i] * (cut if eq < (1 - dd_) * pk else 1.), cap) if want[i] == want[i] else 0.
        if abs(t - h) > band or (t == 0 and h > 0) or (t > 0 and h == 0): h = t
        w[i] = h
    return w
base = mint(M); old = dd._book; dd._book = _b; new = dict(wb=dd.btc_hold(M), wg=dd.gold_hold(M)); newnb = dict(wb=dd.btc_hold(M, brake=(9., 1.)), wg=dd.gold_hold(M, brake=(9., 1.))); dd._book = old; c = rf(M)
for nm, kw in (("plain", {}), ("double cost", dict(mult=2.)), ("six hours late", dict(late=1))):
    A, N = account(M, base, **kw), account(M, new, **kw)
    for w, (a, b) in W_.items(): z = pair(N[a:b], A[a:b], c[a:b]); O[f"fix {nm} {w}"] = z; print(nm, w, "raw", np.round(z["raw"], 2), "equal risk", np.round(z["equal_risk"], 2))
k = float(new["wb"].mean() / base["wb"].mean()); T = account(M, dict(wb=base["wb"] * k, wg=base["wg"] * new["wg"].mean() / base["wg"].mean())); N = account(M, new)
for w, (a, b) in W_.items(): z = pair(N[a:b], T[a:b], c[a:b]); O[f"fix against MINT with the same average holding {w}"] = z; print("same average holding (x%.4f)" % k, w, np.round(z["raw"], 2))
save("check", O)
