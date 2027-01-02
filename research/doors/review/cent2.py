"""S3c and H1 rebuilt on the panel's chained monthly returns (their series list and chaining reused, scoring mine)."""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/doors/panel')
from cent import returns
import numpy as np,pandas as pd; from scipy.stats import rankdata
X=returns(); live=X.notna(); P=np.exp(X.fillna(0).cumsum()); s=(X**2).ewm(halflife=24,min_periods=24,ignore_na=True).mean()**.5; s=s.where(s>1e-4); mov=((X.abs()>1e-9)&live).rolling(12).sum()
def pos(L): return np.sign(P.rolling(2).mean()-P.rolling(L).mean()).where((live.rolling(L).sum()==L)&(mov>=9))
def S3c(a,b,lag=2,set_=(6,8,10,12,14),fams=None,blk=4):
    H={L:pos(L) for L in(6,8,10,12,14)}; ok=H[14].notna(); u=(X/s.shift(lag)).clip(-6,6); A=(sum(H[L] for L in set_)/len(set_)).where(ok).shift(lag)*u; B=H[10].where(ok).shift(lag)*u; A,B=A[a:b],B[a:b]; G={}
    for c in A:
        if A[c].notna().sum()>=120 and B[c].std()>0 and (fams is None or c[0] in fams): G.setdefault(c[0],[]).append((A[c]/A[c].std()-B[c]/B[c].std())*12**.5*10)
    k=(A.index.year-1850)//blk; t=[];inf=0
    for f,v in G.items(): D=pd.concat(v,axis=1); S=D.sum(axis=1).groupby(k).sum(); N=D.notna().sum(axis=1).groupby(k).sum(); m=S.sum()/N.sum(); t.append(m); inf=inf+(S-m*N)/N.sum()/len(G)
    return '%+.3f (%.3f)'%(np.mean(t),(inf**2).sum()**.5)
for a,b in(('1800-01','1984-12'),('1800-01','1913-12'),('1914-01','1984-12'),('1985-01','2025-06')): print(a,b,'five',S3c(a,b),'8-year blocks',S3c(a,b,blk=8),'a month later',S3c(a,b,3),'| 8,10,12',S3c(a,b,2,(8,10,12)),'| without 10',S3c(a,b,2,(6,8,12,14)),'| raw materials',S3c(a,b,fams=('com',)),'others',S3c(a,b,fams=('bon','fx','sha')))
# H1: own pool
c=X.fillna(0).cumsum(); Z=sum(((c-c.shift(L))/(s*L**.5)).clip(-1,1).where(live.rolling(L).sum()==L) for L in(3,6,12))/3; r=(Z.where(mov>=9).shift(2)*(X/s.shift(2))).clip(-4,4)
nz=lambda v:v/(v**2).ewm(halflife=60,min_periods=24,ignore_na=True).mean().shift(1)**.5
p=nz(pd.DataFrame({k:nz(r[k].mean(axis=1).where(r[k].notna().sum(axis=1)>=3)) for k in('com','sha','bon','fx')}).mean(axis=1))
def H1(a,b):
    q=p[a:b]; x=q.rolling(36,min_periods=36).mean(); y=q.rolling(3).sum().shift(-3); I=q.index.month%3==0; f=lambda q_:(lambda d:np.corrcoef(rankdata(d.x),rankdata(d.y))[0,1])(pd.DataFrame(dict(x=q_.rolling(36).mean(),y=q_.rolling(3).sum().shift(-3)))[I].dropna()); v=f(q); R=np.random.default_rng(1); yr=q.index.year.values; U=np.unique(yr); full=[u for u in U if (yr==u).sum()==12]; q2=q[np.isin(yr,full)]; I=q2.index.month%3==0; M=q2.values.reshape(-1,12); o=[f(pd.Series(M[R.permutation(len(M))].ravel(),q2.index)) for _ in range(1000)]; return 'link %+.3f, chance %+.3f (%.3f)'%(v,np.mean(o),np.std(o))
print('H1',H1('1857-07','1984-12'),'| 1985 on',H1('1985-01','2025-06'))
print('by delay and group')
for lag in(2,3,4,5,6):
    print(lag,{(a,b):S3c(a,b,lag) for a,b in(('1800-01','1984-12'),('1985-01','2025-06'))},{f:S3c('1800-01','1984-12',lag,fams=(f,)) for f in('com','sha','bon','fx')})
