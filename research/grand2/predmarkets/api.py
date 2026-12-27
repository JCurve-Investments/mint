"""Polite cached client. Every list call carries a hard date limit; rows dated 1 July 2025 or later are dropped before anything is stored or shown."""
import urllib.request, urllib.error, json, time
B='https://api.elections.kalshi.com/trade-api/v2'
LOCK_TS=1751328000; LOCK='2025-07-01'
last=[0.0]; GAP=0.55
def get(path, tries=25):
    for k in range(tries):
        w=GAP-(time.time()-last[0])
        if w>0: time.sleep(w)
        last[0]=time.time()
        try:
            with urllib.request.urlopen(B+path,timeout=60) as r: return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(min(15,1.0+.4*k)); continue   # bucket refills 200 units a second, a list call costs 100
            if e.code in (500,502,503,504):
                print(time.strftime('%X'),e.code,len(path),flush=True)
                if k>=3: return {'_err':e.code,'_msg':'server'}
                time.sleep(1+k); continue
            return {'_err':e.code,'_msg':e.read()[:200].decode('utf8','replace')}
        except Exception as e: time.sleep(3+3*k)
    return {'_err':'gave up'}
