"""ADAPT engine: 15 settings of MINT's repaired rule on many markets, monthly learners, evaluation. Paper research."""
import sys, os, json
os.environ.setdefault("E8_RAW", "/tmp/e8/raw"); sys.path.insert(0, "/home/user/mint/research/refine/decide/code")
from test import *          # decide's bench: block, signal, BASE, TC, ewsd, boot, mdd ...
OUT = "/home/user/mint/research/refine/adapt/out"
def save(n, o): json.dump(clean(o), open(f"{OUT}/{n}.json", "w"), indent=1)
LM = (1 / 3, 2 / 3, 1, 2, 3); VH = (10, 20, 40); ARMS = [(a, h) for a in LM for h in VH]; F0 = ARMS.index((1, 20)); NA = 15
PP = dict(coin=365, other=252); STEP = dict(coin=30, other=21); WARM = dict(coin=95, other=430); W2 = dict(coin=.5, other=.5); MIN = dict(coin=900, other=1500)
@njit(cache=True)
def book1(r, v, sig, tgtd, cap, lag, band, bdd, bcut, warm):
    """repaired book (a first purchase always trades). Returns holding in force on each day."""
    T = len(r); W = np.zeros(T); h = 0.; eq = pk = 1.
    for t in range(T - 1 - lag):
        eq *= 1 + W[t] * r[t]; pk = max(pk, eq)
        if t >= warm:
            w = min(sig[t] * min(tgtd / max(v[t], 1e-6), 1.) * (bcut if eq < (1 - bdd) * pk else 1.), cap)
            if abs(w - h) > band or (w == 0 and h > 0) or (h == 0 and w > 0): h = w
        W[t + 1 + lag] = h
    return W
def sig1(r, g, m):
    K = dict(BASE[g]); K["a"] = max(2, round(K["a"] * m)); K["b"] = round(K["b"] * m); return signal(r[:, None], K)[:, 0]
def holds(r, g, brake=(.15, .5), seen=None, arms=ARMS):
    """r true returns, seen = returns the rule sees (default the same). [T, len(arms)] holdings"""
    K = BASE[g]; s = r if seen is None else seen; V = {h: np.maximum(ewsd(s, h), 1e-6) for h in {h for _, h in arms}}; S = {m: sig1(s, g, m) for m in {m for m, _ in arms}}
    return np.stack([book1(s, V[h], S[m], K["tgt"] / K["ppy"] ** .5, K["cap"], K["lag"], .2, *brake, WARM[g]) for m, h in arms], 1).astype(np.float32)
def money(W, r, g, mult=1., cost=None):
    """net daily return above cash of a holding path; cost: optional daily price per unit traded"""
    c = TC[g]["c0"] * mult if cost is None else (cost if W.ndim == 1 else cost[:, None]); f = BASE[g]["fund"] / PP[g]; R = r - f if W.ndim == 1 else (r - f)[:, None]; return W * R - c * np.abs(np.diff(W, axis=0, prepend=W[:1] * 0))
def prepare(MK, mult=1., brake=(.15, .5)):
    """MK: name -> (returns above cash, group, kind). Per group: calendar, holdings, monthly sums of x by setting."""
    G = {}
    for g in PP:
        N = [k for k in MK if MK[k][1] == g and len(MK[k][0]) >= MIN[g]]
        if not N: continue
        cal = pd.DatetimeIndex(sorted(set().union(*[MK[k][0].index for k in N]))); L = {}; nm = len(cal) // STEP[g] + 1; X = np.full((nm, len(N), NA), np.nan); u = BASE[g]["tgt"] / PP[g] ** .5
        for i, k in enumerate(N):
            s = MK[k][0]; r = s.values.astype(float); W = holds(r, g, brake); pos = cal.get_indexer(s.index); mo = pos // STEP[g]; x = money(W, r, g, mult) / u; x[:WARM[g] + 2] = np.nan; ok = np.arange(len(r)) >= WARM[g] + 2
            a = np.zeros((nm, NA)); np.add.at(a, mo[ok], x[ok]); c = np.bincount(mo[ok], minlength=nm); a[c < STEP[g] / 3] = np.nan; X[:, i] = a; L[k] = (r, W, mo, s.index, i)
        G[g] = dict(names=N, L=L, X=X, nm=nm, cal=cal)
    return G
# ---------------------------------------------------------------- learners: X[month, market, setting] -> Q[month, market, setting], known at the END of that month
one = lambda nm, n: np.broadcast_to(np.eye(NA)[F0], (nm, n, NA)).copy()
def stats(X):
    """running mean, count and error of the difference to frozen, in yearly Sharpe units. years: months a year = 12"""
    D = X - X[..., F0:F0 + 1]; ok = np.isfinite(D[..., :1]); Z = np.where(ok, np.nan_to_num(D), 0); n = np.cumsum(ok, 0); s = np.cumsum(Z, 0); q = np.cumsum(Z * Z, 0); m = s / np.maximum(n, 1); var = np.maximum(q / np.maximum(n, 1) - m * m, 1e-9) * n / np.maximum(n - 1, 1); return D, n, m, (var / np.maximum(n, 1)) ** .5
SDX = dict(coin=.68, other=.56)      # yearly swing of x: the rule is out about half the time (measured on development markets)
def yr(g): return 12 / PP[g] ** .5 / SDX[g]       # mean monthly sum of x -> yearly Sharpe
def yearly(X, g, blend=None, **k):
    nm, n, _ = X.shape; Q = one(nm, n); D, c, m, se = stats(X); cur = Q[0].copy(); I = np.arange(n)
    for t in range(nm):
        if t % 12 == 11:
            b = np.where(c[t, :, 0] >= 12, m[t].argmax(1), F0); a = np.ones(n) if blend is None else blend ** 2 / (blend ** 2 + (se[t][I, b] * yr(g)) ** 2); cur = (1 - a)[:, None] * np.eye(NA)[F0] + a[:, None] * np.eye(NA)[b]
        Q[t] = cur
    return Q
def shrunk(X, g, tau=.2, **k): return yearly(X, g, blend=tau)
def pooled_post(X, g, t, st):
    """posterior mean and error of each market's difference at month t"""
    D, c, m, se = st; ok = c[t, :, 0] >= 12; y = yr(g)
    if ok.sum() < 3: return None
    d, e = m[t][ok] * y, np.maximum(se[t][ok] * y, 1e-3)
    Z = D[:t + 1][:, ok]; cnt = np.isfinite(Z[..., 0]).sum(1); u = cnt > 0; G = np.nansum(Z[u], 1) / cnt[u][:, None]; w = cnt[u] / cnt[u].sum(); mu = (G * w[:, None]).sum(0) * y; smu = np.maximum((((G * y - mu) ** 2) * w[:, None] ** 2).sum(0) ** .5, 1e-3); sh = .15 ** 2 / (.15 ** 2 + smu ** 2); mu = mu * sh; vmu = smu ** 2 * sh; tau2 = np.maximum(d.var(0) - (e ** 2).mean(0), .0025); v = 1 / (1 / tau2 + 1 / e ** 2); M = np.zeros((len(ok), NA)); V = np.zeros((len(ok), NA)); M[:], V[:] = mu, vmu + tau2; M[ok] = v * (mu / tau2 + d / e ** 2); V[ok] = v + vmu * (v / tau2) ** 2; return M, V ** .5
def pooled(X, g, margin=1., **k):
    nm, n, _ = X.shape; Q = one(nm, n); st = stats(X); cur = Q[0].copy()
    for t in range(nm):
        if t % 12 == 11:
            P = pooled_post(X, g, t, st)
            if P is not None: S = P[0] - margin * P[1]; S[:, F0] = 0; cur = np.eye(NA)[S.argmax(1)]
        Q[t] = cur
    return Q
START = np.full(NA, .5 / (NA - 1)); START[F0] = .5
def mix(X, g, eta=.1, floor=.2, forget=None, **k):
    nm, n, _ = X.shape; Q = one(nm, n); lw = np.zeros((n, NA)); f = 1. if forget is None else .5 ** (1 / (12 * forget)); Z = np.nan_to_num(X - X[..., F0:F0 + 1])
    for t in range(nm): lw = lw * f + eta * Z[t]; w = START * np.exp(lw - lw.max(1, keepdims=True)); w /= w.sum(1, keepdims=True); Q[t] = (1 - floor) * w + floor * START
    return Q
def mixforget(X, g, forget=2., **k): return mix(X, g, forget=forget)
def rollback(X, g, limit=.35, base=yearly, **k):
    Y = base(X, g); nm, n, _ = X.shape; Q = one(nm, n); Z = np.nan_to_num(X - X[..., F0:F0 + 1]) / PP[g] ** .5; F = np.eye(NA)[F0]
    for i in range(n):
        lead = pk = 0.; out = 0
        for t in range(1, nm):
            if out > 0: out -= 1; q = F; lead = pk = 0.
            else:
                q = Y[t, i]; lead += float(Q[t - 1, i] @ Z[t, i]); pk = max(pk, lead)
                if lead < pk - limit: q = F; out = 12; lead = pk = 0.
            Q[t, i] = q
    return Q
def gate_v1(X, g, mem=4., prior=None, **k):
    """belief about the frozen rule's own Sharpe; zero weight while it is below 0"""
    nm, n, _ = X.shape; Q = one(nm, n); x = X[..., F0]; ok = np.isfinite(x); f = .5 ** (1 / (12 * mem)); s = np.zeros(n); c = np.zeros(n); y = yr(g)
    for t in range(nm):
        s = s * f + np.nan_to_num(x[t]); c = c * f + ok[t]; u = c >= 6
        if u.sum() >= 3:
            d = s[u] / c[u] * y; e2 = 12 / c[u]; mu = d.mean(); tau2 = max(d.var() - e2.mean(), .04)      # e2: variance of a yearly Sharpe from c months
            post = np.full(n, mu); post[u] = (mu / tau2 + d / e2) / (1 / tau2 + 1 / e2); Q[t] *= (post > 0)[:, None]
    return Q
def gate(X, g, mem=4., prior=(.3, .3), back=.1, **k):
    """cycle 1 repair: the group's own luck counts as noise. Belief = prior for the group, moved by the group's months with their real error, plus the market's shrunk departure. Out below 0, back above `back`."""
    nm, n, _ = X.shape; Q = one(nm, n); x = X[..., F0]; ok = np.isfinite(x); f = .5 ** (1 / (12 * mem)); y = yr(g); out = np.zeros(n, bool)
    for t in range(nm):
        a = max(0, t - int(48 * mem)); w = f ** np.arange(t - a, -1, -1.); Z = x[a:t + 1]; O_ = ok[a:t + 1]; c = O_.sum(1); u = c > 0
        if u.sum() < 6: continue
        gm = np.nansum(Z[u], 1) / c[u]; wu = w[u] * (c[u] > 0); m = (wu * gm).sum() / wu.sum(); vg = max(((wu * (gm - m)) ** 2).sum() / wu.sum() ** 2, .5 * (wu ** 2).sum() / wu.sum() ** 2 * gm.var(), 1e-6) * y * y; mu = (prior[0] / prior[1] ** 2 + m * y / vg) / (1 / prior[1] ** 2 + 1 / vg)
        E = np.where(O_[u], np.nan_to_num(Z[u]) - gm[:, None], 0) * y; W_ = wu[:, None] * O_[u]; sw = W_.sum(0); h = O_[u].sum(0) >= 6; d = (W_ * E).sum(0) / np.maximum(sw, 1e-9); e2 = (W_ ** 2 * (E - d) ** 2).sum(0) / np.maximum(sw, 1e-9) ** 2
        tau2 = max(d[h].var() - e2[h].mean(), .02) if h.sum() > 2 else .02; post = mu + np.where(h, d * tau2 / (tau2 + np.maximum(e2, 1e-6)), 0); out = np.where(out, post < back, post < 0); Q[t] *= (~out)[:, None]
    return Q
def selfcheck(X, g, floor_gain=.03, half=1., **k):
    """cycle 2 repair of POOLED: it grades its own past advice. Each year the slope of what happened on what it had predicted (all markets, years so far, less one error) multiplies the new prediction; moves only if the graded gain is above floor_gain. Start grade: one imaginary good year is not granted, so three graded years are needed."""
    nm, n, _ = X.shape; Q = one(nm, n); st = stats(X); D = st[0]; y = yr(g); cur = Q[0].copy(); last = None; S = []; keep = np.arange(NA) != F0
    for t in range(nm):
        if t % 12 == 11:
            if last is not None:
                N = D[t - 11:t + 1]; c = np.isfinite(N[..., 0]).sum(0) >= 9; N = np.nansum(N, 0) / 12 * y; a, b = last[c][:, keep], N[c][:, keep]
                if c.sum() >= 3: S.append(((a * b).sum(), (a * a).sum()))
            P = pooled_post(X, g, t, st)
            if P is not None:
                last = P[0]; grade = 0.
                if len(S) >= 3: Z = np.array(S); b = Z[:, 0].sum() / Z[:, 1].sum(); e = (((Z[:, 0] - b * Z[:, 1]) ** 2).sum() * len(Z) / (len(Z) - 1)) ** .5 / Z[:, 1].sum(); grade = min(max(b - e, 0), 1)
                G_ = grade * P[0]; G_[:, F0] = floor_gain; cur = np.eye(NA)[G_.argmax(1)]
        Q[t] = cur
    return Q
LEARN = {"YEARLY": yearly, "SHRUNK": shrunk, "SELF-CHECK": selfcheck, "MIX": mix, "MIX-FORGET": mixforget, "ROLLBACK": rollback, "GATE": gate}
LEARN1 = dict(LEARN) | {"POOLED": pooled}
LEARN1["GATE v1"] = gate_v1
def block(D, PP_, w, _b=block):
    """decide's error rule; a learner that never moved in a group gets difference 0, error 0, p 1"""
    moved = {g: any(np.abs(x[0].values).max() > 1e-12 for x in D.values() if x[1] == g) for g in PP_ if any(x[1] == g for x in D.values())}
    if all(moved.values()): return _b(D, PP_, w)
    E = {k: x for k, x in D.items() if moved[x[1]]}; o = _b(E, PP_, w) if E else {}; o = {g: x for g, x in o.items() if g != "both"}
    for g in moved: o.setdefault(g, dict(diff=0., se=0., p=1.))
    from math import erf
    d = sum(w[g] * o[g]["diff"] for g in moved); e = sum((w[g] * o[g]["se"]) ** 2 for g in moved) ** .5; o["both"] = dict(diff=d, se=e, p=.5 * (1 - erf(d / e / 2 ** .5)) if e > 0 else 1.); return o
# ---------------------------------------------------------------- evaluation
def path(W, Q, mo, g):
    """holding of the learner: weights known at the end of month m act on holdings decided from the next month on (one session later for others)"""
    m = np.r_[mo[:1], mo[:-1]] if BASE[g]["lag"] == 0 else np.r_[mo[:1], mo[:1], mo[:-2]]; q = Q[np.maximum(m - 1, 0)].copy(); q[m < 1] = np.eye(NA)[F0]; return (W * q).sum(1)
def evaluate(G, fns, mult=1.):
    """name -> {market: (daily difference at equal risk, group)} plus raw differences and falls"""
    D = {k: {} for k in fns}; R = {k: {} for k in fns}
    for g, d in G.items():
        for nme, fn in fns.items():
            Q = fn(d["X"], g)
            for k, (r, W, mo, ix, i) in d["L"].items():
                a = money(path(W, Q[:, i], mo, g), r, g, mult)[WARM[g] + 2:]; b = money(W[:, F0].astype(float), r, g, mult)[WARM[g] + 2:]; sa, sb = a.std(), b.std()
                if sb < 1e-9: continue
                D[nme][k] = (pd.Series((a / sa if sa > 1e-9 else a * 0) - b / sb, ix[WARM[g] + 2:]), g); R[nme][k] = ((a.mean() - b.mean()) / sb * PP[g] ** .5, 100 * float(mdd(a / max(sa, 1e-9) * .1 / PP[g] ** .5)), 100 * float(mdd(b / sb * .1 / PP[g] ** .5)), b.mean() / sb * PP[g] ** .5, float(np.abs(np.diff(path(W, Q[:, i], mo, g))).sum() / max(np.abs(np.diff(W[:, F0])).sum(), 1e-9)))
    return D, R
def table(D, R):
    o = {}
    for k in D:
        b = block(D[k], PP, W2); o[k] = {g: [x["diff"], x["se"], x["p"]] for g, x in b.items()}
        o[k]["raw_unscaled"] = {g: float(np.mean([R[k][m][0] for m in R[k] if D[k][m][1] == g])) for g in PP if any(D[k][m][1] == g for m in R[k])}; o[k]["fall_equal_risk_learner_frozen"] = {g: [float(np.mean([R[k][m][j] for m in R[k] if D[k][m][1] == g])) for j in (1, 2)] for g in o[k]["raw_unscaled"]}; o[k]["better_share"] = float(np.mean([R[k][m][0] > 0 for m in R[k]])); o[k]["turnover_ratio"] = float(np.median([R[k][m][4] for m in R[k]]))
    return o
def dev():
    import fit; MK = {}
    for k, (s, ppy, kd) in fit.old().items(): r = s.pct_change().dropna(); MK[k] = ((r - (0 if kd == "coin" else .015 / 252)).replace([np.inf, -np.inf], 0).clip(lower=-.95), "coin" if kd == "coin" else "other", kd)
    assert all(x[0].index.max() < END for x in MK.values()); return MK
def conf():
    import unused, fresh; a = unused.load()[0]; b = fresh.load(); a.update({"fresh:" + k: v for k, v in b.items()}); return a
