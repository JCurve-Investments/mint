import sys,time,requests,pandas as pd,os
T=sys.argv[1:]; H={'User-Agent':'Mozilla/5.0'}
for s in T:
    f=f'/tmp/bk/structure/yh/{s.replace("=","_").replace("^","_")}.csv'
    if os.path.exists(f): continue
    for a in range(4):
        r=requests.get(f'https://query2.finance.yahoo.com/v8/finance/chart/{s}',params=dict(period1=0,period2=1751313600,interval='1d',events='div,splits'),headers=H,timeout=30)
        if r.status_code==429: time.sleep(20*(a+1)); continue
        break
    try:
        j=r.json()['chart']['result'][0]; q=j['indicators']['quote'][0]; d=pd.DataFrame(dict(o=q['open'],c=q['close'],v=q['volume'],a=j['indicators']['adjclose'][0]['adjclose']),index=pd.to_datetime(j['timestamp'],unit='s').normalize()); d=d[d.index<'2025-07-01'].dropna(subset=['a']); d.to_csv(f); print(s,len(d),d.index[0].date(),d.index[-1].date(),j['meta'].get('longName'),round(d.c.min(),2),round(d.c.max(),2))
    except Exception as e: print(s,'MISSING',r.status_code,str(r.text)[:90].replace('\n',' '))
    time.sleep(1.5)
