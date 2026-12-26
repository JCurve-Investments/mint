"""Coin (spot) 1-minute bars (open, close, low, high) for 12 large coins, aligned to the month grid. usage: spot.py FROM TO"""
import sys,io,os,zipfile,calendar,time,numpy as np,pandas as pd,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
import pyarrow.csv as pc,pyarrow as pa
W='/home/user/w/data/r2/forced/spot/';os.makedirs(W,exist_ok=True)
C=['BTC','ETH','BNB','SOL','XRP','ADA','DOGE','LINK','LTC','AVAX','MATIC','DOT']
def one(a):
    c,m=a;f=W+f'{c}USDT_{m}.npy'
    if os.path.exists(f): return
    for k in range(4):
        try: b=urllib.request.urlopen(f'https://data.binance.vision/data/spot/monthly/klines/{c}USDT/1m/{c}USDT-1m-{m}.zip',timeout=60).read();break
        except urllib.error.HTTPError as e:
            if e.code==404: return
        except Exception: pass
        time.sleep(1+k)
    else: print('FAILED',a);return
    z=zipfile.ZipFile(io.BytesIO(b));t=pc.read_csv(pa.BufferReader(z.read(z.namelist()[0])),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False))
    ts=t['f0'].to_numpy();ts=np.where(ts>10**14,ts//1000,ts);y,mo=map(int,m.split('-'));t0=calendar.timegm((y,mo,1,0,0,0))*1000;T=calendar.monthrange(y,mo)[1]*1440
    o=np.full((T,4),np.nan,'f4');i=(ts-t0)//60000;ok=(i>=0)&(i<T);o[i[ok]]=np.stack([t[k].to_numpy() for k in('f1','f4','f3','f2')],1)[ok];np.save(f,o)
if __name__=='__main__':
  J=[(c,m) for m in pd.period_range(sys.argv[1],sys.argv[2],freq='M').astype(str) for c in C]
  with ThreadPoolExecutor(6) as ex: list(ex.map(one,J))
  print(len(os.listdir(W)))
