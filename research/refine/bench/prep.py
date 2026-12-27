import pandas as pd, numpy as np
R='/tmp/e8/raw/'; END=pd.Timestamp('2025-07-01'); D=pd.Timedelta(days=1)
g=pd.read_csv(R+'b1/GCF.csv',index_col=0,parse_dates=True); print(g.tail(2)); col=[x for x in g.columns if x.lower() in('c','close')][0]
s=g[col].dropna(); s.index=pd.to_datetime(s.index).normalize(); s=s['2009':]; s=s[s.index<END]; s.index.name='date'; s.to_frame('close').to_csv('/tmp/ext/gold_gcf_daily.csv')
a=pd.read_csv('/tmp/ext/coinbase_btcusd_1h.csv',index_col=0,parse_dates=True).close; b=pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv',index_col=0,parse_dates=True).close
a.index+=pd.Timedelta(hours=1); b.index+=pd.Timedelta(hours=1); p=pd.concat([a[a.index<b.index[0]],b]).astype(float); p=p[p.index<=END]
g6=pd.date_range('2015-07-21',END,freq='6h'); q=p.reindex(p.index.union(g6)).ffill().reindex(g6); q.to_frame('px').to_parquet(R+'dd/btc6.parquet')
t=pd.read_csv(R+'t3/dtb3.csv',index_col=0,parse_dates=True).iloc[:,0]; t=pd.to_numeric(t,errors='coerce').ffill()/36500-.0025/365
d=pd.date_range('2014-06-01','2025-06-30'); o=pd.DataFrame(dict(px=s.reindex(d).ffill(),dec=pd.Series(d.isin(s.index),d),ir=t.reindex(d).ffill())); o.index=o.index+D; o.to_parquet(R+'dd/gold_day.parquet'); print(q.isna().sum(),o.tail(2),o.isna().sum())
