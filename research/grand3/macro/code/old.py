"""Old years never opened: A1, A2, A3 monthly, and foreign bonds. usage: old.py check|run"""
import sys, json, pandas as pd, numpy as np
from mk import D, RUN, fred
O = D + "old/"; ME = pd.period_range("1960-01", "2025-06", freq="M")
def m(s, how="mean"):
    x = fred(s); x.index = x.index.to_period("M"); g = x.groupby(level=0); return (g.last() if how == "last" else g.mean()).reindex(ME)
def pz(x, k): s = (x ** 2).expanding(min_periods=k).mean() ** .5; return (x / s.shift(1)).clip(-2, 2) / 2
def join(new, old): a, b = m(new), m(old); return a.fillna(b)
SR = {c: m(f"IR3TIB01{c}M156N") for c in "US GB DE FR IT CA AU NL SE CH NO ES BE DK FI AT NZ IE ZA PT KR MX".split()}
SR["JP"] = join("IR3TIB01JPM156N", "IRSTCI01JPM156N").fillna(m("INTDSRJPM193N")); SR["IT"] = SR["IT"].fillna(m("INTDSRITM193N")); SR["SE"] = SR["SE"].fillna(m("IRSTCI01SEM156N")); SR["CH"] = SR["CH"].fillna(m("IRSTCI01CHM156N")); SR["ZA"] = SR["ZA"].fillna(m("INTDSRZAM193N"))
def bare(f):  # the files carry a date openpyxl cannot read: drop that part
    import zipfile, io
    z = zipfile.ZipFile(O + f + ".xlsx"); o = io.BytesIO()
    with zipfile.ZipFile(o, "w") as w:
        for n in z.namelist():
            t = z.read(n)
            if n == "docProps/core.xml": t = b'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties"/>'
            w.writestr(n, t)
    o.seek(0); return o
def vint(f, stop):
    d = pd.read_excel(bare(f), index_col=0, na_values=["#N/A"]); d.index = [pd.Period(str(i)[:4] + "-" + str(i)[-2:], "M") if not hasattr(i, "year") else pd.Period(i, "M") for i in d.index]; out = {}
    for c in d.columns:
        yy, mm = c[-5:].lstrip("ABCDEFGHIJKLNOPQRSTUVWXYZ").split("M"); yy = int(yy); p = pd.Period(f"{1900 + yy if yy > 40 else 2000 + yy}-{int(mm):02d}", "M")
        if p <= stop: out[p] = pd.to_numeric(d[c], errors="coerce")
    return pd.DataFrame(out)
def surprise(vals):  # vals: change known at each vintage, dict vintage -> own history of changes
    s, miss = {}, []
    for p, h in vals.items():
        h = h.dropna().values[-61:]
        if len(h) < 25: continue
        x = np.clip(h[:-1], *np.percentile(h[:-1], [5, 95])); X = np.c_[np.ones(len(x) - 1), x[:-1]]; b = np.linalg.solve(X.T @ X + np.diag([0, .1 * x.var() * len(x) + 1e-12]), X.T @ x[1:]); e = h[-1] - b[0] - b[1] * x[-1]
        sd = np.sqrt(np.mean(np.square(miss[-60:]))) if len(miss) >= 12 else np.nan; s[p] = np.clip(e / sd, -3, 3); miss.append(np.clip(e, -3 * sd, 3 * sd) if sd == sd else e)
    return pd.Series(s).reindex(ME)
def clues():
    x = pd.ExcelFile(O + "spf.xlsx"); q = {k: x.parse(k, na_values=["#N/A"]) for k in ("RGDP", "PGDP", "CPI")}; rows = {}
    for k in q: q[k] = q[k][q[k].YEAR <= 1993].reset_index(drop=True)
    lg = lambda r, k, i, j: 100 * (np.log(r[f"{k}{j + 2}"]) - np.log(r[f"{k}{i + 2}"]))
    for n in range(1, len(q["RGDP"])):
        a, b = {k: q[k].iloc[n - 1] for k in q}, {k: q[k].iloc[n] for k in q}; p = pd.Period(f"{int(b['RGDP'].YEAR)}-{int(b['RGDP'].QUARTER) * 3:02d}", "M")
        G = lg(b["RGDP"], "RGDP", 0, 3) - lg(a["RGDP"], "RGDP", 1, 4); ic = np.mean([b["CPI"][f"CPI{i}"] for i in (3, 4, 5)]) - np.mean([a["CPI"][f"CPI{i}"] for i in (4, 5, 6)]); ip = lg(b["PGDP"], "PGDP", 0, 3) - lg(a["PGDP"], "PGDP", 1, 4); rows[p] = (G, ic if ic == ic else ip * 4 / 3)
    r = pd.DataFrame(rows, ["G", "I"]).T.astype(float); z1 = pd.DataFrame({k: pz(r[k], 8) for k in r}).reindex(ME).ffill(limit=2)
    stop = pd.Period("1998-06", "M"); S = {}
    for f in ("employMvMd", "iptMvMd", "hstartsMvMd"): V = vint(f, stop); S[f] = surprise({p: 100 * np.log(V[p].dropna()).diff() for p in V})
    c = np.log(m("CPIAUCNS")).diff(12) * 100; full = np.log(fred("CPIAUCNS")); full.index = full.index.to_period("M"); y = full.diff(12).mul(100).diff(); si = surprise({p + 1: y[:p] for p in ME[:461]})      # month p is public in p+1
    k = .5 ** (1 / 1.0); g = pd.DataFrame(S).fillna(0).sum(axis=1).where(pd.DataFrame(S).notna().any(axis=1)); ew = lambda v: v.fillna(0).ewm(alpha=1 - k, adjust=False).mean().where(v.notna()); z3 = pd.DataFrame(dict(G=pz(ew(g), 24), I=pz(ew(si), 24)))
    return z1, z3, dict(spf=r, gsum=g, si=si)
def markets():
    b = m("DTB3", "last") / 100; R, C, K = {}, {}, {}
    for s, T in (("DGS2", 2), ("DGS5", 5), ("DGS10", 10), ("DGS30", 30)):
        y = m(s, "last") / 100
        if s == "DGS2": y = y.fillna(np.nan); y1 = m("DGS1", "last") / 100
        f = lambda y, T: (y.shift(1) - b.shift(1)) / 12 - ((1 - (1 + y / 2) ** (-2 * T)) / y).shift(1) * y.diff()
        r = f(y, T); r = r.fillna(f(y1, 1)) if s == "DGS2" else r; R[s] = r; C[s] = "bond"; K[s] = 3e-4
    for n, (s, sg, c) in {"GBP": ("DEXUSUK", 1, "GB"), "CAD": ("DEXCAUS", -1, "CA"), "AUD": ("DEXUSAL", 1, "AU"), "NZD": ("DEXUSNZ", 1, "NZ"), "JPY": ("DEXJPUS", -1, "JP"), "DKK": ("DEXDNUS", -1, "DE"), "CHF": ("DEXSZUS", -1, "CH"), "SEK": ("DEXSDUS", -1, "SE"), "NOK": ("DEXNOUS", -1, "NO"), "ZAR": ("DEXSFUS", -1, "ZA")}.items():
        x = np.log(m(s, "last")) * sg; r = np.expm1(x.diff()) + ((SR[c] - SR["US"]).clip(-15, 15).shift(1).fillna(0)) / 1200; R[n] = r.where(r.index >= pd.Period("1973-04", "M")); C[n] = "fx"; K[n] = 5e-4
    for c in "US GB DE FR IT JP CA AU NL SE CH NO ES BE DK FI AT NZ IE ZA".split():
        x = pd.read_csv(O + f"sp_{c}.csv", index_col=0, parse_dates=True).iloc[:, 0]; x.index = x.index.to_period("M"); x = x.reindex(ME); r = x.pct_change(fill_method=None) + (4 - SR[c].fillna(SR["US"]).shift(1)) / 1200; R["S" + c] = r.shift(-1); C["S" + c] = "index"; K["S" + c] = 25e-4  # row t+1 holds average t+1 to t+2
    return pd.DataFrame(R), pd.Series(C), pd.Series(K)
def fbonds():
    R = {}
    for c in "GB DE FR IT JP CA AU NL SE CH NO ES BE DK FI AT NZ".split(): y = m(f"IRLTLT01{c}M156N") / 100; r = (y.shift(1) - SR[c].shift(1) / 100) / 12 - ((1 - (1 + y / 2) ** -20) / y.clip(lower=.001)).shift(1) * y.diff(); R["B" + c] = r.shift(-1)
    return pd.DataFrame(R)
def book(S, R, C, K, gross=False):
    v = ((R.clip(-.4, .4) ** 2).ewm(halflife=12, min_periods=12, ignore_na=True).mean() ** .5 * 12 ** .5); late = [c for c in R if C[c] in ("index", "fb")]; v[late] = v[late].shift(1)     # their row t closes at the average of t+1
    W = (S * .10 / v.clip(lower=.005)).clip(-10, 10).where(R.notna()).fillna(0); H = W.shift(1).fillna(0); net = H * R.fillna(0) - (0 if gross else 1) * H.diff().abs().fillna(0) * K; out = {}
    for k in pd.unique(C.values):
        ms = C.index[C == k]; on = (S[ms].shift(1).notna() & R[ms].notna()); b = (net[ms].sum(axis=1) / on.sum(axis=1).clip(lower=1)).where(on.any(axis=1)); s = (b ** 2).ewm(halflife=24, min_periods=12, ignore_na=True).mean() ** .5 * 12 ** .5; out[k] = b * (.10 / s).clip(upper=20).shift(2)
    return pd.DataFrame(out)
def st(x, a=None, b=None, n=4000):
    x = x.loc[a:b].dropna(); v = x.values; T = len(v)
    if T < 48: return dict(sharpe=None, months=T)
    sh = v.mean() / v.std() * 12 ** .5; g = np.random.default_rng(1); B = 12; i = g.integers(0, T - B, (n, T // B + 1)); s = v[(i[..., None] + np.arange(B)).reshape(n, -1)]; se = (s.mean(1) / s.std(1)).std() * 12 ** .5
    from scipy.stats import norm
    return dict(sharpe=round(float(sh), 3), se=round(float(se), 3), t=round(float(sh / se), 2), p=round(float(norm.sf(sh / se)), 4), start=str(x.index[0]), end=str(x.index[-1]))
def signed(z, C): g = (z.G + z.I) / 2; e = (z.G - z.I) / 2; return pd.DataFrame({k: e if C[k] == "index" else -g for k in C.index})
def a2(C):
    q = {c: SR[c].diff(12).shift(1) for c in SR}; T = m("DGS2").fillna(m("DGS1")); u = pz(T.diff(12), 36); S = {}; cur = dict(GBP="GB", CAD="CA", AUD="AU", NZD="NZ", JPY="JP", DKK="DE", CHF="CH", SEK="SE", NOK="NO", ZAR="ZA")
    for k in C.index: S[k] = -u if C[k] == "bond" else -pz(q[k[1:]].clip(-6, 6), 36) if C[k] in ("index", "fb") else pz((q[cur[k]] - q["US"]).clip(-6, 6), 36)
    return pd.DataFrame(S)
if __name__ == "__main__":
    z1, z3, raw = clues(); R, C, K = markets(); END = {"A1": "1993-04", "A2": "1988-04", "A3": "1998-05"}; B0 = "1965-01"
    if sys.argv[1] == "check":
        print(raw["spf"].describe().round(2)); print(z1.dropna().index[[0, -1]], z3.dropna().index[[0, -1]], raw["gsum"].dropna().tail(2)); d = pd.DataFrame(dict(n=R.count(), first=[str(R[c].first_valid_index()) for c in R], sd=R.std() * 12 ** .5)); print(d.round(3).T.to_string()); f = fbonds(); print((f.std() * 12 ** .5).round(3).to_dict()); print({k: str(SR[k].first_valid_index()) for k in SR}); sys.exit()
    SS = {"A1": signed(z1, C), "A2": a2(C), "A3": signed(z3, C)}; res, bk = {}, {}
    for n, S in SS.items():
        S = S.loc[:END[n]].reindex(ME); r = R.loc[:END[n]].reindex(ME); cl = book(S, r, C, K); t = cl.mean(axis=1); t = t[B0:END[n]]; bk[n] = t; res[n] = dict(net=st(t), gross=st(book(S, r, C, K, True).mean(axis=1)[B0:END[n]]), classes={k: st(cl[k][B0:END[n]]) for k in cl}); print(n, res[n]["net"], {k: (v["sharpe"], v.get("se")) for k, v in res[n]["classes"].items()})
    x = pd.DataFrame(bk).mean(axis=1); res["OLD MIX3"] = dict(net=st(x), decades={a: st(x, a, b)["sharpe"] for a, b in (("1965-01", "1972-12"), ("1973-01", "1979-12"), ("1980-01", "1987-12"), ("1988-01", "1998-05"))}); print("OLD MIX3", res["OLD MIX3"])
    f = fbonds(); CF = pd.Series("fb", f.columns); t = book(a2(CF), f, CF, pd.Series(3e-4, f.columns))["fb"][B0:]; res["NEWB"] = dict(net=st(t), before88=st(t, None, "1988-04"), since88=st(t, "1988-05", "2007-12"), since2008=st(t, "2008-01")); print("NEWB", res["NEWB"]); pd.DataFrame(dict(old=x, newb=t)).to_csv(RUN + "old.csv")
    json.dump(res, open("../out/old_years.json", "w"), indent=1)
