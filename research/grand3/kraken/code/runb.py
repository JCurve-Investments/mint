"""Binance minute bars, the same monthly Kraken lists, all gate days. Also the coins of the same list alone (no price of Kraken used)."""
from eng import *
U=json.load(open('../out/universe.json'));NM=json.load(open('../out/names.json'));R=[];cov={}
for m,K in U.items():
    N=[bin_name(NM[k],m) for k in K];Z,b0,src=bin_month(m,N);cov[m]=[n for n,s in zip(N,src) if not s];g=gate_month(m)
    if m=='2025-06': g[-1440-1440:]=0
    for r in run(Bars(Z,b0),g,downscreen(Z)): r.update(k=K[r['i']],sym=N[r['i']],t=b0+r['m'],src=src[r['i']]);R.append(r)
    print(m,len(R),'not held',cov[m],flush=True)
r=pd.DataFrame(R);r['date']=pd.to_datetime(r.t*60,unit='s').dt.floor('D');r['raw']=r.px/r.e-1;r['net']=r.raw-np.where(r.taker,.005,.0035);r.to_parquet(D+'fills_bin.parquet');json.dump(cov,open('../out/binance_missing.json','w'))
