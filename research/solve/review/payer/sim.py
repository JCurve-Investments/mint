# reviewer's own simulator. No payer code read when written.
import numpy as np,pandas as pd
from numba import njit,prange
import numba;numba.set_num_threads(2)
R='/home/user/mint/research/'
def load():
    b=pd.read_csv(R+'bottle2/base_btc.csv',index_col=0,parse_dates=True);g=pd.read_csv(R+'bottle2/base_gold.csv',index_col=0,parse_dates=True)
    d=pd.DataFrame({'b':b.e1-b.tb,'g':(g.e1-g.tb).reindex(b.index).fillna(0.),'h':b.held})
    assert d.index.max()<pd.Timestamp('2025-07-01');return d
def bonds():
    m=pd.read_csv(R+'barrier/third/us_G_monthly.csv',index_col=0,parse_dates=True).iloc[:,0].dropna()
    return m['1928':]
T=3650
def plan_mu(p,gold=.06,cov=None):
    "arithmetic yearly excess of the two halves"
    tb=np.log(1.02)
    mg=np.log(1+gold)-tb+cov[1,1]/2
    vf=(cov[0,0]+cov[1,1]+2*cov[0,1])/4
    return np.array([2*(np.log(1+p)-tb+vf/2)-mg,mg])
@njit(parallel=True)
def gen(rb,rg,rh,bm,N,seed,L,mub,mug,sb,sg,stretch,mud,sdd,rs,ms,rg8,lo,hi,mub10,bear,joint,fails,jd,mark):
    n=len(rb);X=np.zeros((N,T,4),np.float32)
    mb=rb.mean();mg=rg.mean();mk=bm.mean();sk=bm.std()*12**.5;nm=len(bm)
    eld=rs*ms+rg8*(lo+hi)/2
    for i in prange(N):
        np.random.seed(seed*100003+i)
        z=[min(2.5,max(-2.5,np.random.normal())) for _ in range(4)]
        lb=(mub+z[0]*stretch*.31*sb)/365;lg=(mug+z[1]*stretch*.17*sg)/365
        md=(mud+(sdd*z[2] if mud>0 else 0))/365;lk=(mub10+.0+ (.0 if mub10==0 else z[3]*.015))/12
        # bears
        st=np.zeros(T,np.bool_)
        if bear>0:
            k=np.random.random()<.15
            left=int(np.random.exponential(400.)) if k else 0
            for t in range(T):
                if left>0: st[t]=True;left-=1
                elif np.random.random()<bear/365: left=int(np.random.exponential(400.))
        share=.0
        if bear>0: share=(bear*400/365)/(1+bear*400/365)
        up=lb/(1-share)
        p=np.random.randint(n)
        rem=np.zeros(T,np.float32)
        for t in range(T):
            if np.random.random()<1./L: p=np.random.randint(n)
            b=rb[p]-mb+(0. if st[t] else up);g=rg[p]-mg+lg;h=rh[p]
            p+=1
            if p==n:p=0
            doy=t%365
            d=np.random.normal()*.02/365**.5+md+eld/365
            # storm
            q=.8/78 if 226<=doy<304 else .2/287
            if np.random.random()<rs*q:
                l=min(.6,np.random.exponential(ms));d-=l
            if np.random.random()<rg8*q:
                l=lo+np.random.random()*(hi-lo);d-=l
                if mark>0:
                    d-=mark
                    for u in range(t+1,min(T,t+366)): rem[u]+=mark/365
            if np.random.random()<.3/365:
                d-=.04
                for u in range(t+1,min(T,t+61)): rem[u]+=.04/60
            d+=rem[t]
            if fails:
                if np.random.random()<.05/365: b-=.35*h
                if np.random.random()<.02/365: b-=.5
                if np.random.random()<.004/365: g-=.5
            if joint>0 and np.random.random()<joint/365:
                b-=.20*sb/(sb+sg);g-=.20*sg/(sb+sg);d-=jd
            X[i,t,0]=b;X[i,t,1]=g;X[i,t,2]=d
        if nm>1 and mub10!=0:
            p=np.random.randint(nm)
            for m in range(120):
                if np.random.random()<1/24.: p=np.random.randint(nm)
                v=(bm[p]-mk)*.10/sk+lk
                p=(p+1)%nm
                a=m*3650//120;e=(m+1)*3650//120
                for t in range(a,e): X[i,t,3]=v/(e-a)
    return X
@njit(parallel=True)
def ev(X,w,tb):
    N,T_,K=X.shape;G=np.zeros(N);F=np.zeros(N);Y=np.zeros(N);TR=np.zeros(N)
    for i in prange(N):
        s=0.;pk=0.;mdd=0.;y0=0.;ly=0
        for t in range(T_):
            r=tb/365
            for k in range(K): r+=w[k]*X[i,t,k]
            s+=np.log1p(max(r,-.95))
            if s>pk:pk=s
            if s-pk<mdd:mdd=s-pk
            if (t+1)%365==0:
                if s<y0:ly+=1
                y0=s
        G[i]=s/10;F[i]=1-np.exp(mdd);Y[i]=ly/10
    return G,F,Y
def stats(X,w,tb=.0392):
    G,F,Y=ev(X,np.asarray(w,float),tb);return dict(med=np.median(G),mean=G.mean(),fall=np.median(F),f95=np.quantile(F,.95),yr=Y.mean()*100)
def match(X,w,dirn,key,tb=.0392):
    "size s of direction dirn with the same med/mean growth as w"
    a=stats(X,w,tb);lo,hi=.02,2.
    for _ in range(13):
        m=(lo+hi)/2
        if stats(X,m*np.asarray(dirn,float),tb)[key]<a[key]: lo=m
        else: hi=m
    s=(lo+hi)/2;r=stats(X,s*np.asarray(dirn,float),tb)
    return s,(a['fall']/r['fall']-1)*100,a['yr']-r['yr'],a,r
class World:
    def __init__(W,plan,seed=1,L=180,gold=.06,mud=.02,law='main',rec=None,N=4000,bear=1/7.,joint=.1,fails=True,bondrew=.20,mintscale=None,jd=.04,mu=None,sure=False,sdd=.015):
        d=load() if rec is None else rec
        m=pd.DataFrame({'b':d.b.values,'g':d.g.values});k=len(m)//30
        mm=m.iloc[:k*30].groupby(np.arange(k*30)//30).sum();W.cov=np.cov(mm.T)*365/30
        W.mu=plan_mu(plan,gold,W.cov) if mu is None else np.array(mu)
        sb,sg=W.cov[0,0]**.5,W.cov[1,1]**.5
        base=((.31*sb)**2+(.17*sg)**2)**.5/2;st=.0 if sure else .058/base
        laws=dict(main=(.7,.028,1/35.,.20,.52,.05),mild=(.7,.028,1/100.,.20,.52,.05),harsh=(.7,.028,1/20.,.2,.52,.05),none=(0.,.0,0.,.2,.5,0.))
        rs,ms,r8,lo,hi,mk=laws[law];W.law=laws[law]
        ex2=rs*2*ms*ms+r8*((hi**3-lo**3)/3/(hi-lo));W.vd=ex2+.0004+.3*.04**2;W.mud=mud;W.bk=.10*bondrew
        W.X=gen(d.b.values,d.g.values,d.h.values,bonds().values,N,seed,float(L),W.mu[0],W.mu[1],sb,sg,st,mud,sdd,rs,ms,r8,lo,hi,W.bk,bear,joint,fails,jd,mk)
    def formula(W,use=(1,1,1,0),cap=.2,money=1.):
        S=np.zeros((4,4));S[:2,:2]=W.cov;S[2,2]=W.vd;S[3,3]=.01
        S[0,3]=S[3,0]=.15*.1*W.cov[0,0]**.5;S[1,3]=S[3,1]=.05*.1*W.cov[1,1]**.5
        mu=np.array([*W.mu,W.mud,W.bk]);u=[i for i in range(4) if use[i]]
        w=np.zeros(4);w[u]=np.linalg.solve(S[np.ix_(u,u)],mu[u]);return np.maximum(w,0)
    def sized(W,use,cap=.2,ref=.52,money=1.):
        "formula direction, scaled to median growth of fused ref; capped"
        w=W.formula(use);tgt=stats(W.X,[ref/2,ref/2,0,0])['med'];lo,hi=.0,1.
        f=lambda c:np.array([c*w[0],c*w[1],min(cap,c*w[2]),c*w[3]])
        for _ in range(14):
            m=(lo+hi)/2
            if stats(W.X,f(m))['med']<tgt: lo=m
            else: hi=m
        v=f(hi)
        if v.sum()>money and v[3]>0: # cut bonds, then rescale once more
            lo2,hi2=0,1.
            for _ in range(3):
                x=v.copy();x[3]=max(0,money-v[:3].sum());v=x
                k=1.
                lo,hi=.5,1.6
                for __ in range(10):
                    k=(lo+hi)/2;y=np.array([k*v[0],k*v[1],v[2],v[3]])
                    if stats(W.X,y)['med']<tgt: lo=k
                    else: hi=k
                v=y
        return v
def show(W,w,name,dirn=(.5,.5,0,0)):
    o=[name,np.round(w,3).tolist()]
    for k in('med','mean'):
        s,f,y,a,r=match(W.X,w,dirn,k);o.append((k,round(float(s),3),round(float(f),1),round(float(y),2)))
    o.append({k:round(float(a[k]),4) for k in a});print(*o,flush=True);return o
