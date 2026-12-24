"""Test A, weekly learners: V2-LEARN HYB1-REGIME TRANSFER-ADAPT U-MIND U3-LEARN FULLMODEL-GOLD FULLMODEL-BTC V2-SIGNALS. Saves weekly books of both versions."""
from base import *
from sklearn.linear_model import LogisticRegression
B = {}                                                                     # B[code][cost][set] = (new, twin)
def put(code, nm, p, Zn, Zo, direct=False):
    c = np.isfinite(Zn) & np.isfinite(Zo); Zn, Zo = np.where(c, Zn, np.nan), np.where(c, Zo, np.nan)
    for cm in (0., 1., 2.): B.setdefault(code, {}).setdefault(cm, {})[nm] = (book(p, Zn, cm, direct=direct), book(p, Zo, cm, direct=direct))
dev = panel("dev"); A, c = moments(dev, 5.); t95, t05 = T0("1995-01-04"), T0(CUT); wk = np.arange(len(WED))
two = lambda a, z: np.where((wk < t05)[:, None], a, z)                     # weights: frozen at end 1994 for the old years, end 2004 after
WF = two(pooled(A, c, "frozen", freeze="1994-12-28"), pooled(A, c, "frozen", freeze="2004-12-31")); W = dict(monthly=pooled(A, c, "monthly"), forget=pooled(A, c, "forget"), frozen=WF)
def trend(nm, coinrule=False):
    P = daily(nm)["P"]; P = P[list(pan(nm)["m"])] if nm in SETS else P; L = P.ffill(limit=5); t = (L > L.shift(21)) if coinrule else (L.rolling(50).mean() > L.rolling(200).mean()); return t.astype(float).reindex(WED, method="ffill", tolerance=5 * D).values
def fwd4(nm, p): L = np.log(daily(nm)["P"][list(p["m"])]).ffill(limit=5); a = lambda f: L.reindex(WED + f * D, method="ffill", tolerance=5 * D).values; return np.where(p["live"], ((a(29) - a(1)) / (p["v"] * 20 ** .5)).clip(-4, 4), np.nan)
XQ = lambda p: np.nan_to_num(np.concatenate([p["X"], np.log(np.maximum(p["v"], 1e-4) / .015)[..., None].clip(-3, 3)], 2)); XD = XQ(dev); y1 = np.where(dev["live"], (np.log1p(dev["ret"]) / (dev["v"] * 5 ** .5)).clip(-4, 4), np.nan); y4 = fwd4("dev", dev)
def gapz(f):                                                               # score against its own last 104 scored weeks, trend weeks only (as in the account book of RESOLVE-153)
    o = np.full(f.shape, np.nan)
    for j in range(f.shape[1]):
        q = pd.Series(f[:, j]).dropna()
        if len(q) > 25: z = (q - q.shift(1).rolling(104, min_periods=20).mean()) / q.shift(1).rolling(104, min_periods=20).std(); o[q.index, j] = z.clip(-3, 3)
    return o
def full(td, freeze):
    m = (td > 0) & np.isfinite(y1) & (wk < T0(freeze) - 1)[:, None]; Xq = XD[m]; mu, s = Xq.mean(0), Xq.std(0); Zq = (Xq - mu) / s; w = 5 / np.maximum(m.sum(1), 1)[np.nonzero(m)[0]]; u = y1[m]; a0 = np.average(u, weights=w); be = np.linalg.solve((Zq * w[:, None]).T @ Zq + 300 * np.eye(Zq.shape[1]), (Zq * w[:, None]).T @ (u - a0)); return lambda x: a0 + ((x - mu) / s) @ be, (a0 + Zq @ be).mean(), (a0 + Zq @ be).std()
tdev = {k: trend("dev", k) for k in (False, True)}; FM = {(k, f): full(tdev[k], f) for k in (False, True) for f in ("1995-01-04", CUT)}
w4 = 5 / np.maximum(((tdev[False] > 0) & np.isfinite(y4)).sum(1), 1) / 4; c4 = 2 * dev["cost"] / (dev["v"] * 20 ** .5); marks = list(range(t95, len(WED), 13)); MO = []
for t in marks: k = (tdev[False] > 0) & np.isfinite(y4) & (wk <= t - 6)[:, None]; MO.append(LogisticRegression(C=1 / 75., max_iter=200).fit(XD[k], (y4 - c4)[k] > 0, sample_weight=np.broadcast_to(w4[:, None], k.shape)[k]))
pd.to_pickle(dict(W=W, MO=MO, marks=marks), f"{W_}/models.pkl"); k05 = int(np.argmin([abs(m - t05) for m in marks])); LK = {}; frozen_i = [0 if m < t05 else k05 for m in marks]
for nm in SETS:
    p = pan(nm); F = {m: apply(p, w) for m, w in W.items()}; vote = np.where(p["live"], (p["X"] * VOTE).mean(2), np.nan); Z = {m: standard(f) for m, f in F.items()}; put("TRANSFER-ADAPT", nm, p, Z["forget"], Z["frozen"]); put("U-MIND", nm, p, Z["monthly"], standard(vote)); put("GOLD-LEARN (closed)", nm, p, Z["monthly"], Z["frozen"])
    E = {m: own(p, m, years=8)[0] for m in ("frozen", "monthly", "regime")}; e = {m: standard(f) for m, f in E.items()}; put("V2-LEARN", nm, p, e["monthly"], e["frozen"]); put("HYB1-REGIME", nm, p, e["regime"], e["monthly"])
    on = {k: np.where(p["live"], trend(nm, k), np.nan) for k in (False, True)}; X = XQ(p); PQ, PF = np.full(on[False].shape, np.nan), np.full(on[False].shape, np.nan)
    for i, a in enumerate(marks): z = marks[i + 1] if i + 1 < len(marks) else len(WED); x = X[a:z].reshape(-1, X.shape[2]); PQ[a:z] = MO[i].predict_proba(x)[:, 1].reshape(z - a, -1); PF[a:z] = MO[frozen_i[i]].predict_proba(x)[:, 1].reshape(z - a, -1)
    k = on[False] > 0; g = lambda q: np.where(p["live"] & (wk >= t95)[:, None], np.nan_to_num(gapz(np.where(k, q, np.nan))), np.nan); zq, zf = g(PQ), g(PF); put("U3-LEARN", nm, p, zq, zf); size = lambda z: np.where(p["live"], k * np.clip(1 + .5 * z, 0, 2), np.nan); put("U3-LEARN as size", nm, p, size(zq), on[False], True); y4n = fwd4(nm, p)
    for cd, kk in (("FULLMODEL-GOLD", False), ("FULLMODEL-BTC", True)):
        m_ = np.full(on[kk].shape, np.nan); sc = m_.copy()
        for f, (i0, i1) in (("1995-01-04", (t95, t05)), (CUT, (t05, len(WED)))): fn, mm, ss = FM[kk, f]; q = fn(X[i0:i1].reshape(-1, X.shape[2])).reshape(i1 - i0, -1); sc[i0:i1] = q; m_[i0:i1] = np.clip(np.round((1 + (q - mm) / ss * .25) * 4) / 4, .5, 1.5)
        put(cd, nm, p, on[kk] * m_, on[kk], True); LK[cd, nm] = link(np.where(on[kk] > 0, sc, np.nan), p["y"], start=t95); put(cd + " as own book", nm, p, np.where(p["live"] & (wk >= t95)[:, None], np.nan_to_num(gapz(np.where(on[kk] > 0, sc, np.nan))), np.nan), on[kk], False)
    LK["U3 learned", nm] = link(np.where(k, PQ, np.nan), y4n, start=t95); LK["U3 frozen", nm] = link(np.where(k, PF, np.nan), y4n, start=t95); sg = np.sign; Xx = p["X"]; tv = (sg(Xx[..., 0]) + sg(Xx[..., 1]) + sg(Xx[..., 2])) / 3; vo = (3 * tv - sg(Xx[..., 3])) / 4; mk = lambda s: np.where(p["live"], s, np.nan); put("V2-SIGNALS", nm, p, 2 * mk(vo), 1.25 * mk(tv)); print(nm, "done", flush=True)
pd.to_pickle(B, f"{W_}/fam1.pkl"); O = {k: report(k, B[k][1.], B[k][2.]) for k in B if "own book" not in k}; print({f"{a} {b}": sl(v) for (a, b), v in LK.items()}); O["links"] = {f"{a} {b}": v for (a, b), v in LK.items()}
for k in ("U3-LEARN", "FULLMODEL-GOLD as own book", "FULLMODEL-BTC as own book", "U-MIND", "TRANSFER-ADAPT", "V2-LEARN", "HYB1-REGIME"):
    r = {}
    for nm, sets, sp in (("new sets 2005 on", ("us", "land"), "new years"), ("old years, all", SETS, "old years"), ("all sets 2005 on", SETS, "new years")): a, z = joint(B[k][1.], sets, sp); r[nm] = [alone(a), alone(z)]
    O["books alone " + k] = r; print(k, {n: [f"{q['sr']:+.2f} ({q['se']:.2f})" for q in v] for n, v in r.items()})
save("fam1", O)
