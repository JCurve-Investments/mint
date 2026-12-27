import json,subprocess,time,datetime as dt,numpy as np,pandas as pd,os,sys
D="/home/user/w/data/r3/principle/cb/"; os.makedirs(D,exist_ok=True)
def get(p,g,a,b):
    f=lambda x:dt.datetime.fromtimestamp(x,dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for k in range(6):
        t=subprocess.run(["curl","-s","-m","30","-A","Mozilla/5.0",f"https://api.exchange.coinbase.com/products/{p}/candles?granularity={g}&start={f(a)}&end={f(b)}"],capture_output=True,text=True).stdout
        try: j=json.loads(t)
        except Exception: time.sleep(2); continue
        if isinstance(j,list): return j
        if "NotFound" in str(j) or "not found" in str(j).lower(): return None
        time.sleep(2)
    return None
T1=1751328000
def hours(p):
    f=D+p+"_1h.npy"
    if os.path.exists(f): return np.load(f)
    o=[]; b=T1; empty=0
    while b>1514764800 and empty<20:
        j=get(p,3600,b-300*3600,b-3600)
        if j is None: return None
        o+=j; empty=empty+1 if not j else 0; b-=300*3600; time.sleep(.12)
    if not o: return None
    v=np.array(o,float); v=v[np.argsort(v[:,0])]; v=v[np.unique(v[:,0],return_index=True)[1]]; np.save(f,v); return v
def minutes(p,v,thr):
    f=D+p+"_1m.npy"
    if os.path.exists(f): return np.load(f)
    s=pd.Series(v[:,4],pd.to_datetime(v[:,0],unit="s")); V=np.nanmax([s.rolling("24h").median().shift().values,s.rolling("24h").median().values,s.rolling("24h").max().values*(1-.0015)],axis=0)
    bad=v[v[:,1]<V*(1-thr),0]; need=set()
    for t in bad:
        for k in range(-25,3): need.add(int(t)+3600*k)
    # after a possible fill: hourly bars decide the exit unless the target was touched, so also fetch 8 hours after
        for k in range(3,9): need.add(int(t)+3600*k)
    blk=sorted({x//18000*18000 for x in need}); o=[]
    for x in blk:
        j=get(p,60,x,x+18000-60); o+=j or []; time.sleep(.1)
    v=np.array(o,float).reshape(-1,6); 
    if len(v): v=v[np.unique(v[:,0],return_index=True)[1]]
    np.save(f,v); print(p,"minutes",len(blk),len(v),flush=True); return v
if __name__=="__main__":
    for p in sys.argv[1].split():
        v=hours(p); print(p,None if v is None else (len(v),str(dt.datetime.fromtimestamp(v[0,0],dt.timezone.utc))[:10],str(dt.datetime.fromtimestamp(v[-1,0],dt.timezone.utc))[:10]),flush=True)
        if v is not None: minutes(p,v,.005 if "BTC" not in p and "ETH" not in p else .01)
