import json, numpy as np, pandas as pd, calendar, datetime as dt
CUT=pd.Timestamp('2025-07-01')
def lastfri(y,m):
    d=dt.date(y,m,calendar.monthrange(y,m)[1])
    while d.weekday()!=4: d-=dt.timedelta(1)
    # CME: preceding business day if holiday in US or London (Good Friday 2024/2018-03-30, Christmas 2020)
    while d in HOL: d-=dt.timedelta(1)
    return pd.Timestamp(d)
HOL={dt.date(2018,3,30),dt.date(2020,12,25),dt.date(2024,3,29)}
def fut(coin):
    if coin=='BTC':
        f=pd.read_csv('/tmp/e8/raw/b1/BTCF.csv',parse_dates=['date']).set_index('date')[['close','volume']]
    else:
        r=json.load(open('/tmp/e8/raw/grand_reg/ethf.json'))['chart']['result'][0]
        q=r['indicators']['quote'][0]
        ix=pd.to_datetime(r['timestamp'],unit='s',utc=True).tz_convert('America/New_York').tz_localize(None).normalize()
        f=pd.DataFrame({'close':q['close'],'volume':q['volume']},index=ix)
    f=f[f.close.notna()&(f.close>0)]; f=f[~f.index.duplicated()]
    assert f.index.max()<CUT, f.index.max()
    return f
def spot(coin):
    s=pd.read_csv(f'/tmp/e8/raw/grand_reg/cb_{coin}-USD.csv')
    # c is the price at t+1h
    s=pd.Series(s.c.values,index=pd.to_datetime(s.t+3600,unit='s',utc=True)).sort_index()
    s=s[~s.index.duplicated()]
    assert s.index.max()<=pd.Timestamp('2025-07-01',tz='UTC')
    return s
def tb():
    t=pd.read_csv('/tmp/e8/raw/t3/dtb3.csv',parse_dates=['observation_date']).set_index('observation_date').iloc[:,0]
    t=pd.to_numeric(t,errors='coerce').dropna(); assert t.index.max()<CUT,t.index.max()
    return t/100
def spot_at(s,dates,h):   # price at NY hour h on each session date
    ix=pd.DatetimeIndex([pd.Timestamp(d)+pd.Timedelta(hours=h) for d in dates]).tz_localize('America/New_York').tz_convert('UTC')
    return pd.Series(s.reindex(ix,method='ffill',tolerance=pd.Timedelta('3h')).values,index=dates)
