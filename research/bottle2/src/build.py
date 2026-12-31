import zipfile,glob,pandas as pd,numpy as np,collections,concurrent.futures as cf,hashlib
G=collections.defaultdict(list)
for f in sorted(glob.glob('/tmp/bk/um/zip/*.zip')): G[f.split('/')[-1].split('-1h-')[0]].append(f)
def one(s):
    D=[]
    for f in G[s]:
        try:
            z=zipfile.ZipFile(f); x=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,4,7,10],low_memory=False); x=x[pd.to_numeric(x[0],errors='coerce').notna()].astype(float); D.append(x)
        except Exception as e: print(f,e)
    if not D: return None
    x=pd.concat(D); x.columns=['t','c','v','tb']; x['t']=pd.to_datetime(x.t.astype('int64'),unit='ms')+pd.Timedelta(hours=1); x=x.drop_duplicates('t'); x['s']=s; return x[x.t<'2025-07-01']
if __name__=='__main__':
    with cf.ProcessPoolExecutor(4) as ex: X=pd.concat([x for x in ex.map(one,G,chunksize=8) if x is not None])
    X['c']=X.c.astype('float64'); X['s']=X.s.astype('category'); X.to_parquet('/tmp/bk/um/h.parquet'); print(len(X),X.s.nunique(),X.t.min(),X.t.max())
