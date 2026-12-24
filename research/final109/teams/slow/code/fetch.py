import sys,time,json,subprocess,os
from concurrent.futures import ThreadPoolExecutor as T
R='/tmp/e8/raw/f109_slow'
def get(u,ua=None): return subprocess.run(['curl','-s','-m','60','--retry','2']+(['-A',ua] if ua else [])+[u],capture_output=True).stdout
CC='AU AT BE CA DK FI FR DE IE IT JP KR NL NZ NO PT ZA ES SE CH GB'.split()
S=['DGS30','DGS10','DGS5','CPIAUCNS','DTWEXM','TB3MS','VXOCLS','DEXGEUS']+[f'MANMM101{c}M189S' for c in CC]+[f'SPASTT01{c}M661N' for c in CC]+[f'IRSTCI01{c}M156N' for c in CC]
def fr(s):
    d=get(f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}&cosd=1955-01-01&coed=2025-06-30'); ok=d[:20].startswith(b'observation_date')
    if ok: open(f'{R}/fred/{s}.csv','wb').write(d)
    return s,ok,d[-25:] if ok else d[:60]
Y='HUT BITF HIVE CLSK BTBT CAN WULF CIFR IREN GLXY.TO BTDR SOS EBON ARBK ^FTSE ^N225 ^GDAXI ^GSPC ETH-USD'.split()
def ya(s):
    from urllib.parse import quote
    d=get(f'https://query1.finance.yahoo.com/v8/finance/chart/{quote(s)}?period1=0&period2=1751241600&interval=1d','Mozilla/5.0')
    try:
        j=json.loads(d)['chart']['result'][0]; q=j['indicators']['quote'][0]['close']; a=j['indicators'].get('adjclose',[{}])[0].get('adjclose',q); tz=j['meta']['exchangeTimezoneName']
        import pandas as pd; ix=pd.to_datetime(j['timestamp'],unit='s',utc=True).tz_convert(tz).tz_localize(None).normalize(); o=pd.DataFrame(dict(c=q,adj=a),index=ix); o=o[o.index<'2025-07-01']; o.to_csv(f'{R}/y/{s}.csv'); return s,True,(str(o.index[0]),str(o.index[-1]),len(o))
    except Exception as e: return s,False,(repr(e),d[:80])
with T(6) as p:
    for r in p.map(fr,S): print(*r)
    for r in p.map(ya,Y): print(*r)
