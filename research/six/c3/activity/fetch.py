"""Download Dukascopy tick months to June 2025, reduce to minute bars in /tmp/g7/tk/m, delete the ticks."""
import json,os,subprocess,time,pandas as pd,pyarrow.parquet as q
B='https://huggingface.co/';R='datasets/Henrik404/dukascopy-ticks'
def sh(u,o):
    for i in range(6): # fresh connection after a stall
        if subprocess.run(['curl','-sfL','--connect-timeout','8','--speed-limit','20000','--speed-time','8','-m','60','-o',o,u]).returncode==0: return 0
        time.sleep(1)
    return 1
for s in 'XAUUSD XAGUSD EURUSD GBPUSD USDJPY USDCHF AUDUSD'.split():
    l=f'/tmp/g7/tk/{s}.json'; sh(f'{B}api/{R}/tree/main/data/{s}',l); P=100000 if s[:3] in('EUR','GBP','AUD') or s=='USDCHF' else 1000
    for f in sorted(json.load(open(l)),key=lambda f:f['path']):
        p=f['path']; m=p[-15:-8]; o=f'/tmp/g7/tk/m/{s}_{m}.parquet'
        if m>'2025-06' or os.path.exists(o): continue
        t=f'/tmp/g7/tk/tmp_{s}.parquet'
        if sh(f'{B}{R}/resolve/main/{p}',t): print('FAIL',p,flush=True); continue
        try: d=q.read_table(t).to_pandas()
        except Exception as e: print('BAD',p,e,flush=True); continue
        d=d[d.timestamp<'2025-07-01']; a,b=d.ask/P,d.bid/P; mid=(a+b)/2
        x=pd.DataFrame(dict(ts=d.timestamp.dt.tz_localize(None).dt.floor('min'),mid=mid,sp=(a-b)/mid*1e4,av=d.ask_volume,bv=d.bid_volume,neg=(a<=b)*1))
        g=x.groupby('ts'); r=g.agg(o=('mid','first'),h=('mid','max'),l=('mid','min'),c=('mid','last'),n=('mid','size'),sp=('sp','mean'),sp1=('sp','first'),av=('av','mean'),bv=('bv','mean'),neg=('neg','sum'))
        r.to_parquet(o); os.remove(t); print(s,m,len(d),len(r),flush=True)
