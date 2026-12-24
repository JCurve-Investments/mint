"""Binance BTCUSDT funding, summed by day. Files end June 2025."""
import glob,zipfile,pandas as pd
d=pd.concat([pd.read_csv(zipfile.ZipFile(f).open(zipfile.ZipFile(f).namelist()[0])) for f in sorted(glob.glob('/tmp/e8/raw/fund1_taxcost/f/BTC*.zip'))])
t=pd.to_datetime(d.calc_time,unit='ms'); assert t.max()<pd.Timestamp('2025-07-01')
s=d.last_funding_rate.groupby(t.dt.normalize().values).sum(); s.to_csv('/tmp/work/taxcost/audit/costs/binance_funding_daily.csv'); print((s.groupby(s.index.year).mean()*36500).round(2).to_dict())
