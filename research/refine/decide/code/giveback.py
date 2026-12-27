"""What an earlier exit costs in missed winners for each point of give-back it saves. Profits in units of the entry-day volatility; the base trade is MINT's signal, held to the signal's own end."""
from model import *
import fit
S10 = 10 ** .5
FAM = [("trailing stop, x 10-day move", 0, (1., 1.5, 2., 3., 4.)), ("give back share of best profit", 1, (.3, .5, .7)), ("profit target, x 30-day move", 2, (1., 2., 3., 4.)), ("time limit, base days", 3, (.5, 1., 2., 4.)), ("price below N days ago", 4, (5, 10, 20)), ("new N-day low", 5, (5, 10, 20)), ("volatility up by factor", 6, (1.25, 1.5, 2.))]
CELL = [(f, k, x) for f, k, X in FAM for x in X]
@njit(cache=True)
def scan(p, v, sig, lag, base, kinds, xs, cash):
    """per trade and cell: trigger day, profit after the trigger until the base exit, risk after it. Also base profit and risk by trade."""
    n = len(p); m = len(kinds); R = np.zeros((n, m, 3)); B = np.zeros((n, 5)); q = 0; t = 200
    while t < n - 1:
        if not (sig[t] > 0 and sig[t - 1] == 0): t += 1; continue
        a = t; b = a
        while b < n - 1 and sig[b] > 0: b += 1
        a1 = min(a + lag, n - 1); b1 = min(b + lag, n - 1); s = max(v[a], 1e-5); c = np.zeros(b1 - a1 + 1)
        for i in range(a1 + 1, b1 + 1): c[i - a1] = c[i - a1 - 1] + (p[i] / p[i - 1] - 1 - cash) / s
        B[q, 0] = a1; B[q, 1] = b1; B[q, 2] = c[-1]; B[q, 3] = b1 - a1; B[q, 4] = c.max()
        for j in range(m):
            x = xs[j]; k = kinds[j]; hit = -1; pk = 0.
            for i in range(a1 + 1, b + 1):
                y = c[i - a1]; pk = max(pk, y); go = False
                if k == 0: go = pk - y > x * 10 ** .5
                elif k == 1: go = pk > 2 * 10 ** .5 and pk - y > x * pk
                elif k == 2: go = y > x * 30 ** .5
                elif k == 3: go = i - a1 >= x * base
                elif k == 4: go = p[i] < p[i - int(x)]
                elif k == 5: go = p[i] <= p[i - int(x):i].min()
                else: go = v[i] > x * s
                if go: hit = min(i + lag, b1); break
            R[q, j, 0] = hit; R[q, j, 1] = c[-1] - c[hit - a1] if hit >= 0 else 0.; R[q, j, 2] = b1 - hit if hit >= 0 else 0.
        q += 1; t = b
    return B[:q], R[:q]
KD = np.array([c[1] for c in CELL]); XS = np.array([c[2] for c in CELL], float)
def collect(L, K, base, cash):
    """L: list of (prices, quarter label per day). Returns sums per quarter: base profit, base days, and per cell saved, lost, days cut, cuts."""
    out = {}; tr = []
    for p, lab in L:
        r = np.r_[0., p[1:] / p[:-1] - 1][:, None]; v = ewsd(r[:, 0]); s = signal(r, K)[:, 0]; B, R = scan(p, v, s, K["lag"], base, KD, XS, cash); tr.append(B)
        for q in range(len(B)):
            z = out.setdefault(lab[int(B[q, 0])], np.zeros((2 + 4 * len(CELL)))); z[0] += B[q, 2]; z[1] += B[q, 3]; D = R[q, :, 1]; h = R[q, :, 0] >= 0; z[2::4] += np.maximum(-D, 0); z[3::4] += np.maximum(D, 0); z[4::4] += R[q, :, 2]; z[5::4] += h
    return np.array(list(out.values())), np.concatenate(tr)
def table(Z, B=2000, seed=4):
    rng = np.random.default_rng(seed); n = len(Z); w = np.stack([np.bincount(rng.integers(0, n, n), minlength=n) for _ in range(B)]); S = Z.sum(0); Sb = w @ Z; o = {}
    for j, (f, k, x) in enumerate(CELL):
        g = lambda s: (s[..., 2 + 4 * j], s[..., 3 + 4 * j], s[..., 4 + 4 * j], s[..., 0] / s[..., 1]); sv, ls, d, mv = g(S); a, b, c, e = g(Sb)
        if sv < 1e-9 or d < 1: continue
        with np.errstate(all="ignore"): rb = b / a; bb = 1 + e * c / a; dd_ = bb - rb
        dd_ = dd_[np.isfinite(dd_)]; o[f"{f}: {x:g}"] = dict(rate=[float(ls / sv), float(np.nanstd(np.where(np.isfinite(rb), rb, np.nan)))], breakeven=float(1 + mv * d / sv), p=float((dd_ <= 0).mean()), later_drift_over_average=float((ls - sv) / d / mv) if mv else None, cuts=int(S[5 + 4 * j]))
    return o
def tradefacts(T): w = T[:, 2] > 0; g = T[:, 4] - T[:, 2]; return dict(trades=len(T), win=float(w.mean()), giveback_of_winners_in_30day_moves=float(g[w].mean() / 30 ** .5), giveback_share=float(g[w].sum() / T[w, 4].sum()), giveback_all_over_profit=float(g.sum() / T[:, 2].sum()))
def lab(ix): return ix.to_period("Q").astype(str).values
def real_list(P, kind): return [(s.values.astype(float), lab(s.index)) for s, _, k in P if (k == "coin") == (kind == "coin") and len(s) > 500]
def wl(K, vol, st, m, yrs, n, seed): r, D = world(dict(K, vol=vol), *st, m, yrs=yrs, n=n, seed=seed, vol=vol); return [(np.cumprod(1 + r[:, i]), np.array([f"{i}"] * len(r))) for i in range(n)]
if __name__ == "__main__":
    P = list(fit.old().values()); b = pd.read_parquet(f"{RAW}/dd/btc6.parquet").px; b = b[(b.index.hour == 0) & (b.index < END)]; g = gold_long(); g = g.px[g.dec]; O = {}; TT = {}
    D = {"old coins": (real_list(P, "coin"), COIN, 15, .03 / 365), "old others": (real_list(P, "other"), GOLD, 100, .015 / 252), "bitcoin (own history)": ([(b.values, lab(b.index))], COIN, 15, .03 / 365), "gold (own history)": ([(g.values, lab(g.index))], GOLD, 100, .015 / 252),
         "world coin, no trend, no premium": (wl(COIN, .6, ("W", 20, 0.), 0., 40, 400, 3), COIN, 15, 0.), "world coin, no trend, premium 1": (wl(COIN, .6, ("W", 20, 0.), 1., 40, 200, 3), COIN, 15, 0.), "world coin, fitted (20 days, 1.0), premium .3": (wl(COIN, .6, ("W", 20, 1.), .3, 40, 200, 3), COIN, 15, 0.), "world bitcoin (40 days, 2.0), premium 1": (wl(COIN, .6, ("W", 40, 2.), 1., 40, 200, 3), COIN, 15, 0.), "world bitcoin switching (80 days, 2.0), premium 1": (wl(COIN, .6, ("S", 80, 2.), 1., 40, 200, 3), COIN, 15, 0.)}
    for k, (L, K, base, cash) in D.items(): Z, T = collect(L, K, base, cash); O[k] = table(Z); TT[k] = tradefacts(T); print(k, json.dumps(clean(TT[k])))
    print(pd.DataFrame({k[:26]: {c: f"{x['rate'][0]:.2f}({x['rate'][1]:.2f})<{x['breakeven']:.2f} p{x['p']:.2f}" for c, x in v.items()} for k, v in O.items()}).to_string()); save("giveback", dict(cells=O, trades=TT))
