"""Cycle 1: what volume do we take? half of first second / five seconds / minute / hour, by cap. Kalshi blocks and Polymarket half A."""
import pandas as pd,numpy as np,json
import eng
d=pd.read_parquet(eng.MY+'panel_kalshi.parquet');f=d[(d.fill==1)&d.v.notna()].copy();f['t']=pd.to_datetime(f.t0,unit='s');f['day']=f.close.dt.date;f['event']=f.event.astype(str);f['per']=np.where(f.t<'2024-07-01','to Jun 24','Jul 24 to Jun 25')
O=[]
for per,r in f.groupby('per'):
    for col in('vs','v5','v1','vh'):
        for cap in(100,300,1000,3000):
            for sh in(.5,1.):
                s=np.minimum(cap,sh*r[col]);a=eng.two(r,s);x=(s*r.pnl/100).groupby(r.day).sum().sort_values(ascending=False);O.append(dict(per=per,take=col,cap=cap,share=sh,size=round(a[0],1),se=round(a[1],1),usd=round(x.sum()),less5=round(x.iloc[5:].sum()),mean=round(s.mean())))
o=pd.DataFrame(O);o.to_csv('out/cyc1.csv',index=False)
for sh in(.5,1.): print(sh);print(o[o.share==sh].pivot_table(index=['per','cap'],columns='take',values=['usd','size','se'])[['size','se','usd']].reindex(columns=['vs','v5','v1','vh'],level=1).to_string())
q=pd.read_parquet(eng.MY+'mech_poly.parquet')
for col in('ord','v1','vh'):
    for cap in(100,1000,3000): s=np.minimum(cap,.5*q[col]);a=eng.two(q,s);print('poly A',col,cap,[round(z,1) for z in a],round((s*q.pnl/100).sum()))
f['q']=f.t.dt.to_period('Q')
for cap in(100,1000): print(cap,(np.minimum(cap,.5*f.vs)*f.pnl/100).groupby(f.q).sum().round().to_dict())
