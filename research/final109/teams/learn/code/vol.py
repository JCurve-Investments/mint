"""MI1-E-LEARN on 919 new shares: weights of four volatility memories learned from recent scores, against weights frozen after 750 days. Loss (primary) and money when shares are sized by either forecast."""
from base import *
O = {}; ql = lambda y, f: y / f - np.log(y / f) - 1
def one(nm):
    P = np.log(daily(nm)["P"]); r = P.ffill(limit=5).diff().where(P.notna()); r = r.clip(-.5, .5); y = r ** 2; ok = y.notna(); N = ok.cumsum(); fl = 1e-7; y = y.clip(lower=fl)
    X = [y.ewm(halflife=k, min_periods=30, ignore_na=True).mean().shift(1) for k in (10, 20, 40, 80)]; base = sum(X) / 4                # known the evening before
    lv = [(y / x).clip(upper=20).expanding(100).mean().shift(1) for x in X]; X = [x * l for x, l in zip(X, lv)]                       # each memory put on the right level from the past only
    dead = (r.abs().rolling(20, min_periods=10).median() > 0); Q = [ql(y, x).clip(upper=20).where(ok & dead) for x in X]; early = [q.where(N <= 750).mean() for q in Q]; mn = pd.concat(early, axis=1).min(axis=1); wf = [np.exp(-(e - mn) * 63) for e in early]; t = sum(wf); wf = [w / t for w in wf]
    S = [q.ewm(halflife=126, min_periods=60, ignore_na=True).mean().shift(1) for q in Q]; m = pd.DataFrame(np.fmin.reduce([s.values for s in S]), S[0].index, S[0].columns); w = [np.exp(-(s - m) * 63) for s in S]; t = sum(w); w = [a / t for a in w]
    A, C = sum(x * k for x, k in zip(X, wf)), sum(x * k for x, k in zip(X, w)); k = (N > 752) & ok & dead & A.notna() & C.notna(); L = (ql(y, A) - ql(y, C)).clip(-20, 20).where(k); eq = (ql(y, sum(X) / 4) - ql(y, C)).clip(-20, 20).where(k); s = r.where(k); sz = lambda F: (.01 / F ** .5).clip(upper=1.5).shift(1); hold = {n: sz(F) for n, F in (("learned", C), ("frozen", A))}; mon = {n: (h * np.expm1(r) - h.diff().abs() * daily(nm)["cost"]).where(k) for n, h in hold.items()}; return L, mon, eq
def test(x, L=63):
    x = x.dropna(); g = np.random.default_rng(5); a = np.r_[0, np.cumsum(x.values)]; n = len(x); i = g.integers(0, n - L, (4000, n // L)); d = (a[i + L] - a[i]).sum(1) / (L * (n // L)); return dict(gain=float(x.mean()), se=float(d.std()), p=float(st.norm.sf(x.mean() / d.std())), days=n)
R = {n: one(n) for n in SETS}; f = lambda q: f"{q['gain']:+.5f} ({q['se']:.5f}) p {q['p']:.1e}"
for nm in SETS: L = R[nm][0]; m = L.mean(); O[nm] = dict(all=test(L.mean(axis=1)), after2005=test(L.mean(axis=1)[CUT:]), before=test(L.mean(axis=1)[:CUT]), better=int((m > 0).sum()), markets=int(m.notna().sum()), against_equal=test(R[nm][2].mean(axis=1))); print(nm, {k: f(v) if isinstance(v, dict) else v for k, v in O[nm].items()})
J = pd.concat([R[n][0].mean(axis=1) for n in ("us", "land")], axis=1).mean(axis=1); O["PRIMARY"] = test(J); O["halves"] = [test(J[a:z]) for a, z in ((None, "2004"), ("2005", "2014"), ("2015", None))]; print("PRIMARY", f(O["PRIMARY"]), [f(q) for q in O["halves"]])
for nm, sets in (("new", ("us", "land")), ("all", SETS)):
    M = {v: pd.concat([R[n][1][v].mean(axis=1) for n in sets], axis=1).mean(axis=1).dropna() for v in ("learned", "frozen")}; c = compare(M["learned"].values, M["frozen"].values, ann=252., L=63); O["money " + nm] = c; print("money, sized by learned against frozen:", nm, sh(c)); mo = {v: x.groupby(x.index.to_period("M")).sum() for v, x in M.items()}; k = mo["frozen"].std() / mo["learned"].std(); print("  worst months (5%)", {v: float((x * (k if v == "learned" else 1)).nsmallest(len(x) // 20).mean()) for v, x in mo.items()})
save("vol", O)
