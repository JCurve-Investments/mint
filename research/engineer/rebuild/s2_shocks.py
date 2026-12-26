"""Catastrophe rows, blind: the whole rule set re-run on a changed world from every start day."""
import sys, json, hashlib; sys.path.insert(0, '/home/user/mint/research/engineer/rebuild')
from ledger import *
W = world(); one = pd.Timedelta('1D'); days = W['days']
st50 = pd.DatetimeIndex(pd.to_datetime(np.linspace(pd.Timestamp('2020-01-15').value, pd.Timestamp('2024-06-28').value, 50))).normalize()
ROWS = {'Bitcoin -50%': (.5, 1., 0., 0), '+ gold -15%': (.5, .85, 0., 0), '+ crash orders full': (.5, .85, .5, 0), '+ one exchange fails': (.5, .85, .5, 1)}
every = pd.date_range('2020-01-15', '2024-06-28', freq='10D')
def path(c, s, f, gf, ck, fail):
    i = days.get_loc(s) * 24; P = W['P'].copy(); P[i + 1:] *= f
    g = W['gold'].copy(); g[g.index >= s] *= gf
    if c == 3:
        d = days[:-1]; j = d.get_loc(s) - 1            # state at 16:00 New York the day before, two days on
        _, pl, _, _ = run_core(W, P=P, gold=g, hit_day=j + 1, cut_k=ck, fail=fail); E = pl.sum(1); return 100 * (E[j + 2] / E[j] - 1), E, j
    S = simulate(W, c, P=P, gold=g, hit=i + 1 if (ck or fail) else -1, cut_k=ck, fail=fail, i1=i + 48 if FAST else None); E = S['E']
    global SHUT; SHUT += int(S['flag'][i:i + 49, 1].any()); return 100 * (E[i + 48] / E[i] - 1), E, i
FAST = True; SHUT = 0; res = []
for c in (1, 2, 3, 4, 5, 6):
    for nm, a in ROWS.items():
        if c == 3 and a[3] and False: continue
        SHUT = 0; x = np.array([path(c, s, *a)[0] for s in st50]); y = np.array([path(c, s, *a)[0] for s in every])
        res.append(dict(candidate=c, row=nm, mean=-x.mean(), worst=-x.min(), mean_all=-y.mean(), worst_all=-y.min(), short_closed=SHUT))
T = pd.DataFrame(res); print(T.round(1).to_string())
if '--save' in sys.argv:
    p = R + 'engineer/rebuild/out/shocks_blind.csv'; T.round(4).to_csv(p, index=False)
    open(R + 'engineer/rebuild/out/blind_sha256.txt', 'a').write(''.join(f"{hashlib.sha256(open(f,'rb').read()).hexdigest()}  {f}\n" for f in [p, R + 'engineer/rebuild/s2_shocks.py']))
