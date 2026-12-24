"""C4: government bond carry over 22 countries; bond trend; E: long history. Monthly averages, one whole month skipped."""
from core import *
CC = "US GB DE FR JP AU CA CH SE DK NO FI ES IT NL BE NZ AT IE PT KR ZA".split()
def rd(k, c): d = pd.read_csv(f"{D_}/fred/{k}{c}.csv"); d.columns = ["d", "v"]; s = pd.Series(pd.to_numeric(d.v, errors="coerce").values, me(pd.to_datetime(d.d))) / 100; return s[s.index < END]
Y = pd.DataFrame({c: rd("IRLTLT01", c) for c in CC}); Q = pd.DataFrame({c: rd("IR3TIB01", c) for c in CC}); us3 = Q.US
def ret(Y, Q, n=10):
    """Par bond bought at last month's average yield, sold at this month's; above the local 3-month rate."""
    y0, y1 = Y.shift(1), Y; k = y0; m = 2 * n - 1 / 6; p = k / y1 * (1 - (1 + y1 / 2) ** -m) + (1 + y1 / 2) ** -m; return p - 1 + y0 / 12 - Q.shift(1) / 12
R = ret(Y, Q)      # clean price change plus a month of coupon less the 3-month rate
def book(sig, skip=1, scale=True, cm=1., mn=8):
    s = sig.shift(1 + skip); v = R.rolling(36, min_periods=24).std().shift(1); ok = s.notna() & v.notna() & R.notna(); s = s.where(ok); rk = s.rank(axis=1); rk = rk.sub(rk.mean(axis=1), axis=0); w = rk.div(rk.abs().sum(axis=1), axis=0) * 2; w = w[ok.sum(axis=1) >= mn].fillna(0); a = (w / v.reindex(w.index)).fillna(0) if scale else w; a = a.div(a.abs().sum(axis=1), axis=0) * 2; g = (a * R.reindex(a.index)).sum(axis=1); to = a.diff().abs().sum(axis=1).fillna(0) + a.abs().sum(axis=1) * 8 / 12; n = g - cm * .0004 * to; return g, n, a, float(a.diff().abs().sum(axis=1).mean() * 12)
slope = Y - Q; O = {}
print("check: flat 5% bond monthly return", float(ret(pd.DataFrame({"x": [.05, .05]}), pd.DataFrame({"x": [0., 0.]})).iloc[1, 0]), "should be about .0041")
g, n, a, to = book(slope); n2 = book(slope, cm=2.)[1]; sc = lambda x: scaled(x, .1).pipe(lambda k: (x * 0 + k).dropna()); O["C4"] = dict(first=str(n.index[0])[:7], turnover=to, countries=int((a != 0).sum(axis=1).max())) | record(n, n2, g, start="1900"); O["C4"]["since_2005"] = sr(n["2005":]); print(O["C4"]["first"], to, O["C4"]["countries"]); show("C4 net", O["C4"]["periods"]); print("primary", O["C4"]["primary"], "x2", f(O["C4"]["doubled"]), "gross", f(O["C4"]["gross"]), O["C4"]["mint"]); print("vol a year of book at 1 unit a side", n["2005":].std() * 12 ** .5)
mom = (1 + R.fillna(0)).rolling(11).apply(np.prod, raw=True).where(R.notna().rolling(11).sum() == 11); ts = np.sign(mom - 1)
O["C4"]["neighbours"] = {}
for k, x in {"12-month average clue": book(slope.rolling(12).mean()), "no spread scaling": book(slope, scale=False), "two months skipped": book(slope, skip=2), "cross-country trend": book(mom), "outside euro area": None}.items():
    if x is None: keep = "US GB JP AU CA CH SE DK NO DE NZ KR ZA".split(); x = book(slope[keep].reindex(columns=CC), mn=6)
    O["C4"]["neighbours"][k] = periods(x[1]); show("  " + k, O["C4"]["neighbours"][k])
v = R.rolling(36, min_periods=24).std().shift(1); p = ts.shift(2) / v; k = (p * R).notna(); w = p.where(k); w = w.div(k.sum(axis=1), axis=0).fillna(0); tg = (w * R.fillna(0)).sum(axis=1)[k.sum(axis=1) >= 4]; tn = tg - .0004 * (w.diff().abs().sum(axis=1) + w.abs().sum(axis=1) * 8 / 12).reindex(tg.index); lo = ((1 / v).where(k).div(k.sum(axis=1), axis=0) * R).sum(axis=1).reindex(tg.index); O["bond_trend"] = dict(net=periods(tn), long_only=periods(lo), mint=beside_m(tn, 2 * tn - tg)); show("bond trend each market 12-1", periods(tn)); show("  always long bonds", periods(lo)); print({q: O["bond_trend"]["mint"][q] for q in ("gain", "se", "x2", "link")})
rng = np.random.default_rng(1); x = n.values; q = {}
for nm, s in (("none", 0.), ("planted_.5", .5)):
    z = x - x.mean() + s * x.std() / 12 ** .5; c = 0
    for i in range(200): i0 = rng.integers(0, len(z) - 6, len(z) // 6); c += sr(np.concatenate([z[j:j + 6] for j in i0]), B=500, seed=i)["p"] < .05
    q[nm] = c / 200
O["C4"]["controls_share_found"] = q; print(q); pd.DataFrame({"C4": n, "C4x2": n2, "C4g": g, "BT": tn}).to_parquet(f"{OUT}/c4.parquet"); save("c4", O)
