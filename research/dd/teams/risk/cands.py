"""Team risk: eight account-level and size rules for MINT (PLAN.md). Every rule uses prices up to the mark it decides at."""
import sys, glob, zipfile, io; sys.path.insert(0, "/home/user/mint/research/dd")
from dd import *
Y = 365 ** .5; YG = 252 ** .5; TB, TG = .40, .12
S1 = lambda v, t: np.minimum(t / np.maximum(v, 1e-9), 1)
def parts(M): return btc_sig(M), btc_vol(M), gold_sig(M), gold_vol(M)
def lag1(x, fill=0.): return np.r_[fill, x[:-1]]                       # value of the day before
# ---------------------------------------------------------------- 1 whole-account volatility
@njit(cache=True)
def _cor(x, y, lam):
    a = b = c = 0.; o = np.zeros(len(x))
    for i in range(len(x)):
        a = lam * a + (1 - lam) * x[i] ** 2; b = lam * b + (1 - lam) * y[i] ** 2; c = lam * c + (1 - lam) * x[i] * y[i]
        o[i] = c / (a * b) ** .5 if a > 0 and b > 0 and i >= 20 else 0.
    return o
def corr(M, half=60):
    """Bitcoin-gold correlation from session to session, by day; includes day i's close and Bitcoin's 24:00 price, so it may be used from day i+1 on."""
    i = np.flatnonzero(M.dec); pb = M.p6[4 * (i + 1)]; c = _cor(np.r_[0., pb[1:] / pb[:-1] - 1], np.r_[0., M.pg[i][1:] / M.pg[i][:-1] - 1], .5 ** (1 / half)); o = np.full(M.n, np.nan); o[i] = c; return pd.Series(o).ffill().fillna(0).values
def acct_vol(M, T=.15, rho=1., only=False, cap=.85):
    sb, vb, sg, vg = parts(M); zb, zg = S1(vb, TB / Y), S1(vg, TG / YG); wb = np.nan_to_num(np.minimum(sb * zb, cap)); wg = np.nan_to_num(np.minimum(sg * zg, cap)); wa = pd.Series(wb).rolling(4, min_periods=1).mean().values; c = np.repeat(lag1(corr(M)), 4) * rho
    def f(a, b, c):
        A, B = .5 * a, .5 * b; v = np.sqrt(np.maximum(A * A + B * B + 2 * c * A * B, 1e-12))
        return np.minimum(1, np.sqrt(A * A + B * B + 1e-12) / v) if only else np.minimum(1, T / v)
    a = np.nan_to_num(wa * vb) * Y; g = np.nan_to_num(wg * vg) * YG
    return dict(wb=btc_hold(M, sb, zb * f(a, np.repeat(lag1(g), 4), c)), wg=gold_hold(M, sg, zg * f(a[3::4], g, c[3::4])))
# ---------------------------------------------------------------- 2, 3 drawdown control of the account
@njit(cache=True)
def _mult(d, mode, D, floor):
    if mode == 1: return max(floor, (1 - (1 - D) / (1 - min(d, .99))) / D)
    if mode == 2: return floor if d > D else 1.
    return 1.
@njit(cache=True)
def _acct(p6, pg, dec, zb, zg, cb, cg, band, cap, mode, D, floor, bdd, bcut, win):
    """Four Bitcoin books, one gold book and the account they form, step by step. Gold decided on a session fills at the next one."""
    n = len(pg); W = np.zeros((4, 4 * n)); G = np.zeros(n); h = np.zeros(4); eq = np.ones(4); pk = np.ones(4); g = gn = 0.; ge = gp = 1.; A = 1.; P = 1.; H = np.ones(n + 1)
    for i in range(n):
        for k in range(4):
            t = 4 * i + k
            if t:
                r = p6[t] / p6[t - 1] - 1; A *= 1 + .5 * h.mean() * r
            if t >= 4: eq[k] *= 1 + h[k] * (p6[t] / p6[t - 4] - 1); pk[k] = max(pk[k], eq[k])
            if k == 0 and i:
                r = pg[i - 1] / pg[i - 2] - 1 if i > 1 else 0.; A *= 1 + .5 * G[i - 2] * r if i > 1 else 1.
            P = max(P, A)
            if win and k == 0:
                H[i] = A; P = A
                for q in range(max(0, i - win), i): P = max(P, H[q])
            m = _mult(1 - A / P, mode, D, floor); w = min(zb[t] * m * (bcut if eq[k] < (1 - bdd) * pk[k] else 1.), cap)
            if abs(w - h[k]) > band or (w == 0 and h[k] > 0): A *= 1 - .125 * abs(w - h[k]) * cb[t]; h[k] = w
            for j in range(4): W[j, t] = h[j]
        # end of day: the gold decision knows the account up to 18:00 and gold's own book up to this close
        if i: ge *= 1 + gn * (pg[i] / pg[i - 1] - 1); gp = max(gp, ge)      # books' own records exactly as dd._book keeps them
        if dec[i]:
            if gn != g: A *= 1 - .5 * abs(gn - g) * cg[i]
            g = gn; w = min(zg[i] * _mult(1 - A / P, mode, D, floor) * (bcut if ge < (1 - bdd) * gp else 1.), cap)
            if abs(w - gn) > band or (w == 0 and gn > 0): gn = w
        G[i] = g
    return W, G
def acct(M, mode=0, D=.2, floor=.5, bdd=9., bcut=.5, win=0, band=.2):
    sb, vb, sg, vg = parts(M); W, G = _acct(M.p6, M.pg, M.dec, np.nan_to_num(sb * S1(vb, TB / Y)), np.nan_to_num(sg * S1(vg, TG / YG)), .0008 + .02 * np.nan_to_num(vb, nan=.04), .0032 + .02 * np.nan_to_num(vg, nan=.01), band, .85, mode, D, floor, bdd, bcut, win); M.books = W; return dict(wb=W.mean(0), wg=G)
cushion = lambda M, **k: acct(M, **(dict(mode=1, D=.20, floor=.5) | k))
acct_brake = lambda M, **k: acct(M, **(dict(mode=2, D=.075, floor=.5) | k))
# ---------------------------------------------------------------- 3 to 6 other size measures
def by_hour(M, f):
    p = M.p6[:-1]; o = np.zeros(len(p))
    for h in range(4): q = p[h::4]; o[h::4] = f(np.r_[np.nan, q[1:] / q[:-1] - 1])
    return o
def by_session(M, f):
    p = pd.Series(M.pg, M.days)[M.dec]
    if M.name == "real": L = gold_long(); L = L.px[L.dec]; p = pd.concat([L[L.index < M.days[0]], p])
    return pd.Series(f(p.pct_change().values), p.index).reindex(M.days).ffill().values
def semi(r, half=20): d = np.minimum(r, 0.); return np.maximum(np.sqrt(2) * ewsd(d, half), 1e-4)
def es(r, n=60): return np.maximum(-pd.Series(r).rolling(n, min_periods=n).apply(lambda x: np.sort(x)[:3].mean(), raw=True).values / 2.06, 1e-4)
def big(r, a=5, b=60): return np.maximum(ewsd(r, a), ewsd(r, b))
def volsize(M, f, btc=True, gold=True): return dict(wb=btc_hold(M, size=S1(by_hour(M, f), TB / Y) if btc else None), wg=gold_hold(M, size=S1(by_session(M, f), TG / YG) if gold else None))
def cont(M, s=.625, cap=9., band=None):
    b = .2 * s if band is None else band; vb, vg = btc_vol(M) * Y, gold_vol(M) * YG; k = dict(band=b, cap=cap, brake=(.15 * s, .5)); return dict(wb=btc_hold(M, size=s * TB / vb, **k), wg=gold_hold(M, size=s * TG / vg, **k))
def lowcap(M, cap): return dict(wb=btc_hold(M, cap=cap), wg=gold_hold(M, cap=cap))
def fineband(M, band=.05): return dict(wb=btc_hold(M, band=band), wg=gold_hold(M, band=band))
# ---------------------------------------------------------------- 7 thin markets
_liq = {}
def hours(pat=RAW + "/spot/BTCUSDT-1h-*.zip"):
    if pat not in _liq:
        o = []
        for f in sorted(glob.glob(pat)):
            z = zipfile.ZipFile(f); d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), header=None, low_memory=False); d = d[pd.to_numeric(d[0], errors="coerce").notna()].astype(float); t = d[0].where(d[0] < 1e14, d[0] / 1000); o.append(pd.DataFrame(dict(o=d[1].values, c=d[4].values, v=d[7].values), pd.to_datetime(t.values, unit="ms")))
        x = pd.concat(o); x = x[~x.index.duplicated()].sort_index(); x.index = x.index.floor("h") + pd.Timedelta("1h"); assert x.index.max() <= END; _liq[pat] = x      # stamped at the END of the hour
    return _liq[pat]
def liq_mult(x, t, win=168, base=90, floor=.5, volume=False):
    v = x.v.where(x.v > 0); a = (1 / v.rolling(win, min_periods=win // 2).mean()) if volume else ((x.c / x.o - 1).abs() / v).rolling(win, min_periods=win // 2).mean(); m = a.rolling(24 * base, min_periods=24 * 60).median(); return (m / a).clip(floor, 1).reindex(t, method="ffill").fillna(1).values
def liq(M, x=None, **k): return dict(wb=btc_hold(M, size=S1(btc_vol(M), TB / Y) * (liq_mult(hours() if x is None else x, M.t6[:-1], **k) if M.name == "real" else 1.)), wg=gold_hold(M))
# ---------------------------------------------------------------- 8 give-back budget
def dist(M):
    p = M.p6[:-1]; D = np.zeros(len(p)); D[120:] = 1 - p[:-120] / p[120:]; q = pd.Series(M.pg, M.days)
    if M.name == "real": L = gold_long().px; q = pd.concat([L[L.index < M.days[0]], q])
    return D, (1 - q.rolling(200).mean() / q).reindex(M.days).values
def giveback(M, B=.10, gold=True, small=False):
    D, G = dist(M); _, vb, _, vg = parts(M); zb, zg = S1(vb, TB / Y), S1(vg, TG / YG)
    if small: return dict(wb=btc_hold(M, size=zb * np.where(D < .5 * vb * 30 ** .5, .5, 1)), wg=gold_hold(M, size=zg * np.where(G < .5 * vg * 35 ** .5, .5, 1)))
    lim = lambda z, d: np.where(d > 0, np.minimum(z, B / np.maximum(d, 1e-9)), z); return dict(wb=btc_hold(M, size=lim(zb, D)), wg=gold_hold(M, size=lim(zg, G)) if gold else gold_hold(M))
CANDS = {"ACCT-VOL": acct_vol, "CUSHION": cushion, "ACCT-BRAKE": acct_brake, "DOWNVOL": lambda M: volsize(M, semi), "MAXVOL": lambda M: volsize(M, big), "CONT": cont, "LIQ": liq, "GIVEBACK": giveback}
STREAMS = {}
def K(fn_, **k): return lambda M: fn_(M, **k)
NEIGH = {
 "ACCT-VOL": {"10%": K(acct_vol, T=.10), "12%": K(acct_vol, T=.12), "18%": K(acct_vol, T=.18), "correlation 0": K(acct_vol, rho=0.), "correlation cut only": K(acct_vol, only=True)},
 "CUSHION": {"limit 15%": K(cushion, D=.15), "limit 30%": K(cushion, D=.30), "floor .25": K(cushion, floor=.25), "peak of last year": K(cushion, win=365), "band .1": K(cushion, band=.1)},
 "ACCT-BRAKE": {"5%": K(acct_brake, D=.05), "10%": K(acct_brake, D=.10), "15%": K(acct_brake, D=.15), "own brake at 10%": K(acct, bdd=.10), "own brake at 20%": K(acct, bdd=.20), "own brake at 25%": K(acct, bdd=.25), "no brake (already seen)": K(acct)},
 "DOWNVOL": {"expected shortfall": K(volsize, f=es), "half-life 40": K(volsize, f=lambda r: semi(r, 40)), "Bitcoin only": K(volsize, f=semi, gold=False), "gold only": K(volsize, f=semi, btc=False)},
 "MAXVOL": {"5 and 20": K(volsize, f=lambda r: big(r, 5, 20)), "10 and 120": K(volsize, f=lambda r: big(r, 10, 120)), "60 alone": K(volsize, f=lambda r: ewsd(r, 60)), "5 alone": K(volsize, f=lambda r: ewsd(r, 5)), "Bitcoin only": K(volsize, f=big, gold=False)},
 "CONT": {"cap .6": K(lowcap, cap=.6), "cap .4": K(lowcap, cap=.4), "band .05": fineband},
 "LIQ": {"24-hour window": K(liq, win=24), "365-day norm": K(liq, base=365), "floor 0": K(liq, floor=0.), "volume alone": K(liq, volume=True)},
 "GIVEBACK": {"7%": K(giveback, B=.07), "15%": K(giveback, B=.15), "Bitcoin only": K(giveback, gold=False), "opposite sign": K(giveback, small=True)}}
