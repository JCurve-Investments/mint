"""C3: shrinkage over 153 factors, two regions, learned yearly on earlier months only."""
from core import *
L = pd.read_csv(f"{D_}/clusters.csv").set_index("characteristic").cluster.str.lower().str.replace("[ -]", "_", regex=True)
F = pd.read_parquet(f"{J}/factors_m.parquet"); F = F[F.location.isin(C) & (F.n_stocks_min >= 20)]; F["date"] = me(F.date); M = market()
def region(cs):
    X = []; W = 0
    d = F[F.location.isin(cs)].pivot_table(index="date", columns=["name", "location"], values="ret", observed=True); R = d.T.groupby(level=0).mean().T; R.columns = R.columns.astype(str); m = M[cs].mean(axis=1); be = beta(R, m); H = R - be.mul(m.reindex(R.index), axis=0); s = float(np.mean([side(c) for c in cs])); cost = pd.Series({k: (TURN[L[k]] * s + FIXED) / 12 for k in H}); return H, cost
_CC = {}
def _corr(tr):
    k = (tr.index[0], tr.index[-1], tr.shape, float(np.nansum(tr.values[-1])))
    if k not in _CC: _CC[k] = tr.corr(min_periods=60).fillna(0).values if tr.isna().values.any() else np.corrcoef(tr.values.T)
    return _CC[k]
def engine(H, cost, z=1., cm=1., first=1995, minm=120, equal=False):
    """Returns gross, net monthly returns in units of past risk."""
    v = H.rolling(36, min_periods=24).std().shift(1); Z = (H / v).clip(-6, 6); K = cost / v; g = []; n = []
    for y in range(first, 2026):
        tr = Z[:f"{y-1}-12"]; te = Z.loc[str(y)]; kt = K.reindex(te.index)
        if not len(te): continue
        ok = tr.columns[(tr.notna().sum() >= minm) & (te.notna().mean() > .9)]; tr = tr[ok].iloc[-600:]
        if len(ok) < 40: continue
        if equal: w = np.ones(len(ok))
        else: m = tr.mean(); c = K[ok].reindex(tr.index).iloc[-36:].mean(); m = np.sign(m) * (m.abs() - cm * c).clip(lower=0); R = _corr(tr); w = np.linalg.solve(R + z * np.eye(len(ok)), m.values)
        if np.abs(w).sum() == 0: g.append(te.iloc[:, 0] * 0); n.append(te.iloc[:, 0] * 0); continue
        w = w / np.abs(w).sum(); r = te[ok].fillna(0) @ w; k = (kt[ok].fillna(kt[ok].median()) @ np.abs(w)); g.append(r); n.append(r - cm * k)
    return pd.concat(g), pd.concat(n)
def pair(regs, **k):
    A = [engine(H, c, **k) for H, c in regs]; v = [a[0].rolling(36, min_periods=24).std().shift(1) for a in A]; q = lambda i: sum((a[i] / x).replace([np.inf, -np.inf], np.nan) for a, x in zip(A, v)).dropna() / 2 * .1 / 12 ** .5; return q(0), q(1)
if __name__ == "__main__":
    RG = [region(["usa"]), region(C[1:])]; print([x[0].shape for x in RG]); O = {}; S = {}
    g, n = pair(RG); n2 = pair(RG, cm=2.)[1]; O["C3"] = record(n, n2, g); show("C3 net", O["C3"]["periods"]); show("C3 gross", O["C3"]["gross_periods"]); print("x2", f(O["C3"]["doubled"]), O["C3"]["mint"]); S = {"C3": n, "C3x2": n2, "C3g": g}
    eg, en = pair(RG, equal=True); O["C3"]["equal_weight"] = dict(net=periods(en), gross=periods(eg)); show("equal net", periods(en)); show("equal gross", periods(eg)); O["C3"]["against_equal"] = dict(net=diff(n["2005":], en["2005":]), gross=diff(g["2005":], eg["2005":])); print(O["C3"]["against_equal"]); O["C3"]["neighbours"] = {}
    for z in (.3, 3, 10): x = pair(RG, z=z); O["C3"]["neighbours"][f"z={z}"] = dict(from_2005=sr(x[1]["2005":]), from_2015=sr(x[1]["2015":])); print("nb", z, f(sr(x[1]["2005":])), f(sr(x[1]["2015":])), f(sr(x[0]["2005":])))
    for nm, i in (("US", 0), ("ex-US", 1)): x = engine(*RG[i]); O["C3"]["neighbours"][nm] = dict(from_2005=sr(x[1]["2005":]), from_2015=sr(x[1]["2015":]), gross_2005=sr(x[0]["2005":])); print("nb", nm, f(sr(x[1]["2005":])), f(sr(x[1]["2015":])), f(sr(x[0]["2005":])))
    O["C3"]["cost_ladder"] = {str(m): dict(from_2005=sr((q := pair(RG, cm=m)[1])["2005":]), from_2015=sr(q["2015":])) for m in (.1, .25, .5)}; print("ladder", {k: (f(v["from_2005"]), f(v["from_2015"])) for k, v in O["C3"]["cost_ladder"].items()})
    BIG = [(H, (H.columns.to_series().map(lambda k: TURN[L[k]] * .0005) + .003) / 12) for H, _ in RG]; q = pair(BIG); O["C3"]["large_firm_costs"] = periods(q[1]); show("large firm", periods(q[1])); q = pair(BIG, equal=True); O["C3"]["large_firm_equal"] = periods(q[1]); show("large firm equal", periods(q[1]))
    pd.DataFrame(S).to_parquet(f"{OUT}/c3.parquet"); save("c3", O)
