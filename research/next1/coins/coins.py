import sys; sys.path[:0]=['/home/user/mint/research/engines','/home/user/mint/research/institute']
from spec import *; import numpy as np,pandas as pd,concurrent.futures as cf,pickle,os
BAD={'USDC','TUSD','BUSD','PAX','USDS','DAI','FDUSD','USDP','EUR','GBP','AUD','WBTC','BTCB','PAXG','XAU','BTCDOM','DEFI','UST','USTC','BTC','STETH','FRAX','SUSD'}
def load():
    A=pd.read_parquet('/tmp/bk/sp/h.parquet'); A['s']=A.s.astype(str); A=A[A.t<'2020-06-01']; B=pd.read_parquet('/tmp/bk/um/h.parquet'); B['s']=B.s.astype(str)
    b=A[A.s=='BTCUSDT'].set_index('t').c; q=A[A.s.str.endswith('BTC')].copy(); q['c']*=b.reindex(q.t).values; q['v']*=b.reindex(q.t).values; q['k']=q.s.str[:-3]; u=A[A.s.str.endswith('USDT')].copy(); u['k']=u.s.str[:-4]
    B['k']=B.s.str[:-4].str.replace(r'^1000(000)?','',regex=True); B.loc[B.s.str.startswith('1000'),'c']/=B.s.str.extract(r'^(1000(?:000)?)')[0].astype(float)[B.s.str.startswith('1000')]
    P={}; V={}
    for k in set(B.k)|set(u.k)|set(q.k):
        if k in BAD: continue
        P[k]=None
    gu={k:x.set_index('t') for k,x in u.groupby('k')}; gq={k:x.set_index('t') for k,x in q.groupby('k')}; gb={k:x.sort_values('t').drop_duplicates('t').set_index('t') for k,x in B.groupby('k')}
    I=pd.date_range('2017-10-01 01:00','2025-06-30 23:00',freq='h'); I6=I[I.hour%6==0]
    for k in list(P):
        c=pd.Series(np.nan,I); v=pd.Series(0.,I)
        for g in (gq,gu,gb): # contract preferred, then dollar, then bitcoin quote
            if k in g: x=g[k][['c','v']].reindex(I); 
            else: continue
            c=x.c.where(x.c.notna(),c); v=v.add(x.v.fillna(0))
        c=c.where(c>0); f,l=c.first_valid_index(),c.last_valid_index()
        if f is None: continue
        # splice between quotes can jump on renamed tickers: drop a coin if an hourly move over 5x stays
        c=c[f:l].ffill(); P[k]=c.reindex(I6); V[k]=v.resample('1D',closed='right',label='right').sum()
    P={k:x for k,x in P.items() if x is not None}; return pd.DataFrame(P),pd.DataFrame(V)
fn='/tmp/bk/coins_p.pkl'
if not os.path.exists(fn): pickle.dump(load(),open(fn,'wb'))
P,V=pickle.load(open(fn,'rb'))
def one_coin(k):
    p=P[k].dropna(); p=p[p.index>=p.index[p.index.hour==0][0]]; n=(len(p)-1)//4*4; p=p.iloc[:n+1]
    if n<4*250: return k,None
    W=dict(asset='btc',p=p.values.astype(float)); w,VV=weights(W); return k,pd.DataFrame(dict(w=w['E1'],v=VV,r=p.values[1:]/p.values[:-1]-1),index=p.index[:-1])
if __name__=='__main__':
    med=V.rolling(60,min_periods=60).median(); age=P.notna()[P.index.hour==0].cumsum(); ms=pd.date_range('2018-01-01','2025-06-01',freq='MS'); L={}
    for t in ms:
        el=[k for k in P if k in med and t in age.index and age.at[t,k]>=250 and P[k].get(t,np.nan)==P[k].get(t,np.nan)]; L[t]=med.loc[t,el].dropna().nlargest(20).index.tolist()
    names=sorted({k for x in L.values() for k in x}); print(len(P),'coins,',len(names),'ever in the top 20; ten from',next(t for t in ms if len(L[t])>=10).date())
    with cf.ProcessPoolExecutor(3) as ex: R=dict(ex.map(one_coin,names,chunksize=4))
    pickle.dump((L,R),open('/tmp/bk/coins_r.pkl','wb'))
    j=[(k,x.r.abs().max().round(2),str(x.r.abs().idxmax())[:13]) for k,x in R.items() if x is not None and x.r.abs().max()>1]; print('jumps over 100% in six hours:',j)
