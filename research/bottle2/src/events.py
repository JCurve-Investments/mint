import pandas as pd,numpy as np,hashlib
X=pd.read_parquet('/tmp/bk/um/h.parquet'); X['s']=X.s.astype(str)
P=X.pivot(index='t',columns='s',values='c').astype('float32'); V=X.pivot(index='t',columns='s',values='v').astype('float32'); T=X.pivot(index='t',columns='s',values='tb').astype('float32')
P.to_pickle('/tmp/bk/um/P.pkl'); 
d=P[P.index.hour==0]; d1=P[P.index.hour==1]; dv=V.resample('1D',closed='right',label='right').sum(min_count=20); tb=T.resample('1D',closed='right',label='right').sum(min_count=20)
for n,x in dict(d=d,d1=d1,dv=dv,tb=tb).items(): x.to_pickle(f'/tmp/bk/um/{n}.pkl')
hi=d.shift(1).rolling(20,min_periods=20).max(); e=(d>hi); prev=e.shift(1).rolling(10,min_periods=1).max().fillna(0)>0; liq=dv.rolling(60,min_periods=60).median().reindex(d.index)>10e6
E=(e&~prev&liq); E=E.drop(columns=[c for c in('BTCUSDT','ETHUSDT') if c in E]); E=E.stack(); E=E[E].reset_index()[['t','s']]; E.columns=['t','s']; E=E[E.t>='2021-12-12']; print(len(E),E.s.nunique(),E.groupby(E.t.dt.year).size()); E.to_parquet('/tmp/bk/um/ev.parquet')
