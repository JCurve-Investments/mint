"""Fast many-path version of HYB-1's base rule (trend x volatility sizing x brake) and world generator for SIM-1.
Engine code is imported from ENGINE_ROOT (a checkout of claude/project-thread-ll06yn, 2061e7e)."""
import os, sys, math
import numpy as np
ROOT = os.environ.get("ENGINE_ROOT", "/home/user/eng")
for p in ("research/timemachine", "research/v2/p1", "research/v2/p2", "research/v3/unified", "research/hybrid/engine"):
    sys.path.insert(0, os.path.join(ROOT, p))
WARM, YEAR = 300, 365
CFG = {"btc": dict(lag=0, fee=5e-4, slip=3e-4, vs=0.02, ppy=365, target=0.40),
       "gold": dict(lag=1, fee=5e-4, slip=7e-4, vs=0.02, ppy=252, target=0.12)}
LAM = 0.5 ** (1 / 20)


def simulate(asset, px, dec, fund, cost_mult=1.0, brake=True, freeze=None, override=None):
    """px, dec, fund: [paths, days]; price known at each 00:00 UTC decision, new-close flag, daily funding.
    freeze: optional bool mask of days on which no order can be sent. override: (mask, 0/1 signal) replaces the trend signal (used for the perfect clue)."""
    c = CFG[asset]; N, T = px.shape; L = c["lag"]
    # executed return credited to each decision day
    rx = np.full((N, T), np.nan); p1 = np.full(N, np.nan); p2 = p1.copy()
    for i in range(T - 1, -1, -1):
        d = dec[:, i]
        r = (p1 / px[:, i] if L == 0 else p2 / p1) - 1
        rx[:, i] = np.where(d, r, np.where(np.isnan(p1 if L == 0 else p2), np.nan, 0.0))
        p2 = np.where(d, p1, p2); p1 = np.where(d, px[:, i], p1)
    rx0 = np.nan_to_num(rx)
    if asset == "btc":
        sig = np.zeros((N, T), bool); sig[:, 30:] = px[:, 30:] / px[:, :-30] - 1 > 0
    else:
        cs = np.cumsum(np.c_[np.zeros(N), px], 1)
        sm = lambda k: np.c_[np.zeros((N, k - 1)), (cs[:, k:] - cs[:, :-k]) / k]
        sig = sm(50) > sm(200)
    v = np.full(N, np.nan); last = np.full(N, np.nan)
    w = np.zeros(N); held = np.zeros(N); eq = np.ones(N); pk = np.ones(N)
    H = np.zeros((N, T)); NET = np.zeros((N, T))
    for i in range(T):
        d = dec[:, i]
        r = np.where(d, px[:, i] / last - 1, np.nan); last = np.where(d, px[:, i], last)
        ok = np.isfinite(r)
        v = np.where(ok, np.where(np.isnan(v), r * r, LAM * v + (1 - LAM) * r * r), v)
        ann = np.sqrt(v * c["ppy"])
        if i:
            eq = eq * (1 + w * rx0[:, i - 1]); pk = np.maximum(pk, eq)
        size = np.nan_to_num(np.clip(c["target"] / np.where(ann > 0, ann, np.nan), 0, 1))
        sg = sig[:, i] if override is None else np.where(override[0][:, i], override[1][:, i], sig[:, i])
        tgt = sg * size * (np.where(eq < 0.85 * pk, 0.5, 1.0) if brake else 1.0)
        w = np.where(d, tgt, w)
        go = d & (np.abs(w - held) > 0.1)
        if freeze is not None:
            go &= ~freeze[:, i]
        new = np.where(go, w, held)
        dv = np.where(np.isnan(v), 0.03, np.sqrt(np.nan_to_num(v)))
        cost = np.abs(new - held) * (c["fee"] + c["slip"] + c["vs"] * dv) * cost_mult
        held = new; H[:, i] = held
        NET[:, i] = np.where(np.isnan(rx[:, i]), 0.0, held * rx0[:, i] - cost - held * fund[:, i])
    return H, NET, rx0


def realised(asset, net, dec):
    """Move P&L from the decision-day label to the day its price move is known: the next new close for Bitcoin, the second-next
    for gold (weekends and holidays included). P&L whose close falls after the last day is dropped."""
    N, T = net.shape; out = np.zeros((N, T)); ar = np.arange(N)
    t1 = np.full(N, T); t2 = np.full(N, T)
    for i in range(T - 1, -1, -1):
        tgt = t1 if asset == "btc" else t2; ok = tgt < T
        out[ar[ok], tgt[ok]] += net[ok, i]
        d = dec[:, i]; t2 = np.where(d, t1, t2); t1 = np.where(d, i, t1)
    return out


def maxdd(net):
    e = np.cumprod(1 + net, 1); e = np.c_[np.ones(len(e)), e]
    return (e / np.maximum.accumulate(e, 1) - 1).min(1)


# ------------------------------------------------------------------ history and worlds
def history():
    import sim, u3
    Db, Dg = sim.Data("btc"), sim.Data("gold")
    assert Db.days == Dg.days and Db.days[-1] <= sim.DEV[1]
    return Db, Dg


def weekly(Db, Dg, since=None):
    """Known daily returns arranged as [week, 7] on Monday-start weeks."""
    k = next(i for i, d in enumerate(Db.days) if i > 5 and d.weekday() == 0)
    if since is not None:
        k = next(i for i, d in enumerate(Db.days) if d >= since and d.weekday() == 0)
    n = (len(Db.days) - k) // 7
    sl = slice(k, k + 7 * n)
    f = lambda x: x[sl].reshape(n, 7)
    return dict(rb=f(np.nan_to_num(Db.ret_known)), rg=f(np.nan_to_num(Dg.ret_known)), db=f(Db.decide), dg=f(Dg.decide),
                fb=f(Db.funding_daily), fg=f(Dg.funding_daily))


def resample(W, N, days, block=4.0, seed=0):
    rng = np.random.default_rng(seed); nw = len(W["rb"]); T = math.ceil(days / 7)
    idx = np.empty((N, T), int); cur = rng.integers(0, nw, N)
    for t in range(T):
        if t:
            cur = np.where(rng.random(N) < 1 / block, rng.integers(0, nw, N), (cur + 1) % nw)
        idx[:, t] = cur
    return {k: v[idx].reshape(N, T * 7)[:, :days].copy() for k, v in W.items()}


def account(P, cost_mult=1.0, **kw):
    """50/50 account. Returns dict of realised-day net returns and holdings."""
    pb, pg = 100 * np.cumprod(1 + P["rb"], 1), 100 * np.cumprod(1 + P["rg"], 1)
    Hb, nb, _ = simulate("btc", pb, P["db"], P["fb"], cost_mult, freeze=kw.get("freeze"), override=kw.get("ov"))
    Hg, ng, _ = simulate("gold", pg, P["dg"], P["fg"], cost_mult, freeze=kw.get("freeze"), override=kw.get("ov"))
    b, g = realised("btc", nb, P["db"]), realised("gold", ng, P["dg"])
    return dict(b=b, g=g, acc=.5 * b + .5 * g, bh=.5 * P["rb"] + .5 * P["rg"], Hb=Hb, Hg=Hg)
