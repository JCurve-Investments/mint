"""Frozen scoring of design 1. usage: score1.py dev|open. Frozen cell FU,FF. Opens 2017 to 21 March 2025 once."""
import sys,pickle; from lib import *
FU,FF='oil','F3'; A,Z=('2017-01-01','2025-03-21') if sys.argv[1]=='open' else ('2009-01-01','2016-12-31')
X={m:hd.load(m)[:Z+' 23:59'] for m in M}; TT={m:trades(x,m,Z) for m,x in X.items()}; TT={m:T[T.index>=A] for m,T in TT.items()}; pickle.dump(TT,open(f'/tmp/rev_inc_{sys.argv[1]}.pkl','wb'))
for u,g in U.items():
    for f in('F1','F2','F3'):
        s0,t0=st(book(TT,f,g,0)); s1,t1=st(book(TT,f,g)); s2,t2=st(book(TT,f,g,2)); a,b,n=bp(TT,f,g); print('FROZEN' if (u,f)==(FU,FF) else '      ',f'{u:9}{f} gross bp {a:+.2f} ({b:.2f}) n {n} | Sharpe gross {s0:+.2f} (t {t0:+.1f}) net {s1:+.2f} (t {t1:+.1f}) twice {s2:+.2f} (t {t2:+.1f})')
b=book(TT,FF,U[FU]); print('years net, in units of one 60-day half-hour swing:',b.groupby(b.index.year).sum().round(1).to_dict())
for a,z in((A,'2018-12-31'),('2019-01-01',Z)):
    if len(b[a:z])>100: print(a,z,'net Sharpe,t',np.round(st(b[a:z]),2),'gross bp',np.round(bp(TT,FF,U[FU],a,z),2))
# placebo clocks, gross bp, frozen form
R={}
for k in range(1,48):
    P={}
    for m in TT:
        if M[m][0] not in U[FU]: continue
        g,tz,h,mi,c=M[m]; t=(h*60+mi+30*k)%1440; T=trades(X[m],m,Z,(g,tz,t//60,t%60,c)); T=T[T.index>=A]
        if len(T)>.6*len(TT[m]): P[m]=T
    if P: R[30*k]=(*bp(P,FF,U[FU])[:2],st(book(P,FF,U[FU],0))[0])
R=pd.DataFrame(R,index=['bp','err','sharpe_gross']).T; r=bp(TT,FF,U[FU])[0]; s=st(book(TT,FF,U[FU],0))[0]; print(f'placebo clocks {len(R)}: own bp {r:.2f} ranks {1+(R.bp>r).sum()}, own gross Sharpe {s:.2f} ranks {1+(R.sharpe_gross>s).sum()}; placebo mean {R.bp.mean():.2f}; top:',R.sort_values('bp').tail(4).round(2).to_dict('index'))
