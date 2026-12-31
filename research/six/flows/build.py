import zipfile,io,glob,pandas as pd
END=pd.Timestamp('2025-07-01')
for d in ('btc','paxg'):
    L=[]
    for f in sorted(glob.glob(f'/tmp/bk/flows/{d}/*.zip')):
        z=zipfile.ZipFile(f); x=pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),header=None,usecols=[0,1,4,7,8,10],names=['t','o','c','v','n','tb'] if False else None)
        x.columns=['t','o','c','v','n','tb']; x=x[pd.to_numeric(x.t,errors='coerce').notna()].astype(float); u=1e3 if x.t.iloc[0]>1e14 else 1; x['t']=pd.to_datetime((x.t/u).astype('int64'),unit='ms'); L.append(x)
    x=pd.concat(L); x=x[x.t<END].drop_duplicates('t').set_index('t').sort_index(); x.to_parquet(f'/tmp/bk/flows/{d}.parquet'); print(d,len(x),x.index[0],x.index[-1],'missing min',int((x.index[-1]-x.index[0])/pd.Timedelta('1min'))+1-len(x))
    if d=='paxg': print((x.n==0).groupby(x.index.year).mean(), x.v.groupby(x.index.year).sum()/365/1e6)
