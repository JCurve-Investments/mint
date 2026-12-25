"""SAFE2 ledger. The judge is REVIEW-C's `run`, imported unchanged (J). `run2` is the same ledger plus: a dollar cushion at the exchanges (tD), the pair switched off by day (on; meanwhile dollars worth aX E stand there, or with mu >= 0 that share of the contracts, the first and failed form),
and corrections at another hour or on weekdays only (cmark, wkonly). With these off it must equal the judge to 1e-12 (see s0_check.py)."""
import os, sys, json; sys.dont_write_bytecode = True
os.environ["NUMBA_CACHE_DIR"] = "/tmp/run/safe2/nb"; os.environ.setdefault("OMP_NUM_THREADS", "1")
R0 = "/home/user/mint/research/refine/"; sys.path.insert(0, R0 + "review/c/code")
import ledger as J
from ledger import np, pd, njit, dd, gain, ret, P0, KEYS
OUT = R0 + "safe2/out/"; W = "2015-07-26"; E1 = "2025-06-26"             # W: first coins have arrived everywhere (plan, A1)
NEG = -.999                                                    # above -1: missing dollars for a coin purchase are not borrowed, the rest is bought in the funds; no conversion by the venue
V2 = dict(X=.24, delay=24, neglim=NEG)                         # version 2, planned terms
HARSH = dict(hair=.8, mm=.05, neglim=0., negcost=.005, delay=72)
def save(n, o): json.dump(dd.clean(o), open(OUT + n + ".json", "w"), indent=1)
@njit(cache=True)
def run2(p, H, L, wb, vb, wg, pg, dec, ir, fund, a, tD, on, mu, cmark, wkonly, wk):
    (aS, aX, zc, zn, zg, hour, zd, zx, hair, mm, delay, cf, slip, sv, coinx, coinf, both, ffee, gfee, gcost, bor, neglim, negcost, nochk, inst, mark6) = a
    n = len(pg); R = np.zeros((n + 1, 14)); cash = 1.; D = cx = ck = q = g = od = mv = cl = cost = conv = 0.; due = -1; low = 9.; pon = 1.
    for i in range(24 * n + 1):
        d = i // 24; h = i % 24; P = p[i]
        if h == 0 and d > 0:                                                                                   # gold
            E = cash + D + (cx + ck) * P + g * pg[d - 1]; T = .5 * wg[d - 1] * E; cur = g * pg[d - 1]
            if dec[d - 1] and (wg[d - 1] != (wg[d - 2] if d > 1 else 0.) or abs(cur - T) > zg * E): od += 2; k = abs(T - cur) * gcost; cash -= T - cur + k; g = T / pg[d - 1]; cost += k
        if i % 6 == 0 and i < 24 * n:
            j = i // 6; G = g * pg[d - 1] if d else 0.; E = cash + D + (cx + ck) * P + G; S = (cx + ck) * P; tc = 0.; o = on[d]
            if i == 0: k = aS * E * coinf; ck = aS * E / P; cash -= aS * E + k; S = aS * E
            flip = h == 0 and o != pon
            if flip or o > 0 and (h == cmark and (wkonly == 0 or wk[d]) or mark6 > 0) and abs(S - aS * E) > zc * E:
                tc = aS * o * E - S; k = abs(tc) * (coinx + both); cost += k; fb = max(tc - max(D, 0.), 0.) if neglim > -1 and tc > 0 else 0.
                D -= tc - fb + k; cx += (tc - fb) / P; ck += fb / P; cash -= fb
                if cx < 0: ck += cx; cash += -cx * P; D -= -cx * P; cx = 0.
                S = (cx + ck) * P
                if inst > 0 and cx * P < (1 - zx) * aX * E: t = min(aX * E / P - cx, ck); cx += t; ck -= t; mv += 2
            if h == 0: pon = o
            X = .5 * wb[j] * E; old = wb[j - 1] if j else 0.
            if wb[j] != old or tc != 0 or (h == 0 and abs(S + q * P - X) > zn * E):
                if tc != 0 and wb[j] == old and not abs(S + q * P - tc - X) > zn * E: X = S + q * P - tc
                t = X - S - q * P; net = t + tc; od += 2 * (abs(t) > 1e-9) + 2 * (tc != 0); k = abs(t) * cf + abs(net) * (slip + sv * vb[j]); D -= k; q += t / P; cost += k
            if abs(q) * P < 1e-9 * E: q = 0.
        if h == hour and i < 24 * n and nochk == 0:
            G = g * pg[d - 1] if d else 0.; E = cash + D + (cx + ck) * P + G; TD = tD * E if on[d] > 0 else (aX * E if mu < 0 else mu * abs(q) * P)
            if (abs(D - TD) > zd * E or on[d] > 0 and abs(cx * P - aX * E) > zx * aX * E) and due < 0: due = i + int(delay)
        if due >= 0 and i >= due and i < 24 * n:
            G = g * pg[d - 1] if d else 0.; E = cash + D + (cx + ck) * P + G; due = -1; TD = tD * E if on[d] > 0 else (aX * E if mu < 0 else mu * abs(q) * P)
            if abs(D - TD) > zd * E: cash += D - TD; D = TD; mv += 2
            if on[d] > 0 and abs(cx * P - aX * E) > zx * aX * E: t = min(aX * E / P - cx, ck); k = abs(t) * P * (coinx + coinf); cx += t; ck -= t; cash -= k; cost += k; mv += 2
        if h == 0:
            G = g * pg[d - 1] if d else 0.; R[d] = np.array([cash + D + (cx + ck) * P + G, cx * P, D, ck * P, q * P, G, cash, low, mv, cl, cost, conv, P, od]); low = 9.
            if i == 24 * n: break
        x = H[i] if q < 0 else L[i]; eq = hair * cx * x + D + q * (x - P)
        if q != 0: low = min(low, eq / (abs(q) * x))
        if q != 0 and eq < mm * abs(q) * x: cl += 1; D += q * (x - P); q = 0.
        else: D += q * (p[i + 1] - P)
        D -= q * P * fund[d] / 8760; cash += cash * max(ir[d], 0.) / 24 - ck * P * ffee / 8760 - (g * pg[d - 1] if d else 0.) * gfee / 8760
        if D < 0: D += D * (max(ir[d], 0.) / 24 + bor / 8760)
        if D < neglim * (cash + D + (cx + ck) * p[i + 1]): s = min(-D, cx * p[i + 1]); cx -= s / p[i + 1]; D += s * (1 - negcost); cost += s * negcost; conv += 1
    return R
COL = "E cx D ck q g cash cover moves closed cost conv P orders".split()
def go2(fund=.03, venue="spliced", full=None, tD=0., on=None, mu=-1., cmark=0, wkonly=0, wb=None, **k):
    M, m, vb, (p, H, L) = J.world(fund, venue); a = P0 | k; f = M.fund if full is None else full; o = np.ones(M.n + 1) if on is None else np.r_[np.asarray(on, float), 1.]
    R = pd.DataFrame(run2(p, H, L, m["wb"] if wb is None else wb, vb, m["wg"], M.pg, M.dec, M.ir, f, tuple(float(a[x]) for x in KEYS), float(tD), o, float(mu), int(cmark), int(wkonly), np.r_[M.days.dayofweek < 5, True]), columns=COL); R.index = pd.date_range(M.days[0], periods=len(R)); return M, m, R
def closings(L, w=W): c = [int(x.closed.iloc[-1] - x[w:].closed.iloc[0]) for x in L]; return dict(total=sum(c), hours_with=sum(z > 0 for z in c), most=max(c), lowest_cover=min(float(x[pd.Timestamp(w) + pd.Timedelta("1D"):].cover.min()) for x in L))
def exch_loss(R, w=W): x = R[w:]; return 100 * (x.cx + x.D.clip(lower=0)) / x.E / 2 + 12.5 * (-x.q).clip(lower=0) / x.E       # one exchange lost whole, 25% fall while its half of the short is bare
_g = {}
def fund_world(fund):
    """the judge's world with the gold fund's own closes (its .40% fee put back; the ledger charges .10%), signal and holding as in the GROWTH record; as final/code/lib.py"""
    if fund not in _g:
        sys.path[:0] = [R0 + q for q in ("falls/code", "alloc/code", "bench")]
        import base as FB
        X = FB.old()[0]; M, m, vb, ph = J.world(fund); gl = X.gld(); gl = gl * np.exp(.004 / 365 * (gl.index - gl.index[0]).days.values); assert gl.index.max() < J.END
        N = dd.NS(**vars(M)); N.pg = gl.reindex(M.days, method="ffill").values; N.dec = np.asarray(M.days.isin(gl.index)); wg = X.gold_hold().reindex(M.days).fillna(0).values; _g[fund] = (N, dict(wb=m["wb"], wg=wg), vb, ph)
    return _g[fund]
def go_world(w, **k):
    M, m, vb, (p, H, L) = w; a = P0 | k
    return pd.DataFrame(J.run(p, H, L, m["wb"], vb, m["wg"], M.pg, M.dec, M.ir, M.fund, tuple(float(a[x]) for x in KEYS)), columns=COL, index=pd.date_range(M.days[0], periods=M.n + 1))
