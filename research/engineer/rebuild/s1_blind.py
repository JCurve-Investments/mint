"""Blind table. Run once before opening any code of the earlier teams; writes out/blind.json and its hash."""
import json, sys, hashlib; sys.path.insert(0, '/home/user/mint/research/engineer/rebuild')
from ledger import *
W = world(); out = {}
for c in CAND:
    for real in (False, True):
        S = simulate(W, c, real=real); m = measure(W, S); m.update(since2015=measure(W, S, '2015-10-01')['ret'], fall2015=measure(W, S, '2015-10-01')['fall'])
        ia = S['i0']; resid = np.abs(S['E'][ia:] - 1 - S['inc'][ia:].sum(1)) / S['E'][ia:]
        w = S['flag'][ia:]; m.update(resid=resid.max(), bills_negative_hours=int(w[:, 0].sum()), closed_hours=int(w[:, 1].sum()),
                                    bills_low=100 * (S['pl'][ia:, 0] / S['E'][ia:])[W['t'][ia:] >= pd.Timestamp('2020')].min())
        out[f'{c}{" real" if real else ""}'] = m
d, pl, inc, x = run_core(W); E = pl.sum(1); a, b = d.get_loc(pd.Timestamp('2019-12-31')), d.get_loc(pd.Timestamp('2025-06-26'))
# inside the day: hour of the New York day, Bitcoin low, gold low, crash mark
t = W['t']; at = ((d + pd.Timedelta('16h')).tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)); ix = t.get_indexer(at)
gl = (W['glow'] / W['gold'].shift(1)).clip(upper=1).reindex(d).fillna(1).values
pk = 0; worst = 0
for i in range(a, b + 1):
    pk = max(pk, E[i])
    if i == b: break
    lo = W['L'][ix[i] + 1:ix[i + 1] + 1].min() / x['p16'][i] - 1
    worst = max(worst, 1 - (E[i] + pl[i, 3] * min(lo, 0) + pl[i, 4] * (gl[i + 1] - 1) + pl[i, 5] / .1 * W['mark'][i + 1]) / pk)
out['3'] = dict(ret=100 * ((E[b] / E[a]) ** (365.25 / (b - a)) - 1), fall=fall(E[a:b + 1]), inside=100 * worst, resid=float(np.abs(E[74:] - 1 - inc[74:].sum(1)).max()), bills_low=100 * (pl[a:, 0] / E[a:]).min())
for k in sorted(out): print(k, {q: (round(v, 3) if abs(v) > 1e-6 else v) for q, v in out[k].items()})
if '--save' in sys.argv:
    p = R + 'engineer/rebuild/out/blind.json'; json.dump(out, open(p, 'w'), indent=1)
    s = ''.join(f"{hashlib.sha256(open(f,'rb').read()).hexdigest()}  {f}\n" for f in [p, R + 'engineer/rebuild/ledger.py', R + 'engineer/rebuild/PLAN.md', R + 'engineer/rebuild/s1_blind.py'])
    open(R + 'engineer/rebuild/out/blind_sha256.txt', 'w').write(s); print(s)
