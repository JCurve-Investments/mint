"""Raw downloads, all ending 30 June 2025 in the request. Output: /tmp/e8/raw/fund1_verify."""
import io, json, time, zipfile, os, subprocess
import pandas as pd
from concurrent.futures import ThreadPoolExecutor as T
O='/tmp/e8/raw/fund1_verify/'
def get(u, ua=None, n=5):
    for k in range(n):
        p=subprocess.run(['curl','-sS','-m','60','-f','-L',*(['-A',ua] if ua else []),u],capture_output=True)
        if p.returncode==0: return p.stdout
        if b'404' in p.stderr: return None
        time.sleep(2*(k+1))
    print('FAILED',u,p.stderr[:100]); return None
def coinbase():
    s=pd.date_range('2015-01-01','2025-06-30',freq='290h'); out=[]
    def f(a):
        e=min(a+pd.Timedelta('289h'),pd.Timestamp('2025-06-30 23:00')); 
        b=get(f'https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=3600&start={a.isoformat()}Z&end={e.isoformat()}Z'); return json.loads(b) if b else []
    with T(4) as p:
        for r in p.map(f,s): out+=r
    d=pd.DataFrame(out,columns=['t','l','h','o','c','v']); d.index=pd.to_datetime(d.t,unit='s'); d=d[~d.index.duplicated()].sort_index()[:'2025-06-30']; d.to_parquet(O+'cb.parquet'); print('coinbase',len(d),d.index[0],d.index[-1])
def binance(kind,start,name):
    ms=pd.period_range(start,'2025-06',freq='M')
    def f(m):
        b=get(f'https://data.binance.vision/data/{kind}-{m}.zip')
        if not b: print('missing',name,m); return None
        z=zipfile.ZipFile(io.BytesIO(b)); return pd.read_csv(z.open(z.namelist()[0]),header=None,low_memory=False)
    with T(6) as p: d=pd.concat([x for x in p.map(f,ms) if x is not None])
    d=d[pd.to_numeric(d[0],errors='coerce').notna()].astype(float); t=d[0].where(d[0]<1e14,d[0]/1000); d.index=pd.to_datetime(t.round(-3),unit='ms'); d=d.sort_index()[:'2025-06-30']
    d.columns=[f'c{c}' for c in d.columns]; d.index.name='t'; d.to_parquet(O+name+'.parquet'); print(name,len(d),d.index[0],d.index[-1])
def yahoo(s):
    b=get(f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1=0&period2=1751241600&interval=1d',ua='Mozilla/5.0'); 
    if not b: return
    r=json.loads(b)['chart']['result'][0]; q=r['indicators']['quote'][0]; d=pd.DataFrame({k:q[k] for k in ['open','high','low','close']}); 
    d['adj']=r['indicators'].get('adjclose',[{'adjclose':q['close']}])[0]['adjclose']; tz=r['meta']['exchangeTimezoneName']
    d.index=pd.to_datetime(r['timestamp'],unit='s',utc=True).tz_convert(tz).tz_localize(None).normalize(); d=d[~d.index.duplicated()][:'2025-06-30']; d.to_parquet(O+'y_'+s.strip('^').replace('=','')+'.parquet'); print(s,len(d),d.index[0],d.index[-1]); time.sleep(2)
if __name__=='__main__':
    import sys; os.makedirs(O,exist_ok=True)
    for s in ['GC=F','SI=F','PL=F','PA=F','HG=F','GLD','IAU','BTC-USD','^IRX']: yahoo(s)
    b=get('https://fred.stlouisfed.org/graph/fredgraph.csv?id=DTB3&coed=2025-06-30'); open(O+'dtb3.csv','wb').write(b)
    b=get('https://community-api.coinmetrics.io/v4/timeseries/asset-metrics?assets=btc&metrics=PriceUSD&start_time=2010-07-18&end_time=2025-06-30&page_size=10000'); d=pd.DataFrame(json.loads(b)['data']); d.index=pd.to_datetime(d.time).dt.tz_localize(None); d.PriceUSD.astype(float).to_frame('p').to_parquet(O+'cm.parquet'); print('cm',len(d))
    binance('spot/monthly/klines/BTCUSDT/1h/BTCUSDT-1h','2017-08','bn'); binance('futures/um/monthly/klines/BTCUSDT/1h/BTCUSDT-1h','2020-01','um'); binance('futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate','2020-01','fund'); coinbase()
    subprocess.run("cp /tmp/work/verify/gm.csv "+O+"gold_monthly.csv",shell=True)
