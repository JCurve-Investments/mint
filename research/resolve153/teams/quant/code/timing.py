"""Part A: new timing rules against MINT's rules on markets never used for them. usage: timing.py [open|reserve] [jump]"""
from qx import *
from tl import rs, TRAIL, HALFT, PROOF, BEHIND, _sim, ewvol, gold_on; from qx import *
import qlib as Q, pickle, time
from numba import njit
part = sys.argv[1] if len(sys.argv) > 1 else "open"; JUMP = len(sys.argv) > 2
FIT = {int(k): v for k, v in json.load(open("/home/user/mint/research/p226/teams/trend/out/SLOW-DRIFT.json"))["real"]["fitted"].items()}; MED = {k: float(np.median([f[k] for f in FIT.values()])) for k in ("a", "drift_share", "mean", "var")}
@njit(cache=True)
def kal(z, a, sg, m, s2):
    n = len(z); pv = sg * s2; R = (1 - sg) * s2; Wq = pv * (1 - a * a); d = 0.; P = pv; F = np.zeros(n)
    for t in range(n):                                      # F[t]: forecast for t+1 from days up to t
        if np.isfinite(z[t]): K = P / (P + R); d += K * (z[t] - m - d); P *= 1 - K
        d *= a; P = a * a * P + Wq; F[t] = m + d
    return F
@njit(cache=True)
def hyst(x, up):
    o = np.zeros(len(x)); on = 0.
    for i in range(len(x)):
        if np.isfinite(x[i]): on = 1. if x[i] > up else 0. if x[i] < 0 else on
        o[i] = on
    return o
def drift(c, on):
    r = np.log(c).diff(); v = np.sqrt((r ** 2).ewm(halflife=20, min_periods=30).mean()); z = (r / v.shift(1)).clip(-4, 4).values; yr = c.index.year.values; x = np.full(len(c), np.nan)
    for y in ([0] if yr[-1] < 2019 else [0] + [y for y in FIT if y <= yr[-1]]):
        p = FIT.get(y, MED); k = yr < 2019 if y == 0 else yr == y
        if k.any(): x[k] = (kal(z, p["a"], p["drift_share"], p["mean"], p["var"]) * min(1 / (1 - p["a"]), 30) * v.values)[k]
    x[:30] = np.nan; return hyst(x, .002)
def run(c, f, fee, xs, force=True):
    """Net daily result above T-bills (xs: rf to charge, or 0), constant risk; decided at a close, filled at the next."""
    x = c.values; v = ewvol(x); u = pd.Series(v).expanding(60).median().values; ok = np.isfinite(u); s = np.where(ok, np.minimum(.8 * np.nan_to_num(u, nan=1.) / np.nan_to_num(v, nan=1.), 1.), 0.); r = np.r_[0., x[1:] / x[:-1] - 1]; H, C = _sim(r, np.nan_to_num(np.asarray(f, float)), s, np.nan_to_num(v), 1, 0, fee, 0., force); H = pd.Series(H, c.index); k = (.1 / 252 ** .5 / pd.Series(u, c.index)).shift(2); return (H.shift(2) * (r - xs) - pd.Series(C, c.index).shift(1)) * k
def funcs(c, coin):
    N = 365 if coin else 252; n1 = 30 if coin else 21; n3 = 91 if coin else 63; up = lambda n: (c.values > c.shift(n).values); o1 = up(n1); o2 = gold_on(c); one = np.ones(len(c)); vol = c.pct_change().rolling(20).std(); calm = (vol < vol.rolling(N, min_periods=N // 2).median()).values
    F = {"TM-BTC1M": ([(o1, one)]), "GOLD-MOM12": [(up(252), o2)], "TM-BTCOTH": [(np.mean([o1, up(n3), up(N), o2], 0), o1)], "SLOW-DRIFT": [(drift(c, o1), o1)], "Q6-HIGH": [(Q.high52(c, coin), o1), (Q.high52(c, coin), o2)], "GOLD-CALM": [(o2 & calm, o2)], "GOLD-MA-HOLD": [(o2, one)]}
    for k, m, a in (("REV1-TRAIL", TRAIL, 5), ("SCALE1-TIME", HALFT, 10), ("SCALE1-PROOF", PROOF, 1), ("BEHIND-HALF", BEHIND, .5), ("TRAIL-8", TRAIL, 8), ("BEHIND-.25", BEHIND, .25)): F[k] = [(rs(m, a)(c, o), o) for o in (o1, o2)]
    for n in (10, 20, 45, 60, 90): F[f"LEN-{n}"] = [(up(n if coin else round(n * .7)), one)]
    return F
def jumpf(c, coin):
    J = Q.jump(c, False, 50., gate=False); yr = c.index.year.values; first = next((y for y in np.unique(yr) if np.flatnonzero(yr == y)[0] - 60 >= 500), 9999); J = np.where(yr < first, 1., J); o1 = c.values > c.shift(30 if coin else 21).values; return {"Q2-JUMP": [(o * J, o) for o in (o1, gold_on(c))]}
def go():
    P = panels(("coins",), part) if part == "reserve" else panels(which_part=part); FEE = dict(shares=.0005, ushares=.0005, index=.0005, raw=.0004, money=.0004, coins=.0015); Z = {}; EV = {}; t0 = time.time()
    for cl, MM in P.items():
        coin = cl == "coins"; names = sorted(MM)[:40] if JUMP else sorted(MM)
        for m in names:
            c = MM[m]
            if len(c) < 600: continue
            xs = rf(c.index).values if cl in ("shares", "ushares", "index") else 0.; fe = FEE[cl]; lr = np.log(c).diff(); ppy = 365 if coin else 252; v250 = lr.rolling(250).std(); state = ((v250 * ppy ** .5 >= .4) & ((np.log(c).diff(250)).abs() >= v250 * 250 ** .5)).shift(2, fill_value=False); start = c.index[min(252, len(c) - 1)]
            memo = {}
            def R(f, cm):
                k = (np.asarray(f, float).tobytes(), cm)
                if k not in memo: memo[k] = run(c, f, fe * cm, xs)[start:]
                return memo[k]
            for code, L in (jumpf(c, coin) if JUMP else funcs(c, coin)).items():
                for cm in (1, 2) if not code.startswith("LEN") else (1,):
                    a = sum(R(f, cm) for f, _ in L) / len(L); o = sum(R(g, cm) for _, g in L) / len(L); Z.setdefault((code, cm, "all"), {}).setdefault(cl, {})[m] = sums(a, o)
                    if cm == 1 and state.sum() > 150: q = state.reindex(a.index); Z.setdefault((code, 1, "state"), {}).setdefault(cl, {})[m] = sums(a[q], o[q])
            if not JUMP:                                                                        # REV1-STATE: next-day result in volatility units, on days and off days
                v = np.sqrt((lr ** 2).ewm(halflife=20, min_periods=20).mean()).shift(2); y = ((c.pct_change() - xs) / v).clip(-6, 6)[start:]
                for nm, on in (("one month", c > c.shift(30 if coin else 21)), ("50/200", pd.Series(gold_on(c), c.index))): h = on.astype(bool).shift(2, fill_value=False).reindex(y.index); k = blk(y.index); d = pd.DataFrame(dict(k=k, n1=h, x1=y.where(h, 0).fillna(0), n0=~h, x0=y.where(~h, 0).fillna(0))).astype(float).groupby("k").sum(); EV.setdefault(nm, {}).setdefault(cl, {})[m] = d
        print(cl, len(names), round(time.time() - t0), "s", flush=True)
    pickle.dump((Z, EV), open(f"{W}/timing_{part}{'_jump' if JUMP else ''}.pkl", "wb"))
if __name__ == "__main__": go()
