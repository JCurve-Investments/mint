"""Month files of 1-minute bars: contract (o,h,l,c,quote volume,taker-buy quote) and index price (o,h,l,c), top-100 universe of the previous month + BTC, ETH.
Contracts keep their last month even if they die in it. usage: build.py FROM TO"""
import sys,json,io,zipfile,os,time,numpy as np,urllib.request,urllib.error,calendar
from concurrent.futures import ThreadPoolExecutor
import pyarrow.csv as pc,pyarrow as pa
D='/home/user/w/data/r2/forced/m1/';U=json.load(open('/home/user/w/data/r2/intraday/universe.json'))
B='https://data.binance.vision/data/futures/um/monthly/'
pa.set_cpu_count(1)
def get(kind,s,m):
    for k in range(4):
        try: return urllib.request.urlopen(f'{B}{kind}/{s}/1m/{s}-1m-{m}.zip',timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
        except Exception: pass
        time.sleep(1+k)
    print('FAILED',kind,s,m,flush=True)
def parse(b,cols):
    z=zipfile.ZipFile(io.BytesIO(b));raw=z.read(z.namelist()[0])
    if not raw[:1].isdigit(): raw=raw[raw.index(b'\n')+1:]
    t=pc.read_csv(pa.BufferReader(raw),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False))
    return t['f0'].to_numpy(),np.stack([t[f'f{c}'].to_numpy().astype('f4') for c in cols],1)
def one(a):
    s,m,t0,T=a;out=np.full((T,10),np.nan,'f4')
    for kind,cols,off in (('klines',(1,2,3,4,7,10),0),('indexPriceKlines',(1,2,3,4),6)):
        b=get(kind,s,m)
        if b is None: continue
        ts,x=parse(b,cols);i=(ts-t0)//60000;ok=(i>=0)&(i<T);out[i[ok],off:off+x.shape[1]]=x[ok]
    return out
if __name__=='__main__':
  for m in sorted(U):
      if not (sys.argv[1]<=m<=sys.argv[2]) or m>'2025-06' or os.path.exists(D+m+'.npy'): continue
      y,mo=map(int,m.split('-'));T=calendar.monthrange(y,mo)[1]*1440;t0=calendar.timegm((y,mo,1,0,0,0))*1000
      S=[u[0] for u in U[m]];S+=[s for s in ('BTCUSDT','ETHUSDT') if s not in S]
      A=np.lib.format.open_memmap(D+m+'.tmp',mode='w+',dtype='f4',shape=(len(S),T,10))
      with ThreadPoolExecutor(8) as ex:
          for i,o in enumerate(ex.map(one,[(s,m,t0,T) for s in S])): A[i]=o
      miss=[s for i,s in enumerate(S) if np.isnan(A[i,:,3]).all()];mi=[s for i,s in enumerate(S) if np.isnan(A[i,:,9]).all()]
      A.flush();del A;json.dump(dict(syms=S,t0=t0,noidx=mi,nobar=miss),open(D+m+'.json','w'));os.rename(D+m+'.tmp',D+m+'.npy');print(m,len(S),'nobar',miss,'noindex',len(mi),mi[:5],time.strftime('%X'),flush=True)
