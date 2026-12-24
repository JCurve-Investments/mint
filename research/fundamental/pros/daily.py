"""C1 with daily returns beside MINT (planned), and E6: C1 to C4 and E1 at equal risk beside MINT (monthly)."""
import io, contextlib
from core import *
with contextlib.redirect_stdout(io.StringIO()): import c12 as z, funds as F
H, K, v = z.base; _, _, B = hedged(z.P, z.M); md = pd.read_parquet(f"{J}/mkt_d.parquet"); md = md[md.location.isin(C)].pivot_table(index="date", columns="location", values="ret", observed=True)
def dbook(cm):
    T = 0
    for c in C:
        d = pd.read_parquet(f"{J}/td_{c}.parquet"); assert d.date.max() < END; d = d.pivot_table(index="date", columns="name", values="ret", observed=True)["2010":]; mk = me(d.index); q = 0
        for t in FOUR: w = 1 / v[c, t]; be = B[c, t]; r = d[t].fillna(0) - be.reindex(mk).values * md[c].reindex(d.index).fillna(0); q = q + r * w.reindex(mk).fillna(0).values - cm * ((ycost(c, t) / 252) + K[c, t].reindex(mk).values / 21) * w.reindex(mk).fillna(0).values
        T = T.add(q / 4, fill_value=0) if not isinstance(T, int) else q / 4
    return T / len(C) * .1 / 12 ** .5
D = {m: dbook(m) for m in (0, 1, 2)}; O = {}
for nm, (n, n2) in dict(base=(D[1], D[2])).items(): r, a = F.money(n["2010":], n2, D[0]); F.acct("C1", a); O["C1_daily"] = r; print("C1 daily", {k: r[k] for k in F.keep}, "gross pp", r["gross_pp"], f(r["own"])); mth = n.resample("ME").sum(); print("agrees with monthly", np.corrcoef(mth["2012":], z.S["C1"].reindex(mth.index)["2012":])[0, 1])
S = {"C1": z.S["C1"], "C2": z.S["C2"], "C3": pd.read_parquet(f"{OUT}/c3.parquet").C3 if os.path.exists(f"{OUT}/c3.parquet") else None, "C4": pd.read_parquet(f"{OUT}/c4.parquet").C4, "E1": F.S["E1"].resample("ME").sum(), "live trend": F.S["E2 trend"].resample("ME").sum(), "bond trend": pd.read_parquet(f"{OUT}/c4.parquet").BT}
Z = pd.DataFrame({k: x / x.rolling(36, min_periods=24).std().shift(1) for k, x in S.items() if x is not None}); O["links_monthly_from_2015"] = Z["2015":].corr().round(2).to_dict(); print(Z["2015":].corr().round(2))
for nm, L in {"E6 planned: C1 C2 C3 C4 E1": ["C1", "C2", "C3", "C4", "E1"], "after looking: the three that are not cost-bound, C1 C4 E1": ["C1", "C4", "E1"]}.items():
    x = Z[[k for k in L if k in Z]]["2009":].mean(axis=1, skipna=False).dropna() * .1 / 12 ** .5; O[nm] = dict(periods=periods(x), mint=beside_m(x, x)); print(nm, f(sr(x)), f(sr(x["2015":])), {k: O[nm]["mint"][k] for k in ("gain", "se", "p", "link")})
save("daily", O)
