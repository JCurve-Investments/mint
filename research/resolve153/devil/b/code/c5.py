"""C5: class 3 forecasts with my own regression (log range variance on day, week, month averages; refitted every quarter on all earlier days). QLIKE loss, base minus new, plus = better."""
import numpy as np,pandas as pd
from pandas.tseries.offsets import BDay
S='/home/user/wt/ll06yn/research/timemachine/data/store/';Y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet');Y['date']=pd.to_datetime(Y.date);assert Y.date.max()<pd.Timestamp('2025-07-01')
OLD="ZW=F ZC=F ZS=F CT=F SB=F KC=F LE=F CL=F NG=F HO=F HG=F 6E=F 6J=F 6B=F 6A=F ZN=F ZB=F SPY".split();EV="ZT=F ZF=F ZN=F ZB=F 6B=F 6A=F 6C=F 6S=F 6N=F 6M=F PL=F PA=F HG=F CL=F DIA MDY IJR VNQ XLF XLU KRE XHB XLK EURJPY=X NZDUSD=X USDCAD=X USDCHF=X USDNOK=X USDSEK=X".split()
rel=pd.DatetimeIndex(sorted({pd.Timestamp(t[:10]) for k in ('cpi','nfp','fomc') for t in pd.read_csv(f'{S}e_{k}_release.csv.gz').t.astype(str)}))
vx=pd.read_csv('/tmp/e8/raw/r153_info/VIXCLS.csv',index_col=0,parse_dates=True).iloc[:,0].astype(float).dropna();vx=vx[vx.index<'2025-07-01']
def fr(g):
    g=g.set_index('date').sort_index();g=g[~g.index.duplicated()];g=g[(g[['o','h','l','c']]>0).all(axis=1)&(g.h>=g.l)];v=np.log(g.o/g.c.shift(1)).clip(-1,1)**2+np.log(g.h/g.l)**2/(4*np.log(2));r=np.log(g.c).diff()
    return pd.DataFrame(dict(v=np.maximum(v,np.maximum(r.rolling(250,min_periods=60).var().bfill()*.01,1e-8)))).dropna()
def mk(m):return fr(Y[Y.m==m])
def coin():x=pd.read_parquet('/tmp/e8/raw/income/coins.parquet');x['date']=pd.to_datetime(x.date);x=x[(x.s=='BTCUSDT')&(x.date<'2025-07-01')];return fr(x)
sp,dx=mk('^GSPC').v,mk('DX-Y.NYB').v
def gain(d,extra,lag,first=1000):
    v=d.v;y=v.shift(-1);B=pd.DataFrame({'c':1.}|{k:np.log(v.rolling(k).mean()) for k in (1,5,22)});al=lambda s:s.reindex(s.index.union(d.index)).ffill(limit=3).shift(lag).reindex(d.index);E={}
    nxt=pd.Series(d.index,d.index).shift(-1)
    if 'rel' in extra:
        n=d.index+(pd.Timedelta(days=1) if d.index.dayofweek.max()>5 else BDay(1));E['rel']=np.isin(n,rel).astype(float)
    if 'vix' in extra:E['vix']=al(2*np.log(vx));E['dv']=al(np.log(vx/vx.shift(5)))
    if 'mkt' in extra:E['sp']=al(np.log(sp.rolling(22).mean()));E['dx']=al(np.log(dx.rolling(22).mean()))
    X=B.join(pd.DataFrame(E,index=d.index));k=X.notna().all(axis=1)&y.notna();X,yy=X[k],y[k];out=[]
    for Q in (X[B.columns],X):
        f=np.full(len(yy),np.nan);A=Q.values;t=yy.values;ly=np.log(t)
        for i in range(first,len(t),63):be=np.linalg.lstsq(A[:i-1],ly[:i-1],rcond=None)[0];h=np.exp(A[:i-1]@be);f[i:i+63]=np.exp(A[i:i+63]@be)*(t[:i-1]/h).mean()
        q=t/f;out.append(pd.Series(q-np.log(q)-1,yy.index))
    return (out[0]-out[1]).dropna()
def bl(s,L=60):s=s.dropna();k=np.arange(len(s))//L;g=(s-s.mean()).groupby(k).sum();return s.mean(),(g**2).sum()**.5/len(s)
new=sorted(m for m in Y[Y.kind=='other'].m.unique() if m not in OLD and len(mk(m))>2500)[:12]
def lag(m):return 1 if m[0]=='^' or m.endswith('=X') else 0
for nm,ms,ex in (('S6-H5 all 29 of theirs (added after the 12)',[m for m in EV if (Y.m==m).any()],('rel',)),('S6-H5 release tomorrow, first 12 of their 29',sorted(EV and [m for m in EV if (Y.m==m).any()])[:12],('rel',)),('VV-FULL without own volume, first 12 unused',new,('rel','vix','mkt')),('VV-FULL without the fear index',new,('rel','mkt'))):
    L={m:gain(mk(m),ex,lag(m)) for m in ms};P=pd.DataFrame(L).mean(axis=1);a,e=bl(P);print(f"{nm}: {a:+.4f} ({e:.4f}), better in {sum(v.mean()>0 for v in L.values())}/{len(L)}; to 2012 {bl(P[:'2012'])[0]:+.4f}, since {bl(P['2013':])[0]:+.4f}; ",{m:round(v.mean(),4) for m,v in L.items()})
    for m,d in (('Bitcoin',coin()),('gold GC=F',mk('GC=F')),('gold GLD',mk('GLD'))):
        g=gain(d,ex,0,1000 if m!='Bitcoin' else 700);a,e=bl(g);print(f'    {m}: {a:+.4f} ({e:.4f}), {len(g)} days from {g.index[0].date()}')

import json;t=json.load(open('/tmp/e8/raw/r153_risk/out/S6-H5.json'));e=t['new']['each'];w=sorted(e)[:12];print('their own gains on my 12:',{m:round(e[m],4) for m in w},'average',round(np.mean([e[m] for m in w]),4))
