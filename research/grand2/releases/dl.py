"""Binance spot 1-minute bars -> npz per coin-month (t minutes since epoch, o h l c, quote volume). Stops at 2025-06."""
import sys,io,zipfile,urllib.request,os,time,numpy as np
D='/home/user/w/data/r2/releases/px/'
def months(a,b='2025-06'):
    y,m=map(int,a.split('-'))
    while f'{y}-{m:02d}'<=b:
        yield f'{y}-{m:02d}'; m+=1
        if m>12: y+=1;m=1
start={'BTC':'2017-08','ETH':'2017-08','PAXG':'2020-08','LTC':'2017-12','XRP':'2018-05','ADA':'2018-04','LINK':'2019-01','DOGE':'2019-07','SOL':'2020-08'}
for c in sys.argv[1:]:
    for mo in months(start[c]):
        f=f'{D}{c}-{mo}.npz'
        if os.path.exists(f): continue
        u=f'https://data.binance.vision/data/spot/monthly/klines/{c}USDT/1m/{c}USDT-1m-{mo}.zip'
        for k in range(4):
            try: b=urllib.request.urlopen(u,timeout=60).read(); break
            except Exception as e:
                b=None
                if '404' in str(e): break
                time.sleep(2**k)
        if not b: print('miss',c,mo,flush=True); continue
        z=zipfile.ZipFile(io.BytesIO(b)); txt=z.read(z.namelist()[0]).decode()
        if not txt[0].isdigit(): txt=txt.split('\n',1)[1]
        a=np.loadtxt(io.StringIO(txt),delimiter=',',usecols=(0,1,2,3,4,7))
        t=a[:,0]; t=np.where(t>1e14,t/1000,t)//60000
        np.savez_compressed(f,t=t.astype('i4'),p=a[:,1:5],v=a[:,5].astype('f4'))
    print('done',c,flush=True)
