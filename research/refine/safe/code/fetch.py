"""Third sources for the guard: Deribit's dollar perpetual (hourly), gold token PAXG at Binance (hourly). Cut at 30 June 2025 on load."""
import json,urllib.request,urllib.parse,io,zipfile,time,os,pandas as pd
R='/tmp/e8/raw/refine_safe/'; E=pd.Timestamp('2025-07-01'); g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python-urllib'}),timeout=60).read()
ms=lambda t:int(t.timestamp()*1000); O=[]; a=pd.Timestamp('2018-08-14')
while a<E:
    b=min(a+pd.Timedelta(hours=4000),E-pd.Timedelta(hours=1)); d=json.loads(g('https://www.deribit.com/api/v2/public/get_tradingview_chart_data?'+urllib.parse.urlencode(dict(instrument_name='BTC-PERPETUAL',start_timestamp=ms(a),end_timestamp=ms(b),resolution=60))))['result']; O.append(pd.DataFrame(dict(t=d['ticks'],c=d['close'],v=d['volume']))); a=b+pd.Timedelta(hours=1); time.sleep(.2)
x=pd.concat(O); x.index=pd.to_datetime(x.t,unit='ms')+pd.Timedelta('1h'); x=x[~x.index.duplicated()].sort_index(); x=x[x.index<=E]; assert x.index.max()<=E; x[['c','v']].to_parquet(R+'deribit_perp_1h.parquet'); print(len(x),x.index[[0,-1]])
P=[]
for m in pd.date_range('2020-08-01','2025-06-01',freq='MS').strftime('%Y-%m'):
    try: z=zipfile.ZipFile(io.BytesIO(g(f'https://data.binance.vision/data/spot/monthly/klines/PAXGUSDT/1h/PAXGUSDT-1h-{m}.zip')))
    except Exception as e: print(m,e); continue
    q=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,4],names=None); q.columns=['t','c']; q=q[pd.to_numeric(q.t,errors='coerce').notna()].astype(float); q['t']=q.t.where(q.t<1e14,q.t/1e3); P.append(q)
x=pd.concat(P); x.index=pd.to_datetime(x.t.round().astype('int64'),unit='ms')+pd.Timedelta('1h'); x=x[x.index<=E]; x[['c']].to_parquet(R+'paxg_1h.parquet'); print(len(x),x.index[[0,-1]])
