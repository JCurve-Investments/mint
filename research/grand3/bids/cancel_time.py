"""Cancellable profit by size of the taker's loss; time trend; supply."""
import pandas as pd,numpy as np,json
import eng
d=pd.read_parquet(eng.MY+'panel_kalshi.parquet',columns='h bid fill last t0 px pre vs v1 vh r60 v pnl close event cat series'.split());f=d[(d.fill==1)&d.v.notna()].copy();f['day']=f.close.dt.date;f['event']=f.event.astype(str);f['t']=pd.to_datetime(f.t0,unit='s');y=f[f.t>='2024-07-01'].copy()
out={}
sb=(y.px-y.pre>20)&(y.px-y.r60>=20);loss=(y.px-y.r60).clip(0)*y.vs/100
for lab,s in(('cap 100, half of the hour',np.minimum(100,.5*y.vh)),('cap 100, first order',np.minimum(100,.5*y.vs)),('cap 1000, first order',np.minimum(1000,.5*y.vs))):
    u=s*y.pnl/100;r=dict(total=round(u.sum()),snapback_fills=int(sb.sum()),snapback_usd=round(u[sb].sum()),rest_usd=round(u[~sb].sum()),break_even_share=round(u.sum()/u[sb].sum(),2))
    for a in(100,500,1000,10000): k=sb&(loss>a);r[f'net if every snap-back costing its sender over ${a} is cancelled']=round(u[~k].sum());r[f'number over ${a}']=int(k.sum())
    out[lab]=r
# how many orders a year cost their sender that much
print(json.dumps(out,indent=1))
y['m']=y.t.dt.to_period('Q');live=d[d.bid>=1].assign(m=lambda x:pd.to_datetime(x.h,unit='s').dt.to_period('Q'));bh=live.groupby('m').size();f['m']=f.t.dt.to_period('Q');R=[]
for q,r in f[f.t>='2023-07-01'].groupby('m'):
    s=np.minimum(1000,.5*r.vs);a=eng.two(r);b=eng.two(r,s);R.append(dict(q=str(q),live_bids=round(bh[q]/2190),fills=len(r),per_1000_bidhours=round(1000*len(r)/bh[q],2),count=round(a[0],1),se=round(a[1],1),size1000=round(b[0],1),size_se=round(b[1],1),usd_cap100=round((np.minimum(100,.5*r.vs)*r.pnl).sum()/100),usd_cap1000=round((s*r.pnl).sum()/100),through_first_order=round(r.vs.sum()),median_through=round(r.vs.median()),snap=round(((r.px-r.pre>20)&(r.px-r.r60>=20)).mean(),2),usd_per_fill100=round((np.minimum(100,.5*r.vs)*r.pnl).mean()/100,2)))
R=pd.DataFrame(R);print(R.to_string(index=False));R.to_csv('out/by_quarter.csv',index=False)
ny=y.t.dt.date.nunique();out['supply a year, first orders beyond the bid, contracts']=round(y.vs.sum());out['of which in orders of 1000 or more']=round(y.vs[y.vs>=1000].sum()/y.vs.sum(),2);u=y.vs*y.pnl/100;out['profit of taking all first-order volume']=round(u.sum());big=y.vs>=1000;out['large first orders']=dict(n=int(big.sum()),count=eng.two(y[big]),size=eng.two(y[big],y.vs[big]));late=(y.vh-y.vs).clip(0);out['later volume in the hour']=dict(contracts=round(late.sum()),cents=float((late*y.pnl).sum()/late.sum()))
print({k:v for k,v in out.items() if not k.startswith('cap')});json.dump(out,open('out/cancel_supply.json','w'),indent=1,default=float)
