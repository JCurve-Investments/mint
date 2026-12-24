"""Raw public trade tape for the 12 unopened weeks (whole UTC weeks from Monday). Resumable a day at a time; keeps every raw field that matters. Only before 1 July 2025."""
import urllib.request,urllib.error,http.client,json,time,os,sys,datetime as dt
import pandas as pd
B='https://api.elections.kalshi.com/trade-api/v2'; OUT='/home/user/w/data/r2/review_r3/trades/'; LOCK='2025-07-01'
WEEKS=['2025-01-20','2025-06-09','2025-03-31','2025-05-12','2025-02-17','2025-06-23','2025-04-28','2025-03-03','2025-05-26','2025-02-03','2025-04-14','2025-03-17']
def get(u):
    k=0
    while 1:
        try:
            with urllib.request.urlopen(B+u,timeout=60) as r:
                rem=int(r.headers.get('x-ratelimit-remaining') or 600); d=json.loads(r.read())
            if rem<250: time.sleep(.3)
            return d
        except urllib.error.HTTPError as e:
            k+=1
            if e.code not in(429,500,502,503,504) or k>200: raise
            time.sleep(min(10,max(.7+.3*k,float(e.headers.get('x-ratelimit-reset') or 0)+.05)) if e.code==429 else min(10,1+k))
        except (urllib.error.URLError,TimeoutError,ConnectionError,http.client.HTTPException,json.JSONDecodeError):
            k+=1
            if k>20: raise
            time.sleep(2+k)
if __name__=='__main__':
    lane=int(sys.argv[1]) if len(sys.argv)>1 else 0; lanes=int(sys.argv[2]) if len(sys.argv)>2 else 1
    days=[dt.date.fromisoformat(w)+dt.timedelta(i) for w in WEEKS for i in range(7)]
    for j,d in enumerate(days):
        if j%lanes!=lane: continue
        assert d<dt.date(2025,7,1); f=OUT+f'{d}.parquet'
        if os.path.exists(f): continue
        a=int(dt.datetime(d.year,d.month,d.day,tzinfo=dt.timezone.utc).timestamp()); c='';R=[];t0=time.time();calls=0
        while 1:
            x=get(f'/historical/trades?limit=1000&min_ts={a}&max_ts={a+86399}'+(f'&cursor={c}' if c else '')); calls+=1
            for q in x.get('trades') or []:
                if q['created_time']<LOCK: R.append((q['trade_id'],q['ticker'],q['created_time'],round(float(q['yes_price_dollars'])*100,2),round(float(q['no_price_dollars'])*100,2),float(q['count_fp']),q['taker_side'],q.get('taker_book_side'),bool(q.get('is_block_trade'))))
            c=x.get('cursor')
            if not c: break
        t=pd.DataFrame(R,columns=['id','ticker','ts','yes','no','n','side','book_side','block']); t['ts']=pd.to_datetime(t.ts,format='ISO8601',utc=True)
        for k in('ticker','side','book_side'): t[k]=t[k].astype('category')
        t.to_parquet(f+'.tmp',compression='zstd'); os.replace(f+'.tmp',f); print(time.strftime('%X'),d,len(t),calls,round(time.time()-t0),'s',flush=True)
