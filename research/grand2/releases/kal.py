"""Kalshi public archive, one slow request at a time with back-off (no account). Only markets that closed before 2025-07-01."""
import urllib.request,json,time,sys,os,calendar
B='https://api.elections.kalshi.com/trade-api/v2/'
O='/home/user/w/data/r2/releases/kal/'; os.makedirs(O,exist_ok=True)
CUT='2025-07-01'
def get(p,wait=1.2):
    for k in range(12):
        try:
            time.sleep(wait); return json.load(urllib.request.urlopen(B+p,timeout=30))
        except urllib.error.HTTPError as e:
            if e.code==404: return None
            time.sleep(min(60,3*2**k))
        except Exception: time.sleep(5)
    return None
def markets(s):
    f=O+s+'.json'
    if os.path.exists(f): return json.load(open(f))
    out=[];cur=''
    while True:
        d=get(f'historical/markets?series_ticker={s}&limit=1000'+(f'&cursor={cur}' if cur else ''))
        if not d: break
        out+=[m for m in d.get('markets',[]) if m['close_time']<CUT]; cur=d.get('cursor','')
        if not cur or not d.get('markets'): break
    json.dump(out,open(f,'w')); print(s,len(out),out[0]['ticker'] if out else '',out[-1]['ticker'] if out else '',flush=True); return out
def ts(x): return calendar.timegm(time.strptime(x[:19],'%Y-%m-%dT%H:%M:%S'))
if __name__=='__main__':
    for s in sys.argv[1:]:
        ms=markets(s); f=O+s+'_c.json'; c=json.load(open(f)) if os.path.exists(f) else {}
        for i,m in enumerate(ms):
            t=m['ticker']
            if t in c: continue
            e=ts(m['close_time']); d=get(f'historical/markets/{t}/candlesticks?start_ts={e-9*86400}&end_ts={e}&period_interval=60')
            c[t]=(d or {}).get('candlesticks',[])
            if i%20==0: json.dump(c,open(f,'w'))
        json.dump(c,open(f,'w')); print('candles',s,len(c),sum(1 for x in c.values() if x),flush=True)
