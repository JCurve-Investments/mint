"""EDGE-1 inv2: new clues as known on each evening. usage: clues.py  (prints coverage only, no outcomes)"""
import os, sys, warnings; warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "..", "intel1")]
from perfect import *
import dips as Dp
HERE = os.path.dirname(os.path.abspath(__file__)); I2 = f"{RAW}/e1/inv2"; T3 = f"{RAW}/t3"; DAYS = pd.date_range("1984-01-01", "2025-06-30")
def out(n, o): json.dump(o, open(f"{HERE}/out/{n}.json", "w"), indent=1, default=lambda v: round(float(v), 5)); print("##", n, json.dumps(o, default=lambda v: round(float(v), 3)), flush=True)
def fred(i): a = pd.read_csv(f"{I2}/{i}.csv", index_col=0, parse_dates=True).iloc[:, 0]; a = pd.to_numeric(a, errors="coerce").dropna(); return a[a.index < END]
def onday(s, lag, limit=None):
    """Value on each calendar day, usable `lag` days after its date."""
    s = s.copy(); s.index = s.index + pd.Timedelta(days=lag); s = s[~s.index.duplicated(keep="last")].sort_index(); return s.reindex(DAYS, method="ffill", limit=limit) if limit is None else s.reindex(DAYS).ffill(limit=limit)
def macro2():
    L = onday(fred("WALCL"), 2) / 1000 - onday(fred("WTREGEN"), 2) - onday(fred("RRPONTSYD"), 1).fillna(0); liq = np.log(L).diff(91); y2 = onday(fred("DGS2"), 1); return pd.DataFrame(dict(easing=-(y2 - y2.shift(182)), liquidity=liq))
COTMAP = {**{k: k for k in "ZWF ZCF ZSF CTF SBF KCF LEF CLF NGF HOF SIF HGF 6EF 6JF 6BF 6AF ZNF ZBF ESF NQF GCF".split()}, "FXE": "6EF", "FXY": "6JF", "FXB": "6BF", "FXA": "6AF", "FXC": "6CF", "USO": "CLF", "UNG": "NGF", "SPY": "ESF", "GSPC": "ESF", "QQQ": "NQF", "IWM": "RTY", "EFA": "EAFE", "EEM": "EM", "EWJ": "NKD", "N225": "NKD", "TLT": "ZBF", "IEF": "ZNF", "UUP": "DX", "DBB": "HGF", "gold": "GCF"}
def cotclues():
    d = pd.read_parquet(f"{I2}/cot.parquet"); d = d[d.d < END]; d.loc[d.m == "RTYold", "m"] = "RTY"; O = {}
    for m, g in d.groupby("m"):
        g = g.groupby("d").agg(oi=("open_interest_all", "sum"), tr=("traders_tot_all", "max"), l=("conc_net_le_4_tdr_long_all", "mean"), s=("conc_net_le_4_tdr_short_all", "mean")).sort_index(); g = g[g.oi > 0]; mm = lambda x: x.rolling(52, min_periods=26).mean(); c = (g.l - g.s); q = pd.DataFrame(dict(oi_growth=np.log(g.oi / mm(g.oi)), traders_growth=np.log(g.tr.where(g.tr > 0) / mm(g.tr.where(g.tr > 0))), top4=c - mm(c)))
        a = q.index + pd.Timedelta(days=6)
        for x, y, z in (("2013-10-01", "2013-11-05", "2013-11-08"), ("2018-12-24", "2019-03-05", "2019-03-08"), ("2023-01-31", "2023-03-14", "2023-03-20")): k = (q.index >= x) & (q.index <= y); a = a.where(~k, np.maximum(a, pd.Timestamp(z)))
        q.index = a; q = q[~q.index.duplicated(keep="last")].sort_index(); O[m] = q.reindex(DAYS).ffill(limit=21)
    return O
def carry():
    """Yearly carry in percent, by pool market."""
    r3 = onday(fred("DGS3MO"), 1); r10, r30 = onday(fred("DGS10"), 1), onday(fred("DGS30"), 1); fx = {k: onday(fred(f"IR3TIB01{k}M156N"), 60, 90) for k in "EZ GB JP AU CA DE".split()}; O = {}
    def dist(p):
        a = ybar(p) if not p.startswith("b1/") else yh(p[3:]); q = np.log(a.adj / a.close); q = q[~q.index.duplicated()].reindex(DAYS).ffill(limit=7); return 100 * (q - q.shift(365)).clip(-.02, .25)
    P = dict(SPY="v2/y_SPY", QQQ="k5/y_QQQ", IWM="k5/y_IWM", EFA="c1/y_EFA", EEM="k5/y_EEM", EWJ="c1/y_EWJ", VNQ="v2/y_VNQ", TLT="v2/y_TLT", IEF="v2/y_IEF", LQD="v2/y_LQD", HYG="v2/y_HYG", TIP="b1/TIP"); Y = {k: dist(p) for k, p in P.items()}; O |= {k: v - r3 for k, v in Y.items()}
    O["GSPC"] = O["ESF"] = O["SPY"]; O["NQF"] = O["QQQ"]; loc = lambda p, k: dist(f"c1/y_{p}") - (fx[k] if k else r3); O |= dict(FTSE=loc("EWU", "GB"), N225=Y["EWJ"] - fx["JP"], AXJO=loc("EWA", "AU"), HSI=loc("EWH", None), GDAXI=loc("EWG", "EZ"))
    f = {k: fx[k] - r3 for k in ("EZ", "GB", "JP", "AU", "CA")}; O |= {"6EF": f["EZ"], "FXE": f["EZ"], "6BF": f["GB"], "FXB": f["GB"], "6JF": f["JP"], "FXY": f["JP"], "6AF": f["AU"], "FXA": f["AU"], "FXC": f["CA"], "UUP": -(.62 * f["EZ"] + .15 * f["JP"] + .13 * f["GB"] + .10 * f["CA"]), "ZNF": r10 - r3, "ZBF": r30 - r3}
    E = pd.read_csv(f"{RAW}/etf22.csv", index_col=0, parse_dates=True)
    def roll(e, f_):
        b = yh(f_).close; b = b[b > 0]; k = e.index.intersection(b.index); q = np.log(e[k] / b[k]).rolling(3).median(); q = (q - q.shift(126)) * 200; q.index = q.index + D; return q.reindex(DAYS).ffill(limit=7) - r3
    O["USO"] = O["CLF"] = O["HOF"] = roll(E["USO"].dropna(), "CLF"); O["UNG"] = O["NGF"] = roll(E["UNG"].dropna(), "NGF"); O["HGF"] = O["DBB"] = roll(yh("CPER").adj.dropna(), "HGF"); O["SIF"] = O["gold"] = -r3; return O
FC, CC = "oi_growth traders_growth top4 carry easing liquidity".split(), "btc_mvrv own_mvrv addresses hashrate easing liquidity".split(); SIGN = dict(oi_growth=-1, traders_growth=-1, top4=1, carry=1, easing=1, liquidity=1, btc_mvrv=-1, own_mvrv=-1, addresses=1, hashrate=1)
def network():
    d = pd.read_parquet(f"{I2}/cm.parquet"); d = d[d.d < END]; O = {}; g = lambda s, a=30, b=365: np.log(s.where(s > 0).rolling(a, min_periods=20).mean() / s.where(s > 0).rolling(b, min_periods=200).mean())
    for c, q in d.groupby("coin"): q = q.groupby("d")[["CapMVRVCur", "AdrActCnt", "HashRate"]].max().reindex(pd.date_range(q.d.min(), q.d.max())); O[c] = pd.DataFrame(dict(mvrv=onday(np.log(q.CapMVRVCur.where(q.CapMVRVCur > 0)), 2, 7), addresses=onday(g(q.AdrActCnt), 2, 7), hashrate=onday(g(q.HashRate), 2, 7)))
    return O
def attach(T, late=0):
    """Adds clues at entry date t0 (evening close), optionally `late` days older."""
    M, C, Y, N = macro2(), cotclues(), carry(), network(); T = T.copy(); L = []; none = pd.DataFrame(np.nan, DAYS, ["oi_growth", "traders_growth", "top4"]); nn = pd.DataFrame(np.nan, DAYS, ["mvrv", "addresses", "hashrate"])
    for (m, k), g in T.groupby(["m", "kind"], sort=False):
        t = pd.DatetimeIndex(g.t0) - pd.Timedelta(days=late); X = M.reindex(t).reset_index(drop=True)
        if k == "coin": c = m.split("USDT")[0].lower(); q = N.get(c, nn).reindex(t); X["btc_mvrv"] = N["btc"].mvrv.reindex(t).values; X["own_mvrv"] = q.mvrv.values if c != "btc" else np.nan; X["addresses"] = q.addresses.values; X["hashrate"] = N["btc"].hashrate.reindex(t).values
        else:
            q = C.get(COTMAP.get(m), none).reindex(t)
            for a in none: X[a] = q[a].values
            X["carry"] = (Y[m].reindex(t).values / (100 * np.exp(g.vol.values) * 365 ** .5)) if m in Y else np.nan
        X.index = g.index; L.append(X)
    return T.join(pd.concat(L))
FAM = dict(sp="SPY ESF GSPC", ndx="QQQ NQF", small="IWM", eafe="EFA", em="EEM", jp="EWJ N225", hk="HSI", uk="FTSE", de="GDAXI", au_="AXJO", reit="VNQ", bond30="TLT ZBF", bond10="IEF ZNF", credit="LQD HYG", tip="TIP", usd="UUP", eur="FXE 6EF", jpy="FXY 6JF", gbp="FXB 6BF", aud="FXA 6AF", cad="FXC", oil="USO CLF HOF", gas="UNG NGF", grain="DBA ZCF ZSF ZWF", cotton="CTF", sugar="SBF", coffee="KCF", cattle="LEF", copper="HGF DBB", silver="SIF"); FAMILY = {m: f for f, s in FAM.items() for m in s.split()}
CLS = dict(shares="sp ndx small eafe em jp hk uk de au_ reit".split(), bonds="bond30 bond10 credit tip".split(), fx="usd eur jpy gbp aud cad".split(), goods="oil gas grain cotton sugar coffee cattle copper silver".split())
def fold(T):
    """Alternate families within each class (sorted names); coins alternate by name."""
    f = {x: i % 2 for c in CLS.values() for i, x in enumerate(sorted(c))}; co = sorted({m.split("USDT")[0] for m in T[T.kind == "coin"].m}); g = {c: i % 2 for i, c in enumerate(co)}; return np.array([g[m.split("USDT")[0]] if k == "coin" else f[FAMILY[m]] for m, k in zip(T.m, T.kind)])
def pool(late=0):
    T = pd.read_parquet(f"{T3}/pool.parquet"); assert T.t1.max() < END; T = attach(T, late); T["fold"] = fold(T); return net(T)
def net(T): c = np.where(T.kind == "coin", .002, .0008); u = np.exp(T.vol) * 30 ** .5; T["net"] = T.res - c; T["gross"] = T.y; T["y"] = T.net / u; T["days"] = (T.t1 - T.t0).dt.days; return T.reset_index(drop=True)
if __name__ == "__main__":
    T = pool(); T.to_parquet(f"{I2}/trades.parquet"); pool(1).to_parquet(f"{I2}/trades_late.parquet")
    for k, c in (("other", FC), ("coin", CC)): g = T[T.kind == k]; a = g.t0 >= ("2015" if k == "other" else "2022"); print(k, "practice-time", int((~a).sum()), "exam-time", int(a.sum()), "folds", np.bincount(g.fold)); print(pd.DataFrame(dict(have_before=g[~a][c].notna().mean(), have_after=g[a][c].notna().mean(), mean=g[c].mean(), sd=g[c].std(), lo=g[c].min(), hi=g[c].max())).round(3).to_string())
