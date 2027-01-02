"""One pass over the public Bitcoin chain (AWS open data), reading only 7 columns. Keeps, per day: every output and every input of 1 BTC or more, the transactions they belong to, and addresses used 20+ times that day.
usage: extract.py outdir first last [workers]. Nothing dated 2025-07-01 or later is requested."""
import sys,os,re,io,time,datetime as dt,numpy as np,pyarrow as pa,pyarrow.parquet as pq,pyarrow.compute as pc,pandas as pd,requests
from multiprocessing import Pool
B='https://aws-public-blockchain.s3.us-east-2.amazonaws.com/'; MINV=1.0
COL=['txid','input_count','output_count','is_coinbase','outputs.list.element.address','outputs.list.element.index','outputs.list.element.value','inputs.list.element.address','inputs.list.element.spent_output_index','inputs.list.element.spent_transaction_hash','inputs.list.element.value']
S=None
def get(u,h=None):
    global S
    if S is None: S=requests.Session()
    for k in range(6):
        try:
            r=S.get(u,headers=h,timeout=180)
            if r.status_code in(200,206): return r.content
            if r.status_code==404: return None
        except Exception: pass
        time.sleep(2*2**k)
    raise IOError(u)
class Sparse(io.RawIOBase):
    def __init__(s,n): s.n=n; s.p=0; s.c=[]
    def readable(s): return True
    def seekable(s): return True
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def tell(s): return s.p
    def read(s,k=-1):
        if k<0: k=s.n-s.p
        for a,b in s.c:
            if a<=s.p and s.p+k<=a+len(b): o=b[s.p-a:s.p-a+k]; s.p+=k; return o
        raise IOError(f'gap {s.p} {k}')
def key(h,i):  # first 16 hex digits of a transaction id, mixed with the output number
    a=np.array(pc.utf8_slice_codeunits(h,0,16).to_pylist() if False else pc.cast(pc.utf8_slice_codeunits(h,0,16),pa.binary()).cast(pa.binary(16)).to_numpy(zero_copy_only=False),dtype='S16')
    b=np.frombuffer(a.tobytes(),np.uint8).reshape(-1,16).astype(np.uint64); b=np.where(b>=97,b-87,b-48); k=np.zeros(len(b),np.uint64)
    for j in range(16): k=(k<<np.uint64(4))|b[:,j]
    return k+np.asarray(i,np.uint64)*np.uint64(0x9E3779B97F4A7C15)
def ah(x): return pd.util.hash_array(np.asarray(x.fill_null('').to_pylist(),dtype=object)) if len(x) else np.zeros(0,np.uint64)
def one(a):
    day,out=a; f=f'{out}/{day}.npz'
    if os.path.exists(f): return 0
    L=re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',get(B+f'?list-type=2&prefix=v1.0/btc/transactions/date={day}/').decode())
    R=[]; nb=0
    for k,n in L:
        n=int(n); u=B+k
        if n<4_000_000: d=Sparse(n); d.c=[(0,get(u))]; nb+=n
        else:
            d=Sparse(n); t=max(0,n-400_000); d.c=[(t,get(u,{'Range':f'bytes={t}-{n-1}'}))]; m=pq.ParquetFile(d).metadata; rg=[]
            for g in range(m.num_row_groups):
                for c in range(m.num_columns):
                    q=m.row_group(g).column(c)
                    if q.path_in_schema in COL: s=q.dictionary_page_offset or q.data_page_offset; s=min(s,q.data_page_offset); rg.append([s,s+q.total_compressed_size])
            rg.sort(); z=[rg[0]]
            for s,e in rg[1:]:
                if s-z[-1][1]<700_000: z[-1][1]=max(e,z[-1][1])
                else: z.append([s,e])
            for s,e in z: d.c.append((s,get(u,{'Range':f'bytes={s}-{e-1}'}))); nb+=e-s
        pf=pq.ParquetFile(d,pre_buffer=False)
        for g in range(pf.metadata.num_row_groups): R.append(pf.read_row_group(g,columns=[c for c in COL if c in {pf.schema.column(j).path for j in range(len(pf.schema))}]))
    if not R: np.savez(f,empty=1); return 0
    oa=[];ia=[];ta=[];OA=[];IA=[]
    for T in R:
        tx=T['txid'].combine_chunks(); 
        for side in('outputs','inputs'):
            E0=(np.zeros(0,np.uint64),np.zeros(0,'f4'),np.zeros(0,np.uint64),np.zeros(0,np.uint64))
            if side not in T.column_names:  # first days: newly minted coins only
                ia.append(E0); IA.append(pa.array([],pa.string())); pi=pa.array([],pa.int64()); continue
            l=T[side].combine_chunks(); par=pc.list_parent_indices(l); e=l.flatten(); v=pc.fill_null(e.field('value'),0.); ad=e.field('address') if any(x.name=='address' for x in e.type) else pa.nulls(len(e),pa.string()); (OA if side=='outputs' else IA).append(ad)
            w=pc.indices_nonzero(pc.greater_equal(v,MINV)); p=par.take(w); tk=key(tx.take(p),np.zeros(len(p))); vv=v.take(w).to_numpy(zero_copy_only=False).astype('f4'); aa=ah(ad.take(w))
            if side=='outputs': oa.append((key(tx.take(p),e.field('index').take(w).to_numpy(zero_copy_only=False)),vv,aa,tk)); po=p
            else: ia.append((key(e.field('spent_transaction_hash').take(w),e.field('spent_output_index').take(w).to_numpy(zero_copy_only=False)),vv,aa,tk)); pi=p
        u=pc.unique(pa.concat_arrays([po.cast(pa.int64()),pi.cast(pa.int64())])); ta.append((key(tx.take(u),np.zeros(len(u))),T['input_count'].combine_chunks().take(u).to_numpy(zero_copy_only=False),T['output_count'].combine_chunks().take(u).to_numpy(zero_copy_only=False),T['is_coinbase'].combine_chunks().take(u).to_numpy(zero_copy_only=False)))
    c=lambda L,j:np.concatenate([x[j] for x in L])
    def busy(A):
        q=pc.value_counts(pa.chunked_array(A)); q=q.filter(pc.greater_equal(q.field('counts'),20)); q=q.filter(pc.is_valid(q.field('values'))); return ah(q.field('values')),q.field('counts').to_numpy(zero_copy_only=False).astype('i4')
    bo,bi=busy(OA),busy(IA)
    np.savez(f+'.tmp.npz',ok=c(oa,0),ov=c(oa,1),oa=c(oa,2),ot=c(oa,3),ik=c(ia,0),iv=c(ia,1),ia=c(ia,2),it=c(ia,3),tk=c(ta,0),tni=c(ta,1).astype('i4'),tno=c(ta,2).astype('i4'),tcb=c(ta,3).astype('i1'),boa=bo[0],bon=bo[1],bia=bi[0],bin=bi[1]); os.replace(f+'.tmp.npz',f); return nb
if __name__=='__main__':
    out,a,b=sys.argv[1:4]; w=int(sys.argv[4]) if len(sys.argv)>4 else 4; assert b<'2025-07-01'; os.makedirs(out,exist_ok=True)
    D=[str(d.date()) for d in pd.date_range(a,b)]; t=time.time(); s=0
    with Pool(w,maxtasksperchild=40) as P:
        for i,n in enumerate(P.imap_unordered(one,[(d,out) for d in D[::-1]])):
            s+=n
            if i%50==0: print(i,len(D),round(s/1e9,1),'GB',round(time.time()-t),'s',flush=True)
    print('done',s/1e9,time.time()-t)
