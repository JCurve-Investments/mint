"""Description only: how did coins do from day 30 to day 365 of age against Bitcoin and against older coins? And how many contracts stopped trading?"""
import json,numpy as np,pandas as pd
R='/tmp/e8/raw/fund1_info'; p=pd.read_parquet(f'{R}/perps.parquet'); C=p.pivot_table(index='date',columns='s',values='c'); V=p.pivot_table(index='date',columns='s',values='qv'); S=json.load(open(f'{R}/spot_first.json'))
last=V.where(V>0).apply(lambda x:x.last_valid_index()); o=dict(contracts=int(C.shape[1]),stopped_trading=int((last<pd.Timestamp('2025-06-29')).sum()))
C=C.where(V>0); f=pd.Series({s:min(C[s].first_valid_index(),pd.Timestamp(S[s]+'-01') if S.get(s) else pd.Timestamp('2100')) for s in C}); P=C.ffill(); N=[]
for s in C:
    a,z=f[s]+pd.Timedelta(days=30),f[s]+pd.Timedelta(days=365)
    if a<pd.Timestamp('2021-01-01') or z>pd.Timestamp('2025-06-30') or a not in P.index or not np.isfinite(P[s][a]): continue
    old=[k for k in C if k!='BTCUSDT' and f[k]<a-pd.Timedelta(days=335) and np.isfinite(C[k].get(a,np.nan))]; N.append((P[s][z]/P[s][a],P.BTCUSDT[z]/P.BTCUSDT[a],np.median(P.loc[z,old]/P.loc[a,old]) if old else np.nan))
N=pd.DataFrame(N,columns='new btc old'.split()); o|=dict(n=len(N),median_new=float(N.new.median()-1),mean_new=float(N.new.mean()-1),median_old=float(N.old.median()-1),behind_btc=float((N.new<N.btc).mean()),behind_typical_old=float((N.new<N.old).mean()))
print(o); json.dump(o,open('/home/user/mint/research/fundamental/info/results_describe.json','w'),indent=1)
r=json.load(open('/home/user/mint/research/fundamental/info/results.json')); r['coins_description']=o; json.dump(r,open('/home/user/mint/research/fundamental/info/results.json','w'),indent=1)
