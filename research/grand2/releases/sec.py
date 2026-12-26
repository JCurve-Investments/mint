"""One-second bars, 8:20 to 8:45 New York on CPI and payroll days."""
from design import *; import io,zipfile,urllib.request
O2=P+'sec/'; os.makedirs(O2,exist_ok=True)
def get(c,t):
    f=O2+f'{c}-{t:%Y-%m-%d}.npz'
    if os.path.exists(f): return
    u=f'https://data.binance.vision/data/spot/daily/klines/{c}USDT/1s/{c}USDT-1s-{t:%Y-%m-%d}.zip'
    try: b=urllib.request.urlopen(u,timeout=60).read()
    except Exception as x: print('miss',c,t.date(),str(x)[:40]); return
    z=zipfile.ZipFile(io.BytesIO(b)); s=z.read(z.namelist()[0]).decode().splitlines(); T=int(t.timestamp()); keep=[]
    for l in s:
        q=l.split(',',8)
        if not q[0].isdigit(): continue
        a=int(q[0]); a=a//1000000 if a>1e14 else a//1000
        if T-600<=a<T+900: keep.append((a-T,float(q[1]),float(q[2]),float(q[3]),float(q[4]),float(q[7])))
    np.savez_compressed(f,x=np.array(keep))
if __name__=='__main__':
    t=sorted(set(fam('CPI+NFP').t))
    for c in ('BTC','PAXG'):
        for x in t:
            if c=='PAXG' and x<pd.Timestamp('2020-09-01',tz='UTC'): continue
            get(c,x)
        print('done',c,flush=True)
