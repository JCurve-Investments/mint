"""Public trades around every touched order (20 min before to 5 min after the exit) and displayed depth. usage: ticks.py b|a|o FROM TO"""
from base import *
import glob,threading
from concurrent.futures import ThreadPoolExecutor
import pyarrow.csv as pc,pyarrow as pa
pa.set_cpu_count(1);sem=threading.Semaphore(2)
UMSET=None
def day_trades(fam,s,d):
    if d>'2025-06-30': return None
    b=fetch(f"{BASE}{fam}/daily/aggTrades/{s}/{s}-aggTrades-{d}.zip")
    if b is None: return None
    with sem:
        t=pc.read_csv(pa.BufferReader(rows(b)),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=['f1','f2','f5','f6'],column_types={'f6':pa.string()}))
        import pyarrow.compute as C
        p,q,ms=[t[c].to_numpy() for c in('f1','f2','f5')];sell=C.equal(C.utf8_lower(t['f6']),'true').to_numpy(zero_copy_only=False).astype(bool)
    if len(ms) and ms[0]>10**14: ms=ms//1000
    return ms,p.astype('f8'),q.astype('f8'),sell     # sell = buyer was resting, a seller hit the bid
def depth(s,d,win):
    for n in(s,'1000'+s,'1000000'+s,'1M'+s,'1'+s):
        if UMSET is not None and n not in UMSET: continue
        b=fetch(f"{BASE}futures/um/daily/bookDepth/{n}/{n}-bookDepth-{d}.zip")
        if b is None: continue
        x=pd.read_csv(io.BytesIO(rows(b)),header=None,names=['t','pc','dq','usd']);x['ms']=pd.to_datetime(x.t).values.astype('datetime64[ms]').astype('i8');k=np.zeros(len(x),bool)
        for lo,hi in win: k|=(x.ms.values>=lo)&(x.ms.values<=hi)
        x=x[k][['ms','pc','usd']];x['name']=n;return x
    return None
def one(a):
    k,s,d,W=a;f=D3+f'tk/{k}_{s}_{d}.npz'
    if os.path.exists(f) : return 0
    try:
        fam='spot' if k in 'bc' else 'futures/um';R=[]
        ds={d}|{str(pd.to_datetime(h,unit='ms').date()) for _,h in W}|{str(pd.to_datetime(l,unit='ms').date()) for l,_ in W}
        for x in sorted(ds):
            r=day_trades(fam,s,x)
            if r is None: continue
            keep=np.zeros(len(r[0]),bool)
            for lo,hi in W: i,j=np.searchsorted(r[0],[lo,hi]);keep[i:j]=True
            R.append([y[keep] for y in r])
        if not R: return -1
        z=[np.concatenate(y) for y in zip(*R)]
        np.savez_compressed(f+'.tmp.npz',ms=z[0],p=z[1],q=z[2].astype('f4'),sell=z[3]);os.rename(f+'.tmp.npz',f)
        if d>='2023-01-01':
            B=[y for x in sorted(ds) if x<='2025-06-30' for y in [depth(s,x,[(l-3600000,h) for l,h in W])] if y is not None]
            if B: pd.concat(B).to_parquet(D3+f'dp/{k}_{s}_{d}.parquet')
        return 1
    except Exception as e: print('fault',s,d,repr(e)[:100],flush=True);return -2
if __name__=='__main__':
    k,FR,TO=sys.argv[1:4];os.makedirs(D3+'tk',exist_ok=True);os.makedirs(D3+'dp',exist_ok=True)
    x=fetch('https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?delimiter=/&prefix=data/futures/um/daily/bookDepth/').decode();UMSET=set(re.findall(r'bookDepth/([^/<]+)/</Prefix>',x))
    for m in sorted(f[2:9] for f in os.listdir(R3+'evt') if f.startswith(k+'_')):
        if not FR<=m<=TO: continue
        r=pd.read_parquet(R3+f'evt/{k}_{m}.parquet');r['d']=pd.to_datetime(r.ts,unit='ms').dt.strftime('%Y-%m-%d');J=[(k,s,d,[(int(a)-1200000,int(b)+300000) for a,b in zip(g.ts,g.tx)]) for (s,d),g in r.groupby(['sym','d'])]
        with ThreadPoolExecutor(8) as ex: o=list(ex.map(one,J))
        print(k,m,len(J),'got',sum(v>=0 for v in o),'none',sum(v==-1 for v in o),'fault',sum(v==-2 for v in o),time.strftime('%X'),flush=True)
