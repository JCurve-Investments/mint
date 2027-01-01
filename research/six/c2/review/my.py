import numpy as np,pandas as pd
def raw(s):
    d=pd.read_parquet(f'/tmp/g7/h/{s}.parquet',columns=['ts','open','high','low','close']); t=pd.to_datetime(d.ts).dt.tz_localize(None)
    d=d.assign(ts=t); d=d[(d.ts<'2025-04-01')&(d.open>0)].drop_duplicates('ts').sort_values('ts'); return d
def ny(s):   # wall clock NY = ts-5h (tested in clk.py), kept as naive wall time
    d=raw(s); d.index=pd.DatetimeIndex(d.ts-pd.Timedelta(hours=5)).as_unit('ns'); d=d.drop(columns='ts'); d.columns=list('ohlc'); return d
def px(d,days,hm,tol=5):
    h,m=map(int,hm.split(':')); t=(pd.DatetimeIndex(days).as_unit('ns')+pd.Timedelta(minutes=60*h+m)).values
    I=d.index.values; i=np.searchsorted(I,t); j=np.minimum(i,len(I)-1); ok=(i<len(I))&((I[j]-t)<=np.timedelta64(tol,'m')); return pd.Series(np.where(ok,d.o.values[j],np.nan),pd.DatetimeIndex(days))
def st(r,f='M'):
    r=r.dropna(); n=len(r); e1=r.std()/n**.5; k=(r-r.mean()).groupby(r.index.to_period(f)).sum(); e=(k**2).sum()**.5/n; return n,round(r.mean(),2),round(e1,2),round(e,2)
def shift(hm,k):
    h,m=map(int,hm.split(':')); x=h*60+m+k; return f'{x//60}:{x%60:02d}'
import os
if os.environ.get('FIX')=='1':
    _n=ny
    def ny(s):   # from 2019 the file follows London's summer time: label is London wall time
        d=_n(s); i=d.index; k=i>='2019-01-01'; ts=i[k]+pd.Timedelta(hours=5); t=ts.tz_localize('Europe/London',ambiguous=True,nonexistent='shift_forward').tz_convert('America/New_York').tz_localize(None).as_unit('ns')
        d.index=i[~k].append(t); return d[~d.index.duplicated()].sort_index()
