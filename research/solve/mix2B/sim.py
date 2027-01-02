import numpy as np,pandas as pd,sys
from numba import njit
from scipy.optimize import brentq
R='/home/user/mint/research/'
TB=.04/365;END='2025-06-30'
b=pd.read_csv(R+'bottle2/base_btc.csv',index_col=0,parse_dates=True).loc[:END]
g=pd.read_csv(R+'bottle2/base_gold.csv',index_col=0,parse_dates=True).loc[:END]
idx=b.index
XB=(b.e1-b.tb).values; HB=b.held.values
XG=(g.e1-g.tb).reindex(idx).fillna(0).values; HG=g.held.reindex(idx).ffill().fillna(0).values
cr=pd.read_csv(R+'grand3/crash/out/daily_bo.csv',index_col=0,parse_dates=True).loc['2018-01-01':END].b_C
CR=cr.reindex(idx)
m0=CR.isna().values;CR=CR.values.copy();CR[m0]=cr.reindex(idx[m0]+pd.Timedelta(days=1461)).values
assert not np.isnan(CR).any()
CR=CR*.6
DEF=dict(world=1,plan=1.14,gold=.071,loss=1.,link=.1,start=0,crash='win',noexch=0,nocrash=0,force=0)
I6=.06*.04
def split(x,tot,how='win'):
    """scale the record so that its yearly sum per day-average = tot (before interest and crash loss)"""
    up=np.maximum(x,0);dn=np.minimum(x,0)
    return (tot/365-dn.mean())/up.mean()*up+dn if how=='win' else x*tot/365/x.mean()
ML=np.array([31,28,31,30,31,30,31,31,30,31,30,31])
def setup(c):
    k=slice(c['start'],None);xb,xg,hb,hg=XB[k],XG[k],HB[k],HG[k]
    sB=xb.std()*365**.5;sG=xg.std()*365**.5;ub=hb/hb.mean();ug=hg/hg.mean()
    nb=xb-xb.mean()*ub; ng=xg-xg.mean()*ug; bb=-.25*sB/365; bg=-.25*sG/365
    def st(mu,bad): return [(mu,1.)] if c['world']==1 else [(2*mu-bad,.5),(bad,.5)]
    def G(mub,mug,w=(.5,.5),bad=True):
        s=sum(pa*pd_*np.log1p(TB+w[0]*(nb+a*ub)+w[1]*(ng+d*ug)).mean()*365 for a,pa in st(mub,bb) for d,pd_ in st(mug,bg))
        return s+(.1*np.log(.97) if bad else 0)
    mug=brentq(lambda m:G(0,m,(0,1),False)-np.log(1+c['gold']),-1e-3,2e-3)
    mub=brentq(lambda m:G(m,mug)-np.log(1.14),-1e-3,5e-3)
    if c['plan']==1.10:
        q=brentq(lambda q:G(q*mub,q*mug)-np.log(1.10),.1,1.2);mub*=q;mug*=q
    f=.5*(nb+ng);two=c['world']==2
    sb=np.array([2*mub-bb,bb]) if two else np.array([mub]*2); sg=np.array([2*mug-bg,bg]) if two else np.array([mug]*2)
    return nb,ng,ub,ug,sb,sg,f/f.std(),.5*(hb+hg),CR[k]
@njit(cache=True)
def gen(seed,n,nb,ng,ub,ug,sb,sg,f,HF,CU,CD,blk,loss,link,noexch,nocrash,force,ML):
    """M: MINT full size. H money used. O: pair own money. B: bonds own money. U,V: crash winning/losing days on the account, V with crash loss. X: exchange losses of crash money"""
    np.random.seed(seed);T=3650;N=len(nb)
    M=np.empty((n,T),np.float32);H=np.empty((n,T),np.float32);P=np.empty((n,T),np.float32);B=np.zeros((n,T),np.float32)
    U=np.empty((n,T),np.float32);V=np.empty((n,T),np.float32);X=np.zeros((n,T),np.float32)
    a=np.sqrt(link-link*link);e=np.sqrt(1-link);sw=1/730.;po=.01/np.sqrt(365.);BS=.049/6.
    for h in range(n):
        i=np.random.randint(N);s1=np.random.randint(2);s2=np.random.randint(2);t=0
        for y in range(10):
            for mo in range(12):
                L=ML[mo];sm=0.;sc=0.
                for d in range(L):
                    if np.random.random()<1/blk: i=np.random.randint(N)
                    else: i=(i+1)%N
                    if np.random.random()<sw: s1=1-s1
                    if np.random.random()<sw: s2=1-s2
                    x=.5*(nb[i]+sb[s1]*ub[i])+.5*(ng[i]+sg[s2]*ug[i])
                    cf=np.random.normal();sm+=f[i];sc+=cf
                    pr=po*(link*f[i]+a*cf+e*np.random.normal());v=CD[i]
                    if np.random.random()<.005/365: pr-=.25
                    if np.random.random()<.1/365 or (force==2 and t==1642):
                        x-=.03;pr-=.007;B[h,t]-=.049/3
                        if not nocrash or (force==2 and t==1642): v-=.03
                    r1=np.random.random();r2=np.random.random();r3=np.random.random();z=0.
                    if (r1<.019/365 and not noexch) or (force==1 and t==1642): x-=.5*loss;z-=.02
                    if not noexch:
                        if r2<.019/365:z-=.02
                        if r3<.019/365:z-=.02
                    M[h,t]=x;H[h,t]=HF[i];P[h,t]=pr;U[h,t]=CU[i];V[h,t]=v;X[h,t]=z;t+=1
                z=(link*sm+a*sc)/np.sqrt(L)+e*np.random.normal()
                e0=np.random.normal();e1=np.random.normal();e2=np.random.normal();eb=(e0+e1+e2)/3;q=z/np.sqrt(3.)
                B[h,t-3]+=BS*(q+e0-eb);B[h,t-2]+=BS*(q+e1-eb);B[h,t-1]+=BS*(q+e2-eb)
                j=np.random.randint(3)
                if np.random.random()<1/120:B[h,t-1-j]-=.06
    return M,H,P,B,U,V,X
@njit(cache=True)
def ev(M,H,P,B,U,V,X,m,wp,cap,wc,mp,mb,ku,cday,cost,ML):
    """ku multiplies winning crash days, cday = interest a day; S yearly payer sums before exchange failures, Z those failures"""
    n,T=M.shape;TB=.04/365;G=np.empty(n);D=np.empty(n);Y=np.empty(n);S=np.zeros((n,10));Z=np.zeros((n,10));W=0.
    win=np.zeros(365,np.bool_);k=0
    for mo in range(12):
        k+=ML[mo];win[k-3:k]=True
    for h in range(n):
        v=1.;pk=1.;dd=0.;ly=0
        for y in range(10):
            v0=v
            for d in range(365):
                t=y*365+d;r=TB+m*M[h,t]
                if wp+cap+wc>0:
                    q=-cost
                    if wp>0:q+=wp*(P[h,t]+mp)
                    if wc>0:q+=ku*U[h,t]+V[h,t]-cday
                    if cap>0 and (win[d] or B[h,t]!=0):
                        w=max(0.,min(cap,1-wp-wc-m*H[h,t]));q+=w*B[h,t]
                        if win[d]:q+=w*mb;W+=w
                    S[h,y]+=q
                    if wc>0:q+=X[h,t];Z[h,y]+=X[h,t]
                    r+=q
                v*=1+r
                if v>pk:pk=v
                elif 1-v/pk>dd:dd=1-v/pk
            if v<v0:ly+=1
        G[h]=np.log(v)/10;D[h]=dd;Y[h]=ly/10
    return G,D,Y,S,W/(n*360),Z
GR=np.arange(.1,1.2001,.05)
PP,PB,PC=.0053,.31*.049,.003
RP=.005*.25+.1*.007;RB=.1*.06+.1*.049/3
class World:
    def __init__(s,n=2000,seeds=10,**kw):
        s.c=c=dict(DEF,**kw);s.n=n;s.seeds=seeds
        *a,C=setup(c);s.up=np.maximum(C,0);s.dn=np.minimum(C,0)
        s.how=c['crash'];s.args=(*a,s.up,s.dn,91. if c['world']==1 else 20.,c['loss'],c['link'],bool(c['noexch']),bool(c['nocrash']),c['force'],ML)
    def seed(s,i): return (50000 if s.c['world']==1 else 60000)+i
    def draw(s,i): return gen(s.seed(i),s.n,*s.args)
    def design(s,m=.5,wp=.25,cap=.4,wc=.06,p=PP,b_=PB,c=PC,cost=0.):
        """planned pay a year -> arguments of ev"""
        loss=0 if s.c['nocrash'] else .003
        need=(c+I6+loss)/365                      # gross average a day wanted from fills
        if s.how=='win': ku=(need-s.dn.mean())/s.up.mean()
        else: ku=need/(s.up.mean()+s.dn.mean())   # losing days handled in run
        s.ku=ku
        return m,wp,cap,wc,(p+RP)/365,(b_+RB)/36,ku,I6/365,cost/365
    def one(s,X,d):
        if s.how=='all':
            X=list(X);V=X[5];U=X[4]; k=d[6]
            jump=np.where(V<-.02,np.float32(-.03),np.float32(0)); X[5]=((V-jump)*k+jump).astype(np.float32)
        return ev(*X,*d,ML)
    def run(s,designs,grid=True):
        out=[[] for _ in designs];s.grid=[]
        for i in range(s.seeds):
            X=s.draw(i)
            if grid:s.grid.append([ev(*X,m,0.,0.,0.,0.,0.,0.,0.,0.,ML)[:3] for m in GR])
            for j,d in enumerate(designs):out[j].append(s.one(X,d))
        return out
def summ(G,D,Y): return np.median(np.expm1(G)),G.mean(),np.median(D),Y.mean(),np.quantile(D,.95)
def cat(x,k): return np.concatenate([d[k] for d in x])
def compare(grid,des):
    def one(gs,d):
        T=np.array([summ(*x) for x in gs]);q=summ(*d[:3]);r=[]
        for j in (0,1):
            m=np.interp(q[j],T[:,j],GR,left=np.nan,right=np.nan);f=np.interp(m,GR,T[:,2]);y=np.interp(m,GR,T[:,3])
            r+=[100*(q[2]/f-1),100*(q[3]-y),m,f,y]
        return np.array(r),q
    gall=[tuple(np.concatenate([g[i][k] for g in grid]) for k in range(3)) for i in range(len(GR))]
    c,q=one(gall,tuple(cat(des,k) for k in range(3)));S=np.array([one(g,d)[0] for g,d in zip(grid,des)])
    return c,S.std(0,ddof=1)/len(S)**.5,q
def reward(des):
    S=np.concatenate([d[3].ravel() for d in des]);Z=S+np.concatenate([d[5].ravel() for d in des])
    return S.mean()*100,S.std()*100,S.mean()/S.std(),Z.mean()*100,Z.std()*100,Z.mean()/Z.std()
