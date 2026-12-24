"""M3c: how much of best MINT's Sharpe is selection? All numbers above T-bills."""
from mlib import *
import itertools
M = b.mint(); r = b.rets().reindex(M.index).fillna(0); rf = pd.read_csv("/tmp/e8/raw/t3/dtb3.csv"); rf.columns = ["d", "y"]; rf["d"] = pd.to_datetime(rf.d); rf = pd.to_numeric(rf.set_index("d").y, errors="coerce"); rf = rf[rf.index < b.END].reindex(pd.date_range("2014-01-01", "2025-06-30")).ffill().bfill() / 36500
P = b.rets(); full = P[["btc", "gold"]].fillna(0); full = full[full.index >= "2014-01-01"]
def btc_rule(x, L, tgt, cost=.001, ppy=365, cap=.85):
    lp = np.log1p(x).cumsum(); on = (lp > lp.shift(L)).astype(float); v = (x ** 2).ewm(halflife=20, min_periods=20).mean() ** .5 * ppy ** .5; w = on * ((tgt / v).clip(upper=cap) if tgt else cap); w = w.shift(1).fillna(0); return w * (x - rf.reindex(x.index).fillna(0) * 365 / ppy) - w.diff().abs().fillna(0) * cost
def gold_rule(x, f, s, tgt=.12, cost=.0005, ppy=252, cap=.85):
    p = (1 + x).cumprod(); on = (p.rolling(f).mean() > p.rolling(s).mean()).astype(float); v = (x ** 2).ewm(halflife=20, min_periods=20).mean() ** .5 * ppy ** .5; w = (on * (tgt / v).clip(upper=cap)).shift(2).fillna(0); return w * (x - rf.reindex(x.index).fillna(0) * 365 / ppy) - w.diff().abs().fillna(0) * cost
Ls = (10, 15, 20, 30, 45, 60, 90, 120, 150, 200); Ts = (.25, .4, None); FS = [(f, s) for f in (20, 30, 50, 70, 100) for s in (100, 150, 200, 250, 300) if f < s]
gd = P.gold.dropna(); gd = gd[(gd != 0)]
def grid(fb, fg): return pd.DataFrame({(L, t): btc_rule(fb, L, t) for L in Ls for t in Ts}), pd.DataFrame({q: gold_rule(fg, *q) for q in FS})
SR = lambda x, ppy=365: x.mean(0) / x.std(0) * ppy ** .5
O = {}
for w0 in ("2015-07-20", "2020-01-01"):
    Bg, Gg = grid(full.btc, gd); ix = pd.date_range(w0, "2025-06-26"); Bg = Bg.reindex(ix).fillna(0).values; Gg = Gg.reindex(ix).fillna(0).values; V = np.stack([.5 * Bg[:, i] + .5 * Gg[:, j] for i in range(Bg.shape[1]) for j in range(Gg.shape[1])], 1); s = SR(V); m = (M.best.reindex(ix).fillna(0) - rf.reindex(ix)).values; mine = float(SR(m)); nob = (M.best - .5 * M.carry if False else M.best).reindex(ix)
    home = V[:, list(itertools.product(range(len(Ls) * len(Ts)), range(len(FS)))).index((Ls.index(30) * len(Ts) + 1, FS.index((50, 200))))]
    parts = np.array_split(np.arange(len(ix)), 10); gap, oos, ins, vsmed, homeo = [], [], [], [], []
    for c in itertools.combinations(range(10), 5):
        a = np.concatenate([parts[i] for i in c]); z = np.concatenate([parts[i] for i in range(10) if i not in c]); sa, sz = SR(V[a]), SR(V[z]); j = sa.argmax(); ins.append(sa[j]); oos.append(sz[j]); gap.append(sa[j] - sz[j]); vsmed.append(sz[j] - np.median(sz)); homeo.append((sz < SR(home[z])).mean())
    g = np.random.default_rng(3); mx = []
    for _ in range(60):
        fb = pd.Series(g.permutation(full.btc.values), full.index); fg = pd.Series(g.permutation(gd.values), gd.index); a, c = grid(fb, fg); a = a.reindex(ix).fillna(0).values; c = c.reindex(ix).fillna(0).values; q = SR(np.stack([.5 * a[:, i] + .5 * c[:, j] for i in range(a.shape[1]) for j in range(c.shape[1])], 1)); mx.append((q.max(), np.median(q), q.max() - np.median(q)))
    mx = np.array(mx); u = b.gain(m, home); O[w0] = dict(mint_excess_sharpe=mine, mint_sharpe_with_tbills=float(SR(M.best.reindex(ix).values)), sharpe_error=float((b._sums([m, m * m], 91, 4000, 1)[0] / np.sqrt(b._sums([m, m * m], 91, 4000, 1)[1]) * 365 ** .5).std()), variants=V.shape[1], home_rule=float(SR(home)), home_rank=float((s < SR(home)).mean()), grid=dict(best=float(s.max()), median=float(np.median(s)), worst=float(s.min()), q90=float(np.quantile(s, .9)), share_positive=float((s > 0).mean())),
        halves=dict(best_in=float(np.mean(ins)), same_out=float(np.mean(oos)), drop=float(np.mean(gap)), median_out=float(np.mean(oos) - np.mean(vsmed)), best_over_median_out=float(np.mean(vsmed)), home_rank_out=float(np.mean(homeo))), shuffled_days=dict(best=float(mx[:, 0].mean()), median=float(mx[:, 1].mean()), luck=float(mx[:, 2].mean()), luck_90=float(np.quantile(mx[:, 2], .9))))
    print(w0, json.dumps(b.clean(O[w0]), indent=0))
# (iii) the same rules elsewhere
c = pd.read_parquet("/tmp/e8/raw/income/coins.parquet"); c = c[c.date < b.END]; skip = ("UPUSDT", "DOWNUSDT", "BULLUSDT", "BEARUSDT"); stable = {"USDCUSDT", "TUSDUSDT", "BUSDUSDT", "PAXUSDT", "FDUSDUSDT", "USDPUSDT", "DAIUSDT", "EURUSDT", "GBPUSDT", "AUDUSDT", "USDSUSDT", "SUSDUSDT", "USTUSDT", "USTCUSDT", "PAXGUSDT", "BTCUSDT", "WBTCUSDT", "AEURUSDT", "EURIUSDT", "XUSDUSDT", "USD1USDT", "USDEUSDT", "WBETHUSDT", "BNSOLUSDT"}; rows = {}
for s, d in c.groupby("s"):
    if s in stable or s.endswith(skip): continue
    x = d.set_index("date").c.pct_change().clip(-.95, 3).dropna()
    if len(x) < 730 or x.std() < .01: continue
    y = btc_rule(x, 30, .4, cost=.0015).iloc[60:]; rows[s] = dict(kind="coin", n=len(y), hold=float(SR((x - rf.reindex(x.index)).iloc[60:])), y=y)
t = pd.read_parquet("/tmp/e8/raw/tech1/yahoo.parquet", columns=["date", "adj", "m", "kind"]); t["date"] = pd.to_datetime(t.date); t = t[(t.kind != "share") & (t.date >= "2014-06-01") & (t.date < b.END)]
for s, d in t.groupby("m"):
    x = d.set_index("date").adj.pct_change().clip(-.5, .5).dropna()
    if len(x) < 1500 or x.std() < .001: continue
    y = gold_rule(x, 50, 200).iloc[220:]; rows["m:" + s] = dict(kind="macro", n=len(y), hold=float(SR((x - rf.reindex(x.index) * 365 / 252).iloc[220:], 252)), y=y)
R = {}
for kind, ppy, own in (("coin", 365, btc_rule(full.btc, 30, .4)["2017-10-16":]), ("macro", 252, gold_rule(gd, 50, 200)["2015-07-20":])):
    k = [q for q in rows if rows[q]["kind"] == kind and q not in ("m:GLD", "m:GC=F", "m:IAU")]; y = pd.DataFrame({q: rows[q]["y"] for q in k}); s = np.array([SR(y[q].dropna(), ppy) for q in k]); n = np.array([rows[q]["n"] for q in k]) / ppy; h = np.array([rows[q]["hold"] for q in k]); pool = y.mean(1).dropna(); e = 1 / n ** .5
    cs = y.corr(min_periods=300).values; rho = float(np.nanmean(cs[np.triu_indices(len(k), 1)])); mu = float(np.average(s, weights=1 / (e ** 2 + .04))); tau2 = max(0., float(np.average((s - mu) ** 2, weights=1 / (e ** 2 + .04)) - np.average(e ** 2 * (1 - rho), weights=1 / (e ** 2 + .04)))); so = float(SR(own.dropna(), ppy)); eo2 = ppy / len(own.dropna()); mu_e2 = rho / n.mean(); post = (so * (tau2 + mu_e2) + mu * eo2) / (tau2 + mu_e2 + eo2); mm = b._sums([pool.values, pool.values ** 2], 91 if ppy == 365 else 63, 2000, 3); 
    R[kind] = dict(markets=len(k), own_sharpe=so, own_rank=float((s < so).mean()), mean=mu, median=float(np.median(s)), true_spread=tau2 ** .5, link_between=rho, share_positive=float((s > 0).mean()), all_together_sharpe=float(SR(pool, ppy)), all_together_error=float((mm[0] / np.sqrt(mm[1]) * ppy ** .5).std()), shrunk_own=float(post), buy_hold_median=float(np.median(h)), link_rule_with_hold=float(np.corrcoef(s, h)[0, 1])); print(kind, R[kind])
O["elsewhere"] = R; save("M3_selection", O)
