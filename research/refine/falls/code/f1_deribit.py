"""Real Deribit trades of quarterly puts struck about 20% under the price, 70 to 100 days before expiry. Everything ends 30 June 2025."""
import json,time,urllib.request,calendar,pandas as pd,numpy as np,os
OUTF='/tmp/e8/raw/refine_falls/puts90.csv'; T=pd.Timestamp; END=T('2025-07-01'); U='https://history.deribit.com/api/v2/public/get_last_trades_by_instrument_and_time?include_old=true&count=200&instrument_name=%s&start_timestamp=%d&end_timestamp=%d'
btc=pd.read_csv('/tmp/ext/binance_btcusdt_1h.csv',index_col=0,parse_dates=True).close; eth=pd.read_parquet('/tmp/e8/raw/trend/coins_1h.parquet').ETH.dropna(); R=[]
def fri(y,m): d=T(y,m,calendar.monthrange(y,m)[1]); return d-pd.Timedelta(days=(d.dayofweek-4)%7)
for cur,px in(('BTC',btc),('ETH',eth)):
    for y in range(2019,2026):
        for mo in(3,6,9,12):
            e=fri(y,mo)+pd.Timedelta('8h')
            if (y,mo)==(2024,3): e=T('2024-03-29 08:00')
            a,b=e-pd.Timedelta('100D'),e-pd.Timedelta('70D')
            if a<T('2019-04-01') or b>=END: continue
            S=px.asof(e-pd.Timedelta('90D')); st=(1000 if S>15000 else 250) if cur=='BTC' else (100 if S>1500 else 50 if S>700 else 10); ks=[k for k in np.arange(np.ceil(.72*S/st)*st,.88*S,st)]; ks=sorted(ks,key=lambda k:abs(k/S-.8))[:14]; got=0
            for k in ks:
                n=f"{cur}-{e.day}{calendar.month_abbr[e.month].upper()}{str(y)[2:]}-{int(k)}-P"
                try: z=json.load(urllib.request.urlopen(U%(n,a.timestamp()*1000,min(b,END).timestamp()*1000),timeout=30))['result']['trades']
                except Exception as x: z=[]
                for t in z: R.append(dict(cur=cur,exp=e,k=k,t=T(t['timestamp'],unit='ms'),px=t['price'],mark=t.get('mark_price'),iv=t.get('iv'),idx=t.get('index_price'),amt=t['amount'],side=t['direction']))
                got+=len(z); time.sleep(.08)
                if got>400: break
            print(n[:12],round(S),got,flush=True)
d=pd.DataFrame(R); d=d[d.t<END]; assert d.t.max()<END; d.to_csv(OUTF,index=False); print(len(d))
