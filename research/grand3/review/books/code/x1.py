"""Own rebuild of X1: form C with the bid in COIN/BUSD, reference in COIN/USDT, 23 months, from the bars, with one account that can never hold more than 10%. No code shared with smallbook.
usage: python3 -B x1.py [delay in minutes] [pool]   ->  out/x1_<...>.csv"""
import sys, json, os, numpy as np, pandas as pd
from numba import njit
F2 = "/home/user/w/data/r2/forced2/"; SB = "/home/user/w/data/r3/smallbook/"; CB = "/home/user/w/data/r3/crash/bars/"; OUT = os.path.dirname(os.path.abspath(__file__)) + "/../out/"; FX = np.load("/home/user/w/data/r3/principle/BUSDUSDT.npy", mmap_mode="r")
SP = set("2020-09 2020-12 2021-03 2021-07 2022-02 2022-06".split()); LAG = int(sys.argv[1]) if len(sys.argv) > 1 else 0; POOL = "pool" in sys.argv; DAY = 1440
def load(m, want):
    """USDT bars open, high, low, close, dollars for the month and up to two days on each side; row for each wanted coin"""
    p = pd.Period(m); t0 = p.start_time.value // 60_000_000_000; T = p.days_in_month * DAY; Z = np.full((len(want), T + 3 * DAY, 5), np.nan); ix = {s: i for i, s in enumerate(want)}; done = set(); top = None
    for k, a, src in ((0, 2 * DAY, m), (-1, 0, str(p - 1)), (1, 2 * DAY + T, str(p + 1))):
        S = json.load(open(F2 + f"b_{src}.json"))["syms"]; X = np.load(F2 + f"b_{src}.npy", mmap_mode="r"); L = X.shape[1]
        for i, s in enumerate(S):
            if s in ix: Z[ix[s], a:a + (2 * DAY if k < 0 else T if k == 0 else DAY)] = X[i, L - 2 * DAY:, :5] if k < 0 else X[i, :T, :5] if k == 0 else X[i, :DAY, :5]
        if k == 0: top = (S, X); done |= set(S)
    f = CB + f"c_{m}.npz"                                                                 # coins 101 to 250
    if any(s not in done for s in want) and os.path.exists(f):
        z = np.load(f); S = z["syms"].tolist(); A = z["A"]
        for j, d in enumerate(z["days"]):
            o = int(d) * DAY - (t0 - 2 * DAY)
            if 0 <= o < Z.shape[1]:
                for i, s in enumerate(S):
                    if s in ix and s not in done: Z[ix[s], o:o + DAY] = A[i, j * DAY:(j + 1) * DAY, :5]
        done |= set(S)
    return Z, t0 - 2 * DAY, T, np.array([s in done for s in want]), top
def crash(top, T, prev):
    """share of the top coins down over 2% in 15 minutes, by finished minute; the first 15 minutes of the month use the month before"""
    S, X = top; up = np.zeros(T); n = np.zeros(T); PS, PX = prev; pi = {s: i for i, s in enumerate(PS)}
    for i, s in enumerate(S):
        c = np.r_[PX[pi[s], -15:, 3] if s in pi else np.full(15, np.nan), X[i, :T, 3]].astype(float); r = c[15:] / c[:-15]; k = np.isfinite(r); n += k; up += np.where(k, r < .98, 0)
    return np.where(n >= 5, up / np.maximum(n, 1), 0.)
@njit(cache=True)
def account(Z, B, g, fx, a, T, lag, pool):
    n = Z.shape[0]; cl = Z[:, :, 3].copy(); lr = np.zeros((n, Z.shape[1])); dv = np.zeros((n, Z.shape[1]))
    for i in range(n):
        for t in range(1, Z.shape[1]):
            if not np.isfinite(cl[i, t]): cl[i, t] = cl[i, t - 1]
            x = cl[i, t] / cl[i, t - 1]; lr[i, t] = lr[i, t - 1] + (np.log(x) ** 2 if np.isfinite(x) else 0.); dv[i, t] = dv[i, t - 1] + (Z[i, t, 4] if np.isfinite(Z[i, t, 4]) else 0.)
    P = np.zeros((40, 9)); np_ = 0; O = np.zeros((20000, 10)); no = 0; most = 0.
    for t in range(a, Z.shape[1]):
        back = np.zeros(2); k = 0
        while k < np_:                                                                    # P: coin, minute, entry, goal, leg, hit, limit, taker, share of flow in dollars
            i = int(P[k, 0]); op = Z[i, t, 0]; old = t - P[k, 1] - 1; px = -1.
            if np.isfinite(op) and (P[k, 5] > 0 or old >= 240): px = op / fx[t]
            elif t - P[k, 1] > 1540: px = cl[i, t - 1] / fx[t]
            if px > 0:
                O[no, 0] = P[k, 1]; O[no, 1] = i; O[no, 2] = P[k, 2]; O[no, 3] = px; O[no, 4] = P[k, 4]; O[no, 5] = P[k, 7]; O[no, 6] = P[k, 8]; O[no, 7] = t; no += 1; back[int(P[k, 4])] += .005
                for q in range(k, np_ - 1): P[q] = P[q + 1]
                np_ -= 1; continue
            k += 1
        s = t - a
        if s < T and s >= 2 + lag and g[s - 2 - lag] >= .25:
            grid = ((t - 1 - lag) // 5) * 5 - 1; newq = (t - 1 - lag) % 5 == 0 or g[s - 3 - lag] < .25
            for leg in range(2):
                dep = (.08, .16)[leg]; used = back.sum() if pool else back[leg]
                for k in range(np_): used += .005 if pool or P[k, 4] == leg else 0.
                room = int((( .10 if pool else .05) - used) / .005 + 1e-6)
                if room <= 0: continue
                sc = np.full(n, -np.inf)
                for i in range(n):
                    r = Z[i, grid, 3]; q = cl[i, t - 2 - lag]
                    if not (np.isfinite(r) and np.isfinite(q)) or dv[i, t - 1] <= dv[i, t - 16] or q / cl[i, t - 2 - DAY] < .6: continue
                    held = False
                    for k in range(np_): held |= P[k, 0] == i and P[k, 4] == leg
                    if not held: sc[i] = (r * (1 - dep) / q - 1) / (np.sqrt((lr[i, t - 1 - lag] - lr[i, t - 61 - lag]) / 60) + 1e-5)
                order = np.argsort(-sc)[:room]
                for i in order:
                    if sc[i] == -np.inf: break
                    lim = Z[i, grid, 3] * (1 - dep) / fx[grid]; lo = B[i, t, 2]
                    if not np.isfinite(lo) or lo >= lim * .999: continue
                    tk = newq and B[i, t, 0] < lim; e = B[i, t, 0] if tk else lim; hi = B[i, t, 1]; part = 1. if hi <= lim else (lim - lo) / (hi - lo)
                    P[np_, 0] = i; P[np_, 1] = t; P[np_, 2] = e; P[np_, 3] = Z[i, grid, 3] / fx[grid]; P[np_, 4] = leg; P[np_, 5] = 0; P[np_, 7] = tk; P[np_, 8] = part * B[i, t, 4] * fx[t]; np_ += 1
        most = max(most, np_ * .005)
        for k in range(np_):
            i = int(P[k, 0]); c = Z[i, t, 3]
            if np.isfinite(c) and t > P[k, 1] and c / fx[t] >= P[k, 3]: P[k, 5] = 1
    return O[:no], most
R = []; big = 0.
for m in [str(p) for p in pd.period_range("2020-08", "2022-12", freq="M") if str(p) not in SP]:
    z = np.load(SB + f"BUSD_{m}.npz"); ok = np.isfinite(z["usd"]); want = [s for s, o in zip(z["syms"], ok) if o]; Z, t0, T, have, top = load(m, want); q = str(pd.Period(m) - 1); g = crash(top, T, (json.load(open(F2 + f"b_{q}.json"))["syms"], np.load(F2 + f"b_{q}.npy", mmap_mode="r")))
    B = np.full((len(want), Z.shape[1], 5), np.nan); B[:, z["mi"] - t0] = z["A"][ok]; f = pd.Series(np.nan, np.arange(Z.shape[1])); k = np.round(FX[:, 0] / 60).astype("i8") - t0; w = (k >= 0) & (k < len(f)); f[k[w]] = FX[w, 4]; f = f.ffill().bfill().values
    x, most = account(Z[have], B[have], g, f, 2 * DAY, T, LAG, POOL); big = max(big, most); nm = [s for s, h in zip(want, have) if h]; R += [(m, nm[int(r[1])], t0 + int(r[0]), *r[2:8]) for r in x]
r = pd.DataFrame(R, columns="m sym t e px leg taker flow tx".split()); r["cost"] = np.where(r.taker > 0, .0025, .001) + .0025 + .001; r["net"] = r.px / r.e - 1 - r.cost; r["pts"] = 100 * np.minimum(.005, .5 * r.flow / 1e4) * r.net
days = sum(pd.Period(m).days_in_month for m in r.m.unique()); ix = pd.DatetimeIndex(np.concatenate([pd.date_range(m, periods=pd.Period(m).days_in_month).values for m in [str(p) for p in pd.period_range("2020-08", "2022-12", freq="M") if str(p) not in SP]])); s = r.groupby(pd.to_datetime(r.t * 60, unit="s").dt.floor("D")).pts.sum().reindex(ix, fill_value=0.); mo = s.groupby(s.index.to_period("M")).sum(); y = len(s) / 365.25; se = max(s.std() * len(s) ** .5, mo.std() * len(mo) ** .5) / y
o = dict(lag=LAG, pool=POOL, fills=len(r), coins=r.sym.nunique(), points=round(s.sum() / y, 2), se=round(se, 2), most_money_out=round(big, 3), mean_net=round(100 * r.net.mean(), 2), fee_40_60=round((s.sum() - 100 * (np.minimum(.005, .5 * r.flow / 1e4) * (np.where(r.taker > 0, .0035, .003) + .0035)).sum()) / y, 2), top4_months=mo.nlargest(4).round(2).rename(str).to_dict().__repr__(), without_top4=round((mo.sum() - mo.nlargest(4).sum()) / ((len(s) - 120) / 365.25), 2), median_month_x12=round(12 * mo.median(), 2), y2021=round(s["2021"].sum() / (len(s["2021"]) / 365.25), 2), y2022=round(s["2022"].sum() / (len(s["2022"]) / 365.25), 2)); print(json.dumps(o)); r.to_csv(f"/home/user/w/run/r3/books/x1_{LAG}_{POOL}.csv", index=False)
