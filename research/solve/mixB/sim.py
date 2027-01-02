import numpy as np,pandas as pd,sys,os
from numba import njit
from scipy.optimize import brentq
R='/home/user/mint/research/'
TB=.04/365;END='2025-06-30'
b=pd.read_csv(R+'bottle2/base_btc.csv',index_col=0,parse_dates=True).loc[:END]
g=pd.read_csv(R+'bottle2/base_gold.csv',index_col=0,parse_dates=True).loc[:END]
idx=b.index
XB=(b.e1-b.tb).values; HB=b.held.values
XG=(g.e1-g.tb).reindex(idx).fillna(0).values; HG=g.held.reindex(idx).ffill().fillna(0).values
N=len(idx)
DEF=dict(world=1,plan=1.14,gold=.071,cut='both',lower='held',common=0,spell=2.,loss=.5,storm='exp',link=.1,badtop=0)
SB=XB.std()*365**.5;SG=XG.std()*365**.5
def setup(c):
    """demeaned halves, drift shapes and state drifts so that the average growth equals the plan"""
    hb=HB/HB.mean() if c['lower']=='held' else np.ones(N); hg=HG/HG.mean() if c['lower']=='held' else np.ones(N)
    nb=XB-XB.mean()*hb; ng=XG-XG.mean()*hg
    bb=-.25*SB/365; bg=-.25*SG/365
    def st(mu,bad): return [(mu,1.)] if c['world']==1 else [(2*mu-bad,.5),(bad,.5)]
    def G(mub,mug,w=(.5,.5),bad=True):
        s=0
        for a,pa in st(mub,bb):
            for d,pd_ in st(mug,bg):
                p=pa*pd_ if not c['common'] else (.5 if (a==bb)==(d==bg) else 0.) if c['world']==2 else 1.
                if p: s+=p*np.log1p(TB+w[0]*(nb+a*hb)+w[1]*(ng+d*hg)).mean()*365
        return s+(.1*np.log(.97) if bad else 0)
    mug=brentq(lambda m:G(0,m,(0,1),False)-np.log(1+c['gold']),-1e-3,2e-3)
    mub14=brentq(lambda m:G(m,mug)-np.log(1.14 if c['plan']==1.10 else c['plan']),-1e-3,5e-3)
    mub=mub14
    if c['plan']==1.10:
        if c['cut']=='both':
            k=brentq(lambda k:G(k*mub14,k*mug)-np.log(1.10),.1,1.2); mub,mug=k*mub14,k*mug
        else: mub=brentq(lambda m:G(m,mug)-np.log(1.10),-1e-3,5e-3)
    f=.5*(nb+ng)
    sb=np.array([2*mub-bb,bb]) if c['world']==2 else np.array([mub,mub])
    sg=np.array([2*mug-bg,bg]) if c['world']==2 else np.array([mug,mug])
    return nb,ng,hb,hg,sb,sg,f/f.std(),mub*365,mug*365
ML=np.array([31,28,31,30,31,30,31,31,30,31,30,31])
@njit(cache=True)
def gen(seed,n,nb,ng,hb,hg,sb,sg,f,HF,blk,common,spell,loss,storm,link,ML):
    np.random.seed(seed); T=3650; N=len(nb)
    M=np.empty((n,T),np.float32);H=np.empty((n,T),np.float32)
    I=np.empty((n,T),np.float32);P=np.empty((n,T),np.float32);B=np.zeros((n,T),np.float32)
    a=np.sqrt(link-link*link); e=np.sqrt(1-link); sw=1/(365*spell)
    so=(4.5 if storm==0 else 9.4)/100/np.sqrt(365.); po=.01/np.sqrt(365.); BS=.049/np.sqrt(36.)
    lam=.137/92 if storm==0 else .02/92
    for h in range(n):
        i=np.random.randint(N);s1=np.random.randint(2);s2=s1 if common else np.random.randint(2)
        t=0
        for y in range(10):
            doy=0
            for mo in range(12):
                L=ML[mo];sm=0.;sc=0.
                for d in range(L):
                    if np.random.random()<1/blk: i=np.random.randint(N)
                    else: i=(i+1)%N
                    if np.random.random()<sw: s1=1-s1
                    if common: s2=s1
                    elif np.random.random()<sw: s2=1-s2
                    x=.5*(nb[i]+sb[s1]*hb[i])+.5*(ng[i]+sg[s2]*hg[i])
                    cf=np.random.normal(); sm+=f[i];sc+=cf
                    il=so*(link*f[i]+a*cf+e*np.random.normal()); pr=po*(link*f[i]+a*cf+e*np.random.normal())
                    if 212<=doy<304 and np.random.random()<lam:
                        il-= min(.8,np.random.exponential(.18)) if storm==0 else .34
                    if np.random.random()<.005/365: pr-=.25
                    if np.random.random()<.1/365:
                        x-=.03; il-=.105/3; pr-=.007; B[h,t]-=.049/3
                    if np.random.random()<.019/365: x-=.5*loss
                    M[h,t]=x;H[h,t]=HF[i];I[h,t]=il;P[h,t]=pr
                    t+=1;doy+=1
                z=link*sm/np.sqrt(L)+a*sc/np.sqrt(L)+e*np.random.normal()
                e0=np.random.normal();e1=np.random.normal();e2=np.random.normal();eb=(e0+e1+e2)/3
                q=z/np.sqrt(3.)
                B[h,t-3]+=BS*(q+e0-eb);B[h,t-2]+=BS*(q+e1-eb);B[h,t-1]+=BS*(q+e2-eb)
                if np.random.random()<1/120: B[h,t-1-np.random.randint(3)]-=.06
    return M,H,I,P,B
@njit(cache=True)
def ev(M,H,I,P,B,m,wi,wp,cap,mi,mp,mb,cost,ML):
    """growth, deepest fall, losing years, and the payers' yearly sums"""
    n,T=M.shape; TB=.04/365; G=np.empty(n);D=np.empty(n);Y=np.empty(n);S=np.empty((n,10));W=0.;win=np.zeros(365,np.bool_)
    k=0
    for mo in range(12):
        k+=ML[mo];win[k-3:k]=True
    pay=(wi>0 or wp>0 or cap>0)
    for h in range(n):
        v=1.;pk=1.;dd=0.;ly=0
        for y in range(10):
            v0=v;s=0.
            for d in range(365):
                t=y*365+d;r=TB+m*M[h,t]
                if pay:
                    q=wi*(I[h,t]+mi)+wp*(P[h,t]+mp)-cost
                    if cap>0 and (win[d] or B[h,t]!=0):
                        w=max(0.,min(cap,1-wi-wp-m*H[h,t])); q+=w*B[h,t]
                        if win[d]: q+=w*mb;W+=w
                    r+=q;s+=q
                v*=1+r
                if v>pk: pk=v
                elif 1-v/pk>dd: dd=1-v/pk
            if v<v0: ly+=1
            S[h,y]=s
        G[h]=np.log(v)/10;D[h]=dd;Y[h]=ly/10
    return G,D,Y,S,W/(n*360)
# expected rare losses a year, on own money (truncation of storm at .8 included)
def rare(c):
    st=.137*.18*(1-np.exp(-.8/.18)) if c['storm']=='exp' else .02*.34
    k=0 if c['badtop'] else 1
    return st+k*.1*.035, .005*.25+k*.1*.007, .1*.06+k*.1*.049/3
GR=np.arange(.1,1.2001,.05)
PAY=dict(I=.012,P=.0053,B=.31*.049)
class World:
    def __init__(s,n=2000,seeds=10,**kw):
        s.c=dict(DEF,**kw);c=s.c;s.n=n;s.seeds=seeds
        *a,s.mub,s.mug=setup(c);s.a=a
        nb,ng,hb,hg,sb,sg,f=a
        s.args=(nb,ng,hb,hg,sb,sg,f,.5*(HB+HG),91. if c['world']==1 else 20.,bool(c['common']),c['spell'],c['loss'],0 if c['storm']=='exp' else 1,c['link'],ML)
        s.rare=rare(c);s.K=[];s.D=[]
    def run(s,designs,grid=True):
        """designs: list of (m,wi,wp,cap,muI,muP,muB,cost). Returns per design a list over seeds"""
        out=[[] for _ in designs]; gridout=[]
        for sd in range(s.seeds):
            X=gen(1000+sd+(500 if s.c['world']==2 else 0),s.n,*s.args)
            if sd==0 : s.sample=X if s.seeds==1 else None
            if grid: gridout.append([ev(*X,m,0.,0.,0.,0.,0.,0.,0.,ML)[:3] for m in GR])
            for j,(m,wi,wp,cap,a,b_,d,cost) in enumerate(designs):
                out[j].append(ev(*X,m,wi,wp,cap,(a+s.rare[0])/365,(b_+s.rare[1])/365,(d+s.rare[2])/36,cost/365,ML))
        if grid:s.grid=gridout
        return out
def summ(G,D,Y): return np.median(np.expm1(G)),G.mean(),np.median(D),Y.mean(),np.quantile(D,.95)
def compare(grid,des):
    """grid: list over seeds of [(G,D,Y) per size]; des: list over seeds of (G,D,Y,..). central + error over seeds"""
    def one(gs,d):
        T=np.array([summ(*x) for x in gs]);q=summ(*d[:3]);r=[]
        for j in (0,1):
            m=np.interp(q[j],T[:,j],GR,left=np.nan,right=np.nan)
            f=np.interp(m,GR,T[:,2]);y=np.interp(m,GR,T[:,3])
            r+=[100*(q[2]/f-1),100*(q[3]-y),m,f,y]
        return np.array(r),q
    gall=[tuple(np.concatenate([g[i][k] for g in grid]) for k in range(3)) for i in range(len(GR))]
    dall=tuple(np.concatenate([d[k] for d in des]) for k in range(3))
    c,q=one(gall,dall);S=np.array([one(g,d)[0] for g,d in zip(grid,des)])
    return c,S.std(0,ddof=1)/len(S)**.5,q
def reward(des):
    S=np.concatenate([d[3].ravel() for d in des]);return S.mean(),S.std(),S.mean()/S.std()
