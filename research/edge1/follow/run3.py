import run2 as R2
from run2 import *
O = {}
FUT = "US DE GB FR IT JP CA AU".split(); SR = {c: al(f"IR3TIB01{c}M156N") for c in C_}
def panel(cl):
    W, Rr, M = {}, {}, {}
    for c, yl, px in zip(C_, Y_, P_):
        if c not in cl or yl is None or px is None or SR[c] is None: print("skip", c, yl is None, px is None, SR[c] is None); continue
        d = pd.DataFrame(dict(y=yl, s=np.log(px).diff(), sr=SR[c])).dropna(); vs = d.s.rolling(36, min_periods=24).std(); x = -(d.s / vs).clip(-3, 3); y0 = d.y / 100; Dn = (1 - (1 + y0 / 2) ** -20) / y0.clip(lower=.001); r = -Dn.shift(1) * y0.diff() + (d.y.shift(1) - d.sr.shift(1)) / 1200; vr = r.rolling(36, min_periods=24).std()
        W[c] = (x / vr).shift(2) * vr.shift(0) * 0 + x.shift(2) / vr.shift(2); Rr[c] = r; M[c] = -(np.sign(-r.rolling(12).sum())).shift(2) / vr.shift(2)
    return pd.DataFrame(W), pd.DataFrame(Rr), pd.DataFrame(M)
def pnl(W, R, cost=.0002, a="2002-01", b="2025-05"):
    k = R.notna() & W.notna(); W = W.where(k).fillna(0); n = k.sum(axis=1).clip(lower=1); W = W.div(n, axis=0) * .1 / 12 ** .5; g = (W * R.fillna(0)).sum(axis=1); c = cost * W.diff().abs().sum(axis=1); return (g - c)[a:b], g[a:b]
def rep(x, g=None): x = x.dropna(); t = test(x, 12, 6); return dict(points_at_10pct=1200 * x.mean() * .1 / (x.std() * 12 ** .5), sharpe=sh(x, 12), p=t["p"], halves=[1200 * h * .1 / (x.std() * 12 ** .5) for h in t["halves"]], n=len(x), before=None if g is None else 1200 * g.mean() * .1 / (x.std() * 12 ** .5))
W, R, M = panel(FUT); x, g = pnl(W, R); O["F5"] = rep(x, g); mean = W.expanding(24).mean(); xt, gt = pnl(W - mean, R); O["timing only (average position removed)"] = rep(xt, gt); L = 1 / R.rolling(36, min_periods=24).std().shift(2); O["always long"] = rep(*pnl(L.where(W.notna()), R)); O["own 12-month trend"] = rep(*pnl(M, R)); O["F5 double cost"] = rep(*pnl(W, R, .0004)); O["1970-2001"] = rep(*pnl(W, R, .0002, "1970-01", "2001-12")); O["by five years"] = {f"{y}": rep(pnl(W, R, .0002, f"{y}-01", f"{y+4}-12")[0])["points_at_10pct"] for y in range(1970, 2025, 5)}; O["each country, after 2002"] = {c: rep(*pnl(W[[c]], R[[c]]))["sharpe"] for c in W}
al_, ar, am = panel(C_); O["all 18 countries"] = rep(*pnl(al_, ar)); us = W["US"]; O["US shares for all"] = rep(*pnl(pd.DataFrame({c: us * R["US"].rolling(36, min_periods=24).std().shift(2) / R[c].rolling(36, min_periods=24).std().shift(2) for c in W}), R)); O["one more month late"] = rep(*pnl(W.shift(1), R)); lng = pnl(L.where(W.notna()), R)[0]; O["link with always long / trend"] = [float(x.corr(lng)), float(x.corr(pnl(M, R)[0]))]
x.to_frame("r").to_parquet("/tmp/e8/raw/e1/follow_f5.parquet"); xt.to_frame("r").to_parquet("/tmp/e8/raw/e1/follow_f5t.parquet")
u = dict(zip(C_, P_))["US"]; us = np.log(u).diff(); xs = -(us / us.rolling(36, min_periods=24).std()).clip(-3, 3)
def slow(p): m = np.log(p.resample("MS").mean()).diff(); v = m.rolling(24, min_periods=12).std(); T = pd.DataFrame(dict(x=xs, y=(m.shift(-2) / v).clip(-4, 4), a=m / v, b=m.shift(1) / v)).dropna()[:"2025-03"]; X = np.c_[np.ones(len(T)), T.a, T.b]; r = lambda q: q - X @ np.linalg.lstsq(X, q, rcond=None)[0]; a, y = r(T.x.values), r(T.y.values); return test(pd.Series(a / a.std() * y / y.std(), T.index), 12, 6)
O["F6 gold"] = slow(yh("GCF").close["2000-09":]); O["F7 bitcoin"] = slow(btc); O["bond fund IEF the same way"] = slow(yjs("IEF")); json.dump(O, open(f"{H}/out/follow3.json", "w"), indent=1, default=float); print("=====3")
for k, v in O.items(): print(k, json.dumps(v, default=lambda x: round(float(x), 4))[:520])
