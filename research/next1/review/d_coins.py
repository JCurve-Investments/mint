"""D: own build. Bitcoin half against Bitcoin + large coins. Only the 20 books (engines/spec.py weights) are taken over"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/engines'); import numpy as np,pandas as pd,re,os,spec
from concurrent.futures import ProcessPoolExecutor as PE
END=pd.Timestamp('2025-06-30 18:00'); IX=pd.date_range('2017-10-02','2025-06-30 18:00',freq='6h'); FI=pd.date_range('2017-10-01 01:00','2025-06-30 23:00',freq='h')
NO=set('USDC TUSD BUSD PAX USDS USDSB DAI FDUSD USDP SUSD UST USTC EUR GBP AUD TRY PAXG XAU XAUT WBTC BTCB BTCST BTCDOM DEFI BLUEBIRD FOOTBALL BTC STETH BETH RAY'.split())-{'RAY'}
def load():
    s=pd.read_parquet('/tmp/bk/sp/h.parquet'); u=pd.read_parquet('/tmp/bk/um/h.parquet'); s['s']=s.s.astype(str); u['s']=u.s.astype(str); bt=s[s.s=='BTCUSDT'].drop_duplicates('t').set_index('t').c.reindex(FI).ffill(); P={}; V={}; F={}
    print('check volume unit: BTC contract median hourly v',u[u.s=='BTCUSDT'].v.median(),' 1000SHIB',u[u.s=='1000SHIBUSDT'].v.median()); 
    C={}
    for k,x in u.groupby('s'):
        if not k.endswith('USDT'): continue
        m=re.match(r'(1000000|1000)?(.+)USDT$',k); b=m.group(2)
        if b in NO: continue
        y=x.drop_duplicates('t').set_index('t'); C.setdefault(b,[]).append(('c',y.c/float(m.group(1) or 1),y.v))
    for k,x in s.groupby('s'):
        y=x.drop_duplicates('t').set_index('t')
        if k.endswith('USDT'): b,c,v=k[:-4],y.c,y.v
        elif k.endswith('BTC'): b=k[:-3]; c=y.c*bt.reindex(y.index); v=y.v*bt.reindex(y.index)
        else: continue
        if b in NO or re.search(r'(UP|DOWN|BULL|BEAR)$',b) and b not in('JUP','SUPER'): continue
        C.setdefault(b,[]).append(('u' if k.endswith('USDT') else 'q',c,v))
    for b,L in C.items():
        p=pd.Series(np.nan,FI); v=pd.Series(0.,FI)
        for kind in 'quc':
            for kk,c,vv in L:
                if kk==kind: c=c[c>0].reindex(FI); p=c.where(c.notna(),p); v=v.add(vv.reindex(FI).fillna(0))
        if p.notna().sum()<24*200: continue
        P[b]=p; V[b]=v
    return P,V
def job(a):
    k,p=a; f,l=p.first_valid_index(),p.last_valid_index(); q=p.ffill()[f:l].reindex(IX).dropna(); q=q[q.index>=q.index[q.index.hour==0][0]]; n=(len(q)-1)//4*4
    if n<1000: return k,None
    w,v=spec.weights(dict(asset='btc',p=q.values[:n+1].astype(float))); fresh=p.notna().rolling(24,min_periods=1).sum().reindex(q.index[:n+1]).values>=12  # half of the last day's hours were really traded
    r=q.values[1:n+1]/q.values[:n]-1; return k,pd.DataFrame(dict(w=w['E1'],v=v,r=r,a=fresh[:-1],b=fresh[1:]),index=q.index[:n]),l
def main():
    P,V=load(); D=pd.DataFrame({k:v.resample('1D',closed='right',label='right').sum() for k,v in V.items()}); A=pd.DataFrame({k:p.notna().resample('1D',closed='right',label='right').max() for k,p in P.items()}).astype(float); med=D.rolling(60).median(); age=A.cumsum(); today=A
    with PE(3) as e: R=dict((x[0],x[1:]) for x in e.map(job,P.items(),chunksize=8))
    T={}
    for t in pd.date_range('2018-01-01','2025-06-01',freq='MS'):
        c=[k for k in P if age.at[t,k]>=250 and today.at[t,k]>0 and R[k][0] is not None]; T[t]=med.loc[t,c].nlargest(30).index.tolist()
    return R,T
fn='/tmp/rv/d.pkl'
if __name__=='__main__':
    if not os.path.exists(fn): pd.to_pickle(main(),fn)
    R,T=pd.read_pickle(fn); print('ever in the ten:',len({k for x in T.values() for k in x[:10]})); [print(t.date(),T[t][:10]) for t in list(T)[6::12]]
