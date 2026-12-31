import urllib.request,time,os,pandas as pd
D='/tmp/bk/review/bz/'; t0=time.time()
for m in pd.period_range('2020-08','2025-06',freq='M'):
    f=D+f'{m}.zip'
    if os.path.exists(f): continue
    if time.time()-t0>210: print('more',m); break
    try: b=urllib.request.urlopen(f'https://data.binance.vision/data/spot/monthly/aggTrades/PAXGUSDT/PAXGUSDT-aggTrades-{m}.zip',timeout=60).read(); open(f,'wb').write(b)
    except Exception as e: print(m,e)
print(len(os.listdir(D)))
