"""Release-day ideas on 29 new markets. usage: f1.py"""
from common import *
D_ = {m: anymkt(m) for m in EV}; since, isev, nxt, ql_ = FC.since, FC.isev, FC.nxt, ql
print({m: (str(d.index[0])[:10], len(d)) for m, d in D_.items()})
cuts = ("2010-01-01", "2018-01-01"); O, F0, F1 = {}, {}, {}
def fin(code, L, Lb=12, lag=1, **k): r = panel_loss(L, cuts, Lb); r["each"] = {m: float(v.mean()) for m, v in L.items()}; sv(code, dict(new=r, **k))
# S6-H5
L, Lr = {}, {}
for m, d in D_.items(): y, f0, f1 = FC.ev_f(d); L[m] = (ql(y, f0) - ql(y, f1)).dropna(); Lr[m] = L[m][(isev(nxt(d)) > 0)[d.index.isin(L[m].index)]]; F0[m], F1[m] = f0, f1
fin("S6-H5", L, 60, on_release_days=panel_loss(Lr, cuts, 12), risk=riskpair(D_, F0, F1, 1))
# MAG-EVENT, MAG-POST, HYBD-TYPE
for code, fl, Lb in (("MAG-EVENT", lambda d: isev(nxt(d)) > 0, 12), ("MAG-POST", lambda d: since(d), 60)):
    L, A, B_, cov = {}, {}, {}, []
    for m, d in D_.items():
        g, k, mult_, info, q = FC.widen(d, fl(d)); L[m] = g; f0 = wf(base_x(d), target(d)); A[m] = f0; B_[m] = f0 / mult_ ** 2; cov.append((info["coverage90_before"], info["coverage90_after"], info["ratio_now"]))
    fin(code, L, Lb, coverage90=[float(x) for x in np.mean(cov, 0)], risk=riskpair(D_, A, B_, 1))
L, A, B_ = {}, {}, {}
for m, d in D_.items():
    y = target(d); f0 = wf(base_x(d), y); u = y / f0; nx = nxt(d); e = isev(nx) > 0; k1 = FC.ratio(u, e); k2 = k1.copy()
    for a in FC.EVD: s_ = isev(nx, FC.EVD[a]) > 0; k2 = k2.where(~s_, FC.ratio(u.where(s_ | ~e), s_, m=20).where(lambda z: z != 1., k1))
    A[m], B_[m] = f0 * np.where(e, k1, 1), f0 * np.where(e, k2, 1); L[m] = (ql(y, A[m]) - ql(y, B_[m]))[e].dropna()
fin("HYBD-TYPE", L, 12, risk=riskpair(D_, A, B_, 1))
for code, kind in (("V2-M", "size"), ("ANT-AFTER", "surprise")):
    L, A, B_ = {}, {}, {}
    for m, d in D_.items():
        y, f0, f1, X = FC.after(d, kind); L[m] = (ql(y, f0) - ql(y, f1)).dropna(); base = wf(base_x(d), target(d, 5), 5); q = (f1 / f0).reindex(d.index).ffill(limit=4).fillna(1.).clip(.25, 4); A[m], B_[m] = base, base * q
    fin(code, L, 12, risk=riskpair(D_, A, B_, 1))
