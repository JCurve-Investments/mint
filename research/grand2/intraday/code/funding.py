import json,io,zipfile,pandas as pd
from concurrent.futures import ThreadPoolExecutor
from dl import get,BV,D
U=json.load(open(D+'universe.json'))
J=sorted({(s,m) for m in U for s,_,_ in U[m]})
def f(a):
    s,m=a;b=get(BV+f'data/futures/um/monthly/fundingRate/{s}/{s}-fundingRate-{m}.zip')
    if b is None: return (s,m,None)
    z=zipfile.ZipFile(io.BytesIO(b));x=pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
    x=x.iloc[:,[0,-1]];x.columns=['ms','rate'];x['sym']=s;return (s,m,x)
R=list(ThreadPoolExecutor(12).map(f,J))
print('missing',[(s,m) for s,m,x in R if x is None][:50],sum(x is None for _,_,x in R),len(R))
pd.concat([x for _,_,x in R if x is not None]).to_parquet(D+'fund/funding.parquet')
