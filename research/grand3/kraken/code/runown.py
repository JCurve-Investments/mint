"""Binance on its own lists (pairs 1 to 100 and 101 to 250), all gate minutes, same engine."""
import sys
from eng import *
R=[];dd=pd.period_range('2020-08','2025-06',freq='M')
for k in 'bc':
    for p in dd:
        m=str(p)
        if k=='b': S=json.load(open(F2+f'b_{m}.json'))['syms']
        elif os.path.exists(BB+f'c_{m}.npz'): S=np.load(BB+f'c_{m}.npz')['syms'].tolist()
        else: continue
        Z,b0,src=bin_month(m,S);g=gate_month(m)
        if m=='2025-06': g[-2880:]=0
        for r in run(Bars(Z,b0),g,downscreen(Z)): r.update(set=k,sym=S[r['i']],t=b0+r['m'],usd=float(Z[r['i'],r['m'],4]));R.append(r)
    print(k,len(R),flush=True)
r=pd.DataFrame(R);r['date']=pd.to_datetime(r.t*60,unit='s').dt.floor('D');r['raw']=r.px/r.e-1;r.to_parquet(D+'fills_own.parquet')
