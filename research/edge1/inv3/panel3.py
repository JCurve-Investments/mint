"""EDGE-1 inv3: weekly clue panel. usage: panel3.py -> panel.pkl in the raw folder. later=1 trades one day later."""
from data3 import *
import sys, pickle
LINK = {k: [(x[:-1], 1 if x[-1] == "+" else -1) for x in v.split()] for k, v in dict(ZW="ZC+", ZC="ZW+ ZS+", ZS="ZC+", CT="ZS+ 6A+", SB="CL+", KC="SB+", LE="ZC-", CL="HG+ 6A+", NG="CL+", HO="CL+", HG="6A+ CL+ ES+", ZN="ES- HG- CL-", ZB="ES- HG- CL-", ES="ZN+", NQ="ZN+", PL="HG+ 6A+", PA="HG+ ES+", HE="LE+ ZC-", GF="LE+ ZC-", OJ="SB+ KC+", ZO="ZC+ ZW+", ZR="ZW+ ZC+", ZM="ZS+", ZL="ZS+ CL+", RB="CL+ HO+", YM="ZN+", RTY="ZN+", ZF="ES- HG- CL-", ZT="ES- HG- CL-", NKD="ES+ ZN+", KE="ZW+ ZC+", BZ="CL+ HG+", GC="6E+ ZN+", BTC="NQ+ 6E+", **{"6E": "6B+ HG+", "6J": "ZN+", "6B": "6E+", "6A": "HG+ CL+", "6C": "CL+ HG+", "6S": "6E+", "6N": "6A+ HG+", "6M": "CL+ ES+", "6Z": "HG+ 6A+"}).items()}
CT_ = {"6E": "EZ", "6J": "JP", "6B": "GB", "6A": "AU", "6C": "CA", "6S": "CH", "6N": "NZ", "6M": "MX", "6Z": "ZA"}
CLUES = "carry macro oi_class oi_own traders conc link".split(); CTRL = "m1 m3 m12 volr".split()
def fred(s): a = pd.read_csv(f"{O}/fred_{s}.csv", index_col=0, parse_dates=True).iloc[:, 0]; a = pd.to_numeric(a, errors="coerce").dropna(); return a[a.index < END]
def cls(m): g = GROUP[m]; return "commodity" if g in COMMOD | {"gold"} else g
def divy(f):
    r = json.load(open(f"{O}/d_{f}.json"))["chart"]["result"][0]; n = lambda t: pd.to_datetime(t, unit="s", utc=True).tz_convert("America/New_York").tz_localize(None).normalize(); c = pd.Series(r["indicators"]["quote"][0]["close"], n(r["timestamp"]), dtype=float).ffill(); c = c[c.index < END]; e = r.get("events", {}).get("dividends", {}); q = pd.Series({n(int(v["date"])): v["amount"] for v in e.values()}).sort_index().reindex(c.index).fillna(0.); y = q.rolling("365D").sum() / c; y[y.index < y.index[0] + 365 * D] = np.nan; return y
def build(later=0, clean=True):
    R = {m: daily(m, clean) for m in ALL}; cal = pd.DataFrame({m: R[m] for m in POOL}).notna().sum(axis=1); cal = cal[cal > 9].index; cal = cal[cal >= "2000-01-01"]
    s = pd.DataFrame({m: R[m].fillna(0).cumsum().reindex(cal, method="ffill", limit=5) for m in ALL}); v = pd.DataFrame({m: R[m].ewm(halflife=40, min_periods=60).std().reindex(cal, method="ffill", limit=5) for m in ALL}); v = v.where(v > 5e-5); fast = pd.DataFrame({m: R[m].rolling(10, min_periods=6).std().reindex(cal, method="ffill", limit=5) for m in ALL})
    W = pd.DatetimeIndex([g.iloc[0] for _, g in pd.Series(cal, cal).groupby(cal.to_period("W"))]); n = lambda k: ((s - s.shift(k)) / (v * k ** .5)).reindex(W); P = dict(m1=n(21), m3=n(63), m12=n(252), volr=np.log(fast / v).reindex(W)); ann = v.reindex(W) * 252 ** .5
    i = np.searchsorted(cal, W) + later; i = np.minimum(i, len(cal) - 1); S = pd.DataFrame(s.values[i], W, ALL); V5 = v.reindex(W) * 5 ** .5; y = (S.shift(-1) - S) / V5
    # rates, known the day before
    f = lambda k: fred(k).pipe(lambda a: a.reindex(cal.union(a.index)).ffill().shift(1).reindex(W)); tb = f("DTB3"); y2, y5, y10, y20 = map(f, ("DGS2", "DGS5", "DGS10", "DGS20"))
    mon = lambda k: (lambda a: a.set_axis(a.index + pd.DateOffset(months=1)).reindex(W, method="ffill", tolerance=70 * D))(fred(k)); us = mon("IR3TIB01USM156N"); sh = {c: mon(f"IR3TIB01{c}M156N") for c in CT_.values()}; sh["JP"] = sh["JP"].fillna(mon("IRSTCI01JPM156N"))
    C = pd.DataFrame(np.nan, W, ALL)
    for m, c in CT_.items(): C[m] = sh[c] - us
    C["ZT"] = y2 - tb + 1.9 * (y2 - tb) / 1.75; C["ZF"] = y5 - tb + 4.5 * (y5 - y2) / 3; C["ZN"] = y10 - tb + 7 * (y10 - y5) / 5; C["ZB"] = y20 - tb + 12 * (y20 - y10) / 10
    for m, e in dict(ES="SPY", NQ="QQQ", YM="DIA", RTY="IWM", NKD="EWJ").items(): C[m] = 100 * divy(e).shift(1).reindex(W, method="ffill") - (sh["JP"] if m == "NKD" else tb)
    C["GC"] = -tb; C["BTC"] = -tb; P["carry"] = C / 100 / ann
    # macro trends
    big = lambda a, per: (a / a.rolling(10 * per, min_periods=2 * per).std()).clip(-2, 2); cl = np.log(fred("ICNSA").rolling(4).sum()); g = big(-(cl - cl.shift(52)), 52); g.index += 9 * D; cp = np.log(fred("CPIAUCNS")).diff(12); q = big(cp - cp.shift(12), 12); q.index += 48 * D
    at = lambda a: a.reindex(W, method="ffill", tolerance=45 * D); g, q = at(g), at(q); d2 = fred("DGS2"); r2 = big(d2 - d2.shift(252), 252).shift(1).reindex(W, method="ffill"); dx = np.log(pd.read_csv(f"{RAW}/b1/DX-Y.NYB.csv", index_col=0, parse_dates=True).close.dropna()); dx = dx[dx.index < END]; dl = big(dx - dx.shift(252), 252).shift(1).reindex(W, method="ffill"); mac = dict(growth=g, infl=q, rate=r2, dollar=dl)
    wt = dict(share=(1, -1, -1, -1), bond=(-1, -1, -1, 1), commodity=(1, 1, 0, -1), gold=(0, 1, -1, -1), bitcoin=(0, 1, -1, -1)); Mx = pd.DataFrame(np.nan, W, ALL)
    for m in ALL:
        if m in CT_: e = sh[CT_[m]] - us; e = e - e.shift(52); Mx[m] = big(e, 52)
        else: w = wt[GROUP[m] if GROUP[m] in wt else "commodity"]; Mx[m] = sum(a * b for a, b in zip(w, (g, q, r2, dl)) if a) / sum(map(abs, w))
    P["macro"] = Mx
    # CFTC
    c = pd.read_parquet(f"{O}/cot3.parquet"); c["t"] = pd.to_datetime(c.report_date_as_yyyy_mm_dd); c = c[c.t < END]; num = lambda k: pd.to_numeric(c[k], errors="coerce"); c["oi"] = np.log(num("open_interest_all").where(lambda x: x > 0)); c["tr"] = np.log(num("traders_tot_all").where(lambda x: x > 0)); c["cn"] = num("conc_net_le_4_tdr_short_all") - num("conc_net_le_4_tdr_long_all")
    def pv(k): p = c.pivot_table(index="t", columns="m", values=k).reindex(columns=ALL)["1996":]; p = p.resample("W-TUE").last().ffill(limit=2); return p
    z = lambda x: (x - x.rolling(156, min_periods=52).mean()) / x.rolling(156, min_periods=52).std(); pub = lambda x: x.set_axis(x.index + 6 * D).reindex(W, method="ffill", tolerance=9 * D)
    oi = pv("oi").rolling(4, min_periods=2).mean(); oi = oi - oi.shift(52); tr = pv("tr").rolling(4, min_periods=2).mean(); tr = tr - tr.shift(52); K = pd.DataFrame({k: oi[[m for m in POOL if cls(m) == k]].median(axis=1) for k in ("commodity", "currency", "bond", "share")}); K = pd.DataFrame({m: K[cls(m)] if cls(m) in K else oi[m] for m in ALL}); P["oi_own"], P["oi_class"], P["traders"], P["conc"] = pub(z(oi)), pub(z(K)), pub(z(tr)), pub(z(pv("cn")))
    P["link"] = pd.DataFrame({m: sum(sg * P["m1"][o].fillna(0) for o, sg in LINK[m]) / len(LINK[m]) for m in ALL})
    vx = np.log(pd.read_csv(f"{RAW}/b1/VIX.csv", index_col=0, parse_dates=True).close.dropna()); vx = vx[vx.index < END]; mac["vix"] = ((vx - vx.rolling(252).mean()) / vx.rolling(252).std()).reindex(W, method="ffill"); ok = P["m12"].notna() & y.notna() & (s.reindex(W).diff().abs().rolling(4).sum() > 0); cut = {}
    tr_ = W < pd.Timestamp("2013-01-01")
    for k in CLUES + CTRL:
        x = P[k].where(ok); a = x.loc[tr_, POOL].values; cut[k] = float(np.sqrt(np.nanmean(np.clip(a, *np.nanpercentile(a, [1, 99])) ** 2))); P[k] = (x / cut[k]).clip(-3, 3)
    have = {k: P[k].notna() for k in CLUES}; return dict(P={k: x.fillna(0.) for k, x in P.items()}, have=have, y=y.where(ok), V=V5, W=W, mac=pd.DataFrame(mac).fillna(0.), scale=cut)
if __name__ == "__main__":
    for nm, kw in dict(main={}, later=dict(later=1), raw=dict(clean=False)).items(): pickle.dump(build(**kw), open(f"{O}/panel_{nm}.pkl", "wb"))
    p = pickle.load(open(f"{O}/panel_main.pkl", "rb")); print(p["scale"], p["W"][[0, -1]], len(p["W"]))
    print(pd.DataFrame({"first": p["y"].apply(lambda x: x.first_valid_index().date()), "n": p["y"].notna().sum(), **{k: (p["have"][k] & p["y"].notna()).sum() / p["y"].notna().sum() for k in CLUES}, **{k + "_m": p["P"][k].where(p["y"].notna()).mean() for k in ("carry", "macro")}}).round(2).to_string())
