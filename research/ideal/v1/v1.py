"""Ideal MINT version 1: signals, account and costs on many paths at once. Uses SIM-1's worlds (../sim/fast.py)."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sim"))
import fast as F
W0, Y = F.WARM, F.YEAR
ECON = ("as history", "half drift", "no drift", "reversed drift", "volatility x1.5", "no memory (1-week blocks)", "13-week blocks",
        "flat mean-reverting year", "gold tied to Bitcoin", "costs x2")


def weeks(Db, Dg, since=None):
    import pit
    W = F.weekly(Db, Dg, since)
    _, p = pit.panel(["y_irx"], field={"y_irx": "close"}, start=str(Db.days[0]), end=str(Db.days[-1]))
    ir = np.array([np.nan if v is None else v for v in p["y_irx"]], float)
    for i in range(1, len(ir)):
        if np.isnan(ir[i]): ir[i] = ir[i - 1]
    D2 = type("X", (), {})(); k = next(i for i, d in enumerate(Db.days) if (d >= since if since else i > 5) and d.weekday() == 0)
    n = (len(Db.days) - k) // 7
    W["ir"] = np.maximum(np.nan_to_num(ir[k:k + 7 * n]).reshape(n, 7) / 100 - .0025, 0) / 365
    return W


def world(WK, name, n, seed):
    """Same economies as sim/part_c.py."""
    mb, mg = WK["rb"].mean(), WK["rg"][WK["dg"]].mean(); sb, sg = WK["rb"].std(), WK["rg"][WK["dg"]].std()
    P = F.resample(WK, n, W0 + Y, {"no memory (1-week blocks)": 1.0, "13-week blocks": 13.0}.get(name, 4.0), seed)
    k = {"half drift": .5, "no drift": 1.0, "reversed drift": 2.0}.get(name, 0.0)
    P["rb"] -= k * mb; P["rg"] -= k * mg * P["dg"]
    if name == "volatility x1.5":
        P["rb"] = np.maximum(mb + 1.5 * (P["rb"] - mb), -.95); P["rg"] = np.where(P["dg"], mg + 1.5 * (P["rg"] - mg), 0)
    if name == "gold tied to Bitcoin":
        P["rg"] = np.where(P["dg"], mg + sg * (.8 * (P["rb"] - mb) / sb + .6 * (P["rg"] - mg) / sg), 0)
    if name == "flat mean-reverting year":
        for r, m, dec in (("rb", mb, P["db"]), ("rg", mg, P["dg"])):
            e = np.log1p(P[r] - m * dec); x = np.zeros(n)
            for t in range(W0, W0 + Y):
                st = np.where(dec[:, t], e[:, t] - .05 * x, 0); x = x + st; P[r][:, t] = np.expm1(st)
    return P


# ---------------------------------------------------------------- signals: [paths, days] in [0, 1], known prices only
def _mom(px, k): return np.c_[np.zeros((len(px), k)), px[:, k:] / px[:, :-k] - 1]
def _sma(px, k):
    c = np.cumsum(np.c_[np.zeros(len(px)), px], 1); return np.c_[np.zeros((len(px), k - 1)), (c[:, k:] - c[:, :-k]) / k]
def _state(enter, leave):
    s = np.zeros(enter.shape); cur = np.zeros(len(enter), bool)
    for i in range(enter.shape[1]):
        cur = np.where(cur, ~leave[:, i], enter[:, i]); s[:, i] = cur
    return s
def _eff(px, k):
    a = np.abs(np.diff(np.log(px), axis=1, prepend=np.log(px[:, :1]))); c = np.cumsum(np.c_[np.zeros(len(px)), a], 1)
    tot = np.c_[np.ones((len(px), k)), c[:, k + 1:] - c[:, 1:-k]]
    return np.abs(np.log1p(_mom(px, k))) / np.maximum(tot, 1e-12)


def signal(rule, asset, px):
    btc = asset == "btc"; k = 30 if btc else 100
    old = (_mom(px, 30) > 0) if btc else (_sma(px, 50) > _sma(px, 200))
    if rule == "A0": return old.astype(float)
    if rule == "A1":
        o = [_mom(px, 91) > 0, _mom(px, 182) > 0] if btc else [_mom(px, 91) > 0, _mom(px, 250) > 0]
        return (old.astype(float) + o[0] + o[1]) / 3
    if rule == "A2":
        r = np.diff(np.log(px), axis=1, prepend=np.log(px[:, :1])); c = np.cumsum(np.c_[np.zeros(len(px)), r * r], 1)
        noise = np.sqrt(np.c_[np.full((len(px), k), 9.), c[:, k + 1:] - c[:, 1:-k]]); m = np.log1p(_mom(px, k))
        return _state(m > .5 * noise, m < 0)
    if rule == "A3": return _state((_mom(px, k) > 0) & (_eff(px, k) > k ** -.5), _mom(px, k) <= 0)
    if rule == "A4":
        from numpy.lib.stride_tricks import sliding_window_view as sw
        hi = np.c_[np.full((len(px), 50), np.inf), sw(px, 50, 1)[:, :-1].max(2)]; lo = np.c_[np.zeros((len(px), 25)), sw(px, 25, 1)[:, :-1].min(2)]
        return _state(px > hi, px < lo)
    if rule == "A5":
        o = old; s3 = lambda z: z & np.c_[np.zeros((len(z), 1), bool), z[:, :-1]] & np.c_[np.zeros((len(z), 2), bool), z[:, :-2]]
        return _state(s3(o), s3(~o))
    if rule == "A6": return old * np.where(_eff(px, k) > k ** -.5, 1.0, 0.5)
    if rule in ("A8", "A8h", "A9", "A10", "A10h"):
        s = signal("A5", asset, px); r = np.diff(np.log(px), axis=1, prepend=np.log(px[:, :1])); W = 120
        roll = lambda z: np.c_[np.zeros((len(z), W)), (lambda c: c[:, W + 1:] - c[:, 1:-W])(np.cumsum(np.c_[np.zeros(len(z)), z], 1))]
        if rule in ("A9", "A10", "A10h"):
            r10 = np.log1p(_mom(px, 10)); v1 = roll(r * r); v10 = roll(r10 * r10) / 10
            ok = v10 > .8 * v1
        else:  # practice profit: yesterday's signal x today's known return
            ok = roll(np.c_[np.zeros((len(s), 1)), s[:, :-1]] * r) > 0
        ok[:, :W] = True
        if rule[:3] == "A10": return np.where(ok, s, (px < _sma(px, 20)) * (.5 if rule == "A10h" else 1.0))
        return s * np.where(ok, 1.0, .5 if rule == "A8h" else 0.0)
    if "+" in rule: a, b = rule.split("+"); return .5 * (signal(a, asset, px) + signal(b, asset, px))


OLDC = dict(gold_spot=False, book=False, band=.1, cash=False, cap=1.0)
NEWC = dict(gold_spot=True, book=True, band=.2, cash=True, cap=.9)


def leg(asset, px, dec, fund, ir, rule, cost_mult=1.0, freeze=None, override=None, gold_spot=False, book=False, band=.1, cash=False, cap=1.0, on_change=False):
    """Positions and net P&L by decision-day label. Brake uses P&L already known (no one-close look-ahead)."""
    c = F.CFG[asset]; N, T = px.shape; L = c["lag"]; fee, slip = c["fee"], c["slip"]
    if asset == "gold" and gold_spot: fee, fund = .0025, fund * 0
    p1 = np.full(N, np.nan); p2 = p1.copy(); rx = np.zeros((N, T)); nx = np.zeros((N, T), bool)
    for i in range(T - 1, -1, -1):
        d = dec[:, i]; r = (p1 / px[:, i] if L == 0 else p2 / p1) - 1
        nx[:, i] = np.isnan(p1 if L == 0 else p2); rx[:, i] = np.where(d, np.nan_to_num(r), 0)
        p2 = np.where(d, p1, p2); p1 = np.where(d, px[:, i], p1)
    S = signal(rule, asset, px)
    if override is not None: S = np.where(override[0], override[1], S)
    v = np.full(N, np.nan); last = v.copy(); held = np.zeros(N); eq = np.ones(N); pk = np.ones(N); q1 = np.zeros(N)
    H, G, C, FU = (np.zeros((N, T)) for _ in range(4))
    for i in range(T):
        d = dec[:, i]; r = np.where(d, px[:, i] / last - 1, np.nan); last = np.where(d, px[:, i], last); ok = np.isfinite(r)
        # held position earned this known return: Bitcoin the last day's holding; gold the holding of the decision before last
        eq = eq * (1 + np.where(ok, (held if L == 0 else q1) * np.nan_to_num(r), 0)); pk = np.maximum(pk, eq)
        v = np.where(ok, np.where(np.isnan(v), r * r, F.LAM * v + (1 - F.LAM) * r * r), v); ann = np.sqrt(v * c["ppy"])
        size = np.nan_to_num(np.clip(c["target"] / np.where(ann > 0, ann, np.nan), 0, 1))
        w = np.minimum(S[:, i] * size * np.where(eq < .85 * pk, .5, 1.), cap)
        go = d & ((np.abs(w - held) > band) | ((w == 0) & (held > 0)))
        if on_change: go |= d & (S[:, i] != (S[:, i - 1] if i else 0))
        if freeze is not None: go &= ~freeze[:, i]
        q1 = np.where(d, held, q1); new = np.where(go, w, held); dv = np.where(np.isnan(v), .03, np.sqrt(np.nan_to_num(v)))
        C[:, i] = np.abs(new - held) * (fee + slip + c["vs"] * dv) * cost_mult; held = new; H[:, i] = held
        G[:, i] = held * rx[:, i]; FU[:, i] = -held * fund[:, i]
    if asset == "btc" and book: FU += .75 * fund - .01 / 365
    if asset == "gold" and cash: FU += (1 - H) * ir
    net = G - C + FU; net[nx] = 0
    return H, net, C, FU


def account(P, rule, cost_mult=1.0, fund_scale=1.0, freeze=None, override=None, **kw):
    pb, pg = 100 * np.cumprod(1 + P["rb"], 1), 100 * np.cumprod(1 + P["rg"], 1)
    Hb, nb, cb, fb = leg("btc", pb, P["db"], P["fb"] * fund_scale, P["ir"], rule, cost_mult, freeze, override, **kw)
    Hg, ng, cg, fg = leg("gold", pg, P["dg"], P["fg"], P["ir"], rule, cost_mult, freeze, override, **kw)
    b, g = F.realised("btc", nb, P["db"]), F.realised("gold", ng, P["dg"])
    return dict(b=b, g=g, acc=.5 * b + .5 * g, Hb=Hb, Hg=Hg, cost=.5 * (cb + cg), fund=.5 * (fb + fg))


def stats(A, x=None):
    x = A["acc"][:, W0:]; e, d = np.prod(1 + x, 1) - 1, F.maxdd(x); q = lambda v, p: round(100 * float(np.percentile(v, p)), 1)
    return dict(median=q(e, 50), p5=q(e, 5), p95=q(e, 95), dd_worst5=q(d, 5), within20=round(100 * float((d > -.2).mean()), 1), beat_cash=round(100 * float((e > .04).mean())),
                drag=round(100 * float((A["cost"] - A["fund"])[:, W0:].sum(1).mean()), 2))
