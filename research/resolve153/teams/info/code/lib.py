"""RESOLVE-153 info: shared parts. Run from /tmp/work/info."""
import sys, os, json, glob, warnings, functools; warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/mint/research/resolve153"); sys.path.insert(0, "/home/user/wt/e8/research/edge1/inv3")
import numpy as np, pandas as pd, res; from scipy import stats as st
b = res.b; RAW, END, D = b.RAW, b.END, b.D; I = f"{RAW}/r153_info"; T = "info"; OUT = "/tmp/work/info/out"; os.makedirs(OUT, exist_ok=True); std = b.standard
STORE = "/home/user/wt/ll06yn/research/timemachine/data/store"
import data3
def cut(a): a = a[~a.index.duplicated(keep="last")].sort_index(); return a[a.index < END]
def Y(s): return cut(pd.read_csv(f"{I}/y/{s}.csv", index_col=0, parse_dates=True))
def fred(s): return cut(pd.read_csv(f"{I}/{s}.csv", index_col=0, parse_dates=True, na_values=".").iloc[:, 0].dropna())
def store(n, f="close"): a = pd.read_csv(f"{STORE}/{n}.csv.gz", usecols=["t", f]); a = a[a.t < "2025-07-01"]; return cut(pd.Series(pd.to_numeric(a[f], errors="coerce").values, pd.to_datetime(a.t.str[:10])).dropna())
OLD21 = "ZW ZC ZS CT SB KC LE CL NG HO SI HG GC 6E 6J 6B 6A ZN ZB ES NQ".split(); NEW = "PL PA HE GF OJ ZO ZR ZM ZL RB YM RTY 6C 6S 6N 6M 6Z ZF ZT NKD KE DC".split(); data3.GROUP["SI"] = "metal"; data3.LISTED["SI"] = "HKNUZ"; SHARE_F = {"ES", "NQ", "YM", "RTY", "NKD"}
@functools.lru_cache(None)
def fut(m):
    """Daily simple return of a future by session, bars around contract changes removed (0), as EDGE-1 did."""
    c = Y(m + "_F").c; c = c[(c > 0) & (c.index.dayofweek < 5)]; r = np.log(c).diff().clip(-.25, .25)
    if m not in ("BTC", "ETH", "DC", "LBR"): k = data3.rolls(m, c.index); k = np.unique(np.r_[tuple(k + j for j in range(3 if m in ("PL", "PA") else 2))]).astype(int); k = k[(k > 0) & (k < len(r))]; r.iloc[k] = 0.
    return np.expm1(r.fillna(0))
def lev(r): return (1 + r.fillna(0)).cumprod()
def fcost(m): return .0003 if m in SHARE_F else .0010 if m in ("BTC", "ETH") else .0005 if m == "GC" else .0004
@functools.lru_cache(None)
def coins():
    """Closes and money turnover of all Binance dollar coins, dead ones kept."""
    import re; out = "^(USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI|UST|USTC|USDS|USDSB|AEUR|XUSD|USD1|AUD|EURI|SUSD|WBTC|WBETH|BNSOL)USDT$|(UP|DOWN|BULL|BEAR)USDT$"; a = pd.read_parquet(f"{RAW}/income/coins.parquet"); a["date"] = pd.to_datetime(a.date); a = a[(a.date < END) & ~a.s.str.contains(out)].drop_duplicates(["s", "date"]); f = lambda c: a.pivot(index="date", columns="s", values=c).asfreq("D").rename(columns=lambda s: s[:-4]); return f("c"), f("qv")
def cmx(k):
    """CoinMetrics community panel of one metric, all coins."""
    O = {}
    for f in sorted(glob.glob(f"{I}/cm_*.csv")):
        a = pd.read_csv(f, parse_dates=["time"])
        if k in a: s = pd.to_numeric(a.set_index("time")[k], errors="coerce").dropna(); s = cut(s); (O.__setitem__(os.path.basename(f)[3:-4], s.asfreq("D").ffill(limit=3)) if len(s) > 400 else 0)
    return O
# ---------------------------------------------------------------- books
def bk(z, r, cost, hold, late=1, x=0): return res.book(z, r, cost, hold, late + x)
def panel(parts, hold, ppy=261, L=91, weights=None, late=1, keep=True):
    """parts {market: (clue, returns, cost)}: T1 on every market at equal risk. portfolio = whole basket (weights = {market: group}: groups get equal weight). single = average reward for risk of ONE market; both with date-block errors."""
    G, N, N2, X = {}, {}, {}, {}
    for m, (z, r, c) in parts.items():
        z = z.replace([np.inf, -np.inf], np.nan).dropna()
        if len(z) < 250: continue
        g, n, n2 = bk(z, r, c, hold, late); k = (g.index >= z.index[0]) & (g.index <= z.index[-1] + pd.Timedelta(days=int(hold * 1.5) + 5)); g, n, n2 = g[k], n[k], n2[k]
        if (g != 0).sum() < 200: continue
        s = g[g != 0].std() if (g != 0).mean() > .02 else np.nan; s = g.std(); G[m], N[m], N2[m] = g / s, n / s, n2 / s; X[m] = float(g.mean() / s * ppy ** .5)
    f = lambda Q: _avg(pd.DataFrame(Q), weights); g, n, n2 = f(G), f(N), f(N2); own = lambda q: dict(sr=float(q.mean() * ppy ** .5), se=_bse(q, L, ppy)); o = dict(markets=len(G), first=str(g.index[0].date()), last=str(g.index[-1].date()), right_sign=int(sum(v > 0 for v in X.values())), single_gross=own(g), single_net=own(n), single_net2=own(n2), basket_gross=res.sr(g, ppy, L), basket_net=res.sr(n, ppy, L), basket_net2=res.sr(n2, ppy, L), cost_in_sr=float((g.mean() - n.mean()) * ppy ** .5), by_market={k: round(v, 2) for k, v in X.items()})
    h = len(n) // 2; o["halves"] = [own(n[:h])["sr"], own(n[h:])["sr"]]; o["markets_a_day"] = float(pd.DataFrame(G).notna().sum(axis=1).mean()); return (o, n) if keep else o
def _avg(X, w): return X.mean(axis=1).dropna() if w is None else pd.concat([X[[c for c in X if w[c] == g]].mean(axis=1) for g in sorted(set(w[c] for c in X))], axis=1).mean(axis=1).dropna()
def _bse(q, L, ppy): x = q.values; s = b._sums([x], max(2, min(int(round(L * ppy / 365)), len(x) // 5)), 3000, 5)[0]; return float(s.std() * ppy ** .5)
def link(parts, h, skip=1, L=91):
    """Rank link of clue and next h returns (after `skip` days), ranks inside each market, date blocks over all markets."""
    O, M, A = [], {}, []
    for m, (z, r, c) in parts.items():
        l = np.log1p(r.fillna(0)).cumsum(); v = (r ** 2).ewm(halflife=20, min_periods=20).mean() ** .5; y = (l.shift(-h - skip) - l.shift(-skip)) / (v * h ** .5); a = pd.concat([z.reindex(r.index), y], axis=1).replace([np.inf, -np.inf], np.nan).dropna()
        if len(a) < 200: continue
        q = a.rank(); q = (q - q.mean()) / q.std(); s = q.iloc[:, 0] * q.iloc[:, 1]; M[m] = float(s.mean()); O.append(s); A.append(z.dropna().autocorr(h))
    s = pd.concat(O); g = s.groupby(((s.index - pd.Timestamp("1950-01-01")).days // max(L, 2 * h))).agg(["sum", "count"]).values; i = np.random.default_rng(1).integers(0, len(g), (3000, len(g))); z = g[i].sum(1); z = z[:, 0] / z[:, 1]; v, e = float(s.mean()), float(z.std()); return dict(link=v, se=e, p=float(st.norm.sf(v / e)), n=len(s), markets=len(M), right_sign=sum(k > 0 for k in M.values()), blocks=len(g), clue_memory=float(np.nanmean(A)))
@functools.lru_cache(None)
def gret():
    """GLD by trading session."""
    g = b.rets().gold; c = Y("GLD"); r = c.adj.pct_change(); return r.dropna()
def own_books(z, asset, hold, L=91, start="2015-01-01"):
    """T1 on Bitcoin (calendar days, acts next day) or gold (sessions, fills at next close, booked a day later as MINT does). z known by the end of its date."""
    z = z.replace([np.inf, -np.inf], np.nan).dropna(); z = z[z.index < END]
    if asset == "btc": r = b.rets().btc.dropna(); q = lambda x: bk(z.reindex(r.index).ffill(limit=5), r, .001, hold, 0, x)
    else:
        r = gret(); zz = z.reindex(r.index.union(z.index)).ffill(limit=7).reindex(r.index); f = lambda s: s.set_axis(s.index + D).reindex(pd.date_range(s.index[0], END - D)).fillna(0); q = lambda x: tuple(f(s) for s in bk(zz, r, .0005, hold, 1, x))
    a = max(pd.Timestamp(start), z.index[0]); e = min(END - D, z.index[-1] + pd.Timedelta(days=hold + 6)); c = lambda s: s[(s.index >= a) & (s.index <= e)]; return tuple(c(s) for s in q(0)), c(q(1)[1])
def own(zs, hold, L=91):
    """zs {asset: clue}. Returns judge record, MINT account, per-asset results, own reward for risk before and after costs, T2 and T3."""
    B = {a: own_books(z, a, hold) for a, z in zs.items()}; mix = lambda k: sum((B[a][0][k] if k < 3 else B[a][1]).pipe(lambda s: s.reindex(pd.date_range(min(B[x][0][0].index[0] for x in B), max(B[x][0][0].index[-1] for x in B))).fillna(0)) for a in B) / len(B); g, n, n2, la = (mix(k) for k in range(4)); r = res.judge(g, n, n2, la); acc = r.pop("account"); each = {}
    for a in B: q = res.judge(B[a][0][0], B[a][0][1], B[a][0][2]); each[a] = dict(gain=q["eq_pp"], se=q["se"], lo=q["lo"], hi=q["hi"], alone=q["own"])
    x = g[g.index >= acc.index[0]]; y = n[n.index >= acc.index[0]]; r["own_gross"] = res.sr(x, 365, L); r["own_net"] = res.sr(y, 365, L); r["cost_in_sr"] = float((x.mean() - y.mean()) / x.std() * 365 ** .5); sec = []
    gt = res.gate(n); t2 = lambda s: s * gt; q = res.judge(t2(g), t2(n), t2(n2)); sec.append(dict(use="T2, acts only on proof", gain=q["eq_pp"], se=q["se"], active_share=float(gt.mean()))) if gt.sum() > 60 else sec.append(dict(use="T2, acts only on proof", gain=0., se=0., active_share=float(gt.mean()), note="the clue never proved itself, so MINT stays unchanged"))
    if len(n) > 1000:
        mu = {}
        for a, z in zs.items():
            zz = z.replace([np.inf, -np.inf], np.nan).dropna(); zz = zz.reindex(pd.date_range(zz.index[0], END - D)).ffill(limit=7); mu["mb" if a == "btc" else "mg"] = res.extreme(zz).shift(1 if a == "btc" else 3)
        a3 = b.multiply(**mu)[0]; M = b.mint(); tw = {}
        for a, k in (("btc", "mb"), ("gold", "mg")):
            if k in mu: m = mu[k].reindex(M.index).fillna(1.); tw[k] = pd.Series(float(m[M["h_" + a] > 0].mean()), M.index)
        s0 = acc.index[0]; q = b.evaluate(a3[s0:], twin=b.multiply(**tw)[0][s0:], x2=b.multiply(**mu, cm=2.)[0][s0:]); sec.append(dict(use="T3, only the outer tenths", gain=q["eq_pp"], se=q["se"], doubled_cost=q["x2cost_pp"], over_twin=q["over_twin"]["gain"], over_twin_se=q["over_twin"]["se"]))
    return dict(real=r, each=each, secondary=sec), acc
def pooled(o, items):
    """Pools own and other markets' single-market reward for risk, before and after costs, and the equivalence reading."""
    g = [dict(sr=o["real"]["own_gross"]["sr"], se=o["real"]["own_gross"]["se"], own=True)] if o else []; n = [dict(sr=o["real"]["own_net"]["sr"], se=o["real"]["own_net"]["se"], own=True)] if o else []
    for p in items: g.append(dict(**p["single_gross"], own=False)); n.append(dict(**p["single_net"], own=False))
    G, N = res.pool(g), res.pool(n); need = o["real"]["cost_in_sr"] if o else items[0]["cost_in_sr"]; return dict(gross=G, net=N, equivalence=res.equivalence(G["sr"], G["se"], need))
def save(code, o, acc=None):
    json.dump(b.clean(o), open(f"{OUT}/{code}.json", "w"), indent=1)
    if acc is not None: acc.to_frame("r").to_parquet(f"{OUT}/{code}.parquet")
    r = (o.get("own") or {}).get("real"); f = lambda d, k=("sr", "se"): " ".join(f"{d[x]:+.2f}" for x in k)
    print(f"## {code}", "" if not r else f"MINT gain {r['eq_pp']:+.2f} ({r['se']:.2f}) gross {r['gross_pp']:+.2f} x2 {r['x2cost_pp']:+.2f} late {r['late_pp']:+.2f} | alone gross {f(r['own_gross'])} net {f(r['own_net'])} cost {r['cost_in_sr']:.2f} | each", "" if not r else {a: (round(v['gain'], 2), round(v['se'], 2)) for a, v in o['own']['each'].items()}, "" if not r else [(s['use'][:2], round(s['gain'], 2), round(s['se'], 2)) for s in o['own']['secondary']])
    for k, p in (o.get("new") or {}).items(): print("   new", k, p["markets"], p["first"], p["last"], "right", p["right_sign"], "| single gross", f(p["single_gross"]), "net", f(p["single_net"]), "| basket net", f(p["basket_net"], ("sr", "se", "p")), "x2", round(p["basket_net2"]["sr"], 2), "halves", [round(h, 2) for h in p["halves"]])
    for k, p in (o.get("links") or {}).items(): print("   link", k, {a: round(c, 4) for a, c in p.items() if isinstance(c, (int, float))})
    if "pooled" in o: q = o["pooled"]; print("   pooled gross", f(q["gross"], ("sr", "se", "hi")), "net", f(q["net"], ("sr", "se", "p", "hi")), "disagree", q["net"]["disagree_p"], "equiv", q["equivalence"]["below"], round(q["equivalence"]["needed"], 2))
def standard_run(code, zs, hold, groups, L=91, h=None, ppy=None, weights=None, extra=None, late=1, used=None):
    """groups {name: parts}. The first group is the confirmatory one. used: other markets earlier studies already used for this question; they join the pooled estimate, never the confirmatory test."""
    groups = dict(groups)
    if used: f0 = list(groups)[0]; groups["used before"] = used; groups["all other markets, new and used"] = {**groups[f0], **used}
    o, acc = own(zs, hold, L) if zs else (None, None); N, K, S = {}, {}, {}
    for k, p in groups.items(): N[k], S[k] = panel(p, hold, (ppy or {}).get(k, 261), L, (weights or {}).get(k), late); K[k] = link(p, h or hold, late)
    f = list(N)[0]; pa = "all other markets, new and used" if used else f; d = dict(own=o, new=N, links=K, pooled=pooled(o, [N[pa]]), first=f, pooled_on=pa, hold=hold) | (extra or {}); save(code, d, acc); S[f].to_frame("r").to_parquet(f"{OUT}/{code}_new.parquet"); return d
