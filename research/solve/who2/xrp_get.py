"""XRP ledger transfers by day, 5 columns only. Keeps for every native XRP transfer: sender, receiver (64-bit hash), value, type. Nothing dated 2025-07-01 or later is asked for."""
import requests,re,io,os,sys,time,datetime as dt,numpy as np,pyarrow.parquet as pq,pyarrow.compute as pc,hashlib,threading
from concurrent.futures import ThreadPoolExecutor
B='https://aws-public-blockchain.s3.us-east-2.amazonaws.com/'; out='/tmp/who2/xrp'; os.makedirs(out,exist_ok=True)
T=threading.local()
def get(u,h=None):
    if not hasattr(T,'s'): T.s=requests.Session()
    for k in range(6):
        try:
            r=T.s.get(u,headers=h,timeout=120)
            if r.status_code in(200,206): return r.content
        except Exception: pass
        time.sleep(2**k)
    raise IOError(u)
class Sp(io.RawIOBase):
    def __init__(s,n): s.n=n;s.p=0;s.c=[]
    def readable(s):return True
    def seekable(s):return True
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def tell(s):return s.p
    def read(s,k=-1):
        if k<0:k=s.n-s.p
        for a,b in s.c:
            if a<=s.p and s.p+k<=a+len(b): o=b[s.p-a:s.p-a+k];s.p+=k;return o
        raise IOError('gap')
COL=['TRANSFER_TYPE','FROM_ADDRESS','TO_ADDRESS','SYMBOL','VALUE']
def h64(a):
    a=a.combine_chunks() if hasattr(a,'combine_chunks') else a
    e=pc.dictionary_encode(pc.fill_null(a,'')); e=e.combine_chunks() if hasattr(e,'combine_chunks') else e
    d=np.array([int.from_bytes(hashlib.blake2b(x.encode(),digest_size=8).digest(),'little') for x in e.dictionary.to_pylist()],dtype=np.uint64)
    return d[e.indices.to_numpy(zero_copy_only=False)] if len(d) else np.zeros(0,np.uint64)
def one(day):
    f=f'{out}/{day}.npz'
    if os.path.exists(f): return 0
    nb=0;R=[]
    for k,n in re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',get(B+f'?list-type=2&prefix=v1.1/sonarx/xrp/transfers/date={day}/').decode()):
        n=int(n);d=Sp(n);t=max(0,n-65536);d.c=[(t,get(B+k,{'Range':f'bytes={t}-{n-1}'}))];nb+=n-t;m=pq.ParquetFile(d).metadata;rg=[]
        for g in range(m.num_row_groups):
            for c in range(m.num_columns):
                q=m.row_group(g).column(c)
                if q.path_in_schema in COL: s=q.dictionary_page_offset or q.data_page_offset;s=min(s,q.data_page_offset);rg.append([s,s+q.total_compressed_size])
        rg.sort();z=[rg[0]]
        for s,e in rg[1:]:
            if s-z[-1][1]<100_000: z[-1][1]=max(e,z[-1][1])
            else: z.append([s,e])
        for s,e in z: d.c.append((s,get(B+k,{'Range':f'bytes={s}-{e-1}'})));nb+=e-s
        R.append(pq.ParquetFile(d,pre_buffer=False).read(columns=COL,use_threads=False))
    F=[];O=[];V=[];Y=[];S=[]
    for t in R:
        t=t.filter(pc.equal(t['SYMBOL'],'XRP'))
        F.append(h64(t['FROM_ADDRESS']));O.append(h64(t['TO_ADDRESS']));V.append(t['VALUE'].to_numpy());Y.append(np.array(pc.utf8_slice_codeunits(pc.fill_null(t['TRANSFER_TYPE'],''),0,12).to_pylist(),dtype='S12'))
    c=lambda a:np.concatenate(a) if a else np.zeros(0)
    np.savez_compressed(f[:-4]+'.tmp.npz',f=c(F),t=c(O),v=c(V),y=c(Y)); os.replace(f[:-4]+'.tmp.npz',f); return nb
if __name__=='__main__':
    a,b=sys.argv[1:3]; assert b<'2025-07-01'
    d0=dt.date.fromisoformat(a);N=(dt.date.fromisoformat(b)-d0).days+1;t=time.time();s=0
    with ThreadPoolExecutor(int(sys.argv[3])) as P:
        for i,n in enumerate(P.map(one,[str(d0+dt.timedelta(i)) for i in range(N)])):
            s+=n
            if i%100==0: print(i,N,round(s/1e9,2),'GB',round(time.time()-t),'s',flush=True)
    print('done',s/1e9,time.time()-t)
