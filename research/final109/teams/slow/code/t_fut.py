"""Tests T, T2 (trend funds' coming trades) and C (crowded speculators) on years before the futures files begin."""
from common import *
Q = f"{RAW}/r153_quant/fred"; FQ = lambda s: cut(pd.to_numeric(pd.read_csv(f"{Q}/{s}.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0], errors="coerce").dropna())
def ret(p): r = p.pct_change(); return r.where(r.abs() < .25, 0.).fillna(0)
def bond(s, yrs):  # daily return of a bond with constant maturity from its yield, above the short rate (futures-like)
    y = fr(s) / 100; k = yrs * 2; dur = (1 - (1 + y / 2) ** -k) / y; return (-dur.shift(1) * y.diff() + .5 * yrs * yrs * .7 * y.diff() ** 2).clip(-.1, .1).fillna(0)
fx = {"mark": ("DEXGEUS", -1), "yen": ("DEXJPUS", -1), "pound": ("DEXUSUK", 1), "franc CH": ("DEXSZUS", -1), "Canada": ("DEXCAUS", -1), "Australia": ("DEXUSAL", 1), "France": ("DEXFRUS", -1), "Italy": ("DEXITUS", -1)}
P = {k: ret(FQ(s) ** e) for k, (s, e) in fx.items()} | {"S&P 500": ret(yy("^GSPC").c), "Nikkei": ret(yy("^N225").c), "FTSE": ret(yy("^FTSE").c), "DAX": ret(yy("^GDAXI").c), "10y": bond("DGS10", 10), "30y": bond("DGS30", 30), "oil": ret(FQ("DCOILWTICO"))}
GRP = {k: "fx" if k in fx else "bonds" if k in ("10y", "30y") else "oil" if k == "oil" else "shares" for k in P}
def basket(parts, hold, cost, a, e, late=1):
    G = {}
    for m, (z, r) in parts.items():
        c = cost[m] if isinstance(cost, dict) else cost; g, n, n2, t = truehold(z, r, c, hold, late); k = (g.index >= max(pd.Timestamp(a), z.dropna().index[0])) & (g.index <= e); g, n, n2, t = (x[k] for x in (g, n, n2, t)); s = g[g != 0].std() if (g != 0).sum() > 100 else np.nan; s = g.std(); G[m] = pd.DataFrame(dict(g=g / s, n=n / s, n2=n2 / s, turn=t / s))
    f = lambda c: pd.DataFrame({m: x[c] for m, x in G.items()}); one = {m: float(x.g.mean() / x.g.std() * 252 ** .5) for m, x in G.items()}; av = f("g").mean(axis=1); se1 = lib._bse(av.dropna(), 91, 252); return {c: f(c).mean(axis=1).dropna() for c in ("g", "n", "n2")}, one, dict(sr=float(av.mean() * 252 ** .5), se=se1), dict(sr=float(f("n").mean(axis=1).mean() * 252 ** .5), se=se1)
def rep(nm, o):
    B, one, sg, sn = o; d = dict(gross=res.sr(B["g"], 252), net=show(nm, B["n"], 252), x2=res.sr(B["n2"], 252), by_market={k: round(v, 2) for k, v in one.items()}, single_gross=sg, single_net=sn, first=str(B["n"].index[0])[:10]); print("     gross", round(d["gross"]["sr"], 2), "x2", round(d["x2"]["sr"], 2), "one market", {k: round(v, 3) for k, v in sg.items()}, d["by_market"]); return d
D_ = {}; tz = {m: (A.sd1(A.tbook(lev(r))), r) for m, r in P.items()}
D_["T"] = rep("T PRIMARY 1980-1998", basket(tz, 5, .0002, "1980-01-01", "1998-12-31"))
for g in ("fx", "bonds", "shares", "oil"): D_["T " + g] = rep("   " + g, basket({m: v for m, v in tz.items() if GRP[m] == g}, 5, .0002, "1980-01-01", "1998-12-31"))
D_["T late"] = rep("   one more session late", basket(tz, 5, .0002, "1980-01-01", "1998-12-31", 2))
# T2: contract tick (points), dollars a point, price near mid 2024 -> cost a side = half a tick + $2.50
CT = dict(CL=(.01, 1000, 75), ES=(.25, 50, 5000), NQ=(.25, 20, 18000), ZN=(1 / 64, 1000, 110), ZB=(1 / 32, 1000, 119), **{"6E": (.00005, 125000, 1.08), "6J": (.0000005, 12500000, .0065), "6B": (.0001, 62500, 1.27)}, ZC=(.25, 50, 450), ZS=(.25, 50, 1150), HG=(.0005, 25000, 4.2), SI=(.005, 5000, 27), GC=(.1, 100, 2200))
cost = {m: (t / 2 * d + 2.5) / (d * p) for m, (t, d, p) in CT.items()}; print("cost a side %", {m: round(100 * c, 4) for m, c in cost.items()}, "mean", round(100 * np.mean(list(cost.values())), 4)); D_["cost_side"] = cost
fz = {m: (A.sd1(A.tbook(lev(fut(m)))), fut(m)) for m in CT}; tw = {m: fz[m] for m in CT if m != "GC"}
for nm, pr, a in (("T2 12 futures, measured cost 1999-2025", tw, "1999-01-01"), ("T2 12 futures plus gold 2015-2025", fz, "2015-01-01"), ("T2 12 futures 1999-2009", tw, "1999-01-01"), ("T2 12 futures 2010-2025", tw, "2010-01-01"), ("T2 gold alone", {"GC": fz["GC"]}, "2001-01-01")): o = basket(pr, 5, cost, a, "2009-12-31" if "2009" in nm else "2025-06-30"); D_[nm] = rep(nm, o)
o = basket(fz, 5, cost, "2015-01-01", "2025-06-30"); cal = [o[0][k].pipe(lambda s: s * .006).reindex(pd.date_range(o[0][k].index[0], END - D)).fillna(0) for k in ("g", "n", "n2")]; j = res.judge(*cal); acc = j.pop("account"); acc.to_frame("r").to_parquet(f"{O}/TRENDFUND.parquet"); D_["money"] = j; print("  MINT", round(j["eq_pp"], 2), round(j["se"], 2), "x2", round(j["x2cost_pp"], 2), "gross", round(j["gross_pp"], 2), "link", round(j["link_with_mint"], 2), "money used", j["capital_share"])
# C: crowded speculators before the futures files begin
gm = pd.read_csv(f"{F}/gold_m_part.csv"); gm = gm[(gm.Date.str.len() == 7) & (gm.Date >= "1984") & (gm.Date <= "2000-12")]
cz = {"6C": "Canada", "6S": "franc CH", "6J": "yen", "6E": "mark", "6B": "pound", "6A": "Australia", "ZN": "10y", "ZB": "30y", "CL": "oil"}; P["HO"] = ret(FQ("DHOILNYH")); cz["HO"] = "HO"; K = {}; cc = {}
for m, k in cz.items(): r = P[k]; K[m] = (A.onto(A.three(A.cotz(m)), r.index, 25), r); cc[m] = .0004
def bk20(z, r, c): return truehold(z, r, c, 20, 1)
o = basket({m: v for m, v in K.items()}, 20, cc, "1986-06-01", "1999-12-31")
# gold: monthly average prices, one month skipped, sign of crowding at month end
g = pd.Series(gm.Price.values.astype(float), pd.to_datetime(gm.Date)); tb = fr("TB3MS").reindex(g.index) / 1200; z = A.three(A.cotz("GC")); z = z[~z.index.duplicated()]; zm = z.groupby(z.index.to_period("M")).last(); y = g.shift(-2) / g.shift(-1) - 1 - tb.shift(-1); y.index = y.index.to_period("M"); w = (zm.reindex(y.index).fillna(0) * .1 / 12 ** .5 / y.shift(2).rolling(12, min_periods=6).std()).clip(-1.5, 1.5); gn = (w * y - w.diff().abs().fillna(0) * .0002)["1986-06":"1999-10"].dropna(); D_["C gold monthly"] = show("C gold alone, monthly", gn, 12, 365)
D_["C ten markets"] = rep("C ten daily markets", o); mo = o[0]["n"].groupby(o[0]["n"].index.to_period("M")).sum() * 10; mg = o[0]["g"].groupby(o[0]["g"].index.to_period("M")).sum() * 10; sg = gn / gn.std() * mo.std() / 10 ** .5; allm = pd.concat([mo, sg.reindex(mo.index).fillna(0)], axis=1).sum(axis=1); D_["C"] = show("C PRIMARY 1986-1999, 11 markets", allm, 12, 365)
dump("TC", D_)
