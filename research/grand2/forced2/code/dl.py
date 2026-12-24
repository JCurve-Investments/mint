"""Fetch 1-minute month files -> one array per market and month (coins x minutes x open, high, low, close, dollar volume, trades). usage: dl.py a|b FROM TO"""
import sys;from common import *
from concurrent.futures import ThreadPoolExecutor
import pyarrow.csv as pc,pyarrow as pa
pa.set_cpu_count(1)
def one(a):
    k,s,m=a;t0,T=month_t0(m);out=np.full((T,6),np.nan,'f4');b=fetch(f"{BASE}{'futures/um' if k!='b' else 'spot'}/monthly/klines/{s}/1m/{s}-1m-{m}.zip")
    if b is None: return out
    t=pc.read_csv(pa.BufferReader(rows(b)),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=['f0','f1','f2','f3','f4','f7','f8']))
    ts=t['f0'].to_numpy()
    if ts[0]>10**14: ts=ts//1000     # spot files in microseconds from 2025
    i=(ts-t0)//60000;ok=(i>=0)&(i<T);out[i[ok]]=np.stack([t[c].to_numpy().astype('f4') for c in('f1','f2','f3','f4','f7','f8')],1)[ok];return out
if __name__=='__main__':
    k,a,z=sys.argv[1:4];U=json.load(open(DD+'universe.json'))[k]
    for m in sorted(U):
        f=DD+f'{k}_{m}'
        if not a<=m<=z or os.path.exists(f+'.npy'): continue
        S=[u[0] for u in U[m]];t0,T=month_t0(m);A=np.lib.format.open_memmap(f+'.tmp',mode='w+',dtype='f4',shape=(len(S),T,6))
        with ThreadPoolExecutor(6) as ex:
            for i,o in enumerate(ex.map(one,[(k,s,m) for s in S])): A[i]=o
        miss=[s for i,s in enumerate(S) if np.isnan(A[i,:,3]).all()];A.flush();del A;json.dump(dict(syms=S,t0=t0,miss=miss),open(f+'.json','w'));os.rename(f+'.tmp',f+'.npy');print(k,m,len(S),'no file',miss,time.strftime('%X'),flush=True)
