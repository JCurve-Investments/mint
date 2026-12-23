"""usage: run.py practice | exam | target"""
from qlib import *
import warnings; warnings.filterwarnings("ignore")
from joblib import Parallel, delayed
SECT = set("XLK XLF XLE XLV XLI XLP XLU XLB XLY XBI IBB SMH ITA IHI IHF PPH KIE XME XOP GDXJ MOO TAN ICLN LIT REM RWX SLX WOOD COPX XRT XHB KRE KBE OIH ITB IYT IGV SOXX VNQ PBW IYZ".split()); USFUND = {"SPY", "MDY", "IJR", "DIA"}
def sigs(c, btc, inf=None):
    """version -> (f, part). part > 0 only for partial trading."""
    f0 = ref(c, btc); q = fdr(c, btc, (.05, .1, .2), inf); O = dict(ref=(f0, 0), q1=(q[1], 0), q1_lo=(q[0], 0), q1_hi=(q[2], 0), q2=(jump(c, btc), 0), q2_lo=(jump(c, btc, 25.), 0), q2_hi=(jump(c, btc, 100.), 0), q2_alone=(jump(c, btc, gate=False), 0), q3=(valmom(c, btc), 0), q3_lo=(valmom(c, btc, 3), 0), q3_hi=(valmom(c, btc, 7), 0), q5=(fip(c, btc), 0), q5_lo=(fip(c, btc, .5), 0), q5_hi=(fip(c, btc, 2.), 0), q6=(high52(c, btc), 0), q6_lo=(high52(c, btc, .25), 0), q6_hi=(high52(c, btc, 1.), 0), q7=(experts(c, btc), 0), q7_lo=(experts(c, btc, .5), 0), q7_hi=(experts(c, btc, 2.), 0), q7_equal=(experts(c, btc, eta=0.), 0))
    for k in (.025, .05, .1, .2, .4, .8): O[f"q4_{k}"] = (f0, k)
    return O
def one(m, c):
    inf = []; Q = sigs(c, False, inf); return m, {k: {n: pan_run(c, f, fee(m) * k, q) for n, (f, q) in Q.items()} for k in (1, 2)}, inf
def panel(role):
    M = markets(role); r = Parallel(2)(delayed(one)(m, c) for m, c in M.items()); return {k: {n: {a[0]: a[1][k][n] for a in r} for n in r[0][1][1]} for k in (1, 2)}, {a[0]: a[2] for a in r}
def xs(M, years=5, parts=("v", "m"), cost=1.):
    """Value and momentum stream inside groups. Weights set at each month-end close, filled at the next close."""
    PX = pd.DataFrame(M).sort_index(); PX = PX[PX.index.dayofweek < 5]; G = {}
    for m in PX: g = group(m); G.setdefault("sector" if m in SECT else "us" if m in USFUND else "country" if g == "eq" else g, []).append(m)
    out = {}
    for g, L in G.items():
        if g in ("us", "fx") and not L[0].startswith("ccy") or len(L) < 5: continue
        X = PX[L].ffill(limit=5); l = np.log(X); r = X.pct_change(fill_method=None).fillna(0); v = r.ewm(halflife=60, min_periods=120).std(); val = l.rolling(252, min_periods=126).mean().shift(int(252 * (years - .5))) - l; mom = l.shift(21) - l.shift(252); W = 0
        for s in (dict(v=val, m=mom)[k] for k in parts): k = s.where(v.notna()).rank(axis=1); k = k.sub(k.mean(axis=1), axis=0); k = k.div(k.abs().sum(axis=1).replace(0, np.nan), axis=0); W = W + k.fillna(0)
        me = pd.Series(X.index, X.index).groupby(X.index.to_period("M")).last().values; W = (W / v).loc[me].fillna(0) * .01; W = W.reindex(X.index).ffill().fillna(0); f = np.array([.0004 if g != "country" and g != "sector" else .0005 for _ in L]); z = (W.shift(2) * r).sum(axis=1) - ((W - W.shift(1)).abs().shift(1) * f).sum(axis=1) * cost; out[g] = z / z.where(z != 0).expanding(250).std().shift(1) * .1 / 252 ** .5
    return pd.DataFrame(out).mean(axis=1).fillna(0), pd.DataFrame(out)
def ccy():
    """Dollars per unit of each currency, from the exam pairs."""
    m = markets("e"); X = pd.DataFrame({k[:6]: m[k] for k in m if k.endswith("=X")}).ffill(limit=3); X = X[X.index.dayofweek < 5]; O = {"CHF": 1 / X.USDCHF, "EUR": X.EURCHF / X.USDCHF}; O["GBP"] = O["EUR"] / X.EURGBP; O["JPY"] = O["EUR"] / X.EURJPY; O["AUD"] = X.AUDJPY * O["JPY"]; O["NZD"] = X.NZDUSD
    for k in ("SEK", "NOK", "CAD", "ZAR", "MXN", "KRW", "TRY", "INR"): O[k] = 1 / X["USD" + k]
    return pd.DataFrame(O)["2003-12-01":]
G10 = "EUR GBP JPY CHF SEK NOK CAD NZD AUD".split()
def rates():
    code = dict(EUR="EZ", GBP="GB", JPY="JP", CHF="CH", SEK="SE", NOK="NO", CAD="CA", NZD="NZ", AUD="AU", ZAR="ZA", MXN="MX", KRW="KR", TRY="TR", INR="IN", USD="US"); O = {}
    for k, c in code.items(): a = pd.read_csv(f"{T1R}/fred/{'IRSTCI01' if k in ('TRY', 'INR') else 'IR3TIB01'}{c}.csv", index_col=0, parse_dates=True).iloc[:, 0]; O[k] = pd.to_numeric(a, errors="coerce")
    x = pd.DataFrame(O)[:"2025-06-01"]; x.index = x.index.to_period("M"); return x
def carry(which=None, sign=False, cost=1., parts=False):
    C = ccy(); C = C[which] if which else C; r = C.pct_change(fill_method=None).fillna(0).clip(-.3, .3); v = r.ewm(halflife=60, min_periods=120).std(); I = rates(); gap = I[list(C)].sub(I.USD, axis=0); M = C.index.to_period("M"); me = pd.Series(C.index, C.index).groupby(M).last(); s = gap.shift(1).reindex(me.index); s.index = me.values                 # at the end of month m the average of month m-1
    k = np.sign(s) / s.notna().sum(axis=1).values[:, None] if sign else (lambda q: q.sub(q.mean(axis=1), axis=0).div(q.sub(q.mean(axis=1), axis=0).abs().sum(axis=1), axis=0))(s.rank(axis=1)); W = (k / v.loc[me.values]).fillna(0) * .01; W = W.reindex(C.index).ffill().fillna(0); days = pd.Series(C.index, C.index).diff().dt.days.fillna(1); inc = gap.shift(1).reindex(M); inc.index = C.index; spot = (W.shift(2) * r).sum(axis=1); ac = (W.shift(2) * inc.fillna(0) / 100).mul(days / 365, axis=0).sum(axis=1); c = ((W - W.shift(1)).abs().shift(1) * .0004).sum(axis=1) * cost; z = spot + ac - c; k = .1 / 252 ** .5 / z.where(z != 0).expanding(250).std().shift(1); return (z * k).fillna(0) if not parts else dict(spot=(spot * k).fillna(0), income=(ac * k).fillna(0))
def q3m(role): m = {k: c for k, c in markets(role).items() if group(k) != "fx"}; return m | ({f"ccy{k}": s.dropna() for k, s in ccy()[G10].items()} if role == "e" else {})
group_ = group
def group(m): return "fx" if m.startswith("ccy") else group_(m)
def practice():
    B, inf = panel("p"); lo, hi = "2005-01-01", "2014-12-31"; X = {n: panel_book(B[1][n]) for n in B[1]}; w = 1 / X["ref"][lo:hi].std(); w /= w.sum(); K = {n: (X[n] * w).sum(axis=1) for n in X}; pr = {n: ptest(K["ref"], K[n], lo, hi) for n in K if n != "ref"}; k = max((.05, .1, .2, .4), key=lambda q: pr[f"q4_{q}"]["gain"]); M = q3m("p"); s = {f"q3_stream{t}": ptest(None, xs(M, y)[0], lo, hi) for t, y in (("", 5), ("_lo", 3), ("_hi", 7))}; s |= {"q8": ptest(None, carry(), lo, hi), "q8_lo": ptest(None, carry(G10), lo, hi), "q8_hi": ptest(None, carry(sign=True), lo, hi)}
    save("practice", dict(weights=w.to_dict(), k4=k, markets=len(B[1]["ref"]), ref_sharpe=S252(K["ref"][lo:hi]), tests={n: {a: v[a] for a in ("gain", "se", "p")} for n, v in (pr | s).items()}))
CORE = ("q1", "q2", "q4", "q5", "q6", "q7")
def names(k): return {"q4": f"q4_{k}", "q4_lo": f"q4_{k / 2}", "q4_hi": f"q4_{k * 2}"}
def exam():
    """The single opening of the exam panel."""
    pr = json.load(open(f"{OUT}/practice.json")); w = pd.Series(pr["weights"]); B, inf = panel("e"); al = names(pr["k4"]); K = {}
    for c in (1, 2): K[c] = {n: (panel_book(B[c][n]) * w).sum(axis=1) for n in B[c]}; K[c] |= {a: K[c][b] for a, b in al.items()}
    lo = "2015-01-01"; T = {}
    for q in CORE + ("q3",):
        T[q] = ptest(K[1]["ref"], K[1][q]); T[q]["double_cost_gain"] = ptest(K[2]["ref"], K[2][q])["gain"]; T[q] |= {f"neighbour_{t}": ptest(K[1]["ref"], K[1][f"{q}_{t}"])["gain"] for t in ("lo", "hi")}
    T["q3_as_trend_blend_not_counted"] = T.pop("q3"); M = q3m("e"); f3 = lambda y=5, **k: xs(M, y, **k)[0]; T["q3"] = ptest(None, f3()) | dict(double_cost_gain=ptest(None, f3(cost=2.))["gain"], neighbour_lo=ptest(None, f3(3))["gain"], neighbour_hi=ptest(None, f3(7))["gain"], value_alone=ptest(None, f3(parts=("v",)))["gain"], momentum_alone=ptest(None, f3(parts=("m",)))["gain"], groups={g: S252(z[lo:]) for g, z in xs(M)[1].items()})
    cp = carry(parts=True); T["q8"] = ptest(None, carry()) | dict(double_cost_gain=ptest(None, carry(cost=2.))["gain"], neighbour_lo=ptest(None, carry(G10))["gain"], neighbour_hi=ptest(None, carry(sign=True))["gain"], price_part_sharpe=S252(cp["spot"][lo:]), income_per_year_points=25200 * float(cp["income"][lo:].mean()))
    T["q7_over_equal_vote_not_counted"] = ptest(K[1]["q7_equal"], K[1]["q7"]); T["equal_vote_over_ref_not_counted"] = ptest(K[1]["ref"], K[1]["q7_equal"]); T["q2_alone_not_counted"] = ptest(K[1]["ref"], K[1]["q2_alone"])
    I = pd.DataFrame([d | {"m": m} for m, L in inf.items() for d in L]); I = I[I.year >= 2015]; yl = I.groupby("year").rank_link.mean(); T["q1_persistence"] = dict(rules=int(I.rules.max()), rank_link=float(yl.mean()), t_over_years=float(yl.mean() / yl.std() * len(yl) ** .5), years={int(a): round(b, 3) for a, b in yl.items()}, kept_share=float((I.kept / I.rules).mean()), market_years_with_none=float((I.kept == 0).mean()), next_year_bp_a_day_kept=float(I.next_kept.mean()), next_year_bp_a_day_all=float(I.next_all[I.kept > 0].mean()))
    save("exam", dict(markets=len(B[1]["ref"]), ref_sharpe=S252(K[1]["ref"][lo:]), tests=T))
def target():
    """Bitcoin and gold in money, against version 1's books."""
    pr = json.load(open(f"{OUT}/practice.json")); al = names(pr["k4"]); p = px6(); g = gold_px(); A = {h: sigs(p[p.index.hour == h], True) for h in HOURS}; inf = {}; Gs = sigs(g, False, inf.setdefault("gold", [])); fdr(p[p.index.hour == 0], True, (.1,), inf.setdefault("btc", [])); O = {}
    V_ = [f"{q}{t}" for q in CORE + ("q3",) for t in ("", "_lo", "_hi")] + ["q2_alone", "q7_equal"]; run = lambda n, c: ((lambda m: (btc_run(p, lambda q, h: A[h][m][0], c, A[0][m][1]), gold_run(g, lambda q, h: Gs[m][0], c, Gs[m][1])))(al.get(n, n))); rb, rg = run("ref", 1.); rb2, rg2 = run("ref", 2.); a0, b0 = "2016-01-01", "2006-01-01"; e = END - D; un = lambda b, gg: (b[a0:e] / rb[a0:e].std() + gg.reindex(pd.date_range(a0, e)).fillna(0) / rg[a0:e].reindex(pd.date_range(a0, e)).fillna(0).std()); base_ = un(rb, rg); c10 = .1 / 365 ** .5 / base_.std(); slim = lambda r: {k: r[k] for k in ("gain", "se", "p", "smallest_visible", "halves", "years_better", "sharpe", "worst_fall", "gain_double_cost") if k in r}
    def comb(b, gg): z = [b[a0:e], gg.reindex(pd.date_range(a0, e)).fillna(0)]; z = sum(x / x.std() if x.std() > 0 else x for x in z); return gain_stats(base_ * c10, z * c10, base_.index)
    for n in V_:
        b, gg = run(n, 1.); b2, g2 = run(n, 2.); pd.DataFrame(dict(btc=b, gold=gg, btc_ref=rb, gold_ref=rg)).to_parquet(f"{T1R}/quant_{n}.parquet"); G = lambda s, a: s[a:e]; ix = G(rg, b0).index
        O[n] = dict(btc=slim(gain_stats(G(rb, a0), G(b, a0), G(b, a0).index, (G(rb2, a0), G(b2, a0)))), gold=slim(gain_stats(G(rg, b0), G(gg, b0), ix, (G(rg2, b0), G(g2, b0)))), both=slim(comb(b, gg)))
    for n, z in (("q3_stream", xs(q3m("e"))[0]), ("q8", carry()), ("q8_lo", carry(G10)), ("q8_hi", carry(sign=True))): u = z[a0:e].reindex(base_.index).fillna(0); s = u.std(); O[n] = dict(added_at_20pct_of_risk=slim(gain_stats(base_ * c10, base_ * c10 + .25 * c10 * base_.std() * u / s, base_.index)), link_with_base=float(np.corrcoef(base_, u)[0, 1])); pd.DataFrame(dict(stream=z)).to_parquet(f"{T1R}/quant_{n}.parquet")
    per = {k: pd.DataFrame(v)[["year", "kept", "rank_link", "next_kept", "next_all"]].to_dict("records") for k, v in inf.items()}; save("target", dict(tests=O, q1_by_year=per))
if __name__ == "__main__" and sys.argv[1] in ("practice", "exam", "target"): globals()[sys.argv[1]]()
