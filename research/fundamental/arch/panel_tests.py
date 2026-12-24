"""C1-C3 on real markets, neighbours, doubled costs, speeds, clocks, the expected-return model. Run only after controls.py."""
from port import *
M = markets(); O = {}; pr = lambda k, v: (O.__setitem__(k, v), print(k, v, flush=True)); q = lambda f, **k: compare(M, f, **k)
pr('C1', q(F_prop)); pr('C2', q(F_abst)); Us = {u: universe(M, *v) for u, v in UNI.items()}; pr('C3', rank_test(Us))
save('panel_confirmatory', O); O = {}
for c in (1., 1.5, 3.): pr(f'C1 cap {c}', q(lambda z, t: F_prop(z, t, c)))
for bd in (0., .1, .4): pr(f'C1 band {bd}', q(F_prop, band=bd))
pr('C1 costs x2', q(F_prop, cm=2.))
for on in (.25, 1., 1.5): pr(f'C2 threshold {on}', q(lambda z, t: F_abst(z, t, on, on / 2)))
pr('C2 costs x2', q(F_abst, cm=2.))
for n, a in (('top quarter', ('top', .25)), ('top half', ('top', .5)), ('proportional', ('prop',))): pr('C3 ' + n, rank_test(Us, *a))
pr('C3 costs x2', rank_test(Us, cm=2.))
pr('C1 from 2015 only', compare({c: [Mk(c, m.name, pd.Series(m.r, m.ix)['2014-01-01':]) for m in M[c] if (m.ix >= '2014-01-01').sum() > 500] for c in M}, F_prop))
met = [m for m in M['raw'] if m.name in ('SI=F', 'PL=F', 'PA=F', 'HG=F')]; pr('C1 other metals', compare(dict(raw=met), F_prop)); pr('C2 other metals', compare(dict(raw=met), F_abst))
# band: MINT's no-trade zone against none and others, on/off rule
for bd in (0., .1, .5): pr(f'on/off band {bd} v .25', q(F_on, band=bd, band_o=.25))
pr('on/off band 0 v .25, costs x2', q(F_on, band=0., band_o=.25, cm=2.))
# the cap (found on MINT: +.63 with cap 1.0 for .85; .85 and 1.0 over a typical .8 are 1.06 and 1.25 here)
def cap_run(m, k): s_ = m.u; med = pd.Series(m.sd).expanding(100).median().values; m.u = np.minimum(k, med / m.sd); x = m.run(F_on(m.z, m.two)); m.u = s_; return pd.Series(norm(x[0], m.ppy), m.ix[m.start:])
for hi_, lo_ in ((1.25, 1.06), (1.5, 1.06), (2., 1.06)):
    V, E, C = [], [], {}
    for c in M: d = daily([cap_run(m, hi_) - cap_run(m, lo_) for m in M[c]]).dropna(); v, e = boot(d.values, M[c][0].ppy); V.append(v); E.append(e); C[c] = [round(v, 4), round(e, 4)]
    pr(f'cap {hi_} v {lo_}', dict(pool(V, E), classes=C))
# always hold against the signal
M_ = M; M = {k: v for k, v in M.items() if k != 'fx'}; pr('always hold v on/off (no currencies)', q(lambda z, t: np.where(np.isfinite(z), 1., 0.) * (not t) + (t * F_on(z, t) if t else 0))); M = M_
save('panel_neighbours', O); O = {}
CM = [1.]
def sp(m, F):
    x = m.run(F, cm=CM[0])[0]; return pd.Series(norm(x, m.ppy), m.ix[m.start:])
def cmpF(fF, fO=None, cls=None):
    V, E, C = [], [], {}
    for c in cls or M:
        d = daily([sp(m, fF(m)) - sp(m, F_on(m.z, m.two) if fO is None else fO(m)) for m in M[c]]).dropna(); v, e = boot(d.values, M[c][0].ppy); C[c] = [round(v, 3), round(e, 3)]; V.append(v); E.append(e)
    return dict(pool(V, E), classes=C)
SP = lambda m: [z_mom(m.r, L) for L in (10, 30, 90, 180)] if m.cls == 'coins' else [z_gap(m.r, *x) for x in ((25, 100), (50, 200), (100, 400))]
nz = np.nan_to_num
pr('vote of speeds (repeat)', cmpF(lambda m: np.mean([nz(F_on(z, m.two)) for z in SP(m)], 0)))
pr('speeds, proportional', cmpF(lambda m: np.mean([nz(F_prop(z, m.two)) for z in SP(m)], 0)))
def clock(m, k):
    F = nz(F_on(m.z, m.two)); return F[np.arange(len(F)) // k * k]
for k in (2, 5, 10, 20): pr(f'rule looked at every {k} days', cmpF(lambda m: clock(m, k)))
def ev(m):      # size frozen at the entry: act only when the signal flips
    F = nz(F_on(m.z, m.two)); f = np.r_[True, F[1:] != F[:-1]]; i = np.maximum.accumulate(np.where(f, np.arange(len(F)), 0)); return F * nz(m.u)[i] / np.where(m.u > 0, m.u, 1)
pr('event only (size fixed at entry)', cmpF(ev))
save('panel_ensemble_clock', O); O = {}
# expected 20-day return model
def feats(m): z = np.clip(m.z, -3, 3); f5 = np.clip(z_mom(m.r, 5), -3, 3); vr = np.clip(np.log(m.u), -1, .3); return np.column_stack([z, np.abs(z), f5, vr, z * vr])
fz, PRE = {}, {}
for c in M:
    X, Y, T, K = [], [], [], []
    for i, m in enumerate(M[c]):
        cs = np.r_[0, np.cumsum(m.r)]; n = len(m.r); y = np.full(n, np.nan); a = np.arange(n - 21 - m.lag); y[a] = (cs[a + 21 + m.lag] - cs[a + 1 + m.lag]) / (m.sd[a] * 20 ** .5); f = feats(m); f[:m.start] = np.nan; X.append(f); Y.append(np.clip(y, -4, 4)); T.append(m.ix.year.values); K.append(np.full(n, i))
    Xa, Ya, Ta, Ka = np.vstack(X), np.concatenate(Y), np.concatenate(T), np.concatenate(K); ok = np.isfinite(Xa).all(1); use = ok & np.isfinite(Ya) & (np.concatenate([np.arange(len(t)) for t in T]) % 5 == 0); P = np.full(len(Ya), np.nan); yrs = np.unique(Ta); first = yrs[0] + (2 if c == 'coins' else 10)
    dates = np.concatenate([m.ix.values for m in M[c]])
    for yv in yrs[yrs >= first]:
        tr = use & (dates < np.datetime64(f'{yv}-01-01') - np.timedelta64(35, 'D')); xm, xs = Xa[tr].mean(0), Xa[tr].std(0); A_ = (Xa[tr] - xm) / xs; ym = Ya[tr].mean() if c != 'fx' else 0.
        lam = tr.sum() * .5; w = np.linalg.solve(A_.T @ A_ + lam * np.eye(5), A_.T @ (Ya[tr] - ym)); te = ok & (Ta == yv); pt = ym + A_ @ w; P[te] = (ym + (Xa[te] - xm) / xs @ w) / np.sqrt((pt ** 2).mean())
    e = use & np.isfinite(P); ic = np.corrcoef(pd.Series(P[e]).rank(), pd.Series(Ya[e]).rank())[0, 1]; bs = np.array([np.corrcoef(P[e & (Ta == v)], Ya[e & (Ta == v)])[0, 1] for v in yrs if (e & (Ta == v)).sum() > 100]); O[f'model link {c}'] = [round(ic, 4), round(bs.std() / len(bs) ** .5, 4), int(e.sum())]
    i0 = 0
    for m in M[c]: PRE[m.name] = P[i0:i0 + len(m.r)]; i0 += len(m.r)
print(O); f0 = lambda m: np.where(np.isfinite(PRE[m.name]), F_on(m.z, m.two), 0); M = {c: [m for m in M[c] if np.isfinite(PRE[m.name]).sum() > 300] for c in M}
for c in M:
    for m in M[c]: m.start = int(np.argmax(np.isfinite(PRE[m.name])))
pr('expected-return sizing v on/off', cmpF(lambda m: nz(np.clip(PRE[m.name], -2 if m.two else 0, 2)), f0))
pr('expected-return sizing v proportional', cmpF(lambda m: nz(np.clip(PRE[m.name], -2 if m.two else 0, 2)), lambda m: nz(F_prop(m.z, m.two))))
CM[0] = 0.; pr('expected-return sizing v on/off, NO costs', cmpF(lambda m: nz(np.clip(PRE[m.name], -2 if m.two else 0, 2)), f0)); CM[0] = 1.
pr('expected return only as a filter (stay in the trend only if forecast above 0)', cmpF(lambda m: f0(m) * (np.sign(nz(PRE[m.name])) == np.sign(f0(m))), f0))
save('panel_expected_return', O)
