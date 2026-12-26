"""CORE's fall inside the day, and the catastrophe rows on the published start days and ruler."""
import sys; sys.path.insert(0, '/home/user/mint/research/engineer/rebuild')
from s4_trace import *
def core_inside(mark, glow):
    d, pl, inc, x = run_core(W); E = pl.sum(1); a, b = d.get_loc(pd.Timestamp('2019-12-31')), d.get_loc(pd.Timestamp('2025-06-26')); ix = W['t'].get_indexer((d + pd.Timedelta('16h')).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)); pk = o = 0
    for i in range(a, b):
        pk = max(pk, E[i]); lo = min(W['L'][ix[i] + 1:ix[i + 1] + 1].min() / x['p16'][i] - 1, 0)
        o = max(o, 1 - (E[i] + pl[i, 3] * lo + pl[i, 4] * (glow[i + 1] - 1) + pl[i, 5] / .1 * mark[i + 1]) / pk)
    return 100 * o
y = pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet', columns=['date', 'm', 'l', 'c']); y = y[y.m == 'GC=F'].set_index('date'); y = y[y.index < CUT]; gl = (y.l / y.c.shift(1) - 1).clip(-.12, 0)
g1 = (W['glow'] / W['gold'].shift(1)).clip(upper=1).reindex(W['days'][:-1]).fillna(1).values
mk = W['mark'].copy(); mk[(W['crash'] != 0) & (mk == 0)] = mk.min()
print('CORE inside: blind %.2f, unmarked crash days at the worst mark %.2f, future low %.2f, both %.2f' % tuple(core_inside(*z) for z in ((W['mark'], g1), (mk, g1), (W['mark'], 1 + gl.reindex(W['days'][:-1]).fillna(0).values), (mk, 1 + gl.reindex(W['days'][:-1]).fillna(0).values))))
days = W['days']; st = pd.date_range('2020-01-15', '2024-06-20', freq='33D'); print(len(st), 'start days')
ROWS = {'Bitcoin -50% in an hour': (.5, 1., 0., 0), 'the same with gold -15%': (.5, .85, 0., 0), 'the same with the crash book full and halved': (.5, .85, .5, 0), 'the same and one exchange fails': (.5, .85, .5, 1)}
pub = pd.read_csv(R + 'round4/final/out/scenarios.csv').set_index(['scenario', 'id']); out = []
V24 = variant(("f = min(F, -z); e = -z - f", "e = min(-z, max(X - exch * hE, 0.)); f = min(-z - e, F); e = -z - f"), ("(redo and t > hit)", "(redo and t >= hit + 24)"), ("w[t] != w[t - 1] or redo or", "(w[t] != w[t - 1] and not redo) or (redo and t >= hit + 24) or"), ("not (single == 1 and redo and t == hit)", "not (redo and t < hit + 24)"))
for c in (1, 2, 3, 4, 5, 6):
    B = simulate(W, c) if c != 3 else None
    for nm, (f_, gf, ck, fail) in ROWS.items():
        r = []; ok = []
        for s in st:
            ok.append(W['gold'].index.isin([s, s + pd.Timedelta('1D')]).any()); i = days.get_loc(s) * 24; P = W['P'].copy(); P[i + 1:] *= f_; g = W['gold'].copy(); g[g.index >= s] *= gf
            if c == 3:
                j = days.get_loc(s) - 1; _, p0, _, _ = run_core(W); _, p1, _, _ = run_core(W, P=P, gold=g, hit_day=j + 1, cut_k=ck, fail=fail); e, b = p1.sum(1), p0.sum(1)
                r.append((100 * (e[j + 2] / e[j] - 1), 100 * (e[j + 2] / e[j] * b[j] / b[j + 2] - 1), 0))
            else:
                k = dict(P=P, gold=g, hit=i + 1 if ck or fail else -1, cut_k=ck, fail=fail, i1=i + 48); e = simulate(W, c, **k)['E']; b = B['E']; x = 100 * (e[i + 48] / e[i] - 1); y = 100 * (e[i + 48] / e[i] * b[i] / b[i + 48] - 1)
                z = y
                if fail and c != 1: q = V24.simulate(W, c, **k)['E']; q0 = V24.simulate(W, c)['E'] if s == st[0] else q0; z = 100 * (q[i + 48] / q[i] * q0[i] / q0[i + 48] - 1)
                r.append((x, y, z))
        r = -np.array(r); p = pub.loc[(nm, str(c))]
        out.append(dict(session_starts=sum(ok), session_mean=r[np.array(ok), 1].mean(), candidate=c, row=nm, theirs_mean=-p.first_two_days_mean, theirs_worst=-p.first_two_days_worst, mine_mean=r[:, 1].mean(), mine_worst=r[:, 1].max(), own_loss_mean=r[:, 0].mean(), own_loss_worst=r[:, 0].max(), as_coded_mean=r[:, 2].mean() if fail and c not in (1, 3) else np.nan, as_coded_worst=r[:, 2].max() if fail and c not in (1, 3) else np.nan))
T = pd.DataFrame(out); print(T.round(2).to_string()); T.round(3).to_csv(R + 'engineer/rebuild/out/shocks_traced.csv', index=False)
