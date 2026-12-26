import sys;sys.dont_write_bytecode=True
import glob,pandas as pd,numpy as np
F='/home/user/w/run/r2/forced2/fills/'
r=pd.concat([x for x in (pd.read_parquet(f) for f in sorted(glob.glob(F+'b_*.parquet'))) if len(x)],ignore_index=True)
print(r.columns.tolist(),r.lag.value_counts().to_dict());r=r[r.lag==1].copy();r['d']=pd.to_datetime(r.tx,unit='ms').dt.floor('D');r['w']=.1/np.maximum(100,r.nset)
c=np.where(r.g>0,.0025,.001)+.0025;r['v']=r.raw-c;r.to_pickle('crash.pkl')
print(r.groupby(r.d.dt.year).agg(n=('v','size'),nset=('nset','median'),v=('v','mean'),qv=('qv','median'),w=('w','median'),pts=('v','sum'),g=('g','mean'),days=('d','nunique')))
s=(r.w*r.v).groupby(r.d).sum();k=pd.read_csv('/home/user/w/r/research/grand2/forced2/out/daily.csv',index_col=0,parse_dates=True).b_coin_pairs_unhedged;print('match',(s.reindex(k.index).fillna(0)-k).abs().max(),'2020+',100*s['2020':].sum()/5.5,'2022+',100*s['2022':].sum()/3.5)
# concurrency
z=r[r.ts>=1577836800000];ev=pd.concat([pd.Series(z.w.values,z.ts.values),pd.Series(-z.w.values,z.tx.values)]).groupby(level=0).sum().sort_index().cumsum();print('max used',ev.max(),pd.to_datetime(ev.idxmax(),unit='ms'))
print(pd.Series(s['2020':]).nlargest(15).mul(100).round(2).to_dict())
