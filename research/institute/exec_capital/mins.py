"""one-minute file: minute closes aligned to UTC minutes from 2017-08-17, dollar volume by day. Cut at 26 June 2025 for scoring, 30 June for loading."""
import zipfile,glob,io,numpy as np,pandas as pd
F=[]
for f in sorted(glob.glob('/tmp/bn1m/z/*.zip')):
    with zipfile.ZipFile(f) as z: d=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,1,2,3,4,7]); 
    t=d[0].values; t=np.where(t>1e14,t//1000,t); d[0]=t; F.append(d)
d=pd.concat(F); assert d[0].max()<pd.Timestamp('2025-07-01').value//10**6; d=d.drop_duplicates(0).sort_values(0); t0=pd.Timestamp('2017-08-17').value//10**6; n=(pd.Timestamp('2025-07-01').value//10**6-t0)//60000; ix=((d[0].values-t0)//60000).astype(int)
v=np.full(n,np.nan); v[ix]=d[4].values; o=np.full(n,np.nan); o[ix]=d[1].values; s=np.zeros(n); s[ix]=d[7].values; miss=np.isnan(v); hl=np.full(n,np.nan); hl[ix]=(d[2]/d[3]-1).values; c=pd.Series(v).ffill().bfill().values
np.savez('/tmp/bn1m/min.npz',c=c,o=o,s=s,miss=miss,hl=hl); print(n,'missing minutes',miss.sum(),'largest hole h',pd.Series(miss).groupby((~miss).cumsum()).sum().max()/60,'day volume $M by year',(pd.Series(s).groupby(np.arange(n)//1440).sum().groupby(pd.date_range('2017-08-17',periods=n//1440).year).median()/1e6).round().to_dict())
