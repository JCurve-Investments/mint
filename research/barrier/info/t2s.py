"""T2 second design. usage: t2s.py (prints development, then exam once)"""
from lib import *
q=pd.read_parquet('/tmp/core/income/coins.parquet'); Q=q[q.s.isin(['BTCUSDT','ETHUSDT','XRPUSDT','LTCUSDT'])].assign(k=lambda d:d.s.str[:3]).pivot_table(index='date',columns='k',values='c'); y=pd.read_parquet('/tmp/e8/raw/tech1/yahoo.parquet',columns=['date','m','c'])
L=np.log(Q).sort_index(); A={};Y={};W=None
for c in('ETH','XRP','LTC'):
    a,b=[pd.read_parquet(f'/tmp/binfo/bfx/wk_{c}_{s}.parquet').set_index('w').v for s in('long','short')]; n=(a-b); W=pd.date_range('2016-11-07','2025-06-30',freq='7D'); n=n.reindex(W).ffill(limit=1); A[c]=z52(n.diff()); rel=(L[c]-L.BTC).reindex(pd.date_range(L.index[0],L.index[-1])).ffill(limit=2); f=rel.shift(-7)-rel; sd=f.shift(8).rolling(182,min_periods=90).std(); Y[c]=(f/sd).clip(-4,4).reindex(W)   # label W = Monday 00:00; its daily close is one day later
A=pd.DataFrame(A);Y=pd.DataFrame(Y)
for n,z in(('dev to 2020',slice(None,'2020')),('EXAM 2021-25',slice('2021',None))):
    led('T2s',n+' MAIN three coins, week ahead, less Bitcoin',plink(A[z].values,Y[z].values,lo=10)); 
    for c in A: led('T2s',f'{n} {c}',plink(A[z][[c]].values,Y[z][[c]].values,lo=10))
