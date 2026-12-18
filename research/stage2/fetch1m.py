import sys,pickle,datetime as dt
sys.path.insert(0,".")
from paper.venue import KrakenFutures
v=KrakenFutures(); out={}; now=dt.datetime.now(dt.timezone.utc); start=dt.datetime(2026,11,6,tzinfo=dt.timezone.utc)
for sym in ("PF_XBTUSD","PF_PAXGUSD"):
    rows={}; cur=start
    while cur<now:
        nxt=min(cur+dt.timedelta(days=1),now)
        for c in v.candles(sym,"1m",cur,nxt): rows[c[0]]=c
        cur=nxt
    out[sym]=sorted(rows.values()); print(sym,len(out[sym]),out[sym][0][0],out[sym][-1][0])
pickle.dump(out,open("research/stage2/min.pkl","wb"))
