"""Download daily prices up to 30 June 2025 from Yahoo. Prints only dates and counts."""
import sys,json,time,urllib.request,datetime as dt,os
OUT='/tmp/solve_fund/yh/'; P1=1262304000; P2=int(dt.datetime(2025,7,1,tzinfo=dt.timezone.utc).timestamp())
for s in sys.argv[1:]:
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={P1}&period2={P2}&interval=1d&events=div%2Csplit'
    try:
        j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=40))['chart']['result'][0]; m=j['meta']; q=j['indicators']['quote'][0]; a=j['indicators'].get('adjclose',[{}])[0].get('adjclose',q['close']); tz=__import__('zoneinfo').ZoneInfo(m['exchangeTimezoneName'])
        R=[(dt.datetime.fromtimestamp(t,tz).strftime('%Y-%m-%d'),c,x,v) for t,c,x,v in zip(j['timestamp'],q['close'],a,q['volume']) if c is not None]; R=[r for r in R if r[0]<'2025-07-01']
        open(OUT+s.replace('=','_')+'.csv','w').write('date,close,adj,volume\n'+'\n'.join(','.join(map(str,r)) for r in R)); print(s,m.get('exchangeName'),m.get('currency'),(m.get('longName') or '')[:60],R[0][0],R[-1][0],len(R),'div',len(j.get('events',{}).get('dividends',{})),'split',len(j.get('events',{}).get('splits',{})))
    except Exception as e: print(s,'FAIL',str(e)[:80])
    time.sleep(.4)
