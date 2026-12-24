"""TRACK-2 part A: fresh evidence for five ideas (PREREG.md). usage: parta.py a1|a2|a3|a4|a5  -> out/a*.json"""
import json, os, re, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from scipy import stats as st
os.environ.setdefault("E8_RAW", "/tmp/e8/raw"); H = os.path.dirname(os.path.abspath(__file__)); P = f"{H}/../p226"; sys.path.insert(0, P); import bench as b
NEW = "/tmp/t2/raw"; RAW = b.RAW; END = b.END
def save(k, o): json.dump(b.clean(o), open(f"{H}/out/{k}.json", "w"), indent=1); print(k, json.dumps(b.clean(o), indent=1)[:6000])
def blk(s, days=91, B=4000, seed=1):
    """Mean of a dated series; error from redrawing whole blocks of calendar days."""
    s = s.dropna(); g = s.groupby((s.index - pd.Timestamp("1960-01-01")).days // days).agg(["sum", "count"]).values; r = np.random.default_rng(seed).integers(0, len(g), (B, len(g))); z = g[r].sum(1); e = float((z[:, 0] / z[:, 1]).std()); m = float(s.mean()); return dict(mean=m, se=e, p=float(st.norm.sf(m / e)), n=len(s))
def a1():
    sys.path.insert(0, f"{P}/teams/volopt/code"); from income import fly, implied, anymkt, wf, base_x, target, IV
    def run(cost, hc=.0005):
        K, S, each, F = {}, {}, {}, []
        for m in IV:
            if m == "GLD": continue
            d = anymkt(m); iv = implied(m); x = fly(d, iv, cost=cost, hc=hc)[1]; i1 = iv.reindex(d.index).ffill(limit=3).shift(1); f = (wf(base_x(d), np.sqrt(target(d, 21)), 21) * 252 ** .5).shift(1); q = pd.DataFrame(dict(x=x, iv=i1, f=f)).dropna(); keep = q.f < q.iv
            K[m], S[m] = q.x.where(keep), q.x.where(~keep); each[m] = dict(kept=100 * float(q.x[keep].mean()), skipped=100 * float(q.x[~keep].mean()), share_kept=float(keep.mean()), link=float(st.spearmanr(q.iv / q.f, q.x)[0]), sd=100 * float(q.x.std())); F.append(pd.DataFrame(dict(m=m, x=q.x / q.x.std(), k=keep)))
        A = pd.concat(F); g = A.groupby([(A.index - pd.Timestamp("1990-01-01")).days // 91, "k"]).x.agg(["sum", "count"]).unstack(fill_value=0).values; r = np.random.default_rng(1).integers(0, len(g), (4000, len(g))); z = g[r].sum(1); f = lambda z: z[..., 1] / z[..., 3] - z[..., 0] / z[..., 2]; v, e = float(f(g.sum(0))), float(f(z).std()); k = pd.DataFrame(K).mean(axis=1).dropna(); sk = pd.DataFrame(S).mean(axis=1).dropna()
        h = {n: float(f(A[(A.index >= a) & (A.index < c)].groupby("k").x.agg(["sum", "count"]).T.values.T.reshape(-1)[[0, 2, 1, 3]])) for n, a, c in (("to 2012", "1990", "2013"), ("2013 on", "2013", "2026"))}
        return dict(kept_minus_skipped_in_usual_swings=v, se=e, p=float(st.norm.sf(v / e)), halves=h, kept_pct_a_cycle={q: (100 * w if q in ("mean", "se") else w) for q, w in blk(k).items()}, skipped_pct_a_cycle={q: (100 * w if q in ("mean", "se") else w) for q, w in blk(sk).items()}, markets=len(each), kept_better=sum(q["kept"] > q["skipped"] for q in each.values()), kept_above_zero=sum(q["kept"] > 0 for q in each.values()), link_right=sum(q["link"] > 0 for q in each.values()), each=each, share_kept=float(A.k.mean()))
    R = run((.5, 1.)); save("a1", dict(primary=R, half_cost={k: v for k, v in run((.25, .5), .00025).items() if k != "each"}, double_cost={k: v for k, v in run((1., 2.), .001).items() if k != "each"}))
def yj(f, tz="America/New_York"):
    r = json.load(open(f))["chart"]["result"][0]; q = r["indicators"]["quote"][0]; ix = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(tz).tz_localize(None).normalize(); a = pd.DataFrame(dict(o=q["open"], c=q["close"]), ix); return a[~a.index.duplicated()]
def a2():
    y = yj(f"{NEW}/tyx.json").c.dropna(); y = y[y > 0] / 100; y = y.where(y < .3, y / 10); dt = pd.Series(y.index, y.index).diff().dt.days / 365; y0 = y.shift(1); n = 60; pr = lambda c, y: c / y * (1 - (1 + y / 2) ** -n) + (1 + y / 2) ** -n; T = (1 + (pr(y0, y) - 1 + y0 * dt).fillna(0)).cumprod(); X = {}
    for f in "AEX AXJO BFX FCHI FTSE GDAXI GSPTSE HSI N225 SSMI".split():
        c = pd.read_csv(f"{RAW}/early/y_{f}.csv", index_col=0, parse_dates=True).c; d = pd.concat([c, T.reindex(c.index, method="ffill", limit=3)], axis=1).dropna().set_axis(["s", "b"], axis=1)[:"2002-07-31"]; L = []
        for m, g in d.groupby(d.index.to_period("M")):
            e = d.index.get_loc(g.index[-1]); j = d.index.get_loc(g.index[0]) - 1
            if len(g) < 18 or j < 0: continue
            v = [g.index[-1]]
            for back in (0, 10):
                z = e - 4 - back
                if z <= j + 1: v.append(np.nan); continue
                q = np.sign(d.s.iloc[z] / d.s.iloc[j] - d.b.iloc[z] / d.b.iloc[j]); v.append(-q * (d.s.iloc[z + 4] / d.s.iloc[z] - 1))
            L.append(v)
        X[f] = pd.DataFrame(L, columns=["m", "end", "mid"]).assign(m=lambda q: q.m.dt.to_period("M").dt.to_timestamp()).set_index("m")
    E, M = (pd.DataFrame({f: X[f][k] for f in X}) for k in ("end", "mid")); a = E.mean(axis=1).dropna(); r = lambda s: (lambda q: q | dict(mean=100 * q["mean"], se=100 * q["se"]))(blk(s, 365))
    save("a2", dict(primary=r(a), control_mid_month=r(M.mean(axis=1)), difference=r((E - M).mean(axis=1)), from_1987=r(a["1987":]), last_ten_markets_share=E.notna().sum().to_dict(), by_market={f: [100 * float(E[f].mean()), str(E[f].dropna().index[0])[:7]] for f in E}, right=int((E.mean() > 0).sum())))
def a3():
    f = f"{NEW}/spy9.json"
    if not os.path.exists(f): import subprocess; subprocess.run(["curl", "-s", "-m", "40", "-A", "Mozilla/5.0", "-o", f, "https://query1.finance.yahoo.com/v8/finance/chart/SPY?period1=728000000&period2=946684800&interval=1d"], check=True)
    s = yj(f).dropna(); on = (s.o / s.c.shift(1) - 1)["1994-01-01":"1999-12-31"]; F = []
    for y in range(1994, 2000):
        for t in re.findall(r"<h5[^>]*>([^<]*?) Meeting - \d{4}", open(f"{NEW}/fomc{y}.htm").read()): mo, *_ = t.split(); d = t.split("-")[-1] if "-" in t else t; d = d if " " in d.strip() else f"{mo} {d}"; F.append(pd.Timestamp(f"{d.strip()} {y}"))
    F = pd.DatetimeIndex(F); e = on.index.isin(F); q = lambda z: dict(n=len(z), bp=1e4 * float(z.mean()), se=1e4 * float(z.std() / len(z) ** .5)); d = on[e].mean() - on[~e].mean(); se = (on[e].var() / e.sum() + on[~e].var() / (~e).sum()) ** .5
    old = pd.read_csv(f"{RAW}/early/y_SPY.csv", index_col=0, parse_dates=True); a = pd.read_csv("/home/user/wt/ll06yn/research/timemachine/data/store/e_fomc_release.csv.gz"); D = pd.DatetimeIndex(sorted(set(pd.to_datetime(a.t, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).dt.normalize()))); D = D[D < END]; o = (old.o / old.c.shift(1) - 1)[1:]; x = o[o.index.isin(D)]; tb = pd.read_csv(f"{RAW}/t3/dtb3.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna(); cash = (tb.reindex(o.index, method="ffill") / 36500 * pd.Series(o.index, o.index).diff().dt.days.fillna(1)); O = {}
    for nm, c in (("fund .03%", .0003), ("future .01%", .0001), ("future .005%", .00005), ("doubled .06%", .0006)): h = pd.Series(o.index.isin(D), o.index) * 1.; z = (h * (o - cash) - 2 * h * c).reindex(pd.date_range(o.index[0], END - b.D)).fillna(0); n, w = b.add_stream(z); g = b.evaluate(n); O[nm] = {k: g[k] for k in ("eq_pp", "se", "p", "added") if k in g} | dict(size_when_on=w, sharpe=b.sharpe(z)); z.to_frame("r").to_parquet(f"/tmp/t2/prefed_{nm[-4:-1]}.parquet")
    save("a3", dict(primary=dict(meetings=int(e.sum()), extra_bp=1e4 * float(d), se=1e4 * float(se), p=float(st.norm.sf(d / se))), fed_nights=q(on[e]), other_nights=q(on[~e]), dates_not_sessions=[str(t.date()) for t in F if t not in on.index], night_before_that=q(on[on.index.isin(on.index[np.flatnonzero(e) - 1])]), old_years=q(x), all_years_net_of_other_nights=None, cost_cases=O))
def a4():
    rd = lambda f: (lambda a: pd.to_numeric(a.iloc[:, 0], errors="coerce").dropna())(pd.read_csv(f, index_col=0, parse_dates=True)) if os.path.exists(f) else None
    X, I, src = {}, {}, {}
    for c in "DE JP GB CH CA AU FR IT NL BE SE NO DK ES AT FI IE NZ PT GR US".split():
        fx = rd(f"{NEW}/f_FX_{c}.csv"); r = None
        for k in ("IR3TIB01", "IRSTCI01", "IRSTCB01", "INTDSR"):
            s = rd(f"{NEW}/f_{k}_{c}.csv")
            if s is not None and len(s): r = s if r is None else r.combine_first(s); src.setdefault(c, []).append(f"{k} from {s.index[0]:%Y-%m}")
        I[c] = r
        if fx is not None and c != "US": X[c] = fx                                        # file: dollars for one unit of the currency (first run had this upside down, see REPORT)
    X, I = pd.DataFrame(X), pd.DataFrame(I); X, I = (z.set_axis(z.index.to_period("M"))["1970":"1986"] for z in (X, I)); lv = {c: float(X[c]["1980-01"]) for c in X}
    def f(cm=1., only=None, late=0, a="1973-04", z="1985-12"):
        L = [c for c in (only or X.columns) if c in I and I[c].notna().any()]; r = X[L].pct_change(fill_method=None).clip(-.3, .3); v = r.rolling(24, min_periods=12).std(); gap = I[L].sub(I.US, axis=0); s = gap.shift(1).where(v.notna() & gap.shift(1).notna()); s = s[s.notna().sum(axis=1) >= 4]; q = s.rank(axis=1); q = q.sub(q.mean(axis=1), axis=0); q = q.div(q.abs().sum(axis=1), axis=0); W = (q / v.loc[s.index]).fillna(0) * .01; W = W.reindex(X.index).fillna(0).shift(1 + late).fillna(0); inc = gap.shift(1) / 1200; g = (W * r.fillna(0)).sum(axis=1), (W * inc.fillna(0)).sum(axis=1); c = W.diff().abs().sum(axis=1) * .001 * cm; t = (g[0] + g[1] - c)[a:z]; k = .1 / 12 ** .5 / t.std(); return t * k, g[0][a:z] * k, g[1][a:z] * k, int((W[a:z] != 0).sum(axis=1).median())
    def sr(t): t = t.copy(); t.index = t.index.to_timestamp(); m = blk(t, 365); s = float(t.std()); return dict(sharpe=m["mean"] / s * 12 ** .5, se=m["se"] / s * 12 ** .5, p=m["p"], months=len(t), worst_month_pct_at_10_risk=100 * float(t.min()), worst_fall_pct=100 * b.drawdown(t.values))
    t, sp, ic, n = f(); full = f(a="1973-04", z="1986-12")
    save("a4", dict(primary=sr(t), currencies_held=n, interest_part_pct_a_year=1200 * float(ic.mean()), exchange_part_pct_a_year=1200 * float(sp.mean()), doubled_cost=sr(f(2.)[0]), a_month_late=sr(f(late=1)[0]), freely_traded_only=sr(f(only="DE GB CA CH JP NL BE".split())[0]), first_half=sr(t[:"1979-08"]), second_half=sr(t["1979-09":]), dollars_for_a_unit_1980=lv, sources=src))
def a5():
    sys.path.insert(0, f"{P}/teams/early/code"); a_, sys.argv = sys.argv, ["x"]; from lib import fut, FUT, panel, vol; from d_rules import coinpanel
    from c_gold import tbook; sys.argv = a_
    def go(C, K=(21, 63, 126, 252), money=False, cost=.0004, ppy=252):
        Q, L = {}, {}
        for m, c in C.items():
            c = c.dropna(); a, z = tbook(c, K); s = z - a; l = np.log(c); y = (l.shift(-6) - l.shift(-1)) / (vol(l.diff()) * 5 ** .5); Q[m] = (s, y.clip(-8, 8))
            if money:
                r = np.expm1(l.diff().clip(-.25, .25)).fillna(0); v = vol(r).shift(1); hold = ((a > 0) * (.1 / ppy ** .5 / v)).clip(upper=2).shift(2).fillna(0); half = pd.Series(np.where(s < 0, .5, 1.), s.index).where(s.notna(), 1.).shift(2).fillna(1.); k = float((hold * half).sum() / hold.sum()); B = lambda h: h * r - h.diff().abs().fillna(0) * cost; L[m] = (B(hold * half) - B(hold * k))[250:]
        o = panel(Q); 
        if money: d = pd.DataFrame(L).sort_index().mean(axis=1); q = blk(d); o["cut_against_same_size_pct_a_year_at_10_risk"] = dict(mean=100 * ppy * q["mean"], se=100 * ppy * q["se"], p=q["p"], markets_right=int(sum(v.mean() > 0 for v in L.values())), of=len(L))
        return o
    F = {m: fut(m) for m in FUT if m != "GCF"}; C, _, top = coinpanel(); coins = {c: C[c].copy() for c in C.columns if top[c].sum() >= 365 and c != "BTCUSDT" and "#" not in c}
    R = go(F, money=True); nb = {str(k): (lambda q: [q["link"], q["se"]])(go(F, k)) for k in ((30, 42, 90, 180), (15, 45, 100, 200), (25, 70, 140, 280), (18, 55, 110, 220))}; co = go(coins, money=True, cost=.0015, ppy=365); co.pop("by_market")
    save("a5", dict(primary=R, neighbours=nb, coins=co))
globals()[sys.argv[1]]()
