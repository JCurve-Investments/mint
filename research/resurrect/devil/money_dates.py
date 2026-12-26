"""Latest date in every file the money parts use. Prints dates only, never values."""
import os,re,json,pandas as pd,datetime as dt
END='2025-07-01'; bad=[]; n=0; skip=[]
roots=['/tmp/e8/raw','/home/user/wt/ee9zkn/research/hybrid/carry/data','/home/user/wt/ee9zkn/research/hybrid/carry/out']
for r in roots:
    for d,_,fs in os.walk(r):
        for f in fs:
            p=os.path.join(d,f); m=None
            try:
                if f.endswith('.parquet'):
                    x=pd.read_parquet(p); c=[]
                    if isinstance(x.index,pd.DatetimeIndex): c.append(x.index.max())
                    for k in x:
                        if str(x[k].dtype).startswith('datetime'): c.append(x[k].max())
                        elif k in('t','ts','time') and x[k].dtype.kind=='i': c.append(pd.to_datetime(x[k].max(),unit='ms' if x[k].max()>1e11 else 's'))
                        elif k in ('d','date','day','time') : c.append(pd.to_datetime(str(x[k].astype(str).max())[:10]))
                    c=[pd.Timestamp(q).tz_localize(None) if pd.Timestamp(q).tzinfo else pd.Timestamp(q) for q in c]; m=str(max(c))[:10] if c else None
                else:
                    s=open(p,errors='ignore').read(60_000_000) if os.path.getsize(p)<6e7 else ''
                    a=re.findall(r'(20[12]\d-[01]\d-[0-3]\d)',s); b=[int(q) for q in re.findall(r'(?<![\d.])(1[4-9]\d{8})(?!\d)',s)] if f.endswith('.json') else []
                    b2=[int(q)//1000 for q in re.findall(r'(?<![\d.])(1[4-9]\d{11})(?!\d)',s)] if f.endswith(('.csv','.jsonl')) else []
                    c=([max(a)] if a else [])+[str(dt.datetime.utcfromtimestamp(max(q)))[:10] for q in (b,b2) if q]; m=max(c) if c else None
            except Exception as e: skip.append((p,repr(e)[:60])); continue
            n+=1
            if m is None: skip.append((p,'no date'))
            elif m>=END: bad.append((p,m)) if '/y_' not in p else None
print(n,'files read; from July 2025 on:'); [print(*b) for b in bad[:40]]; print(len(bad)); print('no date or unreadable',len(skip)); [print(*s) for s in skip[:40]]
