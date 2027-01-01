"""Decision 35 data step. Downloads Binance BTCUSDT 1m and keeps only the open column. Prints counts, never prices."""
import sys,os,subprocess,io,zipfile,json,urllib.request,pandas as pd,concurrent.futures as cf
W='/tmp/d35/z/'; B='https://data.binance.vision/data/spot/'
J=[(f'monthly/klines/BTCUSDT/1m/BTCUSDT-1m-{m}.zip',f'm{m}.zip') for m in pd.period_range('2023-06','2026-11',freq='M')]
J+=[(f'daily/klines/BTCUSDT/1m/BTCUSDT-1m-{d:%Y-%m-%d}.zip',f'd{d:%Y-%m-%d}.zip') for d in pd.date_range('2026-12-01','2027-01-01')]
def g(j):
    p=W+j[1]
    if os.path.exists(p) and os.path.getsize(p)>1000: return
    r=subprocess.run(['curl','-sfL','-m','100','--retry','3','-o',p,B+j[0]]); return None if r.returncode==0 else j[1]
with cf.ThreadPoolExecutor(6) as e: print('missing files',[x for x in e.map(g,J) if x])
L=[]
for _,f in J:
    if not os.path.exists(W+f) or os.path.getsize(W+f)<1000: continue
    z=zipfile.ZipFile(W+f); d=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,1],low_memory=False); d=d[pd.to_numeric(d[0],errors='coerce').notna()].astype(float)
    t=d[0].where(d[0]<1e14,d[0]/1000); L.append(pd.Series(d[1].values,pd.to_datetime(t.astype('int64'),unit='ms')))
o=pd.concat(L); o=o[~o.index.duplicated()].sort_index(); o.to_frame('o').to_parquet('/tmp/d35/minutes.parquet')
full=pd.date_range(o.index[0],o.index[-1],freq='min'); print('minutes',len(o),'gaps',len(full)-len(o),o.index[0],o.index[-1])
# US share trading days, dates only, from SPY's record
u='https://query1.finance.yahoo.com/v8/finance/chart/SPY?interval=1d&period1=1685577600&period2=1798790400'
q=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}); k=json.load(urllib.request.urlopen(q,timeout=40))['chart']['result'][0]['timestamp']
D=sorted({str(pd.Timestamp(s,unit='s',tz='UTC').tz_convert('America/New_York').date()) for s in k}); open('/tmp/d35/days.txt','w').write('\n'.join(D))
H={'2025-07-04','2025-09-01','2025-11-27','2025-12-25','2026-01-01','2026-01-19','2026-02-16','2026-04-03','2026-05-25','2026-06-19','2026-07-03','2026-09-07','2026-11-26','2026-12-25'}
R={str(x.date()) for x in pd.bdate_range('2025-07-01','2026-12-31')}-H; N={x for x in D if '2025-07-01'<=x<='2026-12-31'}; print('days',len(D),'new',len(N),'calendar minus record',sorted(R-N),'record minus calendar',sorted(N-R))
