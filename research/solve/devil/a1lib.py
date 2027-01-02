import sys; sys.path=[p for p in sys.path if p not in('','/home/user/mint/research')]; sys.dont_write_bytecode=True
import numpy as np,pandas as pd,glob,os,pickle,math,warnings; warnings.filterwarnings('ignore')
END=pd.Timestamp('2025-07-01'); Y='/tmp/solve_lrn/y/'; HL=(3,5,10,20,40,80)
try:
    from numba import njit
except Exception:
    njit=lambda f:f
t=pd.read_csv('/tmp/core/t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; TB=(pd.to_numeric(t,errors='coerce').dropna()/100)[:'2025-06-30']
RT={k:f'/tmp/core/income/fred_IR3TIB01{v}M156N.csv' for k,v in dict(USD='US',EUR='EZ',GBP='GB',JPY='JP',CHF='CH',CAD='CA',AUD='AU',NZD='NZ',SEK='SE',NOK='NO',DKK='DK',MXN='MX',ZAR='ZA',KRW='KR').items()}
def rate(c):
    x=pd.read_csv(RT[c],index_col=0,parse_dates=True).iloc[:,0]; return pd.to_numeric(x,errors='coerce').dropna()/100
def excess(ix,s,p,cap):
    """excess return day by day, r[i] = move from close i-1 to i, less carry"""
    r=np.r_[0.,p[1:]/p[:-1]-1]; r[~np.isfinite(r)]=0; r[np.abs(r)>cap]=0
    dt=np.r_[0.,np.diff(ix.values)/np.timedelta64(1,'D')]; tb=TB.reindex(ix,method='ffill').fillna(.03).values
    if s.endswith('=F'): c=0*tb
    elif s.endswith('=X'):
        a,b=(s[:3],s[3:6]) if len(s)==8 else('USD',s[:3])
        if a not in RT or b not in RT: return None,None
        c=(rate(b).reindex(ix,method='ffill').fillna(0)-rate(a).reindex(ix,method='ffill').fillna(0)).values
    else: c=tb-(.025 if s[0]=='^' else 0)
    return r,r-c*dt/365
def ew(x,h):
    return pd.Series(x).ewm(halflife=h,adjust=True).mean().values
@njit
def hold(w,px,band,brake):
    """w wanted holding before brake; brake: half when book is brake under its high; returns held from close i on"""
    n=len(w); h=np.zeros(n); cur=0.; eq=1.; hi=1.
    for i in range(n):
        if i>0: eq*=1+cur*px[i]
        if eq>hi: hi=eq
        g=w[i]*(.5 if eq<hi*(1-brake) else 1.)
        if g==0: cur=0.
        elif cur==0 or abs(cur-g)>band*g: cur=g
        h[i]=cur
    return h
def trend(c,ppy,form):
    n=len(c); C=pd.Series(c)
    if form=='B':
        f=1. if ppy>300 else .7; s=np.zeros(n)
        for L in(20,25,30,35,40):
            k=int(round(L*f)); s+=(C>C.shift(k)).values
        s/=5; u=s*(1+s)/2; u=u*np.where(c<C.rolling(200).mean().values,.5,1.); u[:200]=0; return u
    u=(C.rolling(50).mean()>C.rolling(200).mean()).values.astype(float); u[:200]=0; return u
def load(unread=True):
    out={}
    if unread:
        sys.path.insert(0,'/home/user/mint/research/solve/learner'); import names
        jobs=[(s,k,Y+s.replace('^','_').replace('=','_').replace('&','_')+'.csv') for s,k in names.KIND.items()]
        jobs=[j for j in jobs if os.path.exists(j[2])]+[('PRE '+os.path.basename(f)[:-8],'pre',f) for f in sorted(glob.glob(Y+'*_pre.csv'))]
        for s,k,f in jobs:
            d=pd.read_csv(f,parse_dates=['date']).set_index('date'); d=d[d.index<(pd.Timestamp('1985-01-01') if k=='pre' else END)]; yield s.replace('PRE ',''),k,d.rename(columns=dict(adj='a',close='c',high='h',low='l')),s
    else:
        y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet'); y=y[y.date<END]
        for m,g in y.groupby('m',observed=True):
            if m in('^VIX','^IRX','DX-Y.NYB','GC=F','GLD') or g.kind.iloc[0] in('gold','gold_like'): continue
            k='us' if g.kind.iloc[0]=='share' else 'futfx' if m.endswith(('=F','=X')) else 'fund'
            g=g.set_index('date').sort_index(); yield m,k,g.drop(columns=['a'],errors='ignore').rename(columns=dict(adj='a')),'D '+m
        y=pd.read_parquet('/tmp/core/income/coins.parquet'); y=y[y.date<END]; bad=('BTC','USDC','BUSD','TUSD','USDP','DAI','PAX','FDUSD','XAUT','EUR','GBP','AUD','USD1','USDS','UST')
        for m,g in y.groupby('s'):
            b=m[:-4]
            if b in bad or b.endswith(('UP','DOWN','BULL','BEAR')): continue
            g=g.set_index('date').sort_index(); g['a']=g.c; yield m,'coin',g,'D '+m
def prep(s,k,d):
    if len(d)<400: return None
    coin=k in('coin','coin2'); d=d[~d.index.duplicated()].sort_index()
    if not coin: d=d[d.index.dayofweek<5]
    p=d.a.where(d.a>0,d.c); ok=p>0; d=d[ok]; p=p[ok].values.astype(float)
    if len(p)<(500 if coin else 1512): return None
    ix=d.index; r,ex=excess(ix,s,p,4. if coin else .2 if s.endswith('=X') else .6)
    if r is None: return None
    c=np.cumprod(1+r); still=pd.Series((r==0).astype(float)).rolling(365 if coin else 252,min_periods=60).mean().values
    h,l=d.h.values.astype(float),d.l.values.astype(float); cc=d.c.values.astype(float); g=(h>=cc*.9999)&(cc>=l*.9999)&(h>l)&(l>0); rg=np.where(g,np.log(np.where(g,h/np.where(l>0,l,1),1))**2/(4*math.log(2)),np.nan)
    return dict(ix=ix,r=r,ex=ex,c=c,still=~(still<=.15),rg=rg,ppy=365. if coin else 252.,cost=.003 if k=='coin2' else .001 if k=='coin' else .0015 if k=='abroad' else .0002 if s.endswith('=X') else .0005)
def half(ix): return (ix.year.values-1920)*2+(ix.month.values>6)
GR=dict(us='us',abroad='abroad',fund='other',futfx='other',pre='pre',coin2='coin2',coin='coin')
