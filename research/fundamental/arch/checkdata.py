from lib import *
P = panel()
for k in P:
    print(k, len(P[k]))
    if k != 'coins':
        for m, r in P[k].items(): print('  ', m, str(r.index[0])[:10], len(r), 'vol', round(r.std() * 252 ** .5, 3), 'mean', round(r.mean() * 252, 3), 'min', round(r.min(), 3), 'max', round(r.max(), 3))
x = P['coins']; print(sorted(x)[:400:7], max(r.max() for r in x.values()))
