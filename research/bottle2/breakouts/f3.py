"""F3: spot coins January 2018 to May 2020, taker share alone. One series per coin: the quote with more dollar volume; bitcoin quotes turned into dollars."""
import pandas as pd,numpy as np; rng=np.random.default_rng(0); D=pd.Timedelta(days=1)
X=pd.read_parquet('/tmp/bk/sp/h.parquet'); X['s']=X.s.astype(str); P,V,T=[X.pivot(index='t',columns='s',values=c) for c in('c','v','tb')]
f=lambda Z,h:Z[Z.index.hour==h]; dd=lambda Z:Z.resample('1D',closed='right',label='right').sum(min_count=20)
d0,d10=f(P,0),f(P,1); d10.index=d10.index-pd.Timedelta(hours=1); d10=d10.reindex(d0.index); dv0=dd(V).reindex(d0.index); tb0=dd(T).reindex(d0.index); B=d0.BTCUSDT; B1=d10.BTCUSDT
C={}
for s in P:
    q='USDT' if s.endswith('USDT') else 'BTC'; b=s[:-len(q)]
    if b in('BTC','ETH','') or s=='BTCUSDT': continue
    m=(1 if q=='USDT' else B); vol=(dv0[s]*m).loc['2018':'2020-05'].sum()
    if b not in C or vol>C[b][0]: C[b]=(vol,s,q)
mk=lambda Z,M:pd.DataFrame({b:Z[s]*(1 if q=='USDT' else M) for b,(v,s,q) in C.items()})
d,d1,dv=mk(d0,B),mk(d10,B1),mk(dv0,B); tk=pd.DataFrame({b:2*tb0[s].rolling(5).sum()/dv0[s].rolling(5).sum()-1 for b,(v,s,q) in C.items()})
sd=np.log(d).diff().rolling(30,min_periods=20).std(); liq=dv.rolling(60,min_periods=60).median()>1e6; R=(d1.shift(-1)/d1-1).clip(-.95,5)
def ev(side):
    e=d>d.shift(1).rolling(20,min_periods=20).max() if side>0 else d<d.shift(1).rolling(20,min_periods=20).min()
    e=e&~(e.shift(1).rolling(10,min_periods=1).max().fillna(0)>0)&liq; E=e.stack(); E=E[E].reset_index().iloc[:,:2]; E.columns=['t','s']; E['taker']=[tk.at[t,s] for t,s in zip(E.t,E.s)]; E['v']=[sd.at[t,s] for t,s in zip(E.t,E.s)]; E=E.dropna().reset_index(drop=True); o=[]; T_=E.t.values; v=E.taker.values
    for i in range(len(E)): j=np.searchsorted(T_,T_[i]); k=max(0,j-60); o.append((v[k:j]<v[i]).mean() if j-k>=20 else np.nan)
    E['r']=o; q=d1.ffill(); E['f']=[np.log(q[s].asof(t+20*D)/d1.at[t,s])/v/20**.5 for t,s,v in zip(E.t,E.s,E.v)]; return E[(E.t>='2018-01-01')&(E.t<='2020-05-31')]
def link(E,ctl=()):
    x=E.dropna(); m=x.t.dt.to_period('M'); x=x[m.groupby(m).transform('size')>=5]; m=x.t.dt.to_period('M'); r=lambda c:(x[c].groupby(m).rank(pct=True)-.5).values; p,q=r('r'),r('f')
    if ctl: K=np.c_[tuple(r(c) for c in ctl)]; p=p-K@np.linalg.lstsq(K,p,rcond=None)[0]; q=q-K@np.linalg.lstsq(K,q,rcond=None)[0]
    g=list(pd.Series(m.values).groupby(m.values).indices.values()); c=lambda i:np.corrcoef(p[i],q[i])[0,1]; b=[c(np.concatenate([g[k] for k in rng.integers(0,len(g),len(g))])) for _ in range(1000)]; return f'{c(np.arange(len(p))):+.3f} ({np.std(b):.3f}) n={len(p)}, {len(g)} months'
U,W=ev(1),ev(-1); E=pd.concat([U,W]); print(len(C),'coins; events',len(U),len(W)); print('highs',link(U),'| lows',link(W)); print('swing equal: highs',link(U,('v',)),'| lows',link(W,('v',)))
def rb(E,cost=.001,flip=None):
    A=np.zeros(d.shape); S=E.r.values if flip is None else flip
    for t,s,r,v in zip(E.t,E.s,S,E.v):
        i=d.index.get_loc(t)
        if r>.5: A[i:i+20,d.columns.get_loc(s)]=1/v
    ok0=R.notna().values; A=np.where(ok0,A,0); K=np.where(ok0&liq.values,1/np.maximum(np.nan_to_num(sd.values,nan=9),.01),0.); K=np.where(ok0,K[np.arange(len(K))//7*7],0.); n=lambda x:x/np.maximum(x.sum(1),1e-12)[:,None]; ok=((A>0).sum(1)>=3)&((K>0).sum(1)>=20); w=np.where(ok[:,None],.5*n(A)-.5*n(K),0.); tr=np.abs(np.diff(w,axis=0,prepend=0*w[:1])).sum(1); return pd.Series((w*R.fillna(0).values).sum(1)-cost*tr,d.index)['2018':'2020-06-19'],ok
def sh(n,x): m=x.groupby(x.index.to_period('M')).sum(); e=x.cumsum(); print(f'{n:20s} {36500*x.mean():+.1f} ({1200*m.std()/len(m)**.5:.1f}) a year, swing {100*x.std()*365**.5:.0f}, worst fall {100*(e.cummax()-e).max():.0f}',{y:round(100*v) for y,v in x.groupby(x.index.year).sum().items()})
x,ok=rb(E); sh('R-B',x); sh('double cost',rb(E,.002)[0]); sh('highs only',rb(U)[0]); z=[36500*rb(E,flip=rng.permutation(E.r.values))[0].mean() for _ in range(20)]; print('shuffled',np.mean(z).round(1),np.std(z).round(1))
