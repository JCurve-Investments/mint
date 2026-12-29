import sys; sys.path.insert(0,'/home/user/mint/research/fusion')
from past4 import *; import rules4,itertools
from c_blocks import blocks
OFFB=9.
print('--- brake on the past, X1 less X1 without brake at equal swing / equal fall, by hour')
F={'X1':{},'X1nob':dict(brake=9.),'X0':dict(G=0.),'X0nob':dict(G=0.,brake=9.),'D2':CYC3['D2'],'D2nob':dict(CYC3['D2'],brake=9.),'D1':CYC3['D1'],'noma':dict(ma=0.),'D1f':dict(CYC3['D1'],home=0.)}
R=[];Hd=[]; ir=REAL.ir
for s in range(6): M=world(s); c={}; q={k:account(M,X,v,c) for k,v in F.items()}; R.append({k:v[0] for k,v in q.items()}); Hd.append({k:v[2]['hold'] for k,v in q.items()})
def e(x,y,on,ix=None):
    x,y,c=x[on],y[on],ir[on]; z=eq(x,y,c)[0]; return cagr(x)-cagr(z) if ix is None else cagr(x[ix])-cagr(z[ix])
for a in('2015-10-01','2020-01-01'):
    on=win(a); ix=blocks(on.sum(),800,91,3)
    for k,b in(('X1','X1nob'),('X0','X0nob'),('D2','D2nob')):
        v=[e(r[k],r[b],on) for r in R]; B=np.mean([e(r[k],r[b],on,ix) for r in R],0); f=[cagr(r[k][on])-same_fall(r[b][on],ir[on],fall(r[k][on])) for r in R]; yr=RD.year.values
        print(a[:4],k,'brake effect at equal swing',round(np.mean(v),2),np.round(v,1),'block se',round(B.std(),2),'share>=0',(B>=0).mean().round(2),'| at equal fall',round(np.mean(f),2),np.round(f,1),'| leave a year out',{int(y):round(float(np.mean([e(r[k],r[b],on&(yr!=y)) for r in R])),2) for y in np.unique(yr[on])})
    d=np.abs(Hd[0]['X1']-Hd[0]['X1nob'])*on; g=np.diff(np.r_[0,(d>.02).astype(int),0]); sp=[(str(RD[i])[:10],int(j-i)) for i,j in zip(np.flatnonzero(g==1),np.flatnonzero(g==-1))]; print('  days the brake changes the Bitcoin holding',int((d>.02).sum()),'spells',len(sp),sp[:20])
print('--- factorial read again'); import pickle,glob; import fact
O=[o for f in glob.glob('/tmp/fu/fact_*.pkl') for o in pickle.load(open(f,'rb'))]; W={}
for w,h,q in O: W.setdefault(w,[]).append(q)
print('histories a world',len(next(iter(W.values()))),'worlds',len(W)); al=fact.ALL; full=len(al)-1; J={k:al.index(tuple(0 if g==k else 1 for g in range(7))) for k in range(7)}
Z={w:np.mean(q,0)[:,2] for w,q in W.items()}; st=[w for w in Z if w[0]!='o']
for k in range(7): d=np.array([Z[w][full]-Z[w][J[k]] for w in st]); print('last-in',fact.KEY[k],'eq swing stress',round(d.mean(),2),'se worlds',round(d.std(ddof=1)/26**.5,2),'worlds above 0',int((d>0).sum()))
sh=np.array([fact.shap({b:Z[w][i] for i,b in enumerate(al)}) for w in st]); print('Shapley eq swing stress',dict(zip([k[0] for k in fact.KEY],sh.mean(0).round(2))),'se',(sh.std(0,ddof=1)/26**.5).round(2)); print('sum check',sh.sum(1).mean().round(2),np.mean([Z[w][full]-Z[w][0] for w in st]).round(2))
pr=np.array([fact.pair({b:Z[w][i] for i,b in enumerate(al)})[2,3] for w in st]); print('G with B pair, stress',pr.mean().round(2),(pr.std(ddof=1)/26**.5).round(2))
print('--- clock: fund half and exchange half of the same rules')
on=win('2015-10-01'); r=R[0]; x,y=r['D2'][on],r['D1f'][on]
print('corr same day',np.corrcoef(x,y)[0,1].round(4),'fund leads',np.corrcoef(x[1:],y[:-1])[0,1].round(3),'fund lags',np.corrcoef(x[:-1],y[1:])[0,1].round(3),'swing exch, fund, blend',[round(float((q-ir[on]).std()*36500**.5*10**.5),2) for q in(x,y,r['D1'][on])])
W1=.5*np.cumprod(1+x); W2=.5*np.cumprod(1+y); T=W1+W2; dr=T/np.r_[1,T[:-1]]-1; print('halves never set back: return',round(float(cagr(dr)),2),'fall',round(float(fall(dr)),2),'daily and free (as published)',round(float(cagr(r['D1'][on])),2),round(float(fall(r['D1'][on])),2))
