"""What the corrected brake (EVENT) does, book by book. Blind."""
import sys, hashlib; sys.path.insert(0, '/home/user/mint/research/engineer/rebuild')
from ledger import *
W = world(); days = W['days']; P = W['P']; pd.set_option('display.width', 220)
def frames(use200, ev):
    _, _, raw = btc_books(P, use200, ev); o = {}
    for h, x in raw.items(): o[f'BTC {h:02d}'] = pd.DataFrame(dict(p=x['p'], size=x['size'], wish=x['wish'], brake=x['brake'], half=x['half'], sig=x['sig'], vol=x['vol']), index=pd.to_datetime(W['t'][h::24]))
    g = gold_book(W['gold'], ev); g['half'] = 0.; o['gold'] = g[g.index >= '2015-07-20']; return o
def run(use200):
    A, B = frames(use200, False), frames(use200, True); sw = []; ep = []; lock = []
    for k in A:
        wt = .125 if k != 'gold' else .5
        for nm, X in (('original', A[k]), ('EVENT', B[k])):
            X = X[X.index >= '2015-10-01']; s = X['size'].values; b = X.brake.values; w = X.wish.values; late = k == 'gold'
            for i in np.flatnonzero(np.diff(b) != 0) + 1:
                aft = s[min(i + 1, len(s) - 1)] if late else s[i]
                bef = s[i] if late else s[i - 1]
                sw.append(dict(book=k, version=nm, day=X.index[i], switch='on' if b[i] else 'off', signal=int(X.sig.values[i]), before=bef, after=aft, wish=w[i], h200=int(X.half.values[i])))
            out = (X.sig.values > 0) & (s == 0) & (w > 0)
            if late: out &= np.r_[False, out[:-1]]
            for y, m in (('2015-10', X.index >= '2015-10-01'), ('2020', (X.index >= '2020-01-01') & (X.index < '2025-06-27'))):
                n = (m & (X.sig.values > 0)).sum(); lock.append(dict(book=k, version=nm, since=y, up_days=int(n), shut_out=int((out & m).sum()), over_wish_days=int((m & (s > w + 1e-9) & (s - w > .1) & (X.brake.values > 0)).sum())))
        a, b = A[k], B[k]; i0 = '2015-10-01'
        r = a.p.pct_change().values; c = .0005 if k == 'gold' else None
        def pnl(X):
            s = X['size'].values; hold = np.r_[0, s[:-1]]; cost = np.abs(np.diff(np.r_[0, s])) * (.0005 if k == 'gold' else .0008 + .02 * np.nan_to_num(X.vol.values))
            return wt * (hold * np.nan_to_num(r) - cost)
        if k == 'gold': # index uses the size held BEFORE the fill at that close
            pass
        df = pd.Series(pnl(b) - pnl(a), a.index); ne = (a['size'] != b['size']).values; act = ne | np.r_[False, ne[:-1]]
        sidx = np.flatnonzero(act & ~np.r_[False, act[:-1]])
        for s0 in sidx:
            e = s0
            while e + 1 < len(act) and act[e + 1]: e += 1
            q = s0 - 1 if k == 'gold' else s0
            bk = B[k].iloc[q]; pr = B[k].iloc[q - 1]
            why = 'entry' if B[k]['size'].iloc[s0 - 1] == 0 else ('brake on' if bk.brake > pr.brake else 'brake off' if bk.brake < pr.brake else 'other')
            if why == 'entry' and a['size'].iloc[s0] > 0: why = 'entry size'
            ep.append(dict(book=k, start=a.index[s0], end=a.index[e], why=why, size_old=a['size'].iloc[s0], size_new=b['size'].iloc[s0], points=100 * df.iloc[s0:e + 1].sum(), p2020=100 * df.iloc[s0:e + 1][lambda z: (z.index >= '2020') & (z.index < '2025-06-27')].sum()))
    return pd.DataFrame(sw), pd.DataFrame(ep), pd.DataFrame(lock)
if __name__ == '__main__':
    for u in (True, False):
        sw, ep, lk = run(u); tag = 'with 200-day rule' if u else 'MINT, no 200-day rule'
        print('\n=====', tag)
        on = sw[sw.switch == 'on'].copy(); on['held'] = on.before > 0; on['halved'] = on.held & (on.after <= .62 * on.before); on['none'] = on.held & (on.after == on.before)
        for y in ('2015', '2020'):
            z = on[on.day >= y + '-01-01'].groupby(['version', 'book'])[['held', 'halved', 'none']].agg(['sum']); z['switches on'] = on[on.day >= y + '-01-01'].groupby(['version', 'book']).size(); print(y, '\n', z.to_string())
        off = sw[(sw.switch == 'off')]; print('off switches', off.groupby(['version', 'book']).size().to_dict())
        print(lk.to_string())
        q = ep[ep.p2020 != 0]; yrs = 2004 / 365.25
        print('sum since 2020, points a year:', q.p2020.sum() / yrs, 'episodes', len(q)); print(q.groupby('why').p2020.agg(['size', 'sum']))
        print(q.sort_values('p2020').round(3).to_string())
        if u: sw.round(3).to_csv(R + 'engineer/rebuild/out/brake_switches.csv', index=False); ep.round(4).to_csv(R + 'engineer/rebuild/out/brake_episodes.csv', index=False); lk.to_csv(R + 'engineer/rebuild/out/brake_shutout.csv', index=False)
