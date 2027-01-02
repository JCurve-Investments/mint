"""data and error bars. Nothing from 1 July 2025 on."""
import numpy as np,pandas as pd
from scipy.stats import rankdata
END=pd.Timestamp('2025-07-01'); Yd='/tmp/facts/y/'; H='/tmp/facts/hd/'; ME='/home/user/mint/research/doors/facts/'
def Y(s):
    d=pd.read_csv(Yd+s.replace('^','_').replace('=','_')+'.csv',parse_dates=['date']); d=d[(d.date<END)&(d.close>0)].drop_duplicates('date',keep='last').set_index('date').sort_index(); return d
def hd(s,off=0):
    """opening price every 5th minute; index = true UTC. Clock repair of six/c2/hd.py: to 2018 New York time + 5 h, from 2019 London time"""
    d=pd.read_parquet(H+s+'.parquet').set_index('ts').open; k=d.index>='2019-01-01'
    w=(d.index[~k]-pd.Timedelta(hours=5)).tz_localize('America/New_York',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC'); v=d.index[k].tz_localize('Europe/London',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')
    d.index=w.append(v).tz_localize(None).as_unit('ns'); d=d[~d.index.duplicated()].sort_index(); return d[d.index<END]
def at(d,D,hm,tz='America/New_York',tol=10,off=0):
    """price stamped at local clock time hm (array or one 'HH:MM') on days D, or up to tol minutes before"""
    D=pd.DatetimeIndex(D); h=pd.to_timedelta([x+':00' for x in hm] if not isinstance(hm,str) else [hm+':00']*len(D)); t=(D+h).tz_localize(tz).tz_convert('UTC').tz_localize(None).as_unit('ns').values+np.timedelta64(off,'m'); I=d.index.values
    i=np.searchsorted(I,t,'right')-1; ok=(i>=0); i=np.maximum(i,0); ok&=(t-I[i])<=np.timedelta64(tol,'m'); return pd.Series(np.where(ok,d.values[i],np.nan),D)
def clue(p,med=250,n=5):
    """5-day mean less its past year's middle, over its past year's swing. p: log premium per day"""
    a=p.rolling(n,min_periods=max(1,n-1)).mean(); z=a-p.rolling(med,min_periods=min(120,med//2)).median(); return (z/p.rolling(med,min_periods=min(120,med//2)).std()).clip(-6,6)
def fwd(c,h=5,lag=1): l=np.log(c); return l.shift(-h-lag)-l.shift(-lag)
rc=lambda a,b: np.corrcoef(rankdata(a),rankdata(b))[0,1]
def resid(D,cols):
    X=np.c_[np.ones(len(D)),*[rankdata(D[k]) for k in cols]]; f=lambda v: v-X@np.linalg.lstsq(X,v,rcond=None)[0]; return np.corrcoef(f(rankdata(D.u)),f(rankdata(D.y)))[0,1]
def frame(u,c,h=5,lag=1,a=None,b=None,ctrl=None):
    D=dict(u=u,y=fwd(c,h,lag)); D|=ctrl or {}; D=pd.DataFrame(D).dropna(); D=D[D.index<END]; return D[(a or '1900'):(b or '2025-06-30')]
def panel(F,cols=(),n=1000,seed=1,months=1,w=None):
    """F: list of frames (u,y). Statistic = mean rank link over frames; error = same calendar blocks drawn for all"""
    R=np.random.default_rng(seed); st=lambda Z: [resid(d,cols) if cols else rc(d.u,d.y) for d in Z]; s=np.array(st(F)); G=[]; U=set()
    for d in F: b=(d.index.year*12+d.index.month-1)//months; g={k:np.flatnonzero(b==k) for k in np.unique(b)}; G.append(g); U|=set(g)
    U=np.array(sorted(U)); O=[]
    for _ in range(n):
        q=U[R.integers(0,len(U),len(U))]; Z=[]
        for d,g in zip(F,G):
            j=[g[k] for k in q if k in g]
            Z.append(d.iloc[np.concatenate(j)] if j else d.iloc[:0])
        O.append(np.nanmean([resid(z,cols) if cols else rc(z.u,z.y) for z in Z if len(z)>60]))
    return float(s.mean()),float(np.nanstd(O)),s
