"""Is the crash rest honest? It stops the crash dollars from the day after a loss; positions still open overnight then vanish from the book without their later loss or gain. Variant: rest starts one day later. Also orders 6 h late in the own rebuild."""
import sys; sys.path.insert(0,'/home/user/mint/research/fusion'); sys.path.insert(0,'/home/user/exam3')
from fbank import *; import rules4,exam3
from a_exam import ip
def rest2(kd,days,lim=-.01,size=.10):
    cr=np.full(len(kd),size)
    for d in np.flatnonzero(kd<lim): cr[d+2:d+1+int(days)]=0.
    return cr
old=rules4.crashrest; K=(.25,.4,.55,.7,.85,1.); O=[]; nx=[]; frozen=[]
for w in exam3.WORLDS:
    for h in range(90,150):
        M,x=exam3.make(w,h); j=np.flatnonzero(M.kd[S0:-6]<-.01)+S0
        for i in j: nx.append((w,M.kd[i],M.kd[i+1],M.kd[i+2:i+6].sum()))
        c={}; o=dict(world=w,h=h)
        for q,s in {f'X1k{int(100*k)}':dict(k=k) for k in K}.items(): r=account(M,x,s,c)[0][S0:]; o[q]=(cagr(r),fall(r))
        o['T']=(cagr(M.ir[S0:]),0.); b=dict(looks=L5,NS=1.); r=account(M,x,b,c)[0][S0:]; o['norest']=(cagr(r),fall(r))
        for n,fn in(('rest',old),('rest from day 2',rest2)): rules4.crashrest=fn; c.pop(('acc',)+tuple(sorted((a,str(v)) for a,v in dict(b,rest=5).items())),None); r=account(M,x,dict(b,rest=5),c)[0][S0:]; o[n]=(cagr(r),fall(r))
        rules4.crashrest=old; O.append(o)
D=pd.DataFrame(O); nm=['T']+[f'X1k{int(100*k)}' for k in K]; V={}
for w,g in D.groupby('world'):
    R=np.array([np.mean([q[0] for q in g[n]]) for n in nm]); F=np.array([np.median([q[1] for q in g[n]]) for n in nm]); V[w]={n:np.mean([q[0] for q in g[n]])-ip(np.median([q[1] for q in g[n]]),F,R) for n in('norest','rest','rest from day 2')}
V=pd.DataFrame(V).T; s=V[V.index.str[0]!='o']; print(s.mean().round(3).to_dict(),(s.std(ddof=1)/26**.5).round(3).to_dict()); print(V[(V['rest']-V['norest']).abs()>.15].round(2).to_string())
N=pd.DataFrame(nx,columns='w d0 d1 d2_5'.split()); print('days with a crash-dollar loss over 1%:',len(N),'mean result that day, next day, days 2 to 5 (share of crash dollars)',N[['d0','d1','d2_5']].mean().round(4).to_dict(),'next day loses',(N.d1<0).mean().round(2))
