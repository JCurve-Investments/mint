# own rebuild of option rows. Engine weights via my own engine code are checked against base held; weights then from frozen engine (raw input).
import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
import spec,real,numpy as np,pandas as pd
from math import log,sqrt,exp,erf
N=lambda x:.5*(1+erf(x/sqrt(2)))
def call(F,K,s,t,df):
    if t<=1e-9: return max(F-K,0)*1.
    v=max(s,.03)*sqrt(t); d=log(F/K)/v+v/2; return df*(F*N(d)-K*N(d-v))
def vega(F,K,s,t): 
    v=max(s,.03)*sqrt(t); d=log(F/K)/v+v/2; return F*exp(-d*d/2)/sqrt(2*3.14159265)*sqrt(t)
def prep(a):
    W=real.btc() if a=='btc' else real.gld(); w,_=spec.weights(W); k=4 if a=='btc' else 1; n=len(W['days']); u=w['E1'][::k][:n]; P=W['p'][::k]; m=min(len(u),len(P)-1); X=pd.DataFrame(dict(S=P[:m],S1=P[1:m+1],u=u[:m],tb=np.asarray(W['ir'][:m])/(365. if a=='btc' else 252.)),index=pd.DatetimeIndex(W['days'])[:m])
    if a=='btc':
        d=pd.read_csv('/tmp/opt6/dvol.csv'); s=pd.Series(d.c.values/100,pd.to_datetime(d.t,unit='ms')+pd.Timedelta(days=1)); X['iv']=s.reindex(X.index).ffill(); X=X[X.iv.notna()&(X.index>='2021-03-25')]; 
        q=pd.read_csv('/home/user/mint/research/six/options/btc_iv.csv',index_col=0,parse_dates=True).basis30.dropna().rolling(5,min_periods=1).median().clip(-.15,.3); X['c']=q.reindex(X.index).ffill().fillna(0)
    else:
        g=pd.read_csv('/tmp/opt6/GVZCLS.csv'); s=pd.Series(pd.to_numeric(g.iloc[:,1],errors='coerce').values,pd.to_datetime(g.iloc[:,0])).dropna()/100; X['iv']=.95*s.reindex(X.index).ffill(); X=X[X.iv.notna()]; X['c']=X.tb*252
    X=X[X.index<'2025-06-28']; X['dd']=np.r_[np.diff(X.index.values)/np.timedelta64(1,'D'),1]; v=X.S.pct_change().ewm(halflife=20).std().fillna(.03 if a=='btc' else .01); X['sv']=v; return X
FEE=dict(btc=(.0008,.02),gold=(.0005,0))
def coin(X,a,share):  # share multiplies wanted weight
    w=X.u.values*share; c=np.abs(np.diff(np.r_[0,w]))*(FEE[a][0]+FEE[a][1]*X.sv.values); return w*(X.S1/X.S-1-X.tb).values-c
def ages(X):
    o=np.zeros(len(X),int)
    for i,u in enumerate(X.u.values): o[i]=(o[i-1] if i else 0)+1 if u>.05 else 0
    return o
def calls(X,a,upto,sp):
    ag=ages(X); r=np.zeros(len(X)); q=0; yr=365. if a=='btc' else 252.; ch=0
    U,S,S1,iv,c,dd,tb,sv=[X[k].values for k in 'u S S1 iv c dd tb sv'.split()]; n=len(X)
    for i in range(n):
        use=ag[i]>0 and ag[i]<=upto; wo=U[i] if use else 0; wc=U[i]-wo if ag[i] else 0; cost=abs(wc-ch)*(FEE[a][0]+FEE[a][1]*sv[i]); ch=wc
        val=lambda s,j,t:call(s*(1+c[j]*t),K,iv[j],t,exp(-tb[j]*yr*t))
        if q and (wo==0 or T*365<=2.01 or abs(wo-last)>.1): cost+=q*min(val(S[i],i,T),sp*vega(S[i],K,iv[i],T)+.0003*S[i]); q=0
        if not q and wo>0: K=S[i];T=30/365;q=wo/S[i];last=wo;cost+=q*(sp*vega(S[i],K,iv[i],T)+.0003*S[i])
        p=0
        if q: v0=val(S[i],i,T); T=max(T-dd[i]/365,0); j=min(i+1,n-1); v1=val(S1[i],j,T) if T>0 else max(S1[i]-K,0); p=q*(v1-v0*(1+tb[i]))
        r[i]=p+ch*(S1[i]/S[i]-1-tb[i])-cost; q/=1+r[i]+tb[i]
    return r
def rep(X,a,r0,r1,lab):
    yr=365. if a=='btc' else 252.; L=91 if a=='btc' else 63; k=r0.std()/r1.std(); tb=X.tb.values; d=(np.log1p(k*r1+tb)-np.log1p(r0+tb))*yr*100; m=len(d)//L; b=d[-m*L:].reshape(m,L).mean(1); on=X.u.values>.05; s=np.cumsum(np.r_[1,on[1:]!=on[:-1]]); g=pd.DataFrame(dict(a=r0,b=k*r1,s=s))[on].groupby('s').sum(); bad=g[g.a<0]; t=g.nlargest(10,'a')
    j=np.array([1-(bad.b.sum()-x.b)/(bad.a.sum()-x.a) for x in bad.itertuples()]); se=((len(j)-1)/len(j)*((j-j.mean())**2).sum())**.5
    print(f'{lab:34s} {d.mean():+6.2f} ({b.std(ddof=1)/m**.5:.2f}) false saved {1-bad.b.sum()/bad.a.sum():+.2f} ({se:.2f}) best10 {t.b.sum()/t.a.sum():.2f} n {len(g)}/{len(bad)}')
if __name__=='__main__':
    for a in('gold','btc'):
        X=prep(a); print(a,X.index[0].date(),X.index[-1].date(),len(X)); r0=coin(X,a,1.); ag=ages(X); w5=coin(X,a,np.where(ag<=20,.5,1.)); rep(X,a,r0,w5,'control half 20d')
        for sp in((0,.01) if a=='gold' else (0,.005,.02)):
            f1=calls(X,a,10**6,sp); f3=calls(X,a,20,sp); rep(X,a,r0,f1,f'all calls cost {sp}'); rep(X,a,r0,f3,f'calls 20d {sp}'); rep(X,a,w5,f3,f'  calls20 against control {sp}')
        D=pd.read_csv(f'/home/user/mint/research/six/options/out_trend_{a}_daily.csv',index_col=0,parse_dates=True).reindex(X.index).fillna(0); print(' THEIRS, same days'); [rep(X,a,D.base.values,D[c].values,'  '+c) for c in('F1','F3','W5')]
