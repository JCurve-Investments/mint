"""Shared loader, HistData minutes. load(sym) -> frame o,h,l,c, index UTC (true), clock repaired. Never returns days from July 2025 (files end 21 March 2025).
at(x,D,h,m,tz): price at the first minute stamped within 5 minutes after the clock time on each day of D (open of that minute)."""
import numpy as np,pandas as pd
def load(s):
    d=pd.read_parquet(f'/tmp/g7/h/{s}.parquet',columns=['ts','open','high','low','close']); d.ts=pd.to_datetime(d.ts).dt.tz_localize(None); d=d[(d.ts<'2025-06-30')&(d.open>0)].set_index('ts')
    # second repair (found by the reviewer, 1 Jan 2027, after the openings): from 2019 the file clock is London time, to 2018 New York time + 5 hours
    k=d.index>='2019-01-01'; w=(d.index[~k]-pd.Timedelta(hours=5)).tz_localize('America/New_York',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC'); v=d.index[k].tz_localize('Europe/London',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC')
    d.index=w.append(v).tz_localize(None).as_unit('ns')
    if 0: d.index=(d.index-pd.Timedelta(hours=5)).tz_localize('America/New_York',ambiguous=True,nonexistent='shift_forward').tz_convert('UTC').tz_localize(None).as_unit('ns')
    d.columns=list('ohlc'); return d[~d.index.duplicated()].sort_index()
def at(x,D,h,m,tz='America/New_York',tol=5):
    D=pd.DatetimeIndex(D); I=x.index.values; t=(D+pd.Timedelta(hours=h,minutes=m)).tz_localize(tz).tz_convert('UTC').tz_localize(None).as_unit('ns').values
    i=np.searchsorted(I,t); ok=i<len(I); i=np.minimum(i,len(I)-1); ok&=(I[i]-t)<=np.timedelta64(tol,'m'); return pd.Series(np.where(ok,x.o.values[i],np.nan),D)
# udxusd and etxeur are another instrument from 17 Dec 2018; grxeur is Euro Stoxx from 15 June 2020 to 3 Dec 2023: use income/fixed.py for these three.
