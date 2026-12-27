"""REVIEW-C: hourly ledger of the safe MINT form, written from REFINED_SPEC.md only."""
import os, sys, json, numpy as np, pandas as pd
sys.dont_write_bytecode = True
os.environ.setdefault("E8_RAW", "/tmp/e8/raw"); os.environ.setdefault("NUMBA_CACHE_DIR", "/tmp/run/review_c/nb")
sys.path.insert(0, "/home/user/mint/research/refine/bench")
import dd
from numba import njit
OUT = "/home/user/mint/research/refine/review/c/out"; END = pd.Timestamp("2025-07-01")
def hourly(M, venue="spliced"):
    f = lambda n: pd.read_csv(f"/tmp/ext/{n}.csv", index_col=0, parse_dates=True)[["open", "high", "low", "close"]].astype(float)
    a = f("coinbase_btcusd_1h"); b = f("binance_btcusdt_1h"); x = a if venue == "coinbase" else pd.concat([a[a.index < b.index[0]], b]); x = x[x.index < END]; assert x.index.max() < END
    ix = pd.date_range(M.t6[0], END, freq="h")[:-1]; c = x.close.reindex(ix).ffill().bfill().values; h = np.fmax(x.high.reindex(ix).values, c); l = np.fmin(x.low.reindex(ix).values, c)
    p = np.r_[np.nan, c]; p[::6] = M.p6          # marks exactly as in the bench
    p = pd.Series(p).ffill().values; h = np.maximum(h, np.maximum(p[1:], p[:-1])); l = np.minimum(l, np.minimum(p[1:], p[:-1])); return p, h, l
# parameters: name -> default
P0 = dict(S=.375, X=.16, zc=.0375, zn=.02, zg=.02, hour=0, zd=.05, zx=.30, hair=.95, mm=.01, delay=0, cf=.0005, slip=.0003, sv=.02, coinx=.0010, coinf=.0005, both=.0002, ffee=.0025, gfee=.001, gcost=.0005, bor=.05, neglim=-9., negcost=.002, nochk=0, inst=0, mark6=0)
KEYS = list(P0)
@njit(cache=True)
def run(p, H, L, wb, vb, wg, pg, dec, ir, fund, a):
    """All values are dollars, start 1. rec per day (00:00, after trades): E, coins at exchanges, dollars at exchanges, coins at keepers, contract, gold, cash; lowest cover of the day; moves; closings."""
    (aS, aX, zc, zn, zg, hour, zd, zx, hair, mm, delay, cf, slip, sv, coinx, coinf, both, ffee, gfee, gcost, bor, neglim, negcost, nochk, inst, mark6) = a
    n = len(pg); R = np.zeros((n + 1, 14)); cash = 1.; D = 0.; cx = 0.; ck = 0.; q = 0.; g = 0.; due = -1; od = 0.; mv = 0.; cl = 0.; low = 9.; cost = 0.; conv = 0.
    for i in range(24 * n + 1):
        d = i // 24; h = i % 24; P = p[i]
        if h == 0 and d > 0:                                      # gold: close of day d-1
            E = cash + D + (cx + ck) * P + g * pg[d - 1]; T = .5 * wg[d - 1] * E; cur = g * pg[d - 1]
            if dec[d - 1] and (wg[d - 1] != (wg[d - 2] if d > 1 else 0.) or abs(cur - T) > zg * E): od += 2; k = abs(T - cur) * gcost; cash -= T - cur + k; g = T / pg[d - 1]; cost += k
        if i % 6 == 0 and i < 24 * n:
            j = i // 6; G = g * pg[d - 1] if d else 0.; E = cash + D + (cx + ck) * P + G; S = (cx + ck) * P; tc = 0.
            if i == 0: k = aS * E * coinf; ck = aS * E / P; cash -= aS * E + k; S = aS * E; tr = True
            if (h == 0 or mark6 > 0) and abs(S - aS * E) > zc * E:
                tc = aS * E - S; k = abs(tc) * (coinx + both); cost += k; fb = max(tc - max(D, 0.), 0.) if neglim > -1 and tc > 0 else 0.   # venue settles losses at once: no debt allowed for a purchase, the rest is bought in the funds
                D -= tc - fb + k; cx += (tc - fb) / P; ck += fb / P; cash -= fb
                if cx < 0: ck += cx; cash += -cx * P; D -= -cx * P; cx = 0.
                S = (cx + ck) * P
                if inst > 0 and cx * P < (1 - zx) * aX * E: t = min(aX * E / P - cx, ck); cx += t; ck -= t; mv += 2      # their code: free top-up at the moment of a correction, not in the specification
            X = .5 * wb[j] * E; old = wb[j - 1] if j else 0.
            if wb[j] != old or tc != 0 or (h == 0 and abs(S + q * P - X) > zn * E):
                if tc != 0 and wb[j] == old and not abs(S + q * P - tc - X) > zn * E: X = S + q * P - tc        # pair trade only: net unchanged
                t = X - S - q * P; net = t + tc; od += 2 * (abs(t) > 1e-9) + 2 * (tc != 0); k = abs(t) * cf + abs(net) * (slip + sv * vb[j]); D -= k; q += t / P; cost += k
        if h == hour and i < 24 * n and nochk == 0:
            G = g * pg[d - 1] if d else 0.; E = cash + D + (cx + ck) * P + G
            need = abs(D) > zd * E or abs(cx * P - aX * E) > zx * aX * E
            if need and due < 0: due = i + int(delay)
        if due >= 0 and i >= due and i < 24 * n:
            G = g * pg[d - 1] if d else 0.; E = cash + D + (cx + ck) * P + G; due = -1
            if abs(D) > zd * E: cash += D; D = 0.; mv += 2
            if abs(cx * P - aX * E) > zx * aX * E: t = min(aX * E / P - cx, ck); k = abs(t) * P * (coinx + coinf); cx += t; ck -= t; cash -= k; cost += k; mv += 2
        if h == 0:
            G = g * pg[d - 1] if d else 0.; R[d] = np.array([cash + D + (cx + ck) * P + G, cx * P, D, ck * P, q * P, G, cash, low, mv, cl, cost, conv, P, od]); low = 9.
            if i == 24 * n: break
        # one hour
        x = H[i] if q < 0 else L[i]; eq = hair * cx * x + D + q * (x - P); need2 = mm * abs(q) * x
        if q != 0: low = min(low, eq / (abs(q) * x))
        if q != 0 and eq < need2: cl += 1; D += q * (x - P); q = 0.                                # closed; reopened at next trade
        else: D += q * (p[i + 1] - P)
        D -= q * P * fund[d] / 8760; cash += cash * max(ir[d], 0.) / 24 - ck * P * ffee / 8760 - (g * pg[d - 1] if d else 0.) * gfee / 8760
        if D < 0: D += D * (max(ir[d], 0.) / 24 + bor / 8760)
        if D < neglim * (cash + D + (cx + ck) * p[i + 1]): s = min(-D, cx * p[i + 1]); cx -= s / p[i + 1]; D += s * (1 - negcost); cost += s * negcost; conv += 1; 
    return R
_c = {}
def world(fund=.03, venue="spliced"):
    if (fund, venue) not in _c: M = dd.real(fund); _c[fund, venue] = (M, dd.mint(M), np.nan_to_num(dd.btc_vol(M), nan=.04), hourly(M, venue))
    return _c[fund, venue]
def go(fund=.03, venue="spliced", full=None, **k):
    M, m, vb, (p, H, L) = world(fund, venue); a = P0 | k; ff = M.fund if full is None else full
    R = pd.DataFrame(run(p, H, L, m["wb"], vb, m["wg"], M.pg, M.dec, M.ir, ff, tuple(float(a[x]) for x in KEYS)), columns="E cx D ck q g cash cover moves closed cost conv P orders".split()); R.index = pd.date_range(M.days[0], periods=len(R)); return M, m, R
def ret(R): return pd.Series(R.E.values[1:] / R.E.values[:-1] - 1, R.index[:-1])
def gain(a, b, s, e="2025-06-26"):
    x = (a - b)[s:e].dropna().values; n = len(x) // 91; z = x[len(x) - 91 * n:].reshape(n, 91).mean(1); return round(36500 * x.mean(), 3), round(36500 * z.std(ddof=1) / n ** .5, 3)
def save(n, o): json.dump(dd.clean(o), open(f"{OUT}/{n}.json", "w"), indent=1); print(json.dumps(dd.clean(o)))
