import sys,runpy
sys.path.insert(0,'/home/user/work/research/missing_intel/missing_info')
import numpy as np,pandas as pd, shortvol as SV
from common_mi import *
src=open('/home/user/work/research/missing_intel/missing_info/study.py').read(); i=src.index('o = pd.read_parquet(f"{RAW}/BTC_daily.parquet")'); j=src.index('g = branch_csv("oy4oqu", "research/v3/vol/out/forecasts_btc.csv", parse_dates')
import re
wm=re.search(r'^def wmed.*?(?=^\S)',src+'\nX',re.S|re.M)
if 'wmed' not in globals(): exec(wm.group(0)) if wm else exec("from shortvol import *")
exec(src[i:j])
h=pd.to_datetime(o.t,unit='ms'); lag=(pd.to_datetime(o.key)-h).dt.total_seconds()/3600; print('hours before key midnight',lag.min(),lag.max()); print('hours to expiry from key',((o.exp-pd.to_datetime(o.key).astype('datetime64[ms]').astype('int64'))/3600000).describe())
d=IV1.rename('atm_iv_1d_ann').rename_axis('date').to_frame().round(4); d['hours_to_expiry_from_00utc']=((o.exp-pd.to_datetime(o.key).astype('datetime64[ms]').astype('int64'))/3600000).groupby(pd.to_datetime(o.key)).first()
d=d[d.index<='2025-06-30']; full=pd.date_range(d.index[0],'2025-06-30'); miss=full.difference(d.index)
print(len(d),d.index[0],d.index[-1],'missing',len(miss)); print(pd.Series(1,miss).groupby(miss.year).size().to_dict()); print('since 2020-06', len(miss[miss>='2020-06-01'])); print(d.describe())
d.to_csv('/home/user/work/research/missing_intel/missing_info/btc_atm_iv_1d.csv')
