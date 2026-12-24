"""Relative-value, reversal and forecast entries on daily markets. usage: rel.py rev pairs fundmom value carry matched goldvol rev2 rev1"""
from core import *
import gzip, csv
Y = yahoo(); FEE = lambda m: .0004 if "=" in m else .0005
def fut(m, a="1980"): return repair(Y[m].c[a:])
def bookz(z, r, cost, cm=1.): return z.shift(2).fillna(0) * r - z.diff().abs().shift(1).fillna(0) * cost * cm      # set at a close, filled at the next, earning from the one after
def rev():
    P = {m: fut(m, "2000-06-01") for m in ("SI=F", "PL=F", "HG=F", "PA=F", "GC=F")}
    def f(names=("SI=F", "PL=F", "HG=F"), n=30, late=0, cm=1.):
        O = {}
        for m in names: c = cal(P[m].pct_change()).add(1).cumprod(); r = P[m].pct_change().fillna(0); v = r.ewm(halflife=20, min_periods=60).std() * 252 ** .5; s = -np.sign(np.log(c / c.shift(n))).reindex(P[m].index); O[m] = bookz(((.1 / v).clip(upper=1.5) * s).shift(late).fillna(0), r, .0004, cm)
        return cal(pd.DataFrame(O).mean(axis=1))
    stream("GOLD-REV", f(), f(cm=2), f(late=1), neighbours=near({"21 days": f(n=21), "42 days": f(n=42), "with palladium": f(("SI=F", "PL=F", "HG=F", "PA=F")), "before costs": f(cm=0), **{m: f((m,)) for m in P}}), gold_itself=alone(f(("GC=F",))), before_2015=alone(f()[:"2015-07-19"]))
PAIRS = "GC=F/SI=F GC=F/PL=F PL=F/PA=F CL=F/HO=F CL=F/RB=F ZC=F/ZW=F ZS=F/ZM=F ZS=F/ZL=F LE=F/GF=F LE=F/HE=F 6A=F/6N=F 6E=F/6S=F ZN=F/ZF=F EWA/EWC EWG/EWQ SMH/SOXX".split()
def rollday(m, ix):
    """Sessions round a front contract's change, where Yahoo's series jumps from one delivery month to the next (amendment 1)."""
    d = pd.Series(ix.day, ix); k = d.groupby(ix.to_period("M")).cumcount(); n = d.groupby(ix.to_period("M")).transform("size"); me = (k >= n - 4) | (k <= 1); me = pd.Series(me.values, ix)
    if m in ("CL=F",): return (d >= 18) & (d <= 25)
    if m in ("HO=F", "RB=F", "LE=F", "GF=F", "GC=F", "SI=F", "PL=F", "PA=F", "ZN=F", "ZF=F"): return me
    if m == "HE=F": return pd.Series(((k >= 7) & (k <= 13)).values, ix)
    if m[:2] in ("ZC", "ZW", "ZS", "ZM", "ZL") or m[:2] in ("6A", "6N", "6E", "6S"): return (d >= 11) & (d <= 20)
    return pd.Series(False, ix)
def pairs():
    def one(p, n=250, late=0, cm=1., k=2., clean=True):
        a, c = p.split("/"); X = pd.concat([repair(Y[a].c), repair(Y[c].c)], axis=1).dropna(); R = X.pct_change().fillna(0); l = np.log(X.iloc[:, 0] / X.iloc[:, 1]); z = (l - l.rolling(n).mean()) / l.rolling(n).std(); w = (-z / k).clip(-1, 1).fillna(0); wk = w.where(pd.Series(w.index.isocalendar().week.values, w.index).diff().fillna(1) != 0).ffill(); sp = R.iloc[:, 0] - R.iloc[:, 1]; sp = sp.where(~(rollday(a, sp.index) | rollday(c, sp.index)), 0.) if clean is not False else sp; l = l if not clean else (sp.cumsum()); z = (l - l.rolling(n).mean()) / l.rolling(n).std(); w = (-z / k).clip(-1, 1).fillna(0); wk = w.where(pd.Series(w.index.isocalendar().week.values, w.index).diff().fillna(1) != 0).ffill(); v = sp.rolling(60, min_periods=40).std() * 252 ** .5; wk = (wk * (.1 / v).clip(upper=3)).fillna(0).shift(late).fillna(0); wk = wk.where(wk.index.to_period("W") != pd.Series(wk.index, wk.index).shift(1).dt.to_period("W").values).ffill().fillna(0); return bookz(wk, sp, 2 * FEE(a), cm) - wk.shift(2).abs().fillna(0) * .005 / 252
    f = lambda **k: cal(pd.DataFrame({p: one(p, **k) for p in PAIRS}).mean(axis=1)["2001-06-01":]); O = {p: sboot(cal(one(p)["2001-06-01":]))["sharpe"] for p in PAIRS}
    g = one("GC=F/SI=F"); stream("GOLD-SILVER", f(), f(cm=2), f(late=1), neighbours=near({"125 days": f(n=125), "500 days": f(n=500), "before costs": f(cm=0), "as planned, contract changes left in": f(clean=False), "contract changes left in the signal and out of the profit": f(clean=None)}), sharpe_of_each_pair=O, pairs_above_zero=sum(v > 0 for v in O.values()), gold_silver_alone=alone(cal(g["2001-06-01":])))
SECT = set("XLK XLF XLE XLV XLI XLP XLU XLB XLY XBI IBB SMH ITA IHI IHF PPH KIE XME XOP GDXJ MOO TAN ICLN LIT REM RWX SLX WOOD COPX XRT XHB KRE KBE OIH ITB IYT IGV SOXX VNQ PBW IYZ".split()); US = {"SPY", "MDY", "IJR", "DIA"}
def fundmom():
    E = pd.DataFrame({m: a.c for m, a in Y.items() if m[0] != "^" and "=" not in m and m not in US | {"GLD", "TLT", "DX-Y.NYB"}}).sort_index()
    S = pd.DataFrame({m: repair(a.c) for m, a in yahoo(("share",)).items()}).sort_index()
    def f(E, n=252, fr=1 / 3, late=0, cm=1.):
        E = E[E.index.dayofweek < 5].ffill(limit=5); R = E.pct_change(fill_method=None); v = R.rolling(60, min_periods=40).std(); s = (np.log(E.shift(21)) - np.log(E.shift(n))) / v; k = s.notna().sum(axis=1) >= 10; r = s.rank(axis=1, pct=True); w = (r > 1 - fr) / v; q = (r <= fr) / v; W = (.5 * w.div(w.sum(axis=1), axis=0).fillna(0) - .5 * q.div(q.sum(axis=1), axis=0).fillna(0)).mul(k.astype(float), axis=0); e = pd.Series(W.index.month, W.index).diff().fillna(1) != 0; W = W.where(e, np.nan).ffill().fillna(0).shift(late).fillna(0); H = W.shift(2).fillna(0); return cal((H * R.fillna(0)).sum(axis=1) - H.diff().abs().sum(axis=1).shift(-1).fillna(0) * .0005 * cm - H.abs().sum(axis=1) / 2 * .005 / 252)
    x = f(E); sh = f(S); stream("FUND-MOMENTUM", x["2000-01-01":], f(E, cm=2)["2000-01-01":], f(E, late=1)["2000-01-01":], funds=E.shape[1], neighbours=near({"6 months": f(E, 126), "9 months": f(E, 189), "top and bottom fifth": f(E, fr=.2), "before costs": f(E, cm=0)}), shares_1986_survivors_only=alone(sh["1986-06-01":]), shares_added=near(dict(x=sh["1986-06-01":]))["x"], shares_before_2015=alone(sh["1986-06-01":"2014-12-31"]))
FXR = {"GBP": ("DEXUSUK", 1, "GB"), "CAD": ("DEXCAUS", -1, "CA"), "AUD": ("DEXUSAL", 1, "AU"), "NZD": ("DEXUSNZ", 1, "NZ"), "SEK": ("DEXSDUS", -1, "SE"), "NOK": ("DEXNOUS", -1, "NO"), "JPY": ("DEXJPUS", -1, "JP"), "CHF": ("DEXSZUS", -1, "CH"), "EUR": ("DEXUSEU", 1, "EZ"), "DKK": ("DEXDNUS", -1, "DK"), "ZAR": ("DEXSFUS", -1, "ZA"), "MXN": ("DEXMXUS", -1, "MX"), "KRW": ("DEXKOUS", -1, "KR"), "INR": ("DEXINUS", -1, "IN"), "BRL": ("DEXBZUS", -1, "BR")}
def fr(i): a = pd.read_csv(f"{MY}/fred_{i}.csv", index_col=0, parse_dates=True).iloc[:, 0]; return pd.to_numeric(a, errors="coerce").dropna()
def ccy():
    C = pd.DataFrame({k: fr(s) ** p for k, (s, p, _) in FXR.items()}).sort_index().ffill(limit=5); C = C[C.index.dayofweek < 5]; C.loc["1999-01-01":, "DKK"] = np.nan; return C["1985":]
def rates():
    O = {}
    for k, c in {**{k: v[2] for k, v in FXR.items()}, "USD": "US"}.items():
        L = [f"{MY}/fred_{p}{c}M156N.csv" for p in ("IR3TIB01", "IRSTCI01")]; s = [fr(os.path.basename(f)[5:-4]) for f in L if os.path.exists(f)]
        if s: O[k] = s[0] if len(s) == 1 else s[0].combine_first(s[1])
    x = pd.DataFrame(O); x.index = x.index.to_period("M"); return x
def carry():
    C, I = ccy(), rates(); print("rates from", {k: str(I[k].first_valid_index()) for k in I}, flush=True); G10 = [k for k in "GBP CAD AUD NZD SEK NOK JPY CHF EUR DKK".split() if k in I]
    def f(which=None, sign=False, cm=1., late=0, part=None):
        L = [k for k in (which or list(C)) if k in I]; X = C[L]; r = X.pct_change(fill_method=None).clip(-.3, .3).fillna(0); v = r.ewm(halflife=60, min_periods=120).std().where(X.notna()); gap = I[L].sub(I.USD, axis=0); Mo = X.index.to_period("M"); me = pd.Series(X.index, X.index).groupby(Mo).last(); s = gap.shift(1).reindex(me.index); s.index = me.values; s = s.where(v.loc[me.values].notna()); s = s[s.notna().sum(axis=1) >= 4]; q = np.sign(s).div(s.notna().sum(axis=1), axis=0) if sign else (lambda q: q.sub(q.mean(axis=1), axis=0).div(q.sub(q.mean(axis=1), axis=0).abs().sum(axis=1), axis=0))(s.rank(axis=1)); W = (q / v.loc[s.index]).fillna(0) * .01; W = W.reindex(X.index).ffill().fillna(0).shift(late).fillna(0); days = pd.Series(X.index, X.index).diff().dt.days.fillna(1); inc = gap.shift(1).reindex(Mo); inc.index = X.index; sp = (W.shift(2) * r).sum(axis=1); ac = (W.shift(2) * inc.fillna(0) / 100).mul(days / 365, axis=0).sum(axis=1); c = (W.diff().abs().shift(1) * .0004).sum(axis=1) * cm; z = sp + ac - c; k = .1 / 252 ** .5 / z.where(z != 0).expanding(250).std().shift(1); return cal(({"spot": sp, "income": ac}.get(part, z) * k).fillna(0))
    x = f(); stream("Q8-CARRY", x, f(cm=2), f(late=1), neighbours=near({"rich countries only": f(G10), "sign of the gap": f(sign=True), "before costs": f(cm=0)}), income_part_pct=36500 * f(part="income").mean(), exchange_part_pct=36500 * f(part="spot").mean(), before_2005=alone(x[:"2004-12-31"]), years_2005_2025=alone(x["2005":]))
def value():
    C = ccy(); G = dict(sector={m: Y[m].c for m in SECT if m in Y}, country={m: a.c for m, a in Y.items() if m[0] != "^" and "=" not in m and m not in SECT | US | {"GLD", "TLT", "DX-Y.NYB"}}, index={m: repair(a.c) for m, a in Y.items() if m[0] == "^" and m not in ("^VIX", "^IRX", "^STOXX50E", "^GSPC")}, goods={m: repair(a.c) for m, a in Y.items() if m.endswith("=F") and m[:2] not in ("6A", "6B", "6C", "6E", "6J", "6M", "6N", "6S", "ZF", "ZT", "ZN", "ZB")}, money={k: C[k].dropna() for k in "GBP CAD AUD NZD SEK NOK JPY CHF EUR".split()})
    def f(years=5, parts="vm", cm=1., late=0, only=None):
        out = {}
        for g, L in G.items():
            if only and g != only: continue
            X = pd.DataFrame(L).sort_index(); X = X[X.index.dayofweek < 5].ffill(limit=5); l = np.log(X); r = X.pct_change(fill_method=None).clip(-.4, .4).fillna(0); v = r.ewm(halflife=60, min_periods=120).std().where(X.notna()); val = l.rolling(252, min_periods=126).mean().shift(int(252 * (years - .5))) - l; mom = l.shift(21) - l.shift(252); W = 0
            for p in parts: s = dict(v=val, m=mom)[p]; k = s.where(v.notna()); k = k[k.notna().sum(axis=1) >= 5].reindex(k.index).rank(axis=1); k = k.sub(k.mean(axis=1), axis=0); W = W + k.div(k.abs().sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
            me = pd.Series(X.index, X.index).groupby(X.index.to_period("M")).last().values; W = (W / v).loc[me].fillna(0) * .01; W = W.reindex(X.index).ffill().fillna(0).shift(late).fillna(0); z = (W.shift(2) * r).sum(axis=1) - W.diff().abs().shift(1).sum(axis=1) * (.0005 if g in ("sector", "country") else .0004) * cm; z = z[z.ne(0).cumsum() > 0]; out[g] = z / z.expanding(250).std().shift(1) * .1 / 252 ** .5
        return cal(pd.DataFrame(out).mean(axis=1).dropna())
    x = f(); stream("Q3-VALUE", x, f(cm=2), f(late=1), markets=sum(len(v) for v in G.values()), neighbours=near({"value over 3 years": f(3), "value over 7 years": f(7), "value alone": f(parts="v"), "momentum alone": f(parts="m"), "before costs": f(cm=0)}), sharpe_by_group={g: sboot(f(only=g)) for g in G}, before_2005=alone(x[:"2004-12-31"]), years_2005_2025=alone(x["2005":]))
def trend_trades(c, cost, feats, n=30):
    """Long trades of the 30-day rule: signal at a close, filled at the next. n in sessions of a calendar-filled series, as THREE-1."""
    c = c.reindex(pd.date_range(c.index[0], c.index[-1])).ffill(); l = np.log(c); s = l.diff().rolling(30, min_periods=25).std().values; on = (l > l.shift(n)).values & l.shift(n).notna().values; e = np.flatnonzero(on[1:] & ~on[:-1]) + 1; x = np.flatnonzero(~on[1:] & on[:-1]) + 1; L = l.values; T = c.index; F = {k: f.reindex(T).ffill(limit=10).values for k, f in feats.items()}; R = []
    for i in e:
        j = x[x > i]
        if i < 200 or not len(j) or i + 1 >= len(L): continue
        j = min(j[0] + 1, len(L) - 1); q = L[j] - L[i + 1] - 2 * cost; R.append((T[i], q, q / (s[i] * n ** .5 + 1e-9), *[F[k][i] for k in F]))
    return pd.DataFrame(R, columns=["t", "net", "y", *feats])
def forecast(T, f, name):
    T = T.dropna(subset=[f, "y"]); T = T[np.isfinite(T[f])].sort_values("t"); r = lambda s: (s.rank() - s.rank().mean()) / s.rank().std(); g = lambda q: (lambda t: dict(name=None, value=t["mean"], se=t["se"], n=t["n"]))(tstat((r(q[f]) * r(q.y)).values, q.t.dt.to_period("Q").values)); a = tstat((r(T[f]) * r(T.y)).values, T.t.dt.to_period("Q").values); big = T.y >= T.y.quantile(.9); from sklearn.metrics import roc_auc_score as auc
    P = [dict(g(T[(T.t >= x) & (T.t < y)]), name=n) for n, x, y in name if ((T.t >= x) & (T.t < y)).sum() > 50]; return dict(link=a["mean"], se=a["se"], p=a["p"], n=a["n"], quarters=a["periods"], big_winner_auc=float(auc(big, T[f])), third_low_mid_high=[float(q.y.mean()) for _, q in T.groupby(pd.qcut(T[f].rank(method="first"), 3))], periods=P)
ERA = [("to 2009", "1980", "2010"), ("2010 to 2017", "2010", "2018"), ("2018 to June 2025", "2018", "2026")]
def both(zb, zg, fmt="size", cm=1., late=0): return b.multiply(pd.Series(b.policy(zb.values, fmt), zb.index).shift(1 + late), pd.Series(b.policy(zg.values, fmt), zg.index).shift(3 + late), cm=cm)
def money_both(code, zb, zg, **more):
    zb, zg = zb.dropna(), zg.dropna(); n, t = both(zb, zg); s = max(zb.index[0], zg.index[0], M.index[0]); mb = float(pd.Series(b.policy(zb.values, "size"), zb.index).shift(1).reindex(M.index)[M.h_btc > 0].mean()); mg = float(pd.Series(b.policy(zg.values, "size"), zg.index).shift(3).reindex(M.index)[M.h_gold > 0].mean()); tw = b.multiply(pd.Series(mb, M.index), pd.Series(mg, M.index))[0]
    one = lambda a, z: (lambda n: b.gain(M.best[s:], n[s:]))(b.multiply(**{a: pd.Series(b.policy(z.values, "size"), z.index).shift(1 if a == "mb" else 3)})[0]); return swap(code, n[s:], both(zb, zg, cm=2)[0], both(zb, zg, late=1)[0], twin=tw, turnover=t, capital=0., bitcoin_only=one("mb", zb), gold_only=one("mg", zg), average_multiple=[mb, mg], **more)
def closes(): p = b.rets(); bc = (1 + p.btc["2014-01-01":].fillna(0)).cumprod(); g = Y["GLD"].c; return bc, g
def rev2():
    sq = lambda c: np.log(c.pct_change().rolling(10).std() / c.pct_change().rolling(60).std()).replace([np.inf, -np.inf], np.nan); L = []
    for k, kinds, roles in (("98 markets", ("other",), ("e",)), ("189 shares", ("share",), ("e",))):
        for m, a in yahoo(kinds, roles).items(): c = repair(a.c); L.append(trend_trades(c, FEE(m), dict(x=sq(c))).assign(m=m, k=k))
    T = pd.concat(L); bc, g = closes(); F = forecast(T, "x", ERA); F["by_pool"] = {k: {a: v for a, v in forecast(q, "x", ERA).items() if a in ("link", "se", "p", "n")} for k, q in T.groupby("k")}; zb, zg = b.standard(sq(bc)), b.standard(sq(g), 252); print({k: round(F[k], 4) for k in ("link", "se", "p")}, F["big_winner_auc"], F["periods"], F["by_pool"]); money_both("REV2-FEAT", zb, cal(zg.dropna()).replace(0, np.nan).ffill(), forecast=F, poker=b.expected_value(T.net))
def cotz():
    d = pd.read_parquet(f"{MY}/cot.parquet"); d["t"] = pd.to_datetime(d.report_date_as_yyyy_mm_dd.str[:10]); O = {}
    for m, g in d.groupby("m"):
        g = g.drop_duplicates("t").set_index("t").sort_index().drop(columns=["m", "report_date_as_yyyy_mm_dd"]).astype(float); x = (g.noncomm_positions_long_all - g.noncomm_positions_short_all) / g.open_interest_all; z = (x - x.rolling(156, min_periods=52).mean()) / x.rolling(156, min_periods=52).std(); a = z.index + 6 * D
        for u, v, w in (("2013-10-01", "2013-11-05", "2013-11-08"), ("2018-12-24", "2019-03-05", "2019-03-08"), ("2023-01-31", "2023-03-14", "2023-03-20")): k = (z.index >= u) & (z.index <= v); a = a.where(~k, np.maximum(a, pd.Timestamp(w)))
        z.index = a; z = z[~z.index.duplicated(keep="last")].dropna(); O[m] = z[z.index < END].reindex(pd.date_range(z.index[0], END - D)).ffill(limit=21)
    return O
def rev1():
    Z = cotz(); L = []
    for m, z in Z.items():
        if f"{m}=F" in Y: L.append(trend_trades(fut(f"{m}=F"), .0004, dict(x=z)).assign(m=m))
    T = pd.concat(L); F = forecast(T, "x", ERA); F["without_gold"] = {a: v for a, v in forecast(T[T.m != "GC"], "x", ERA).items() if a in ("link", "se", "p", "n")}; F["markets_plus"] = [int(sum(st.spearmanr(q.x, q.y, nan_policy="omit")[0] > 0 for _, q in T.groupby("m"))), T.m.nunique()]; z = Z["GC"].dropna(); r = b.apply_clue(z, "gold", "size"); n = b.multiply(mg=pd.Series(b.policy(z.values, "size"), z.index).shift(3))[0]; n.to_frame("r").to_parquet(f"{RES}/REV1-FEAT.parquet"); u = {f"gold {f}": b.apply_clue(z, "gold", f)["eq_pp"] for f in ("filter", "derisk", "boost", "direction")}; o = dict(real=r, forecast=F, other_uses=u, poker=b.expected_value(T.net)); dump("REV1-FEAT", o); show("REV1-FEAT", o); print("twin", r["over_twin"], {k: F[k] for k in ("link", "se", "p", "n", "periods", "without_gold", "markets_plus")}, u)
def releases():
    S = os.environ["ENGINE_ROOT"] + "/research/timemachine/data/store"; O = set()
    for n in ("e_cpi_release", "e_nfp_release", "e_fomc_release"):
        with gzip.open(f"{S}/{n}.csv.gz", "rt") as f: r = [x["t"][:10] for x in csv.DictReader(f) if x["t"] < "2025-07-01"]; print(n, r[0], r[-1], len(r)); O |= set(r)
    return pd.DatetimeIndex(sorted(O))
def events(c, zmin): r = np.log(c).diff(); s = r.rolling(60, min_periods=40).std().shift(1); return r, s, (r / s).abs() >= zmin
def goldvol():
    rel_ = releases(); use = {m: a for m, a in Y.items() if (m[0] != "^" and "=" not in m and m != "DX-Y.NYB")}; E, X = [], {}
    def one(m, a, zmin=1.5, vcut=.5, hold=5, late=0, cm=1., keep=False):
        c, v = a.c, a.v.where(a.v > 0); r, s, big = events(c, zmin); lv = np.log(v / v.rolling(60, min_periods=40).median().shift(1)); news = pd.Series(c.index.isin(rel_), c.index); heavy = big & (lv >= vcut) & ~news; l = np.log(c)
        if keep: y = np.sign(r) * (l.shift(-1 - hold) - l.shift(-1)) / (s * hold ** .5); q = big & ~news; E.append(pd.DataFrame(dict(t=c.index, y=y, heavy=heavy, m=m, net=-np.sign(r) * (np.exp(l.shift(-1 - hold) - l.shift(-1)) - 1) - .001))[q.values])
        w = (-np.sign(r)).where(heavy) * (.1 / 252 ** .5 / s).clip(upper=3); w = w.ffill(limit=hold - 1).fillna(0).shift(late).fillna(0); return bookz(w, c.pct_change().fillna(0), .0005, cm)
    f = lambda P, **k: cal(pd.DataFrame({m: one(m, a, **k) for m, a in P.items()}).mean(axis=1)["2001-01-01":]); pan = {m: a for m, a in use.items() if m != "GLD"}; g = {"GLD": use["GLD"]}; x = f(pan, keep=True); T = pd.concat(E).dropna(subset=["y"]); T["y"] = T.y.clip(-6, 6); d = T[T.t >= "2001"]; o_ = d.y - d.groupby(d.t.dt.year).y.transform("mean"); h = d[d.heavy]; F = tstat(-h.y.values, h.t.dt.to_period("Q").values); vs = tstat(-(h.y - d[~d.heavy].y.mean()).values, h.t.dt.to_period("Q").values)
    per = [dict(name=n, **(lambda q: {"value": q["mean"], "se": q["se"], "n": q["n"]})(tstat(-h.y[(h.t >= a) & (h.t < z)].values, h.t[(h.t >= a) & (h.t < z)].dt.to_period("Q").values))) for n, a, z in ERA]; stream("MI1-CAUSE-GOLDVOL", x, f(pan, cm=2), f(pan, late=1), funds=len(pan), neighbours=near({"1 sigma": f(pan, zmin=1.), "2 sigma": f(pan, zmin=2.), "hold 3": f(pan, hold=3), "hold 10": f(pan, hold=10), "before costs": f(pan, cm=0)}), gold_alone=alone(f(g)), gold_alone_added=near(dict(x=f(g)))["x"], forecast=dict(link=F["mean"], se=F["se"], p=F["p"], n=F["n"], unit="part of a normal 5-day move that comes back", periods=per, against_moves_on_normal_volume=vs), poker=b.expected_value(h.net)); print(F, vs)
def matched():
    P = {m: repair(a.c) for m, a in yahoo(("other",), ("e",)).items()}; U = {m: repair(a.c) for m, a in yahoo(("share",), ("e",)).items()}
    def ev(P):
        L = []
        for m, c in P.items():
            lr = np.log(c).diff(); sd = lr.rolling(60, min_periods=40).std(); l = np.log(c); m5 = l.diff(5) / (sd * 5 ** .5); f = (m5 < -1.5).fillna(False); f = f & ~f.shift(1, fill_value=False); L.append(pd.DataFrame(dict(t=c.index, x=l.diff(250) / (sd * 250 ** .5), y=((l.shift(-11) - l.shift(-1)) / (sd * 10 ** .5)).clip(-4, 4), m=m))[f.values])
        return pd.concat(L).dropna()
    def link(e): r = lambda s: (s.rank() - s.rank().mean()) / s.rank().std(); q = (r(e.x) * r(e.y)).values; a = tstat(q, e.t.dt.to_period("M").values); w = e.copy(); w["x"] = w.x - w.groupby(w.t.dt.to_period("M")).x.transform("mean"); w["y"] = w.y - w.groupby(w.t.dt.to_period("M")).y.transform("mean"); a2 = tstat((r(w.x) * r(w.y)).values, w.t.dt.to_period("M").values); return a, a2
    def book(P, late=0, cm=1., cut=1.5, hold=10):
        O = {}
        for m, c in P.items(): l = np.log(c); r = c.pct_change().fillna(0); sd = l.diff().rolling(60, min_periods=40).std(); f = (l.diff(5) / (sd * 5 ** .5) < -cut).fillna(False); w = np.sign(l.diff(250)).where(f) * (.1 / 252 ** .5 / sd).clip(upper=3); O[m] = bookz(w.ffill(limit=hold - 1).fillna(0).shift(late).fillna(0), r, FEE(m), cm)
        return cal(pd.DataFrame(O).mean(axis=1)["2001-01-01":])
    e = ev(P); a, a2 = link(e); s1, s2 = link(ev(U)); per = [dict(name=n, **(lambda q: dict(value=q["mean"], se=q["se"], n=q["n"]))(link(e[(e.t >= x) & (e.t < z)])[0])) for n, x, z in ERA]; x = book(P); stream("MATCHED-YEARTREND", x, book(P, cm=2), book(P, late=1), neighbours=near({"1 normal move": book(P, cut=1.), "2 normal moves": book(P, cut=2.), "hold 5": book(P, hold=5), "before costs": book(P, cm=0)}), forecast=dict(link=a["mean"], se=a["se"], p=a["p"], n=a["n"], months=a["periods"], periods=per, within_the_same_month=a2, new_189_shares=dict(all=s1, within_month=s2))); print(a, a2, s1, s2)
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
