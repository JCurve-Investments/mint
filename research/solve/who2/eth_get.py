"""Ethereum, every second Wednesday, 3 columns: receiver, value, gas used. Keeps plain coin transfers (21000 gas) of 1 ETH or more."""
import sys;sys.path.insert(0,'/home/user/mint/research/solve/who2')
import xrp_get as X,re,os,time,datetime as dt,numpy as np,pyarrow.parquet as pq,pyarrow.compute as pc,pyarrow as pa
from concurrent.futures import ThreadPoolExecutor
out='/tmp/who2/eth';os.makedirs(out,exist_ok=True);COL=['to_address','value','receipt_gas_used']
def one(day):
    f=f'{out}/{day}.npz'
    if os.path.exists(f): return 0
    nb=0;T=[];V=[]
    for k,n in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',X.get(X.B+f'?list-type=2&prefix=v1.0/eth/transactions/date={day}/').decode()):
        n=int(n);d=X.Sp(n);t=max(0,n-200000);d.c=[(t,X.get(X.B+k,{'Range':f'bytes={t}-{n-1}'}))];nb+=n-t;m=pq.ParquetFile(d).metadata
        for g in range(m.num_row_groups):
            for c in range(m.num_columns):
                q=m.row_group(g).column(c)
                if q.path_in_schema in COL: s=q.dictionary_page_offset or q.data_page_offset;s=min(s,q.data_page_offset);e=s+q.total_compressed_size;d.c.append((s,X.get(X.B+k,{'Range':f'bytes={s}-{e-1}'})));nb+=e-s
        pf=pq.ParquetFile(d,pre_buffer=False)
        for g in range(m.num_row_groups):
            b=pf.read_row_group(g,columns=COL,use_threads=False);b=b.filter(pc.equal(b['receipt_gas_used'],21000));v=pc.cast(b['value'],pa.float64()).to_numpy()
            if len(v) and np.nanmax(v)>1e12: v=v/1e18
            b=b.filter(pa.array(v>=1));T.append(X.h64(b['to_address']));V.append(v[v>=1])
    np.savez_compressed(f[:-4]+'.tmp.npz',t=np.concatenate(T) if T else np.zeros(0,'u8'),v=np.concatenate(V) if V else np.zeros(0));os.replace(f[:-4]+'.tmp.npz',f);return nb
if __name__=='__main__':
    a,b=sys.argv[1:3];assert b<'2025-07-01';d=dt.date.fromisoformat(a);D=[]
    while str(d)<=b: D.append(str(d));d+=dt.timedelta(14)
    t=time.time();s=0
    with ThreadPoolExecutor(int(sys.argv[3])) as P:
        for i,n in enumerate(P.map(one,D)):
            s+=n
            if i%10==0: print(D[i],i,len(D),round(s/1e9,2),'GB',round(time.time()-t),'s',flush=True)
    print('done',s/1e9,time.time()-t)
