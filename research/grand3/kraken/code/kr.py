"""Kraken public calls: one at a time, one a second (Kraken's stated safe pace), longer waits when told so."""
import json,time,urllib.request
API="https://api.kraken.com/0/public/";nx=[0.];stat=dict(calls=0,limited=0,failed=0)
def get(u,pace=1.0):
    for k in range(9):
        time.sleep(max(0,nx[0]-time.time()));nx[0]=time.time()+pace;stat['calls']+=1
        try: r=json.loads(urllib.request.urlopen(urllib.request.Request(API+u,headers={"User-Agent":"python"}),timeout=40).read())
        except Exception as e: time.sleep(3+2*k);continue
        if not r["error"]: return r["result"]
        if "Rate" in str(r["error"]) or "Too many" in str(r["error"]) or "busy" in str(r["error"]) or "navailable" in str(r["error"]): stat['limited']+=1;time.sleep(5+5*k);continue
        return None
    stat['failed']+=1;return False
