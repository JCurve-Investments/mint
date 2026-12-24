"""C1 four classic factors, C2 factor momentum, E4 volatility-managed; JKP themes with dead shares."""
from core import *
P, M = themes(), market(); ALL = list(TURN); O = {}
def prep(on=True, look=36):
    H, K, B = hedged(P, M, on); v = H.rolling(look, min_periods=min(24, look)).std().shift(1); return H, K, v
def c1(H, K, v, th=FOUR, cs=C, cm=1.):
    """Equal risk over themes and countries. Returns gross, net."""
    G = {}; N = {}
    for c in cs:
        for t in th: x = H[c, t]; G[c, t] = x / v[c, t]; N[c, t] = (x - cm * (ycost(c, t) / 12 + K[c, t])) / v[c, t]
    a = lambda X: pd.DataFrame(X).T.groupby(level=0).mean().T.mean(axis=1).dropna() * .1 / 12 ** .5; return a(G), a(N)
def full(on=True, look=36, **k): H, K, v = prep(on, look); g, n = c1(H, K, v, **k); return g, n, c1(H, K, v, cm=2., **k)[1]
base = prep(); g, n = c1(*base); n2 = c1(*base, cm=2.)[1]; O["C1"] = record(n, n2, g); show("C1 net", O["C1"]["periods"]); show("C1 gross", O["C1"]["gross_periods"]); print("x2", f(O["C1"]["doubled"]), O["C1"]["mint"]); S = {"C1": n, "C1x2": n2, "C1g": g}
O["C1"]["theme_alone"] = {t: periods(c1(*base, th=[t])[1]) for t in FOUR}
for t in FOUR: show("  "+t, O["C1"]["theme_alone"][t])
NB = {"unhedged": dict(on=False), "without momentum": dict(th=["value", "quality", "low_risk"]), "US only": dict(cs=["usa"]), "ex-US": dict(cs=C[1:]), "big five": dict(cs=["usa", "gbr", "deu", "fra", "jpn"]), "24 months": dict(look=24), "60 months": dict(look=60)}
O["C1"]["neighbours"] = {}
for k, a in NB.items(): x = full(**a); O["C1"]["neighbours"][k] = dict(from_2005=sr(x[1]["2005":]), from_2015=sr(x[1]["2015":]), gross_2015=sr(x[0]["2015":])); print("  nb", k, f(sr(x[1]["2005":])), f(sr(x[1]["2015":])))
# ---- C2
def c2(H, K, v, L=12, cm=1., cs=C, always=False, sig=None):
    H, K, v = H[cs], K[cs], v[cs]; s = np.sign(H.rolling(L, min_periods=L).sum()).shift(1); s = s * 0 + 1 if always else s; fl = s.diff().abs().fillna(0); yc = pd.Series({(c, t): ycost(c, t) / 12 for c in cs for t in ALL}); sd = pd.Series({(c, t): side(c) for c in cs for t in ALL}); H, K, v, s = (z[yc.index] for z in (H, K, v, s)); fl = fl[yc.index]; k = s.notna() & v.notna(); a = lambda X: X.where(k).T.groupby(level=0).mean().T.mean(axis=1).dropna() * .1 / 12 ** .5; return a(s * H / v), a((s * H - cm * (yc + K + fl * 2 * sd)) / v)     # a flip changes 2 bought + 2 sold = 4 units; fl = 2 on a flip
g, n = c2(*base); n2 = c2(*base, cm=2.)[1]; O["C2"] = record(n, n2, g); show("C2 net", O["C2"]["periods"]); show("C2 gross", O["C2"]["gross_periods"]); print("x2", f(O["C2"]["doubled"]), O["C2"]["mint"]); S |= {"C2": n, "C2x2": n2, "C2g": g}
ag, an = c2(*base, always=True); O["C2"]["always_long"] = record(an, c2(*base, always=True, cm=2.)[1], ag); show("always net", O["C2"]["always_long"]["periods"]); show("always gross", O["C2"]["always_long"]["gross_periods"]); print(O["C2"]["always_long"]["mint"]); S |= {"ALW": an, "ALWg": ag}
O["C2"]["timing_against_always"] = dict(net_2005=diff(n["2005":], an["2005":]), gross_2005=diff(g["2005":], ag["2005":]), net_2015=diff(n["2015":], an["2015":])); print(O["C2"]["timing_against_always"])
O["C2"]["neighbours"] = {}
for L in (1, 6, 24, 36): x = c2(*base, L=L); O["C2"]["neighbours"][f"{L} months"] = dict(from_2005=sr(x[1]["2005":]), from_2015=sr(x[1]["2015":]), gross_2005=sr(x[0]["2005":])); print("  nb", L, f(sr(x[1]["2005":])), f(sr(x[1]["2015":])), f(sr(x[0]["2005":])))
# ---- E4
O["E4"] = {}
for k in ("C1", "C2"):
    x, x2 = S[k], S[k + "x2"]; var = x.rolling(6).var().shift(1); w = (var.expanding(36).median() / var).clip(upper=2); y = x * w - w.diff().abs() * .0015 * 1.5; d = diff(y["2005":], x["2005":]); O["E4"][k] = dict(managed=sr(y["2005":]), plain=sr(x["2005":]), gain=d); print("E4", k, O["E4"][k])
# ---- cost ladder (amendment 2)
O["ladder"] = {str(m): dict(C1=periods(c1(*base, cm=m)[1]), C2=periods(c2(*base, cm=m)[1])) for m in (0, .25, .5, 1, 2)}; _s, _y, _d = side, ycost, None
side = lambda c: .0005; ycost = lambda c, t: TURN[t] * .0005 + .003
O["ladder"]["large firm"] = dict(C1=periods(c1(*base)[1]), C2=periods(c2(*base)[1]), always=periods(c2(*base, always=True)[1])); side, ycost = _s, _y
for m, x in O["ladder"].items(): print("ladder", m, {k: (f(v["from_2005"]), f(v["from_2015"])) for k, v in x.items()})
H, K, v = base; sz = pd.DataFrame({(c, t): .1 / 12 ** .5 / v[c, t] for c in C for t in FOUR}); O["C1"]["money_bought_per_unit_of_account_at_10pct_theme_risk"] = float((sz.sum(axis=1) / 72)["2015":].mean()); print("bought share", O["C1"]["money_bought_per_unit_of_account_at_10pct_theme_risk"], "book vol", float(S["C1"]["2015":].std() * 12 ** .5))
# ---- controls C1 test size
rng = np.random.default_rng(1); x = S["C1"]["2005":].values; q = {}
for nm, s in (("none", 0.), ("planted_.5", .5)):
    z = x - x.mean() + s * x.std() / 12 ** .5; c = 0
    for i in range(200): i0 = rng.integers(0, len(z) - 6, len(z) // 6); y = np.concatenate([z[a:a + 6] for a in i0]); r = sr(y, B=500, seed=i); c += r["p"] < .05
    q[nm] = c / 200
O["C1"]["controls_share_found"] = q; print(q)
pd.DataFrame(S).to_parquet(f"{OUT}/c12.parquet"); save("c12", O)
