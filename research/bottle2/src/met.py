import pandas as pd,requests,concurrent.futures as cf,os,io,zipfile
E=pd.read_parquet('/tmp/bk/um/ev.parquet'); S=requests.Session(); S.mount('https://',requests.adapters.HTTPAdapter(pool_maxsize=40,max_retries=3)); os.makedirs('/tmp/bk/um/m',exist_ok=True)
K={(s,(t-pd.Timedelta(days=k)).strftime('%Y-%m-%d')) for t,s in zip(E.t,E.s) for k in(1,11)}; print(len(K))
def g(k):
    s,d=k; f=f'/tmp/bk/um/m/{s}_{d}.csv'
    if os.path.exists(f): return 1
    r=S.get(f'https://data.binance.vision/data/futures/um/daily/metrics/{s}/{s}-metrics-{d}.zip',timeout=60)
    if not r.ok: return 0
    z=zipfile.ZipFile(io.BytesIO(r.content)); x=pd.read_csv(z.open(z.namelist()[0])); x.sort_values('create_time').tail(3).to_csv(f,index=False); return 1
with cf.ThreadPoolExecutor(40) as ex: print(sum(ex.map(g,K)))
