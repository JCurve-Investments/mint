from my import *
import glob
ex={'eurchf','eurgbp'}; S=[f.split('/')[-1][:-8] for f in sorted(glob.glob('/tmp/g7/h/*.parquet'))]
def z(c,bar):
    r=np.log(c).diff(); 
    dt=pd.Series(c.index,c.index).diff(); gap=dt>pd.Timedelta(bar)*1.01 if bar!='1D' else dt>pd.Timedelta(days=5)
    s=(r**2).ewm(halflife=20).mean()**.5; pos=sum((np.log(c/c.shift(L))/(s*L**.5)).clip(-1,1) for L in(20,25,30,35,40))/5
    q=(pos.shift()*r/s.shift()).where(~gap); q=q.replace([np.inf,-np.inf],np.nan).dropna(); q=q.clip(-20,20); g=q.groupby(q.index.to_period('Q')); return (g.sum()/np.sqrt(g.apply(lambda v:(v**2).sum()))).where(g.size()>=(40 if bar=='1D' else 100))
R=[]
for s in S:
    d=ny(s).c
    if s in('udxusd','etxeur'): d=d[:'2018-12-13']
    if s=='grxeur': d=d[:'2020-06-12']
    r=np.log(d).diff(); d=d[~((r.abs()>.03)&(r.shift(-1).abs()>.03))]
    F=pd.concat([z(d.resample(b).last().dropna(),b) for b in('5min','30min','3h')],axis=1).mean(axis=1,skipna=False)
    dd=d.copy(); dd.index=dd.index+pd.Timedelta(hours=7); dd=dd.resample('1D').last().dropna(); dd=dd[dd.index.dayofweek<5]; R.append(pd.DataFrame(dict(m=s,F=F,S=z(dd,'1D'))))
R=pd.concat(R); R.to_pickle('/tmp/rev_l.pkl')
