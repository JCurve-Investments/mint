"""X2 data: 15-minute bars of Binance perpetuals in none of the earlier three sets, to June 2025."""
import io,re,sys,time,zipfile,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
R='/tmp/e8/raw'; V='https://data.binance.vision/data/futures/um/monthly/klines/'
seen=set(pd.read_parquet(f'{R}/r153_micro/k15.parquet',columns=['s']).s.unique())|set(pd.read_parquet(f'{R}/r153_micro/f15_perp.parquet',columns=['s']).s.unique())|{x+'USDT' for x in 'BTC ETH XRP BNB LTC ADA SOL DOGE LINK'.split()}
BAD='^(?:USDC|BUSD|TUSD|USDP|FDUSD|EUR|GBP|PAXG|DAI|USD1|XAUT|USTC|SUSD|USDE|DEFI|BTCDOM|BLUEBIRD|FOOTBALL)'
P=pd.read_parquet(f'{R}/income/perp.parquet',columns=['s','date','qv']);P['date']=pd.to_datetime(P.date);P=P[(P.date<'2025-07-01')&~P.s.str.contains(BAD)]
g=P.groupby('s').agg(a=('date','min'),z=('date','max'),q=('qv','median'),n=('date','size'))
S=g[~g.index.isin(seen)&(g.a<'2024-07-01')&(g.n>=300)].sort_values('q',ascending=False).index[:60]
print(len(seen),len(S),list(S))
def f(j):
    for k in range(4):
        try: x=urllib.request.urlopen(f'{V}{j[0]}/15m/{j[0]}-15m-{j[1]}.zip',timeout=60).read();break
        except urllib.error.HTTPError as e:
            if e.code==404:return None
        except Exception: time.sleep(1)
    else: return 'fail'
    z=zipfile.ZipFile(io.BytesIO(x));a=pd.read_csv(z.open(z.namelist()[0]),header=None,dtype=str,usecols=[0,4]);a=a[a[0].str.isdigit()]
    return pd.DataFrame(dict(s=j[0],t=(a[0].astype('int64')//60000).astype('int32'),c=a[4].astype('float32')))
J=[(s,str(m)) for s in S for m in pd.period_range(max(g.a[s],pd.Timestamp('2020-01-01')),min(g.z[s],pd.Timestamp('2025-06-30')),freq='M')]
with ThreadPoolExecutor(8) as ex: r=list(ex.map(f,J))
print('files',len(J),'failed',sum(isinstance(x,str) for x in r),'missing',sum(x is None for x in r))
d=pd.concat([x for x in r if isinstance(x,pd.DataFrame)]);assert d.t.max()*60<pd.Timestamp('2025-07-01').timestamp();d.to_parquet(f'{R}/r153_devilb/k15x.parquet');print(d.s.nunique(),len(d))
