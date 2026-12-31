import sys,os,subprocess,pandas as pd,concurrent.futures as cf
B='https://data.binance.vision/data/'
J=[]
for s,d,a in (('BTCUSDT','btc','2017-08'),('PAXGUSDT','paxg','2020-08')):
    for m in pd.period_range(a,'2025-06',freq='M'): J.append((f'spot/monthly/klines/{s}/1m/{s}-1m-{m}.zip',f'/tmp/bk/flows/{d}/{m}.zip'))
def g(j):
    if os.path.exists(j[1]) and os.path.getsize(j[1])>1000: return
    r=subprocess.run(['curl','-sf','-m','100','--retry','3','-o',j[1],B+j[0]]); return None if r.returncode==0 else j[0]
with cf.ThreadPoolExecutor(6) as e: print([x for x in e.map(g,J) if x])
