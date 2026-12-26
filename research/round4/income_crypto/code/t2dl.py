import sys,io,zipfile,json,os,pandas as pd;sys.path.insert(0,'/home/user/mint/research/grand2/forced2/code')
from common import fetch,rows,BASE
from universe import ls
O='/tmp/e8/raw/r4_income_crypto/'
R=[]
for s in ('WBETHETH','BETHETH','BNSOLSOL','WBETHUSDT'):
    for k in ls(f'data/spot/monthly/klines/{s}/1h/'):
        if k[-11:-4]>'2025-06': continue
        x=pd.read_csv(io.BytesIO(rows(fetch(BASE+k[5:]))),header=None,usecols=[0,1,2,3,4,7]);x.columns=['t','o','h','l','c','qv'];x['s']=s;x['t']=x.t.where(x.t<1e14,x.t//1000);R.append(x)
d=pd.concat(R);assert d.t.max()<1751328000000;d.to_parquet(O+'lst.parquet');print(d.groupby('s').agg(n=('t','size'),a=('t','min'),b=('t','max'),qv=('qv','sum')))
