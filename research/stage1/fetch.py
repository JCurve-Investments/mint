"""Stage 1 data: Kraken Futures public hourly trade candles + historical funding. Read-only public endpoints."""
import sys,pickle,datetime as dt,time
sys.path.insert(0,".")
from paper.venue import KrakenFutures
v=KrakenFutures(); out={}
now=dt.datetime.now(dt.timezone.utc)
for sym,start in (("PF_XBTUSD",dt.datetime(2022,3,20,tzinfo=dt.timezone.utc)),("PF_PAXGUSD",dt.datetime(2023,8,10,tzinfo=dt.timezone.utc))):
    rows={}; cur=start
    while cur<now:
        nxt=min(cur+dt.timedelta(days=90),now)
        for c in v.candles(sym,"1h",cur,nxt): rows[c[0]]=c
        cur=nxt
    c=sorted(rows.values()); 
    try: f,interval=v.funding_history(sym)
    except Exception as e: f,interval=[],None; print("funding err",sym,e)
    out[sym]={"candles":c,"funding":f,"funding_interval_h":interval}
    print(sym,"hourly bars",len(c),c[0][0],"->",c[-1][0],"| funding pts",len(f),"interval h",interval)
pickle.dump(out,open("research/stage1/data.pkl","wb"))
