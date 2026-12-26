"""Investigation 1. usage: run.py   (needs own_btc/own_gold/trades files from edge1/inv2: clues.py, exam.py own)"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ.get("E8_CODE", "/home/user/wt/e8/research") + "/edge1/inv2")
import exam as X2                                                    # the engine has its own module called common, so ours is loaded by path
_s = importlib.util.spec_from_file_location("rescommon", os.path.join(HERE, "..", "common.py")); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m); globals().update({k: v for k, v in vars(_m).items() if k[0] != "_"})
from sklearn.metrics import roc_auc_score as auc
I2 = f"{RAW}/e1/inv2"; SZ = lambda s: np.clip(1 + .5 * np.asarray(s, float), 0, 2); CORE = lambda s: 1 + .5 * np.clip(np.asarray(s, float), 0, 2)
B_ = best("2019-01-01"); ix = B_.index; T = {a: pd.read_parquet(f"{I2}/own_{a}.parquet") for a in ("btc", "gold")}; COST = dict(btc=.001, gold=.0005)


def path(tr, size, ix=ix):
    m = np.ones(len(ix)); 
    for a, b, z in zip(ix.searchsorted(tr.t0, "right"), ix.searchsorted(tr.t1, "right"), size): m[a:b] = z
    return m
def account(mb, mg, cm=1.):
    """The published way: each market's profit times its size, less costs of the size changes (typical holding one half of its half)."""
    c = lambda m, x, k: k * cm * np.abs(np.diff(m, prepend=m[0])) * (x != 0) * .25
    b, g = .5 * B_.btc.values, .5 * B_.gold.values; return B_.best.values + b * (mb - 1) - c(mb, b, COST["btc"]) + g * (mg - 1) - c(mg, g, COST["gold"])
def twins(mb, mg): return account(np.full(len(ix), twin(mb, B_.btc != 0)), np.full(len(ix), twin(mg, B_.gold != 0)))
def show(x, base): return dict(per_year=100 * cagr(x), sharpe=sharpe(x), worst_daily_fall=100 * drawdown(x), against_mint=gain(base, x))


# ------------------------------------------------------------ 2012 to February 2018, weights fixed from 2018-2025
def early():
    a = pd.read_csv(f"{RAW}/e1/inv1/cm.csv"); p = pd.Series(a.PriceUSD.astype(float).values, pd.to_datetime(a.time.str[:10]))["2010-08-01":"2018-03-10"]
    r = p.pct_change().fillna(0); on = (p > p.shift(30)) & p.shift(30).notna(); v = np.sqrt((r ** 2).ewm(halflife=20, min_periods=40).mean()); size = np.minimum(.4 / 365 ** .5 / v, .85).fillna(0)
    e = np.flatnonzero(np.diff(np.r_[0, on.values.astype(int)]) == 1); x = np.flatnonzero(np.diff(np.r_[on.values.astype(int), 0]) == -1); t = pd.DataFrame(dict(m="BTCUSDT.0", kind="coin", t0=p.index[e], t1=p.index[np.minimum(x + 1, len(p) - 1)], vol=np.log(v.values[e]))); t = t[(t.t0 >= "2012-01-01") & (t.t1 <= "2018-02-28")].reset_index(drop=True)
    t = X2.attach(t, 0); C = X2.load(); C = C[C.kind == "coin"]; f, w, _ = X2.fit(C, X2.COLS["coin"]); t["s"] = f(t); t["net"] = [np.log(p[b] / p[a]) - .002 for a, b in zip(t.t0, t.t1)]
    def book(m, cm=1.):
        w_ = (on * size).values * m; h = np.zeros(len(p)); cur = 0.; 
        for i in range(len(p)):
            tgt = min(w_[i], .85 * 2)
            if abs(tgt - cur) > .1 or on.values[i] != (on.values[i - 1] if i else False): cur = tgt
            h[i] = cur
        y = np.r_[0, h[:-1]] * r.values - np.abs(np.diff(h, prepend=0)) * .001 * cm; return y
    k = (p.index >= "2012-01-01") & (p.index <= "2018-02-28"); return t, w, p, book, k


O = {}; base = B_.best.values; mb, mg = path(T["btc"], SZ(T["btc"].s)), path(T["gold"], SZ(T["gold"].s)); cand = account(mb, mg); tw = twins(mb, mg)
cb, cg = path(T["btc"], CORE(T["btc"].s)), path(T["gold"], CORE(T["gold"].s)); core = account(cb, cg); ctw = twins(cb, cg)
O["average size"] = dict(btc=twin(mb, B_.btc != 0), gold=twin(mg, B_.gold != 0), core_btc=twin(cb, B_.btc != 0)); O["mint"] = dict(per_year=100 * cagr(base), sharpe=sharpe(base), worst_daily_fall=100 * drawdown(base)); O["candidate"] = show(cand, base); O["twin"] = show(tw, base); O["core plus overlay"] = show(core, base)
O["R1 candidate against twin"] = gain(tw, cand); O["R3 core plus overlay against twin"] = gain(ctw, core)
t, w, p, book, k = early(); m = path(t, SZ(t.s), p.index); c = path(t, CORE(t.s), p.index); on = book(np.ones(len(p))) != 0; b0 = book(np.ones(len(p))); e1, e1t = book(m)[k], book(np.full(len(p), twin(m, on & k)))[k]; e2, e2t = book(c)[k], book(np.full(len(p), twin(c, on & k)))[k]
O["R2 2012-18, candidate against twin"] = gain(e1t, e1); O["R4 2012-18, core plus overlay against twin"] = gain(e2t, e2)
O["2012-18"] = dict(trades=len(t), weights=w, average_size=twin(m, on & k), scores=[float(t.s.min()), float(t.s.mean()), float(t.s.max())], sharpe_rule=sharpe(b0[k]), sharpe_sized=sharpe(e1), sharpe_core=sharpe(e2), against_rule=gain(b0[k], e1), link_score_result=[float(q) for q in st.spearmanr(t.s, t.net, alternative="greater")], by_year={int(y): round(100 * float((e1 * b0[k].std() / e1.std() - b0[k])[p.index[k].year == y].sum()), 1) for y in range(2012, 2018)})
# ------------------------------------------------------------ taking the published number apart
g = np.random.default_rng(1); yr = ix.year; scale = lambda x, b: x * b.std() / x.std() - b
def rnd(n, start):
    q = ix >= start; L = []
    for _ in range(n):
        s = T["btc"].s.values.copy(); u = (T["btc"].t1 >= start).values; s[u] = g.permutation(s[u]); L.append(36500 * scale(account(path(T["btc"], SZ(s)), mg)[q], base[q]).mean())
    v = 36500 * scale(cand[q], base[q]).mean(); return dict(gain=float(v), shuffled_mean=float(np.mean(L)), shuffled_sd=float(np.std(L)), share_of_shuffles_as_good=float((np.array(L) >= v).mean()))
O["random twin 2019-25"] = rnd(2000, pd.Timestamp("2019-01-01")); O["random twin 2021-25"] = rnd(2000, pd.Timestamp("2021-01-01"))
d = 36500 / len(ix) * scale(cand, base); O["gain by year, points in that year"] = {int(y): float(100 * scale(cand, base)[yr == y].sum()) for y in np.unique(yr)}; by = max(O["gain by year, points in that year"], key=O["gain by year, points in that year"].get); q = yr != by; O["without best year"] = dict(year=by, against_mint=gain(base[q], cand[q]), against_twin=gain(tw[q], cand[q]))
O["costs doubled, against twin"] = gain(tw, account(mb, mg, 2.)); sl = T["btc"].s.shift(1).fillna(0); O["sizes one trade late, against mint"] = gain(base, account(path(T["btc"], SZ(sl)), mg))
prof = pd.Series([B_.btc[(ix > a) & (ix <= b)].sum() for a, b in zip(T["btc"].t0, T["btc"].t1)]); top = prof.nlargest(5).index; k5 = np.ones(len(ix), bool)
for j in top: k5[(ix > T["btc"].t0[j]) & (ix <= T["btc"].t1[j])] = False
O["without the five best Bitcoin trades, against mint"] = gain(base[k5], cand[k5]); O["five best trades"] = [[str(T["btc"].t0[j])[:10], round(100 * float(prof[j]), 1), round(float(SZ(T["btc"].s[j])), 2)] for j in top]; O["share of profit of best tenth of trades kept, by size"] = float((prof * SZ(T["btc"].s))[prof >= prof.quantile(.9)].sum() / prof[prof >= prof.quantile(.9)].sum()); O["same, core plus overlay"] = float((prof * CORE(T["btc"].s))[prof >= prof.quantile(.9)].sum() / prof[prof >= prof.quantile(.9)].sum())
y = T["btc"].y; hi, lo = y >= y.quantile(.8), y <= y.quantile(.2); s = T["btc"].s; O["what the score ranks (0.5 = nothing)"] = dict(good_against_bad=float(auc(hi[hi | lo], s[hi | lo])), big_move_either_way=float(auc(hi | lo, s)), large_absolute=float(st.spearmanr(s, y.abs())[0]), link_with_result=float(st.spearmanr(s, y)[0]), trades=len(y))
z = pd.qcut(s, 3, labels=["low", "middle", "high"]); O["by third of the score"] = {n: dict(trades=len(q_), won=float((q_.y > 0).mean()), average_net_pct=100 * float(q_.net.mean()), average_size=float(SZ(q_.s).mean())) for n, q_ in T["btc"].groupby(z, observed=True)}
C = X2.load(); C = C[C.kind == "coin"]
def drop(cols):
    s2 = []
    for r in T["btc"].itertuples(): pass
    q_ = T["btc"].copy()
    for y_ in sorted(q_.t0.dt.year.unique()): f, *_ = X2.fit(C[C.t1 < pd.Timestamp(f"{y_}-01-01")], cols); u = q_.t0.dt.year == y_; q_.loc[u, "s"] = f(q_[u])
    n = account(path(q_, SZ(q_.s)), mg); j = ix >= "2021-01-01"; return [float(36500 * scale(n, base).mean()), float(36500 * scale(n[j], base[j]).mean())]
A = X2.COLS["coin"]; O["clue removed: gain 2019-25, gain 2021-25"] = {"none": drop(A), **{f"without {c_}": drop([a for a in A if a != c_]) for c_ in A}, **{f"only {c_}": drop([c_]) for c_ in A if c_ != "own_mvrv"}}
eq = np.ones(len(ix)); h = np.ones(len(ix)); cur = pk = 1.
for i in range(len(ix)): h[i] = .5 if cur < .9 * pk else 1.; cur *= 1 + base[i]; pk = max(pk, cur)
O["plain rule: half Bitcoin while 10% under the peak"] = gain(base, account(h, np.ones(len(ix))))
j = ix >= "2021-01-01"; j &= ix <= "2025-05-31"; r = gain(base[j], cand[j]); O["published window, daily"] = r | dict(against_twin=gain(tw[j], cand[j]), worst_daily_fall=[100 * drawdown(base[j]), 100 * drawdown(cand[j])]); se = 2.94; O["years to confirm +2.6 (80%, 5%)"] = dict(from_published_error=years_needed(2.6, se, 4.4), from_daily_error_2019=years_needed(2.6, O["candidate"]["against_mint"]["se"], len(ix) / 365), chance_in_published_window=power(2.6, se), chance_one_more_year=power(2.6, se * 4.4 ** .5))
O["counted"] = {n[:2]: O[n]["p"] for n in O if n[:2] in ("R1", "R2", "R3", "R4")}; pd.DataFrame(dict(best=base, candidate=cand, twin=tw, core=core), ix).to_parquet("/tmp/e8/raw/t3/inv1_series.parquet")
json.dump(O, open(f"{HERE}/out/inv1.json", "w"), indent=1, default=lambda v: round(float(v), 5)); [print(a, json.dumps(b, default=lambda v: round(float(v), 3))) for a, b in O.items()]
