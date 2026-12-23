"""usage: run.py practice | exam | oi20 | accuracy. Rules in PREREG.md."""
from clues import *
_p = {}
def base(a):
    if a not in _p:
        c = prices(a); l = np.log(c); r = l.diff(); v = np.sqrt((r ** 2).ewm(halflife=20, min_periods=40).mean()); _p[a] = l, v, pd.DataFrame({k: (l - l.shift(k)) / (v * k ** .5) for k in (5, 21, 63, 252)}).assign(v=np.log(v))
    return _p[a]
rk = lambda q: (st.rankdata(q) - (len(q) + 1) / 2) / (len(q) / 12 ** .5)
def link(x, a, s, e, H=5, B=4000):
    """Rank link with the next H days, raw and after removing past trend and volatility; 91-day block bootstrap."""
    l, v, C = base(a); y = (l.shift(-H) - l) / (v * H ** .5); d = pd.concat([x.rename("x"), y.rename("y"), C], axis=1).reindex(l.index)[s:e]; d = d[:len(d) - H] if d.index[-1] > END - 9 * D else d; d = d.dropna(); X, Y = rk(d.x), rk(d.y); Z = np.c_[np.ones(len(d)), np.column_stack([rk(d[k]) for k in C])]; res = lambda q: q - Z @ np.linalg.lstsq(Z, q, rcond=None)[0]; p, q = res(X), res(Y); p, q = p / p.std(), q / q.std(); L = 91 if a == "btc" else 63
    M = np.c_[p, q, p * p, q * q, p * q, np.ones(len(p))]; S = np.r_[np.zeros((1, 6)), M.cumsum(0)]; g = np.random.default_rng(101); i = g.integers(0, len(p) - L + 1, (B, len(p) // L)); m = (S[i + L] - S[i]).sum(1); m /= m[:, 5:]; r = (m[:, 4] - m[:, 0] * m[:, 1]) / np.sqrt((m[:, 2] - m[:, 0] ** 2) * (m[:, 3] - m[:, 1] ** 2)); w = float((p * q).mean()); h = len(p) // 2
    yr = d.index.year; best = max(set(yr), key=lambda t: (p * q)[yr == t].sum()); k = yr != best
    return dict(raw=float((X * Y).mean()), link=w, se=float(r.std()), p=float((r - r.mean() >= w).mean()), halves=[float((p * q)[:h].mean()), float((p * q)[h:].mean())], without_best_year=[int(best), float((p * q)[k].mean())], share_of_clue_known_from_price=1 - float(res(X).var() / X.var()), n=len(d), first=str(d.index[0])[:10], last=str(d.index[-1])[:10])
def right(x, a, s, e, s0, e0, H):
    l, v, _ = base(a); y = (l.shift(-H) - l); d = pd.concat([x, y, y / (v * H ** .5)], axis=1, keys=list("xyw")).dropna(); t = d[s0:e0].iloc[:-H]; f = d[s:e]; b = np.polyfit(t.x, t.w, 1); up = f.y > 0; call = np.polyval(b, f.x) > 0; return dict(clue_sign=float(((f.x > 0) == up).mean()), practice_fit=float((call == up).mean()), always_up=float(up.mean()), says_up=float(call.mean()))
_b = {}
def money(z, a, s, e, g=.5):
    """Points a year at the simple book's risk, after costs: size change, added own position, own position alone."""
    if a not in _b: _b[a] = Bench(a)
    B = _b[a]; ix = B.c.index; z = z.reindex(ix).fillna(0).clip(-2, 2).values; k = np.asarray((ix >= s) & (ix <= e)); f = lambda W, on: pd.Series(bk(B.r, W[None], on, B.cost, .1)[0], ix)[k]; b = pd.Series(B.b, ix)[k]; O = {"simple_book": [100 * B.A * b.mean(), sh(b, B.A)]}
    for n, r in (("size_change", f(B.on * B.size * np.clip(1 + g * z, 0, 2), B.on)), ("added_position", f(B.on * B.size + g * B.size * z / 2, B.on))): t = test(scaled(b, r), B.A); O[n] = [100 * B.A * t["mean"], 100 * B.A * t["se"], t["p"]]
    o = f(B.size * z / 2, np.zeros(len(ix))); O["alone"] = [100 * B.A * o.mean(), sh(o, B.A)]; return O
def get(n, e=0): a, *_, f, _n = CLUE[n]; return f(base(a)[0].index, e)
def scale(x, s, e): q = x[s:e].dropna(); return (x - q.mean()) / q.std()
def practice():
    O = {}
    for n, (a, s0, s1, e1, f, nb) in CLUE.items():
        if n == "gbtcR": continue
        e0 = str(pd.Timestamp(s1) - D)[:10]; e5 = str(pd.Timestamp(s1) - 32 * D)[:10]; x = get(n); O[n] = dict(practice=link(x, a, s0, e5), days21=link(x, a, s0, e5, 21), neighbours={k: link(g(base(a)[0].index, 0), a, s0, e5, B=300)["link"] for k, g in nb.items()}, one_day_late=link(get(n, 1), a, s0, e5, B=300)["link"], money=money(scale(x, s0, e0), a, s0, e0)); r = O[n]["practice"]; print(f"{n:5s} raw {r['raw']:+.3f} link {r['link']:+.3f} se {r['se']:.3f} p {r['p']:.3f} halves {r['halves'][0]:+.3f} {r['halves'][1]:+.3f} n {r['n']} {r['first']} | 21d {O[n]['days21']['link']:+.3f} p {O[n]['days21']['p']:.3f} | known from price {r['share_of_clue_known_from_price']:.2f} | nb", {k: round(v, 3) for k, v in O[n]["neighbours"].items()}, "late", round(O[n]["one_day_late"], 3), "|", {k: [round(q, 2) for q in v] for k, v in O[n]["money"].items()}, flush=True)
    ok = sorted([n for n in O if O[n]["practice"]["link"] > 0 and O[n]["practice"]["p"] < .2], key=lambda n: O[n]["practice"]["p"])[:5]; bya = {a: [n for n in ok if CLUE[n][0] == a] for a in ("btc", "gold")}; a = max(bya, key=lambda k: len(bya[k])); pick = dict(singles=ok, combination=bya[a] if len(bya[a]) > 1 else [], oi20=O["oi"]["practice"]["link"] > 0); O["to_exam"] = pick; print(pick); out("practice", O); json.dump(pick, open(f"{HERE}/finalists.json", "w"))
def exam():
    P = json.load(open(f"{HERE}/finalists.json")); O = {}; jobs = {n: [n] for n in P["singles"] + ["gbtcR"]}
    if P["combination"]: jobs["combination"] = P["combination"]
    for n, L in jobs.items():
        a = CLUE[L[0]][0]; s1, e1 = max(CLUE[k][2] for k in L), min(CLUE[k][3] for k in L); sc = lambda k, x: scale(x, CLUE[k][1], str(pd.Timestamp(CLUE[k][2]) - D)[:10]); mk = lambda e: sum(sc(k, get(k, e)) for k in L) / len(L); x = mk(0); s0 = max(CLUE[k][1] for k in L); e0 = str(pd.Timestamp(s1) - 32 * D)[:10]; O[n] = r = dict(exam=link(x, a, s1, e1), days21=link(x, a, s1, e1, 21), one_day_late=link(mk(1), a, s1, e1, B=300)["link"], neighbours={f"{k}: {m}": link(g(base(a)[0].index, 0), a, s1, e1, B=300)["link"] for k in L for m, g in CLUE[k][5].items()} if len(L) == 1 else {}, money=money(x, a, s1, e1), money_neighbours={f"{k}: {m}": money(sc(k, g(base(a)[0].index, 0)), a, s1, e1)["size_change"][0] for k in L for m, g in CLUE[k][5].items()} if len(L) == 1 else {}, right={H: right(x, a, s1, e1, s0, e0, H) for H in (5, 21)}); print(n, json.dumps(r, default=lambda v: round(float(v), 3)), flush=True)
    out("exam", O)
def oi20():
    import signals as S
    P, Y, V = S.panel(); W = Y.index; mk = [m for m in Y.columns if m != "GCF"]; pick = lambda ps: dict(dict(main={}, late=dict(extra=7)), **ps)
    def go(kw, B=4000):
        X = pd.DataFrame({m: oi(W, m, **kw) for m in Y.columns}); T = {}
        for m in mk:
            d = pd.DataFrame(dict(x=X[m], y=Y[m], a=P["w1"][m], b=P["m1"][m], c=P["m3"][m], d=P["m12"][m], v=np.log(V[m])))["2001-01-01":].dropna()
            if len(d) < 100: continue
            Z = np.c_[np.ones(len(d)), np.column_stack([rk(d[k]) for k in "abcdv"])]; res = lambda q: q - Z @ np.linalg.lstsq(Z, q, rcond=None)[0]; p, q = res(rk(d.x)), res(rk(d.y)); T[m] = pd.Series(p / p.std() * q / q.std(), d.index)
        T = pd.DataFrame(T); s, n = T.sum(axis=1), T.notna().sum(axis=1); s, n = s[n > 0].values, n[n > 0].values; L = 13; g = np.random.default_rng(101); i = g.integers(0, len(s) - L + 1, (B, len(s) // L)); cs, cn = np.r_[0, s.cumsum()], np.r_[0, n.cumsum()]; r = (cs[i + L] - cs[i]).sum(1) / (cn[i + L] - cn[i]).sum(1); w = s.sum() / n.sum(); yr = T.index.year; Q = {t: T[yr == t].sum().sum() for t in set(yr)}; b = max(Q, key=Q.get); k = yr != b; return dict(link=w, se=r.std(), p=float((r - r.mean() >= w).mean()), halves=[T.iloc[:len(T) // 2].stack().mean(), T.iloc[len(T) // 2:].stack().mean()], without_best_year=[int(b), T[k].stack().mean()], markets_right=int((T.mean() > 0).sum()), markets=T.shape[1], by_market=T.mean().to_dict()), X
    O, X = go({}); O["neighbours"] = {n: go(k, 300)[0]["link"] for n, k in {"open interest": dict(part=0), "traders": dict(part=1), "concentration": dict(part=2), "26 weeks": dict(wk=26), "one week late": dict(extra=7)}.items()}
    base_ = S.scores("trend votes", P, Y); keep = [c != "GCF" for c in Y.columns]; Yk, Vk = Y.loc[:, keep], V.loc[:, keep]; o = X.loc[:, keep].fillna(0).values; bb = S.book(base_[:, keep], Yk, Vk, "2001-06-01", "2025-06-30")[0]; al_ = S.book(o, Yk, Vk, "2001-06-01", "2025-06-30")[0]; u = np.abs(base_[:, keep]).mean() / np.abs(o[o != 0]).mean(); mix = S.book(base_[:, keep] + .5 * u * o, Yk, Vk, "2001-06-01", "2025-06-30")[0]; t = test(scaled(bb, mix), 52); O["money"] = dict(trend_sharpe=sh(bb, 52), alone_sharpe=sh(al_, 52), mixed_sharpe=sh(mix, 52), gain_points=[5200 * t["mean"], 5200 * t["se"], t["p"]]); print(json.dumps(O, default=lambda v: round(float(v), 3))); out("oi20", O)
def accuracy():
    """Bets of one unit on direction, errors spread evenly over the days; cost counted on the changes that such a caller makes."""
    O = {}; need = (1.645 + .842) ** 2
    for a, s, per, cost, Hs in (("btc", "2015-07-20", 365, .001, (1, 5, 30)), ("gold", "2004-11-18", 252, .0005, (1, 5, 21))):
        l = base(a)[0][s:"2025-06-30"]
        for H in Hs:
            r = (np.exp(l.shift(-H) - l) - 1).dropna(); up = (r > 0).mean()
            for q in (.52, .55, .6, .65):
                m = (2 * q - 1) * r.abs().mean(); call_up = q * up + (1 - q) * (1 - up); flip = 2 * call_up * (1 - call_up); c = flip * 2 * cost; sd = (r.pow(2).mean() - m ** 2) ** .5; n = per / H; gs, ns = m / sd * n ** .5, (m - c) / sd * n ** .5; O[f"{a} {H}d {q:.0%}"] = [gs, ns, need / ns ** 2 if ns > 0 else None]; print(a, H, q, f"Sharpe {gs:.2f} after costs {ns:.2f} years to prove {need / ns ** 2:.1f}" if ns > 0 else f"Sharpe {gs:.2f} after costs {ns:.2f} never")
    out("accuracy", O)
if __name__ == "__main__": os.makedirs(f"{HERE}/out", exist_ok=True); globals()[sys.argv[1]]()
