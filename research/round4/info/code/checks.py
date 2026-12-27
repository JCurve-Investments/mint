"""Faults looked for: clock of the Kraken bars, later prices moving earlier rows, planted effects at event level. usage: checks.py"""
import ev
from ev import *
O={};R=[]
for s in ['ATOMUSDT','ADAUSDT','AAVEUSDT','NEARUSDT','BTCUSDT']:
    k=pd.read_parquet(D+f'kr/{s}.parquet');k.index//=3600;q=pd.read_parquet(D+f'k1h/{s}.parquet').set_index('t');a=np.log(k['trade-volume']+1);b=np.log(q.qv+1);c=(np.log(q.h/q.l));l=np.log(k['liquidation-volume']+1);R.append([a.diff().corr(b.shift(j).diff()) for j in(-1,0,1)]+[l.corr(c.shift(j)) for j in(-1,0,1)])
O['link of Kraken volume changes with Binance one bar later, same, one earlier; then liquidations with range']=np.mean(R,0).round(3).tolist();print(O)
S=['ATOMUSDT','AAVEUSDT','NEARUSDT','ALGOUSDT','UNIUSDT','SANDUSDT'];e=events(S);T=480000;pa=ev.panel
def bent(ss):
    W=pa(ss);rs=np.random.default_rng(0)
    for k in W: m=W[k].index>T;W[k].loc[m]=W[k].loc[m]*np.exp(rs.normal(0,.1,(m.sum(),W[k].shape[1])))
    return W
ev.panel=bent;f=events(S);ev.panel=pa;c=['t','s','fall','sd','prev24','vr','sell','lvol'];a=e[e.t<=T][c].reset_index(drop=True);b=f[f.t<=T][c].reset_index(drop=True);O['events before the change identical']=bool(a.equals(b));y=['y'];m=e.t<=T-30;O['outcomes ending before the change identical']=bool(np.allclose(e[m].y.values,f[f.t<=T-30].y.values,equal_nan=True));print(O);save('checks.json',O)
