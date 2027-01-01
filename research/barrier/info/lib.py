"""Shared: prices (Yahoo front futures, contract-change days set to zero as in six/c3/crowd/lib.py), CFTC tables, links with shifted-time errors, 20-day breaks."""
import sys,warnings,os; warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,importlib.util
C='/tmp/binfo/cot/'; END=pd.Timestamp('2025-07-01')
def mod(p,n): s=importlib.util.spec_from_file_location(n,p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
cl=mod('/home/user/mint/research/six/c3/crowd/lib.py','crowdlib')
M={'GC=F':['088691'],'SI=F':['084691'],'HG=F':['085692'],'PL=F':['076651'],'PA=F':['075651'],'CL=F':['067651'],'HO=F':['022651'],'RB=F':['111652','111659'],'NG=F':['023651'],
'ZC=F':['002601','002602'],'ZS=F':['005601','005602'],'ZW=F':['001601','001602'],'ZL=F':['007601'],'ZM=F':['026603'],'KC=F':['083731'],'SB=F':['080732'],'CT=F':['033661'],'OJ=F':['040701'],'LE=F':['057642'],'HE=F':['054641','054642'],'GF=F':['061641'],'ZO=F':['004601','004603'],
'6E=F':['099741'],'6J=F':['097741'],'6B=F':['096742'],'6C=F':['090741'],'6A=F':['232741'],'6S=F':['092741'],'6M=F':['095741'],'6N=F':['112741'],'ZB=F':['020601'],'ZN=F':['043602'],'ZF=F':['044601'],'ZT=F':['042601'],'^GSPC':['138741','13874A'],'^N225':['240741'],'IJR':['239741','23977A','239742'],'DIA':['124603']}
K={c:m for m,q in M.items() for c in q}
def prices():
    y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj']); y=y[(y.date<END)&y.m.isin(M)]; y['p']=np.where(y.m.isin(['DIA','IJR']),y.adj,y.c); P=y.pivot_table(index='date',columns='m',values='p')['2000':]; P=P[P.index.weekday<5]; P=P.where(P>0)
    r=np.log(P.ffill(limit=5)).diff().clip(-.25,.25)
    for m in r: k=r.index.isin(cl.rolls(m,r.index)); r.loc[k&r[m].notna().values,m]=0.
    r=r.where(P.ffill(limit=5).notna()); return P,r
def cot(f,g):
    """long/short columns of group g in futures-only (F) and combined (A)"""
    a=pd.read_parquet(C+f+'_fut.parquet'); b=pd.read_parquet(C+f+'_com.parquet')
    for x in(a,b):
        x['code']=x.code.astype(str).str.zfill(6)
    a=a[a.code.isin(K)].drop_duplicates(['d','code']); b=b[b.code.isin(K)].drop_duplicates(['d','code']); n=lambda x:[c for c in x.columns if c.startswith(g[0])][0],lambda x:[c for c in x.columns if c.startswith(g[1])][0]
    l,s=n[0](a),n[1](a)
    for c in(l,s,'oi'): a[c]=pd.to_numeric(a[c],errors='coerce'); b[c]=pd.to_numeric(b[c],errors='coerce')
    x=a.merge(b,on=['d','code'],suffixes=('','_c')); x['m']=x.code.map(K); x['F']=(x[l]-x[s])/x.oi; x['P']=((x[l+'_c']-x[s+'_c'])-(x[l]-x[s]))/x.oi; x['os']=x.oi_c/x.oi-1
    return x.sort_values(['code','d'])
def avail(d): return cl.avail(d)
def z52(x,n=52,mn=30): return (x/x.rolling(n,min_periods=mn).std().shift(1)).clip(-3,3)
def fwd(r,ks):
    """swing-scaled sums of the next k days, by entry day close"""
    sw=r.rolling(60,min_periods=40).std(); c=r.fillna(0).cumsum(); return {k:((c.shift(-k)-c)/sw/k**.5).clip(-4,4).where(r.notna()&c.shift(-k).notna()) for k in ks},{k:((c-c.shift(k))/sw/k**.5).clip(-4,4) for k in(5,20)}
def rank(a): return pd.Series(a).rank().values
def res(y,X): X=np.c_[np.ones(len(y)),X]; return y-X@np.linalg.lstsq(X,y,rcond=None)[0]
def plink(A,Y,ctl=(),n=400,seed=1,lo=26):
    """A,Y weeks x markets. pooled rank link and its error from shifting all markets together"""
    A=np.asarray(A,float); Y=np.asarray(Y,float); T=len(A); rng=np.random.default_rng(seed)
    def one(A):
        ok=np.isfinite(A)&np.isfinite(Y)
        for c in ctl: ok&=np.isfinite(c)
        if ok.sum()<50: return np.nan,0
        a,y=rank(A[ok]),rank(Y[ok])
        if len(ctl): X=np.c_[tuple(rank(c[ok]) for c in ctl)]; a,y=res(a,X),res(y,X)
        return np.corrcoef(a,y)[0,1],ok.sum()
    v,N=one(A); lo=min(lo,T//4); z=[one(np.roll(A,k,axis=0))[0] for k in rng.choice(np.arange(lo,T-lo),min(n,T-2*lo),replace=False)]; return v,float(np.nanstd(z)),N
def breaks(P,r):
    """first close beyond last 20 closes, adjusted series; none in same direction in the 5 days before"""
    L=r.fillna(0).cumsum().where(P.ffill(limit=5).notna()&r.notna()); hi=L.rolling(20).max().shift(); lo=L.rolling(20).min().shift(); s=(L>hi)*1-(L<lo)*1; u=(s>0)&~((s>0).rolling(5).max().shift().fillna(0)>0); d=(s<0)&~((s<0).rolling(5).max().shift().fillna(0)>0); return u*1-d*1
def blink(e,a,y,nb=2000,seed=1):
    """rank link at breaks, calendar-month bootstrap"""
    e=e.dropna(subset=[a,y]); 
    if len(e)<40: return np.nan,np.nan,len(e)
    x,z=rank(e[a]),rank(e[y]); x=(x-x.mean())/x.std(); z=(z-z.mean())/z.std(); U,i=np.unique(e.D.dt.to_period('M').astype(str),return_inverse=True); S=np.array([np.bincount(i,w) for w in(x*z,x,z,x*x,z*z,np.ones(len(x)))]); rng=np.random.default_rng(seed); j=rng.integers(0,len(U),(nb,len(U)))
    B=S[:,j].sum(2); f=lambda B:(B[0]/B[5]-B[1]*B[2]/B[5]**2)/np.sqrt((B[3]/B[5]-(B[1]/B[5])**2)*(B[4]/B[5]-(B[2]/B[5])**2)); return float(f(S.sum(1))),float(f(B).std()),len(e)
LED=[]
def led(id,what,v,verdict=''):
    print(f'{id:5s} {what:58s} {v[0]:+.3f} ({v[1]:.3f}) n {v[2]} {"*" if abs(v[0])>2*v[1] else ""}',flush=True)
