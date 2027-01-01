"""T4, T1 own rebuild: weekly CFTC, 20-day breaks, front futures with contract-change days neutral (calendar list borrowed from six/c3/crowd)."""
import sys; sys.path.insert(0,'../info'); from lib import M,cl
import numpy as np,pandas as pd
from scipy.stats import rankdata
C='/tmp/binfo/cot/'; rng=np.random.default_rng(4)
y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c','adj']); y['date']=pd.to_datetime(y.date); y=y[(y.date<'2025-07-01')&(y.date>='2000')&y.m.isin(M)]
f=pd.read_parquet(C+'leg_fut.parquet'); a=pd.read_parquet(C+'leg_com.parquet'); print(list(f.columns)); E=[];Wk=[]
L='noncomm_positions_long';S='noncomm_positions_short'; lc=[c for c in f if c.startswith(L)][0]; sc=[c for c in f if c.startswith(S)][0]
for q in(f,a):
    q['code']=q.code.astype(str).str.zfill(6); q['d']=pd.to_datetime(q.d)
    for c in('oi',lc,sc): q[c]=pd.to_numeric(q[c],errors='coerce')
for m,codes in M.items():
    g=y[y.m==m].set_index('date'); p=g.adj if m in('DIA','IJR') else g.c; p=p[(p>0)&(p.index.weekday<5)]; p=p[~p.index.duplicated()]; r=np.log(p).diff().clip(-.25,.25); k=r.index.isin(cl.rolls(m,r.index)); r[k]=0; s=r.fillna(0).cumsum(); sd=r.rolling(60,min_periods=40).std()
    o=f[f.code.isin(codes)].drop_duplicates(['d','code']).merge(a[a.code.isin(codes)].drop_duplicates(['d','code'])[['d','code','oi',lc,sc]],on=['d','code'],suffixes=('','_c')).sort_values(['code','d']); o['P']=((o[lc+'_c']-o[sc+'_c'])-(o[lc]-o[sc]))/o.oi
    o['dO']=np.log(o.oi).groupby(o.code).diff(4); o['dP']=o.groupby('code').P.diff(); o=o.sort_values('oi').drop_duplicates('d',keep='last').sort_values('d').set_index('d'); 
    for c in('dO','dP'): o[c]=o[c]/o[c].rolling(52,min_periods=30).std().shift(1)
    o['av']=o.index+pd.Timedelta(days=6); z=o.set_index('av')[['dO','dP']]; z=z[~z.index.duplicated(keep='last')]
    up=(s>s.rolling(20).max().shift()); dn=(s<s.rolling(20).min().shift()); u=up&~(up.rolling(5).max().shift()>0); v=dn&~(dn.rolling(5).max().shift()>0); B=u.astype(int)-v.astype(int); y20=((s.shift(-20)-s)/sd/20**.5).clip(-4,4); y5=((s.shift(-5)-s)/sd/5**.5).clip(-4,4); zz=z.reindex(s.index,method='ffill',tolerance=pd.Timedelta(days=12))
    i=B[B!=0].index; E.append(pd.DataFrame(dict(D=i,m=m,O=zz.dO[i].values,P=(zz.dP[i]*B[i]).values,y=(y20[i]*B[i]).values))); w=s.index[s.index.searchsorted(z.index[z.index<s.index[-1]])]; Wk.append(pd.DataFrame(dict(D=w,m=m,P=zz.dP.reindex(w).values,y=y5.reindex(w).values)))
def link(e,c):
    e=e.dropna(subset=[c,'y']); x=rankdata(e[c]);z=rankdata(e.y); x=(x-x.mean())/x.std(); z=(z-z.mean())/z.std(); u,i=np.unique(e.D.dt.to_period('M').astype(str),return_inverse=True); n=len(u); S=np.bincount(i,x*z); N=np.bincount(i); j=rng.integers(0,n,(2000,n)); return '%+.3f (%.3f) n %d'%((x*z).mean(),(S[j].sum(1)/N[j].sum(1)).std(),len(e))
E=pd.concat(E); W=pd.concat(Wk)
for nm,e,c in(('T4 open contracts at breaks',E,'O'),('T1b at breaks',E,'P'),('T1 next 5 days',W,'P')): print(nm,'to 2012',link(e[e.D<'2013'],c),'| 2013 on',link(e[e.D>='2013'],c))
