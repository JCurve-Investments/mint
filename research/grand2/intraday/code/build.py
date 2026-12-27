"""One parquet per month: full 5m grid x (universe of m and of m+1). Columns ts,sym,open,high,low,close,qvol,tbshare,trades,prem,rank."""
import json,io,zipfile,sys,os,numpy as np,pandas as pd,pyarrow as pa,pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor
from dl import get,BV,D
U=json.load(open(D+'universe.json'));ms=sorted(U)
def nxt(m): return str(pd.Period(m)+1)
def load(kind,s,m,cols):
    b=get(BV+f'data/futures/um/monthly/{kind}/{s}/5m/{s}-5m-{m}.zip')
    if b is None: return None
    z=zipfile.ZipFile(io.BytesIO(b)); raw=z.read(z.namelist()[0])
    x=pd.read_csv(io.BytesIO(raw),header=None,usecols=cols,skiprows=1 if raw[:4]==b'open' else 0).to_numpy(float)
    return x
allm=['2020-01']+ms
for m in allm:
    f=D+f'panel/{m}.parquet'
    if os.path.exists(f): continue
    rk={s:r for s,_,r in U.get(m,[])}
    syms=sorted(set(rk)|{s for s,_,_ in U.get(nxt(m),[])}|{'BTCUSDT','ETHUSDT'})
    t0=pd.Timestamp(m+'-01').value//10**9 if pd.Timestamp(m+'-01').unit=='ns' else int(pd.Timestamp(m+'-01').timestamp())
    t0=int(pd.Timestamp(m+'-01',tz='UTC').timestamp());T=pd.Period(m).days_in_month*288
    def one(s):
        k=load('klines',s,m,[0,1,2,3,4,7,8,10]);p=load('premiumIndexKlines',s,m,[0,4])
        A=np.full((T,8),np.nan,'f4')
        if k is not None:
            i=((k[:,0]/1000-t0)/300).round().astype(int);ok=(i>=0)&(i<T);i=i[ok];k=k[ok]
            q=k[:,5];A[i,0:4]=k[:,1:5];A[i,4]=q;A[i,5]=np.where(q>0,k[:,7]/np.where(q>0,q,1),np.nan);A[i,6]=k[:,6]
        if p is not None:
            i=((p[:,0]/1000-t0)/300).round().astype(int);ok=(i>=0)&(i<T);A[i[ok],7]=p[ok,1]
        return s,A,k is None,p is None
    with ThreadPoolExecutor(12) as ex: R=list(ex.map(one,syms))
    M=np.concatenate([r[1] for r in R])
    ts=np.tile(np.arange(T)*300+t0,len(syms)).astype('int64')
    cols={'ts':pa.array(ts*1000,pa.timestamp('ms')),'sym':pa.DictionaryArray.from_arrays(pa.array(np.repeat(np.arange(len(syms)),T).astype('int32')),pa.array(syms))}
    for j,n in enumerate(['open','high','low','close','qvol','tbshare','trades','prem']): cols[n]=pa.array(M[:,j],from_pandas=True)
    cols['rank']=pa.array(np.repeat([rk.get(s,0) for s in syms],T).astype('int16'))
    pq.write_table(pa.table(cols),f+'.tmp',compression='zstd');os.replace(f+'.tmp',f)
    print(m,len(syms),'no kline',[r[0] for r in R if r[2]],'no prem',len([r[0] for r in R if r[3]]),'nan share',round(float(np.isnan(M[:,3]).mean()),4),flush=True)
