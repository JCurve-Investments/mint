"""MINT itself: parts switched off, other designs, separate engines, honest yearly pick, abstention with a planted clue."""
from mintsim import *; from port import markets, universe, run, UNI
ix = M0.index; B0, G0 = btc_leg(), gold_leg(); BASE = account(B0[0], G0[0]); O = {}
def rec(name, a, x2=None, late=None, keep=None):
    e = b.evaluate(a, x2=x2, late=late); g = b.gain(BASE, a.reindex(ix).fillna(0)); h = a['2020-01-01':'2025-06-26']; g2 = b.gain(BASE['2020-01-01':'2025-06-26'], h)
    O[name] = dict(pp=round(g['gain'], 2), se=round(g['se'], 2), lo=round(g['lo'], 2), hi=round(g['hi'], 2), p=round(g['p'], 3), since2020=[round(g2['gain'], 2), round(g2['se'], 2)], fall=round(e['worst_fall_new'], 1), sharpe=round(e['sharpe_new'], 2), stat2020=stat(h), kept=round(e['kept_best_months'], 0), by_market=e['by_market'], by_year=e['by_year'])
    if x2 is not None: O[name]['x2'] = round(b.gain(X2, x2.reindex(ix).fillna(0))['gain'], 2)
    if late is not None: O[name]['late'] = round(b.gain(LATE, late.reindex(ix).fillna(0))['gain'], 2)
    print(name, {k: v for k, v in O[name].items() if k not in ('by_market', 'by_year')}, flush=True); ALL[name] = a.reindex(ix).fillna(0); return O[name]
ALL = {}; X2 = account(btc_leg(cm=2.)[0], gold_leg(cm=2.)[0]); LATE = account(btc_leg(late=1)[0], gold_leg(late=1)[0])
def design(name, bk={}, gk={}): rec(name, account(btc_leg(**bk)[0], gold_leg(**gk)[0]), account(btc_leg(cm=2., **bk)[0], gold_leg(cm=2., **gk)[0]), account(btc_leg(late=1, **bk)[0], gold_leg(late=1, **gk)[0]))
print('MINT rebuilt', stat(BASE['2020-01-01':'2025-06-26']), stat(BASE)); O['mint_rebuilt'] = dict(since2020=stat(BASE['2020-01-01':'2025-06-26']), all=stat(BASE))
# ---- H: switch parts off
one = lambda p, sd: np.where(np.isfinite(sd), 1., np.nan); cb, cg = (lambda w: float(w[w > 0].mean()))(B0[1][ix]), (lambda w: float(w[w > 0].mean()))(G0[1][ix]); O['average size when on'] = [cb, cg]
design('off: signal (always hold)', dict(sig=one), dict(sig=one)); design('off: signal, Bitcoin only', dict(sig=one)); design('off: signal, gold only', {}, dict(sig=one))
design('off: volatility sizing', dict(const=cb), dict(const=cg)); design('off: no-trade band', dict(band=0.), dict(band=0.)); design('off: brake', dict(brake=False), dict(brake=False)); design('off: cap .85', dict(cap=1.), dict(cap=1.))
design('cap .7', dict(cap=.7), dict(cap=.7)); design('cap 1, Bitcoin only', dict(cap=1.)); design('cap 1, gold only', {}, dict(cap=1.))
S1 = [account(btc_leg(hours=(h,))[0], G0[0]) for h in (0, 6, 12, 18)]; rec('off: four-times split (one hour, average of 4)', sum(S1) / 4); gs = [b.gain(BASE, s)['gain'] for s in S1]; O['off: four-times split (one hour, average of 4)'] = dict(pp=round(np.mean(gs), 2), each=np.round(gs, 2).tolist(), since2020=[round(np.mean([b.gain(BASE['2020':], s['2020':])['gain'] for s in S1]), 2)]); ALL.pop('off: four-times split (one hour, average of 4)'); print(O['off: four-times split (one hour, average of 4)'])
rec('off: funding pair', account(B0[0], G0[0], carry=False)); rec('off: T-bills on idle gold money', account(B0[0], gold_leg(cash=False)[0])); rec('off: gold half (all Bitcoin)', account(B0[0], G0[0], 1.) + .5 * M0.carry); rec('off: Bitcoin half (all gold)', account(B0[0], G0[0], 0.) - .5 * M0.carry)
part = list(ALL)
# ---- B
prop = lambda cap: ((lambda p, sd: np.r_[np.full(30, np.nan), np.clip(np.log(p[30:] / p[:-30]) / (sd[30:] * 30 ** .5), 0, cap)]))
def gz(p, a, c): s = pd.Series(p); A_, B_ = s.rolling(a).mean(), s.rolling(c).mean(); return ((A_ - B_) / B_).values
gprop = lambda cap, sp=((50, 200),), on=False: (lambda p, sd: np.mean([np.nan_to_num((gz(p, *x) > 0) * 1. if on else np.clip(gz(p, *x) / (sd * kgap(*x)), 0, cap)) for x in sp], 0))
def bsp(Ls, cap=2., on=False):
    def f(p, sd):
        o = []
        for L in Ls: z = np.full(len(p), 0.); z[L:] = np.log(p[L:] / p[:-L]) / (np.nan_to_num(sd[L:], nan=1.) * L ** .5); o.append((z > 0) * 1. if on else np.clip(z, 0, cap))
        return np.mean(o, 0)
    return f
G3 = ((25, 100), (50, 200), (100, 400))
design('proportional size (C1 law)', dict(sig=prop(2.)), dict(sig=gprop(2.))); design('proportional, cap 1', dict(sig=prop(1.)), dict(sig=gprop(1.)))
design('vote of speeds (repeat)', dict(sig=bsp((10, 30, 90, 180), on=True)), dict(sig=gprop(1., G3, True))); design('speeds, proportional', dict(sig=bsp((10, 30, 90, 180))), dict(sig=gprop(2., G3))); design('two speeds 30/90', dict(sig=bsp((30, 90), on=True)))
ab = lambda on, off: ((lambda p, sd: F_abst(np.r_[np.full(30, np.nan), np.log(p[30:] / p[:-30]) / (sd[30:] * 30 ** .5)], False, on, off))); ag = lambda on, off: ((lambda p, sd: F_abst(gz(p, 50, 200) / (sd * kgap(50, 200)), False, on, off)))
design('stay out of weak trends (C2 rule)', dict(sig=ab(.5, .25)), dict(sig=ag(.5, .25)))
for k in (2, 5, 10): design(f'rule looked at every {k} days', dict(every=k), dict(every=k))
design('event only (size fixed at entry)', dict(freeze=True), dict(freeze=True))
S = pd.read_parquet(f'{A}/split_schemes.parquet')
for k in S:
    if k != 'fixed': rec('split: ' + k, S[k])
for nm, k in (('monthly', 30), ('quarterly', 91), ('never', 10 ** 6)):
    x = np.column_stack([B0[0].reindex(ix).fillna(0) + M0.carry, G0[0].reindex(ix).fillna(0)]); v = np.array([.5, .5]); o = []
    for t in range(len(x)):
        if t % k == 0: v = np.array([.5, .5]) * v.sum()
        s = v.sum(); v = v * (1 + x[t]); o.append(v.sum() / s - 1)
    rec(f'halves reset {nm}', pd.Series(o, ix))
# ---- A: separate engines
M = markets(); U = universe(M, *UNI['2000-2025']); T = pd.Series(run(U, 'equal'), U['ix']); D = []
for m in M['shares']:
    p = pd.Series(np.exp(np.cumsum(np.log1p(m.r))), m.ix); z = z_mom(m.r, 5); dip = pd.Series(np.nan_to_num(z) < -1.5, m.ix) & (p > p.rolling(200).mean()); w = (dip.rolling(5).max().fillna(0) * m.u).shift(2).fillna(0); D.append((w * m.r - w.diff().abs().fillna(0) * m.cost).rename(m.name))
D = daily(D)['2010':]; T = T['2010':]
for nm, s in (('multi-market trend', T), ('index dips (near O4)', D)): a, cap = b.add_stream(s); O['stream ' + nm] = dict(sharpe=round(b.sharpe(s['2015-07-21':], 252), 2), sharpe2010=round(b.sharpe(s, 252), 2), link_with_mint=round(np.corrcoef(s.reindex(ix).fillna(0), BASE)[0, 1], 3), capital=round(cap, 3)); rec(f'engine added at 20% of risk: {nm}', a.reindex(ix).fillna(BASE)); print(O['stream ' + nm])
def budgets(L):
    X = pd.concat(L, axis=1).reindex(ix).fillna(0); v = X.rolling(250, min_periods=60).std().shift(2); W = (BASE.std() / len(L) ** .5 / v).clip(upper=4.).where(v.notna(), 0).iloc[np.arange(len(X)) // 30 * 30].set_axis(X.index).fillna(0); r = (W * X).sum(axis=1) + .5 * M0.carry - (W.diff().abs() * .001).sum(axis=1); return r['2015-10-15':].reindex(ix).fillna(BASE)
gx = G0[0]; rec('engines at equal risk: Bitcoin, gold', budgets([B0[0], gx])); rec('engines at equal risk: + multi-market trend', budgets([B0[0], gx, T])); rec('engines at equal risk: + trend + dips', budgets([B0[0], gx, T, D]))
# ---- honest yearly pick: earlier years only
C = pd.DataFrame({k: v for k, v in ALL.items() if k not in part or 'Bitcoin half' not in k}); C['MINT'] = BASE; ch = BASE.copy(); picks = {}
for y in range(2018, 2026): q = C[:f'{y - 1}-12-31']; k = (q.mean() / q.std()).idxmax(); picks[y] = k; ch[str(y)] = C[k][str(y)] * (BASE[:f'{y - 1}'].std() / q[k].std())
g = b.gain(BASE['2018':], ch['2018':]); O['honest yearly pick'] = dict(pp=round(g['gain'], 2), se=round(g['se'], 2), p=round(g['p'], 3), picks=picks, designs=C.shape[1]); print(O['honest yearly pick'])
hs = {k: b.gain(BASE['2018':], C[k]['2018':])['gain'] for k in C}; k = max(hs, key=hs.get); O['best in hindsight 2018 on'] = [k, round(hs[k], 2)]; print(k, hs[k]); C.to_parquet(f'{A}/mint_designs.parquet')
# ---- G: abstention with a planted clue on MINT's own Bitcoin trades
w = B0[1].reindex(ix).fillna(0).values; r = B0[0].reindex(ix).fillna(0).values; on = w > 1e-9; st_ = np.where(on & ~np.r_[False, on[:-1]])[0]; idn = np.cumsum(np.r_[False, on[1:] & ~on[:-1]]) if False else np.where(on, np.cumsum(on & ~np.r_[False, on[:-1]]) - 1, -1); n = len(st_); res = np.array([r[idn == i].sum() for i in range(n)]); zz = st.norm.ppf((st.rankdata(res) - .5) / n); g = np.random.default_rng(11); TT = {}; base = BASE.values
for rho in (0., .05, .1, .2, .3, .5):
    for q in (.1, .3, .5):
        G = []
        for _ in range(300):
            s = rho * zz + (1 - rho ** 2) ** .5 * g.standard_normal(n); skip = s < np.quantile(s, q); y = base - .5 * np.where(on, skip[idn] * r, 0); G.append(36500 * (y.mean() / y.std() * base.std() - base.mean()))
        TT[f'clue {rho} skip {q}'] = [round(np.mean(G), 2), round(np.std(G), 2), round(np.mean(np.array(G) > 0), 2)]
O['abstention on MINT trades'] = dict(trades=n, table=TT); print(n, TT); save('mint', O)
