"""Universe for test B: Binance USDT spot pairs ranked 101 to 300 by the previous month's dollar volume; every third rank (101, 104, ...) is taken. Rule fixed before any 1-minute bar was fetched. Pairs that later died are kept."""
import sys,json;sys.path.insert(0,'/home/user/w/r/research/grand2/forced2/code')
import pandas as pd
d=pd.read_parquet('/home/user/w/data/r2/forced2/spot1d.parquet');U={}
for p in pd.period_range('2021-01','2025-06',freq='M'):
    x=d[(d.m==str(p-1))&(d.days>=20)].sort_values('qv',ascending=False).reset_index(drop=True)
    U[str(p)]=[[s,float(q),i+1] for i,(s,q) in enumerate(zip(x.sym,x.qv)) if 101<=i+1<=300 and (i-100)%3==0]
json.dump(U,open('/home/user/w/data/r2/runaway2/uni_b.json','w'))
print({m:(len(u),round(u[-1][1]/30/1e6,2)) for m,u in U.items() if m[-2:] in('01','07')},sum(map(len,U.values())))
