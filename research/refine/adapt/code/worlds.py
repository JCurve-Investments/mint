"""Made-up worlds with known truth. python worlds.py [draws]"""
from lib import *
P = 365; M = 40; YRS = 12; VOL = .75; A = P ** .5
@njit(cache=True)
def gen(nc, no, lv, dc, do, H, s, prem, rev, jump, mis):
    """returns [T, M]. H, s, prem, rev by day (and market for H). drift: common part (half) + own part. rev: drift = -rev x sign of the last 30 days, yearly Sharpe units. mis > 0: share of noise and drift common to all coins"""
    T, M = no.shape; r = np.zeros((T, M)); a = 365 ** .5; c = np.zeros(M); un = mis if mis > 0 else .4; ud = mis if mis > 0 else .5
    d = np.zeros(M); p = np.zeros((T + 1, M))
    for t in range(T):
        for i in range(M):
            f = .5 ** (1 / H[t, i]); q = (1 - f * f) ** .5; c[i] = f * c[i] + q * dc[t]; d[i] = f * d[i] + q * do[t, i]; D = prem[t] + s[t] * (ud ** .5 * c[i] + (1 - ud) ** .5 * d[i])
            if rev[t] > 0 and t > 30: D += -rev[t] * np.sign(p[t, i] - p[t - 30, i])
            v = .75 / a * np.exp(lv[t, i]); x = v * ((un ** .5 * nc[t] + (1 - un) ** .5 * no[t, i]) + D / a) + jump[t]; r[t, i] = max(-.8, min(1.5, x)); p[t + 1, i] = p[t, i] + np.log(1 + r[t, i])
    return r
def world(name, seed):
    rng = np.random.default_rng([seed, 77]); T = YRS * P; y = np.arange(T) / P; t4 = lambda *n: rng.standard_t(4, n) / 2 ** .5; H = np.full((T, M), 40.); s = np.full(T, 1.5); prem = np.full(T, .3); rev = np.zeros(T); jump = np.zeros(T); cost = None; seen = None; reg = np.zeros(T, int)
    if name == "slow trends": H[:] = 200
    if name == "changing": reg = (y // 3 % 2).astype(int); H[reg == 0] = 12; H[reg == 1] = 200; s[:] = 2.
    if name == "fading": s = np.maximum(2.2 * (1 - y / 10), 0); reg = (y >= 6).astype(int)
    if name == "reversing": reg = (y >= 6).astype(int); s[reg == 1] = 0; rev[reg == 1] = 1.5; prem[:] = 0
    if name == "stop and return": reg = ((y >= 5) & (y < 7)).astype(int); s[reg == 1] = 0; prem[reg == 1] = 0
    if name == "misleading": reg = (y >= 2.5).astype(int); H[reg == 0] = 8; s[reg == 0] = 5.
    if name == "crashes": j = rng.random(T) < 1.5 / P; jump[j] = -rng.uniform(.15, .45, j.sum())
    if name == "cost shock": reg = ((y >= 5) & (y < 7)).astype(int); cost = np.where(reg == 1, .015, .0015)
    if name == "mixed markets": H[:, ::2] = 12; H[:, 1::2] = 200; s[:] = 2.
    if name == "no income": s[:] = 0; prem[:] = 0
    if name == "premium only": s[:] = 0; prem[:] = .6
    lv = np.zeros((T, M)); f = .5 ** (1 / 60); z = rng.normal(size=(T, M)) * .8 + rng.normal(size=(T, 1)) * .6; lv[0] = .45 * z[0]
    for t in range(1, T): lv[t] = f * lv[t - 1] + .45 * (1 - f * f) ** .5 * z[t]
    r = gen(t4(T), t4(T, M), lv - .2, rng.normal(size=T), rng.normal(size=(T, M)), H, s, prem, rev, jump, 0.)
    if name.startswith("corrupted data"):      # a false price for one day: seen return is wrong, next day's undoes it
        k = rng.random((T, M)) < .01; e = np.where(k, rng.choice([-1, 1], (T, M)) * rng.uniform(.1, .5, (T, M)), 0); p = np.cumprod(1 + r, 0) * (1 + e); seen = np.vstack([p[:1] - 1, p[1:] / p[:-1] - 1]); 
    return r, seen, cost, reg
def guard(s):
    """a jump over 6 daily swings (and 8%) taken back next day by at least 60% is held to be a false price; the pair is replaced by its net move. Needs one day of waiting, charged by acting on it a day late."""
    s = s.copy(); v = ewsd(s)
    for t in range(30, len(s) - 1):
        if abs(s[t]) > max(3 * v[t - 1], .08) and s[t] * s[t + 1] < 0 and abs((1 + s[t]) * (1 + s[t + 1]) - 1) < .4 * abs(s[t]): net = (1 + s[t]) * (1 + s[t + 1]) - 1; s[t] = 0.; s[t + 1] = net
    return s
NAMES = ["steady", "slow trends", "changing", "fading", "reversing", "stop and return", "misleading", "crashes", "cost shock", "corrupted data", "corrupted data, guard", "mixed markets", "no income", "premium only"]
def setup(name, seed):
    r, seen, cost, reg = world(name, seed); g = "coin"; T = len(r); ix = pd.date_range("2010-01-01", periods=T); mo = np.arange(T) // STEP[g]; nm = mo[-1] + 1; X = np.full((nm, M, NA), np.nan); XT = X.copy(); L = {}; u = BASE[g]["tgt"] / A; Tn = np.zeros((nm, M, NA)); hc = np.zeros(nm)
    for i in range(M):
        rs = r[:, i] if seen is None else seen[:, i]; rs = guard(rs) if "guard" in name else rs; W = holds(r[:, i], g, seen=None if seen is None else rs); W = np.vstack([W[:1], W[:-1]]) if "guard" in name else W; x = money(W, r[:, i], g, cost=cost) / u; xs = x if seen is None else money(W, rs, g, cost=cost) / u; w0 = WARM[g] + 2
        for Z, zz in ((X, xs), (XT, x), (Tn, np.abs(np.diff(W, axis=0, prepend=W[:1] * 0)))): a = np.zeros((nm, NA)); np.add.at(a, mo[w0:], zz[w0:]); a[: w0 // STEP[g]] = np.nan; Z[:, i] = a
        L[i] = (r[:, i], W, mo, ix, i)
    return dict(X=X, XT=XT, L=L, nm=nm, turn=Tn, cost=cost, reg=np.bincount(mo, weights=reg, minlength=nm) / np.bincount(mo) > .5, regd=reg, names=list(range(M)))
def costlearner(d, seed, quotes=False):
    """learns the price of trading from fills (noise .07% a fill) plus one quote a month, then picks length or cash"""
    rng = np.random.default_rng([seed, 5]); nm = d["nm"]; Q = one(nm, M); prior = {1: .5, 2: .45, 3: .40, 2 / 3: .40, 1 / 3: .35}; ks = [ARMS.index((a, 20)) for a in LM]; pr = np.array([prior[a] for a in LM]); c = np.full(nm, .0015) if d["cost"] is None else np.array([d["cost"][t * 30:t * 30 + 30].mean() for t in range(nm)])
    for i in range(M):
        buf = [.0015] * 10; k = F0
        for t in range(nm):
            nf = 1 + int(round(np.nan_to_num(d["turn"][t, i, k]) / .4)) if k is not None else 1; buf = (buf + list(np.maximum(c[t] + rng.normal(0, .0007, nf), 0)))[-10:] if not quotes else list(np.maximum(c[t] + rng.normal(0, .0007, nf + 3), 0)); ch = np.mean(buf); a = max(0, t - 24); tr = np.nan_to_num(np.nanmean(d["turn"][a:t + 1, i][:, ks], 0)) * P / 30 if t >= 6 else np.full(5, 8.); U = pr - tr * ch / (.4 * SDX["coin"]); j = U.argmax(); k = ks[j] if U[j] > 0 else None
            if t >= 6: Q[t, i] = np.eye(NA)[k] if k is not None else 0
    return Q
def run(name, seeds, L):
    S = [setup(name, s) for s in seeds]; g = "coin"; y = yr(g); regs = sorted(set(np.concatenate([d["reg"] for d in S]).tolist())); O = {}; kindm = [np.arange(M) % 2 == j for j in (0, 1)] if name == "mixed markets" else [np.ones(M, bool)]
    truth = {(q, j): np.nanmean(np.concatenate([d["XT"][d["reg"] == q][:, m].reshape(-1, NA) for d in S]), 0) * y for q in regs for j, m in enumerate(kindm)}; km = np.zeros(M, int) if len(kindm) == 1 else np.arange(M) % 2
    O["truth"] = {f"regime {int(q)} group {j}": dict(frozen=float(v[F0]), best=float(v.max()), best_setting=f"x{ARMS[v.argmax()][0]:.2g}/{ARMS[v.argmax()][1]}", worst=float(v.min())) for (q, j), v in truth.items()}
    O["perfect"] = float(np.mean([max(truth[bool(q), km[i]].max(), 0) - truth[bool(q), km[i]][F0] for d in S for q in d["reg"][5:] for i in range(0, M, 20 if len(kindm) == 1 else 1)][:200000]))
    for nme, fn in L.items():
        dif, per, fa, mw, ad, ret, tn = [], [], [], [], [], [], []
        for sd, d in zip(seeds, S):
            Q = fn(d, sd) if nme.startswith("COST") else fn(d["X"], g); tv = np.stack([[truth[bool(q), km[i]] for i in range(M)] for q in d["reg"]]); val = (Q * tv).sum(-1); f = tv[..., F0]; better = np.where((tv > f[..., None] + .05), Q, 0).sum(-1) + np.where(f < -.05, 1 - Q.sum(-1), 0); worse = np.where(tv < f[..., None] - .05, Q, 0).sum(-1) + np.where(f > .05, 1 - Q.sum(-1), 0); b = worse > .5; fa.append(((b[1:] & ~b[:-1]).sum(0) + b[0]) / (d["nm"] - 15) * 12 * 10 * (365 / 360)); mw.append(b[15:].mean())
            for i, (r, W, mo, ix, _) in d["L"].items():
                w = path(W, Q[:, i], mo, g); a = money(w, r, g, cost=d["cost"]); b0 = money(W[:, F0].astype(float), r, g, cost=d["cost"]); a, b0 = a[P:], b0[P:]; sb = b0.std(); sa = a.std(); dif.append(((a.mean() / sa if sa > 1e-9 else 0) - b0.mean() / sb) * A); z = (a - b0) / sb * A; per.append([z[k * P:(k + 1) * P].mean() for k in range(YRS - 1)]); tn.append(np.abs(np.diff(w)).sum() / np.abs(np.diff(W[:, F0])).sum())
            ch = np.flatnonzero(np.diff(d["reg"].astype(int)) != 0) + 1; ad.append([(c, [next((k for k in range(0, d["nm"] - c) if better[c + k, i] > .5), None) for i in range(M)]) for c in ch] if (np.abs(tv - tv[0]).max() > 0) else [(0, [next((k for k in range(d["nm"]) if better[k, i] > .5), None) for i in range(M)])])
        dif = np.array(dif).reshape(len(S), M); per = np.array(per).reshape(len(S), M, -1); se = lambda z: float(z.mean(1).std(ddof=1) / len(S) ** .5); o = dict(gain=[float(dif.mean()), se(dif)], raw_gain=[float(per.mean()), se(per.mean(-1))], by_year=per.mean((0, 1)).round(3).tolist(), false_per_10y=float(np.mean(fa)), time_in_worse=float(np.mean(mw)), turnover=float(np.median(tn)))
        T = {}
        for a in ad:
            for c, z in a: T.setdefault(int(c), []).extend(z)
        o["months_to_adapt"] = {str(c): [float(np.median([99 if q is None else q for q in z])), float(np.mean([q is not None for q in z]))] for c, z in T.items()}; O[nme] = o
    return O
if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6; s0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0; tag = sys.argv[3] if len(sys.argv) > 3 else "worlds"; L = dict(LEARN); L |= {"POOLED": pooled, "GATE v1": gate_v1, "COST": lambda d, sd: costlearner(d, sd, True), "COST v1": costlearner}; R = {}
    for nm in NAMES:
        R[nm] = run(nm, range(s0, s0 + n), L); print(f"\n{nm}: truth {clean(R[nm]['truth'])} perfect {R[nm]['perfect']:.2f}")
        for k in L: o = R[nm][k]; print(f"  {k:11s} {o['gain'][0]:+.2f} ({o['gain'][1]:.2f}) raw {o['raw_gain'][0]:+.2f} false/10y {o['false_per_10y']:.1f} worse {o['time_in_worse']:.2f} turn {o['turnover']:.2f} adapt {o['months_to_adapt']} yrs {o['by_year']}")
    save(tag, R)
