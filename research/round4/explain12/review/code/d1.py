"""why 12 goes in and 11.6 comes out; and the step list one at a time"""
import sys,os; sys.dont_write_bytecode=True; R4='/home/user/mint/research/round4/'; sys.path.insert(0,R4+'final/code'); os.chdir(R4+'final/code')
from sim import *
M=world(); S=shapes(M,allin(M)); 
W1=np.array([vec({'O':1})])
def t(nm,B=6000,N=2008,**k):
    G=[];
    for c in range(0,B,500):
        X,ir=draw(S,np.random.default_rng([7,c]),500,N,**k); r=X[0]+ir; G.append(np.log1p(r.astype('f8')).mean(1)*365)
    g=np.concatenate(G); print(f'{nm:42s} mean of paths {100*np.expm1(g.mean()):.2f}  median {100*np.expm1(np.median(g)):.2f}  mean of yearly growth {100*np.expm1(g).mean():.2f} se {100*g.std()/B**.5:.2f}'); return g
t('belief 12 (4.7), 5.5y'); t('certain 12, 5.5y',sd=0.); t('certain 12, 5.5y, 24000',sd=0.,B=24000)
for i in(0,1):
    x=S.X[i]; r=x.e[0]+x.ir; print(i,'record window: arith %.2f  var/2 %.2f  E log %.2f; approx error (arith-var/2-Elog) %.3f'%(36500*r.mean(),50*365*x.e[0].var(),36500*np.log1p(r).mean(),36500*(r.mean()-x.e[0].var()/2-np.log1p(r).mean())))
    q=x.q[0]/x.q[0].mean(); a=(np.log1p(.12)+x.e[0].var()*365/2)/365-x.ir.mean(); y=x.e[0]-x.e[0].mean()*q+a*q; z=y+x.ir; print('   recentred at 12: exact growth %.2f; var ratio %.3f; cov(size,recentred shift) effect'%(100*np.expm1(365*np.log1p(z).mean()),y.var()/x.e[0].var()))
