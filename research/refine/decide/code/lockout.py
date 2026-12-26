"""Root cause of cycle 2: with the brake on, the halved size can be smaller than the no-trade band, so the book cannot buy again, cannot make a new high, and stays out. FIX: a first purchase always trades."""
from test import *
@njit(cache=True)
def runF(r, v, sig, tgtd, cap, fund, c0, lag, band, bdd, bcut, fix):
    T, n = r.shape; o = np.zeros((T, n)); W = np.zeros((T, n)); X = np.zeros((T, n))
    for i in range(n):
        h = 0.; eq = pk = 1.
        for t in range(T - 1 - lag):
            eq *= 1 + W[t, i] * r[t, i]; pk = max(pk, eq)
            if t >= 200:
                w = min(sig[t, i] * min(tgtd / max(v[t, i], 1e-6), 1.) * (bcut if eq < (1 - bdd) * pk else 1.), cap)
                if abs(w - h) > band or (w == 0 and h > 0) or (fix and h == 0 and w > 0): o[t + 1 + lag, i] -= abs(w - h) * c0; h = w
                X[t + 1 + lag, i] = 1. if (h == 0 and w > 0) else (2. if w > 0 else 0.)      # 1 = wants in, locked out; 2 = in
            W[t + 1 + lag, i] = h; o[t + 1 + lag, i] += h * (r[t + 1 + lag, i] - fund)
    return o, W, X
def book(r, v, g, fix, brake=(.15, .5), mult=1.): K = BASE[g]; return runF(r, v, signal(r, K), K["tgt"] / K["ppy"] ** .5, K["cap"], K["fund"] / K["ppy"], TC[g]["c0"] * mult, K["lag"], .2, brake[0], brake[1], fix)
def go(MK, name):
    PP = dict(coin=365, other=252); V = {"FIX against MINT": ((True, (.15, .5)), (False, (.15, .5))), "FIX without brake against FIX": ((True, (9., 1.)), (True, (.15, .5))), "FIX without brake against no brake": ((True, (9., 1.)), (False, (9., 1.)))}; w = dict(coin=.5, other=.5); O = {}; L = {}
    for k, (x, y) in V.items():
        for q in (1., 2.):
            D, F = {}, []
            for n, (s, g, sb) in MK.items():
                r = s.values[:, None].astype(float); v = np.maximum(vols(r), 1e-6); a, _, _ = book(r, v, g, *x, q); b, _, X = book(r, v, g, *y, q); a, b = a[250:, 0], b[250:, 0]; p = PP[g] ** .5
                if a.std() < 1e-9 or k.startswith("FIX without") and b.std() < 1e-9: continue
                z = b / b.std() if b.std() > 1e-9 else b * 0; D[n] = (pd.Series(a / a.std() - z, s.index[250:]), g); F.append((g, sb, 100 * float(mdd(a / a.std() * .1 / p)), 100 * float(mdd(z * .1 / p)), D[n][0].mean() * p))
                if k == "FIX against MINT" and q == 1.: L[n] = (g, float((X[250:] == 1).sum() / max((X[250:] > 0).sum(), 1)))
            z = block(D, PP, w); O.setdefault(k, {})[f"cost x{q:g}"] = z
            if q == 1.: O[k]["fall_equal_risk"] = {g: [float(np.mean([f[i] for f in F if f[0] == g])) for i in (2, 3)] for g in PP}; O[k]["by_kind"] = {u: [float(np.mean([f[4] for f in F if f[1] == u])), sum(f[1] == u for f in F)] for u in sorted({f[1] for f in F})}
        print(name, k, json.dumps(clean(O[k])))
    O["share_of_trend_days_locked_out"] = {g: float(np.mean([x[1] for x in L.values() if x[0] == g])) for g in PP}; O["markets"] = {g: sum(x[0] == g for x in L.values()) for g in PP}; print(name, clean(O["share_of_trend_days_locked_out"]), O["markets"]); save("lockout_" + name, O)
def oldmk():
    import fit; MK = {}
    for k, (s, ppy, kd) in fit.old().items(): r = s.pct_change().dropna(); MK[k] = ((r - (0 if kd == "coin" else .015 / 252)).replace([np.inf, -np.inf], 0), "coin" if kd == "coin" else "other", kd)
    return {k: x for k, x in MK.items() if len(x[0]) > 400}
def mintself():
    """MINT's own books: how often locked out, and what the fix would have done (description only)."""
    import dd
    @njit
    def _b(px, want, band, cap, dd_, cut):
        n = len(px); w = np.zeros(n); eq = pk = 1.; h = 0.; lock = np.zeros(n)
        for i in range(n):
            if i: eq *= 1 + h * (px[i] / px[i - 1] - 1); pk = max(pk, eq)
            t = min(want[i] * (cut if eq < (1 - dd_) * pk else 1.), cap) if want[i] == want[i] else 0.
            if abs(t - h) > band or (t == 0 and h > 0) or (t > 0 and h == 0): h = t; lock[i] = t < band
            w[i] = h
        return w
    M = real(); A = account(M, mint(M)); p = M.p6[:-1]; sig = btc_sig(M); W = M.books; lk = (W == 0) & (sig > 0); d6 = np.repeat(M.days >= START, 4); d20 = np.repeat(M.days >= "2020-01-01", 4); brk = []; o = dict(btc_share_of_trend_time_locked_out={"since2015": float(lk[:, d6].sum() / (sig[d6].sum() * 4)), "since2020": float(lk[:, d20].sum() / (sig[d20].sum() * 4))}); y = {}
    for t in range(2015, 2026): q = np.repeat(M.days.year == t, 4) & d6; y[str(t)] = float(lk[:, q].sum() / 16)
    o["btc_days_locked_by_year_average_book"] = y; g = gold_sig(M) > 0; wg = gold_hold(M); o["gold_share_locked_out"] = float(((wg == 0) & g)[M.days >= START].sum() / g[M.days >= START].sum()); old = dd._book; dd._book = _b; N = account(M, dict(wb=dd.btc_hold(M), wg=dd.gold_hold(M))); dd._book = old; c = rf(M)
    for w, (a, b) in W_.items(): z = pair(N[a:b], A[a:b], c[a:b]); o["fix minus MINT " + w] = {k: z[k] for k in ("raw", "equal_risk", "sharpe_mint", "sharpe_plain", "fall_mint", "fall_plain")}
    print(json.dumps(clean(o), indent=1)); save("lockout_mint", o)
W_ = globals()["W"]
if __name__ == "__main__":
    if sys.argv[1] == "mint": mintself()
    elif sys.argv[1] == "old": go(oldmk(), "old")
    elif sys.argv[1] == "unused": import unused; go(unused.load()[0], "unused")
    else: import fresh; go(fresh.load(), "fresh")
