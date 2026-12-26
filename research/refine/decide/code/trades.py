from com import *
M = real(); mint(M); BK = M.books; wg = gold_hold(M); p = pd.Series(M.p6[:-1], M.t6[:-1]); v = btc_vol(M); sb = np.nan_to_num(v, nan=.04); L200 = pd.Series(M.p6[:-1]).rolling(800, min_periods=1).mean().values; q = pd.Series(v).expanding(400).rank(pct=True).values; T = []
eq = account(M, mint(M)); 
for h in range(4):
    w = BK[h]; tr = np.abs(np.diff(w, prepend=0.)); g = w * M.r6 - tr * (.0008 + .02 * sb)
    for a, b in spells(w > 0):
        if M.t6[a] < pd.Timestamp(START): continue
        e = min(b, len(w) - 1); px = M.p6[a:e + 1]; run = np.cumsum(w[a:b] * M.r6[a:b]); T.append(dict(half="btc", book=h, start=M.t6[a], end=M.t6[e], days=(b - a) / 4, pts=100 * .125 * (g[a:b].sum() - (tr[b] * (.0008 + .02 * sb[b]) if b < len(w) else 0)), move=px[-1] / px[0] - 1, best=100 * .125 * max(run.max(), 0), giveback=100 * .125 * (max(run.max(), 0) - run[-1]), above200=bool(M.p6[a] > L200[a]), volrank=q[a], sd=v[a], peakmove=np.log(px.max() / px[0]), giveprice=np.log(px.max() / px[-1])))
rg = np.r_[0., M.pg[1:] / M.pg[:-1] - 1]; pw = np.r_[0., wg[:-1]]; sg = np.nan_to_num(gold_vol(M), nan=.01); tg = np.abs(np.diff(wg, prepend=0.)); G2 = pd.concat([gold_long().px[lambda s: s.index < M.days[0]], pd.Series(M.pg, M.days)]).rolling(200).mean().reindex(M.days).values; qg = pd.Series(sg).expanding(100).rank(pct=True).values
for a, b in spells(wg > 0):
    if M.days[min(b, M.n - 1)] < pd.Timestamp(START): continue
    e = min(b, M.n - 1); run = np.cumsum((pw * rg)[a + 1:e + 1]); run = run if len(run) else np.zeros(1); T.append(dict(half="gold", book=0, start=M.days[a], end=M.days[e], days=e - a, pts=50 * (run[-1] - (tg * (.0032 + .02 * sg))[a:e + 1].sum()), move=M.pg[e] / M.pg[a] - 1, best=50 * max(run.max(), 0), giveback=50 * (max(run.max(), 0) - run[-1]), above200=bool(M.pg[a] > G2[a]), volrank=qg[a], sd=sg[a], peakmove=np.log(M.pg[a:e + 1].max() / M.pg[a]), giveprice=np.log(M.pg[a:e + 1].max() / M.pg[e])))
T = pd.DataFrame(T); T.to_csv(f"{OUT}/trades.csv", index=False); O = {}
def summ(t, yrs, div=1):
    w = t[t.pts > 0]; l = t[t.pts <= 0]; s = t.pts.sort_values(ascending=False); big = t[t.best > t.best.median()]
    return dict(trades_a_year=len(t) / div / yrs, win_rate=len(w) / len(t), avg_days=t.days.mean(), days_win=w.days.mean(), days_loss=l.days.mean(), win_over_loss=float(w.pts.mean() / -l.pts.mean()), pts_a_year=t.pts.sum() / yrs, giveback_share=float(w.giveback.sum() / w.best.sum()), giveback_all=float(t.giveback.sum() / t.best.sum()), share_top={k: float(s.iloc[:k * div].sum() / s.sum()) for k in (1, 3, 5, 10)}, pts_a_year_without_top={k: float(s.iloc[k * div:].sum() / yrs) for k in (1, 3, 5, 10)})
for w, (a, b) in W.items():
    yrs = (pd.Timestamp(b) - pd.Timestamp(a)).days / 365.25; t = T[T.start >= a]
    for hf, div in (("btc", 4), ("gold", 1)):
        x = t[t.half == hf]; o = summ(x, yrs, div); f = lambda key: {str(k): dict(n=len(g) / div, pts_a_year=g.pts.sum() / yrs, win=float((g.pts > 0).mean())) for k, g in x.groupby(key, observed=True)}
        o["by_length"] = f(pd.cut(x.days, [0, 3, 10, 30, 60, 1000])); o["by_year"] = {str(y): float(g.pts.sum()) for y, g in x.groupby(x.end.dt.year)}; o["by_200day"] = f("above200"); o["by_vol"] = f(pd.cut(x.volrank, [0, 1 / 3, 2 / 3, 1.])); O[f"{hf} {w}"] = o; print(hf, w, json.dumps(clean(o)))
save("trades", O)
