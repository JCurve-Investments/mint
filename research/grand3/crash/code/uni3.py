"""Fresh sets. c: Binance coin pairs ranked 101 to 250 by dollar volume of the previous month; d: coin-margined perpetual contracts, every one with a month file. Only lists, no returns."""
from base import *
import universe as un
d=pd.read_parquet(DD+'spot1d.parquet');ms=[str(p) for p in pd.period_range('2018-01','2025-06',freq='M')];C={}
for m in ms:
    x=d[(d.m==pm(m,-1))&(d.days>=20)].sort_values('qv',ascending=False);x=x[~x.sym.isin(['PAXGUSDT'])];x=[(s,q) for s,q in zip(x.sym,x.qv) if un.ok(s)];top={u[0] for u in UB['b'].get(m,[])};C[m]=[[s,q,i+1] for i,(s,q) in enumerate(x) if s not in top][:150]
from concurrent.futures import ThreadPoolExecutor
x=fetch(un.LS+'data/futures/cm/monthly/klines/').decode();P=re.findall(r'klines/([A-Z0-9]+USD_PERP)/',x)
with ThreadPoolExecutor(8) as ex: K=list(ex.map(lambda s:un.ls(f'data/futures/cm/monthly/klines/{s}/1m/'),P))
Dm={}
for s,ks in zip(P,K):
    for q in ks:
        m=q[-11:-4]
        if m<='2025-06': Dm.setdefault(m,[]).append([s,0,0])
json.dump(dict(c=C,d=Dm),open(D3+'uni3.json','w'))
print({m:(len(C[m]),round(C[m][-1][1]/1e6,1) if C[m] else 0) for m in ms if m[-2:] in('01','07')});print({m:len(Dm[m]) for m in sorted(Dm)[::6]})
