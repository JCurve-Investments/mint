"""Coinbase ETH-USD hourly closes, Feb 2021 to June 2025"""
import urllib.request,json,time,datetime as dt
U=dt.timezone.utc; a=dt.datetime(2021,2,1,tzinfo=U); z=dt.datetime(2025,7,1,tzinfo=U); R={}
while a<z:
    b=min(a+dt.timedelta(hours=299),z-dt.timedelta(hours=1)); u=f"https://api.exchange.coinbase.com/products/ETH-USD/candles?granularity=3600&start={a:%Y-%m-%dT%H:%M:%SZ}&end={b:%Y-%m-%dT%H:%M:%SZ}"
    for k in range(5):
        try: j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'python'}),timeout=30)); break
        except Exception as e: time.sleep(2)
    for r in j: R[r[0]]=r[4]
    a=b+dt.timedelta(hours=1); time.sleep(.15)
E1=z.timestamp(); K=sorted(k for k in R if k<E1)
open('/tmp/solve_fund/eth_1h.csv','w').write('t,close\n'+'\n'.join(f'{k},{R[k]}' for k in K)); print(len(K),dt.datetime.fromtimestamp(K[0],U),dt.datetime.fromtimestamp(K[-1],U))
