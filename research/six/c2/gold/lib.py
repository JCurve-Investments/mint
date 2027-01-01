import os,sys; sys.path.insert(0,'/home/user/mint/research/six/c2/gold')
import numpy as np,pandas as pd,hd
from numba import njit
N=1380; CO={'xauusd':2.,'auxaud':4.,'xagusd':4.}
def M(h,m=0): return ((h-18)%24)*60+m
class W: pass
def world(s,a='2009-01-01',b='2016-12-31',minobs=1000):
    """minute grid, sessions 18:00-17:00 NY dated by end day. p: open of each minute (last close when empty), c: close carried on, rg: high less low in bp (nan when empty)"""
    f=f'/tmp/gi/{s}.npz'
    if not os.path.exists(f):
        d=hd.load(s); n=d.index.tz_localize('UTC').tz_convert('America/New_York').tz_localize(None); k=n+pd.Timedelta(hours=6); D=k.normalize(); m=((k-D)//pd.Timedelta(minutes=1)).values; ok=(m<N)&(D.dayofweek<5).__array__()
        d=d[ok]; D=D[ok]; m=m[ok]; u,i=np.unique(D.values,return_inverse=True); cnt=np.bincount(i); g=cnt>=minobs if s=='xauusd' else cnt>=500; X={}
        for q in 'ohlc': Z=np.full((len(u),N),np.nan); Z[i,m]=d[q].values; X[q]=Z[g]
        np.savez(f,days=u[g].astype('datetime64[D]'),**X)
    z=np.load(f); d=pd.DatetimeIndex(z['days']); k=(d>=a)&(d<=b); w=W(); w.s=s; w.d=d[k]; c=pd.Series(z['c'][k].ravel()).ffill().bfill().values; o=z['o'][k].ravel(); w.have=~np.isnan(o); pc=np.r_[c[0],c[:-1]]; w.p=np.where(w.have,o,pc); w.c=c
    w.rg=((z['h'][k]-z['l'][k])/z['c'][k]*1e4); w.n=len(w.d); w.P=w.p.reshape(-1,N); w.C=w.c.reshape(-1,N); w.cost=CO.get(s,CO.get(s,1.)); return w
def lg(a,b): return 1e4*np.log(b/a)
def err(r,t):
    r=np.asarray(r,float); g=pd.Series(r-r.mean()).groupby(pd.DatetimeIndex(t).to_period('M').__array__()).sum(); n=len(r); k=len(g); return max(r.std(ddof=1)/n**.5,np.sqrt((g**2).sum()*k/max(k-1,1))/n)
def led(i,sample,form,r,t,cost,note=''):
    r=np.asarray(r,float); ok=~np.isnan(r); r=r[ok]; t=pd.DatetimeIndex(t)[ok]
    if len(r)<8: print(i,form,'n',len(r)); return None
    m,e=r.mean(),err(r,t); s=f'{i},{sample},{form},{len(r)},{m:+.2f},{e:.2f},{m-cost:+.2f},{note}'; open('/home/user/mint/research/six/c2/gold/LEDGER.csv','a').write(s+'\n'); print(f'{i:12s}{sample:5s}{form:34s} n{len(r):5d} {m:+7.2f} ({e:.2f}) t {m/e:+.1f} net {m-cost:+.2f} {note}'); return m,e
def ev(w,kinds=('jobs','cpi','fed')):
    E=pd.read_csv('/home/user/mint/research/six/c2/gold/events.csv',parse_dates=['t']); E=E[E.k.isin(kinds)]; j=w.d.get_indexer(E.t.dt.normalize()); E=E.assign(i=j,m=[M(x.hour,x.minute) for x in E.t])[j>=0]; return E
# ---- forms: each returns (bets in bp, dates)
def N1(w,kinds=('jobs','cpi','fed'),hold=90,cut=5):
    E=ev(w,kinds); k=E.i.values*N+E.m.values; s=np.sign(w.p[k+cut]-w.p[k-1]); return s*lg(w.p[k+cut+1],w.p[k+hold]),w.d[E.i]
def N2(w,kinds=('jobs','cpi','fed')):
    x=w.P[:,M(16)]; r=np.r_[np.nan,lg(x[:-1],x[1:])]; e=np.zeros(w.n,bool); E=ev(w,kinds); e[E.i.values]=True; a=ev(w); al=np.zeros(w.n,bool); al[a.i.values]=True; return r[e]-np.nanmean(r[~al]),w.d[e]
@njit(cache=True)
def _s1(P,C,a,b1,b2,x):
    n=len(P); s1=np.zeros(n); t1=np.zeros(n,np.int64); s2=np.zeros(n); t2=np.zeros(n,np.int64)
    for i in range(n):
        hi=C[i,:a].max(); lo=C[i,:a].min(); mid=(hi+lo)/2
        for m in range(a,b1):
            if C[i,m]>hi or C[i,m]<lo:
                s1[i]=1 if C[i,m]>hi else -1; t1[i]=m+1
                for q in range(m+1,b2):
                    if (C[i,q]-mid)*s1[i]<0: s2[i]=-s1[i]; t2[i]=q+1; break
                break
    return s1,t1,s2,t2
def _asia(w): return _s1(w.P,w.C,M(3),M(12),M(14),0)
def S1(w,x=16):
    s,t,_,_=_asia(w); i=np.where(s!=0)[0]; return s[i]*lg(w.P[i,t[i]],w.P[i,M(x)]),w.d[i]
def S2(w):
    _,_,s,t=_asia(w); i=np.where(s!=0)[0]; return s[i]*lg(w.P[i,t[i]],w.P[i,M(16)]),w.d[i]
def _s3(w,L=20,wait=120):
    H=pd.Series(w.C.max(1)).rolling(L).max().shift(1).values; Lo=pd.Series(w.C.min(1)).rolling(L).min().shift(1).values; O=[]
    for i in range(L,w.n-1):
        y=w.C[i,M(20):M(13,55)]
        u=np.where((y>H[i])|(y<Lo[i]))[0]
        if not len(u) or w.C[i-1,M(16)]>H[i] or w.C[i-1,M(16)]<Lo[i]: continue
        m=M(20)+u[0]; b=1 if w.C[i,m]>H[i] else -1; lv=H[i] if b>0 else Lo[i]; q=m+wait; gen=(w.C[i,q]-lv)*b>0; O.append((i,b,gen,q+1))
    return O
def S3(w,part=None,k=1):
    O=[o for o in _s3(w) if o[0]+k<w.n and (part is None or o[2]==part)]; i=np.array([o[0] for o in O]); s=np.array([o[1]*(1 if o[2] else -1) for o in O]); q=np.array([o[3] for o in O]); return s*lg(w.P[i,q],w.P[i+k,M(16)]),w.d[i]
def S4(w): s=np.sign(lg(w.P[:,M(3)],w.P[:,M(8,15)])); i=s!=0; return (s*lg(w.P[:,M(8,16)],w.P[:,M(16)]))[i],w.d[i]
@njit(cache=True)
def _j(c,p,sd,a,b,skip,hold,N,mult):
    o=[]; k=5; n=len(c)
    while k<n-hold-2:
        m=k%N; i=k//N
        if m<a or m>=b or sd[i]!=sd[i] or skip[k]: k+=1; continue
        r=np.log(c[k]/c[k-5])*1e4
        if abs(r)>mult*sd[i]: o.append((k,1. if r>0 else -1.)); k+=hold+1
        else: k+=1
    return o
def _jump(w,a,b,hold=60,mult=6.):
    r5=lg(w.C[:,:-5:5],w.C[:,5::5]); sd=pd.Series((r5**2).mean(1)).rolling(20).mean().shift(1).values**.5; sk=np.zeros(w.n*N,bool); E=ev(w)
    for k in E.i.values*N+E.m.values: sk[k-1:k+11]=True
    return _j(w.c,w.p,sd,a,b,sk,hold,N,mult)
def J(w,a,b,sg,hold=60,mult=6.):
    O=_jump(w,a,b,60,mult); k=np.array([o[0] for o in O],int); s=np.array([o[1] for o in O]); k2=np.minimum(k+1+hold,len(w.p)-1); return sg*s*lg(w.p[k+1],w.p[k2]),w.d[k//N]
def J1(w,**q): return J(w,M(3),M(15),1,**q)
def J2(w,**q): return J(w,5,M(3),-1,**q)
def L1(w,top=True):
    R=[];T=[]
    for h in range(1,21):   # hour h: minutes 60h..60h+59 ; 19:00 .. 14:00 start, next hour follows
        g=pd.Series(np.nanmean(w.rg[:,60*h:60*h+60],axis=1)); z=g/g.rolling(20,min_periods=15).mean().shift(1); lim=z.rolling(250,min_periods=120).quantile(.8).shift(1); k=(z>lim).values if top else ((z<=lim)).values
        mv=lg(w.P[:,60*h],w.C[:,60*h+59]); nx=lg(w.P[:,60*h+61],w.P[:,60*h+120]); i=k&(mv!=0); R.append((-np.sign(mv)*nx)[i]); T.append(w.d[i])
    return np.concatenate(R),pd.DatetimeIndex(np.concatenate(T))
def daily(w):
    x=w.P[:,M(16)]; r=np.r_[np.nan,lg(x[:-1],x[1:])]; G=w.p.reshape(-1); k=np.arange(w.n)[:,None]*N+M(16)-np.arange(46,-1,-1)*30; k=np.maximum(k,0); a=np.abs(np.diff(np.log(G[k]),axis=1)).sum(1)*1e4; sm=np.abs(r)/a
    bz=lg(w.P[:,M(3)],x); qt=np.r_[np.nan,lg(x[:-1],w.P[1:,M(3)])]; nx=np.r_[lg(x[:-1],x[1:]),np.nan]; return pd.DataFrame(dict(x=x,r=r,sm=sm,bz=bz,qt=qt,nx=nx),index=w.d)
def D1(w,top=True):
    d=daily(w); m=d.sm.rolling(250,min_periods=120).median().shift(1); k=((d.sm>m) if top else (d.sm<=m))&m.notna()&d.nx.notna(); return (np.sign(d.r)*d.nx)[k].values,d.index[k]
def D2(w): d=daily(w); k=(d.bz*d.qt<0)&d.nx.notna(); return (np.sign(d.bz)*d.nx)[k].values,d.index[k]
def D3(w):
    d=daily(w); st=(d.x.rolling(50).mean()>d.x.rolling(200).mean()).astype(float); st[d.x.rolling(200).mean().isna()]=np.nan; r5=np.diff(np.log(w.p[::5]),prepend=np.nan).reshape(w.n,-1); rv=(pd.Series(np.nansum(r5**2,1),d.index).rolling(20).mean()*252)**.5; sv=((d.r/1e4)**2).ewm(halflife=20).mean().mul(252)**.5; O=[]
    for v in (rv,sv): h=st*np.minimum(.12/v,.85); y=h*d.nx-d_cost(h,w.cost); O.append(y)
    k=O[0].notna()&O[1].notna()&st.notna(); a,b=O[0][k],O[1][k]; return (a*(b.std()/a.std())-b).values,a.index
def d_cost(h,c): return h.diff().abs().fillna(0)*c/2
FORMS=dict(N1=N1,N2=N2,S1=S1,S2=S2,S3=S3,S4=S4,J1=J1,J2=J2,L1=L1,D1=D1,D2=D2,D3=D3)
