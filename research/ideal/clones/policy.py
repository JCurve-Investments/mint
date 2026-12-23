"""MINT's reaction rules as adjustable settings. OLD reproduces the simulator's MINT rule exactly (checked in __main__)."""
import math
import numpy as np
from numba import njit, prange
import worlds as Wd
F = Wd.F
#        name       low   high   old MINT (setting that switches the reaction off)
SPEC = [("b1",      0.0,  1.5,   0.0),   # weight on extra trend clock 1 (old MINT's own signal has weight 1)
        ("b2",      0.0,  1.5,   0.0),   # weight on extra trend clock 2
        ("logL1",   math.log(5),  math.log(60),  math.log(15)),
        ("logL2",   math.log(40), math.log(250), math.log(90)),
        ("enter",  -1.0,  1.5,   0.0),   # go in when score is above
        ("gap",     0.0,  1.5,   0.0),   # come out when score is below enter - gap
        ("ramp",    0.0,  2.0,   0.0),   # scale in: full size only when score is ramp above the exit level
        ("stop",    0.3,  3.0,   3.0),   # trailing stop, in 20-day volatility units (3.0 = off)
        ("wait",    0.0, 30.0,   0.0),   # days to wait after a stop
        ("shk_m",   0.0,  1.0,   1.0),   # share of size kept after a shock day
        ("shk_k",   1.5,  5.0,   3.0),   # a shock day is a fall of this many daily volatilities
        ("shk_h",   1.0, 20.0,   5.0),   # for this many days
        ("brk_d",   0.04, 0.30,  0.15),  # brake: drawdown that triggers it
        ("brk_m",   0.0,  1.0,   0.5)]   # brake: share of size kept
NAMES = [s[0] for s in SPEC]; LO, HI, OLD = (np.array([s[k] for s in SPEC]) for k in (1, 2, 3))


def prep(a, px, dec, fund):
    """Everything about the paths that does not depend on the settings."""
    c = F.CFG[a]; N, T = px.shape; lag = c["lag"]; rx = np.full((N, T), np.nan); p1 = np.full(N, np.nan); p2 = p1.copy()
    for i in range(T - 1, -1, -1):
        d = dec[:, i]; r = (p1 / px[:, i] if lag == 0 else p2 / p1) - 1
        rx[:, i] = np.where(d, r, np.where(np.isnan(p1 if lag == 0 else p2), np.nan, 0.0))
        p2 = np.where(d, p1, p2); p1 = np.where(d, px[:, i], p1)
    if a == "btc":
        sig = np.zeros((N, T), bool); sig[:, 30:] = px[:, 30:] / px[:, :-30] - 1 > 0
    else:
        cs = np.cumsum(np.c_[np.zeros(N), px], 1); sm = lambda k: np.c_[np.zeros((N, k - 1)), (cs[:, k:] - cs[:, :-k]) / k]
        sig = sm(50) > sm(200)
    return dict(a=a, px=px, lp=np.log(px), dec=dec, fund=fund, rx=rx, sig=sig,
                c=np.array([c["fee"] + c["slip"], c["vs"], c["ppy"], c["target"], F.LAM]))


@njit(parallel=True, cache=True)
def _run(px, lp, dec, fund, rx, sig, c, th, t0, H, NET, out):
    N, T = px.shape; full = H.shape[0] == N
    L1, L2 = int(round(math.exp(th[2]))), int(round(math.exp(th[3])))
    stop_on = th[7] < 2.999
    for n in prange(N):
        v = np.nan; last = np.nan; w = held = 0.0; eq = pk = 1.0; inn = False; hi = 0.0; lock = shock = 0
        g = 0.0; gp = 0.0; dd = 0.0
        for i in range(T):
            d = dec[n, i]; r = np.nan; pv = v
            if d:
                r = px[n, i] / last - 1; last = px[n, i]
                if r == r: v = r * r if v != v else c[4] * v + (1 - c[4]) * r * r
            if i:
                q = rx[n, i - 1]; q = 0.0 if q != q else q
                eq *= 1 + w * q; pk = max(pk, eq)
            if d:
                ann = math.sqrt(v * c[2]) if v == v else 0.0
                size = min(max(c[3] / ann, 0.0), 1.0) if ann > 0 else 0.0
                s = 1.0 if sig[n, i] else -1.0
                if ann > 0:
                    if i >= L1: s += th[0] * math.tanh((lp[n, i] - lp[n, i - L1]) / (ann * math.sqrt(L1 / 365)))
                    if i >= L2: s += th[1] * math.tanh((lp[n, i] - lp[n, i - L2]) / (ann * math.sqrt(L2 / 365)))
                if lock > 0: lock -= 1
                if shock > 0: shock -= 1
                if r == r and pv == pv and r < -th[10] * math.sqrt(pv): shock = int(round(th[11]))
                if inn:
                    hi = max(hi, px[n, i])
                    if s <= th[4] - th[5]: inn = False
                    elif stop_on and v == v and px[n, i] < hi * (1 - th[7] * math.sqrt(v * 20)):
                        inn = False; lock = int(round(th[8]))
                elif s > th[4] and lock == 0:
                    inn = True; hi = px[n, i]
                f = 0.0
                if inn: f = 1.0 if th[6] < 1e-6 else min(max((s - th[4] + th[5]) / th[6], 0.0), 1.0)
                w = f * size * (th[13] if eq < (1 - th[12]) * pk else 1.0) * (th[9] if shock > 0 else 1.0)
            new = w if d and abs(w - held) > 0.1 else held
            dv = math.sqrt(v) if v == v else 0.03
            cost = abs(new - held) * (c[0] + c[1] * dv); held = new
            q = rx[n, i]; x = held * q - cost - held * fund[n, i] if q == q else 0.0
            if full: H[n, i] = held; NET[n, i] = x
            if i >= t0:
                g += math.log1p(x); gp = max(gp, g); dd = max(dd, 1 - math.exp(g - gp))
        out[n, 0] = g; out[n, 1] = dd


def run(Q, th, t0=Wd.W0, full=False):
    """Returns [log growth, worst fall] per path from day t0, plus holdings and daily net returns if full."""
    s = Q["px"].shape if full else (0, 0); H, NET = np.zeros(s), np.zeros(s); out = np.zeros((len(Q["px"]), 2))
    _run(Q["px"], Q["lp"], Q["dec"], Q["fund"], Q["rx"], Q["sig"], Q["c"], np.asarray(th, float), t0, H, NET, out)
    return (out, H, NET) if full else out


def run_held(Q, w):
    """Daily net returns for given target holdings w (used for the merged specialists), same costs and trade band."""
    H = np.zeros_like(w); NET = np.zeros_like(w); held = np.zeros(len(w)); v = np.full(len(w), np.nan); last = v.copy(); c = Q["c"]
    for i in range(w.shape[1]):
        d = Q["dec"][:, i]; r = np.where(d, Q["px"][:, i] / last - 1, np.nan); last = np.where(d, Q["px"][:, i], last)
        v = np.where(np.isfinite(r), np.where(np.isnan(v), r * r, c[4] * v + (1 - c[4]) * r * r), v)
        new = np.where(d & (np.abs(w[:, i] - held) > .1), w[:, i], held); dv = np.where(np.isnan(v), .03, np.sqrt(np.nan_to_num(v)))
        cost = np.abs(new - held) * (c[0] + c[1] * dv); held = new; H[:, i] = held; q = Q["rx"][:, i]
        NET[:, i] = np.where(np.isnan(q), 0, held * np.nan_to_num(q) - cost - held * Q["fund"][:, i])
    return H, NET


if __name__ == "__main__":
    import time
    P = Wd.futures(Wd.source(0), 1000, 1)
    for a in ("btc", "gold"):
        px, dec, fu = Wd.asset(P, a); Q = prep(a, px, dec, fu); H, N, _ = F.simulate(a, px, dec, fu); o, h, x = run(Q, OLD, full=True)
        print(a, "largest difference from simulator: held", np.abs(H - h).max(), "net", np.abs(N - x).max(), "merge path", np.abs(run_held(Q, h)[1] - x).max())
        t = time.time(); [run(Q, OLD) for _ in range(10)]; print("s per 1000 paths", (time.time() - t) / 10)
        w = px[:, Wd.W0 - 1:]; mv = w[:, -1] / w[:, 0] - 1
        for k, nm in enumerate(Wd.KINDS):
            j = P["kind"][a] == k; print(nm, j.sum(), "year move 5/50/95%", np.round(np.percentile(mv[j], [5, 50, 95]) * 100), "old MINT growth", round(o[j, 0].mean() * 100, 1), "fall", round(o[j, 1].mean() * 100, 1))
