"""Robustness of the leads (after looking; labelled so). usage: d_check.py liq india stocks width"""
from lib import *
from a_fut import *
import a_fut
R = {}
def gainof(z, a, h, L=91): o, _ = own({a: z}, h, L); r = o["real"]; return dict(gain=r["eq_pp"], se=r["se"], x2=r["x2cost_pp"], alone=r["own_net"]["sr"], alone_se=r["own_net"]["se"], link_with_mint=r["link_with_mint"], bitcoin_link=None)
def placebo(z, a, h, n=60, seed=5):
    z = z.dropna(); g = np.random.default_rng(seed); s0 = z.index.searchsorted(pd.Timestamp("2014-10-01")); w = z.iloc[max(0, s0):]; O = []
    for k in g.integers(200, len(w) - 200, n): q = own_books(pd.Series(np.roll(w.values, k), w.index), a, h)[0]; O.append((res.judge(*q)["eq_pp"], b.sharpe(q[1])))
    return np.array(O)
def liqz(w=13):
    al = lambda s: cut(pd.read_csv(f"{RAW}/early/{s}.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna()); a = al("WALCL"); r = al("RRPONTSYD").reindex(a.index, method="ffill", tolerance=7 * D).fillna(0); n = np.log(a - al("WDTGAL").reindex(a.index) - 1000 * r); x = (n - n.shift(w)).dropna(); x.index = x.index + D; return std(daily(x, 10).dropna())
def liqc():
    o = {f"{w} weeks": gainof(liqz(w), "btc", 63, 182) for w in (4, 8, 13, 26, 52)}; o["held 21 days"] = gainof(liqz(), "btc", 21); p = placebo(liqz(), "btc", 63); v = o["13 weeks"]; o["moved in time"] = dict(average=float(p[:, 0].mean()), sd=float(p[:, 0].std()), share_as_good=float((p[:, 0] >= v["gain"]).mean()), share_as_good_alone=float((p[:, 1] >= v["alone"]).mean())); r = json.load(open(f"{OUT}/LIQUIDITY-BTC.json")); o["by_year"] = r["own"]["real"]["by_year"]; o["without_best_year"] = r["own"]["real"]["without_best_year_pp"]; o["by_market"] = r["new"]["three central banks, own share market"]["by_market"]; o["worst_fall"] = [r["own"]["real"]["worst_fall_mint"], r["own"]["real"]["worst_fall_new"]]; R["LIQUIDITY-BTC"] = o
    B = own_books(liqz(), "btc", 63)[0][1]; G = b.rets().btc.reindex(B.index).fillna(0); c = np.cov(B, G); be = c[0, 1] / c[1, 1]; R["LIQUIDITY-BTC"]["share of the book that is just holding Bitcoin"] = dict(beta=float(be), rest=res.sr(B - be * G, 365, 182))
def india():
    import b_coin as B; S = B.wgc(); f = lambda lag: daily(B.comp(S, lag)[1]["india change"].dropna()); o = {f"{l} days late": gainof(f(l), "gold", 20) for l in (1, 7, 14, 21)}; o["coverage"] = {k: [str(s.index[0].date()), str(s.index[-1].date()), len(s)] for k, s in S.items()}; G = Y("GC_F").c; a = Y("GOLDBEES.NS").c; p = np.log(a) - np.log(G.reindex(a.index, method="ffill")) - np.log(Y("INR_X").c.reindex(a.index, method="ffill")); p = p.rolling(5).mean(); c = p - p.shift(20); z = -(c / c.shift(1).rolling(250, min_periods=120).std()).clip(-3, 3).dropna(); o["Indian fund price instead"] = gainof(daily(z), "gold", 20); o["Indian fund price before 2013, never used"] = link({"GC": (onto(z, fut("GC").index, 5)[:"2013-02-15"], fut("GC")[:"2013-03-20"], 0)}, 20); R["FG-GOLDPREM"] = o
def widthc():
    import c_event as C; keep = dict(C.IVS); C.IVS = {k: v for k, v in keep.items() if k not in ("Apple", "Amazon", "Goldman", "IBM", "Google")}; f = f"{OUT}/ANT-WIDTH.json"; t = open(f).read(); C.antwidth(); R["ANT-WIDTH without single shares"] = json.load(open(f)); open(f, "w").write(t)
for w in sys.argv[1:]: globals()[w]()
f = f"{OUT}/checks.json"; Q = json.load(open(f)) if os.path.exists(f) else {}; Q |= b.clean(R); json.dump(Q, open(f, "w"), indent=1); print(json.dumps(b.clean(R), indent=0)[:6000])
