"""Download the public trade tape week by week (only trades dated before 1 July 2025; contracts are matched later and any that closed later are dropped).
usage: tape.py START END [STEP weeks]; writes one parquet a week."""
import sys,os,time,datetime as dt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import api; api.GAP=0.12
import pandas as pd
D='/home/user/w/data/r2/predmarkets/trades/'
a=dt.date.fromisoformat(sys.argv[1]);end=min(dt.date.fromisoformat(sys.argv[2]),dt.date(2025,7,1))
STEP=int(sys.argv[3]) if len(sys.argv)>3 else 1
ep=lambda d:int(dt.datetime(d.year,d.month,d.day,tzinfo=dt.timezone.utc).timestamp())
while a<end:
    b=min(a+dt.timedelta(7),end); f=D+f'{a}.parquet'
    if not os.path.exists(f):
        rows=[];c='';t0=time.time()
        while True:
            d=api.get(f'/historical/trades?limit=1000&min_ts={ep(a)}&max_ts={ep(b)-1}'+(f'&cursor={c}' if c else ''))
            if '_err' in d: print(a,d,flush=True); sys.exit(1)
            for x in d.get('trades') or []:
                if x['created_time']<api.LOCK:
                    rows.append((x['ticker'],x['created_time'],round(float(x['yes_price_dollars'])*100,2),float(x['count_fp']),x['taker_side'],bool(x.get('is_block_trade'))))
            c=d.get('cursor')
            if not c: break
        t=pd.DataFrame(rows,columns=['ticker','ts','p','n','side','block'])
        if len(t):
            t['ts']=pd.to_datetime(t.ts,format='ISO8601',utc=True); t['ticker']=t.ticker.astype('category'); t['side']=t.side.astype('category')
        t.to_parquet(f+'.tmp'); os.replace(f+'.tmp',f)
        print(a,len(t),round(time.time()-t0),'s',flush=True)
    a=a+dt.timedelta(7*STEP)
