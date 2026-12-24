import urllib.request,json,sys,pandas as pd
def y(s,a=1262304000,z=1751241600,iv='1d'):
    u=f'https://query1.finance.yahoo.com/v8/finance/chart/{s}?period1={a}&period2={z}&interval={iv}&events=div'
    try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30))['chart']['result'][0]
    except Exception as e: return None
    if 'timestamp' not in r: return None
    q=r['indicators']['quote'][0]; d=pd.DataFrame(dict(o=q['open'],h=q['high'],l=q['low'],c=q['close'],v=q['volume'],adj=(r['indicators'].get('adjclose') or [{'adjclose':q['close']}])[0]['adjclose'])); d.index=pd.to_datetime(r['timestamp'],unit='s'); d['tz']=r['meta']['exchangeTimezoneName']; return d
if __name__=='__main__':
    for s in sys.argv[1:]:
        d=y(s); print(s, None if d is None else (len(d),d.index[0],d.index[-1],round(d.adj.iloc[-1],2)))
