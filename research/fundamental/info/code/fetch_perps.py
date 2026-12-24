"""All Binance USDT perpetuals, dead ones included: daily bars and funding, first month to 2025-06. No later file is requested."""
import io,re,sys,time,urllib.request,urllib.error,urllib.parse,zipfile
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
OUT="/tmp/e8/raw/fund1_info"; BV="https://data.binance.vision/"; S3="https://s3-ap-northeast-1.amazonaws.com/data.binance.vision?prefix="
def get(u):
    for k in range(6):
        try: return urllib.request.urlopen(u,timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code==404: return None
        except Exception: pass
        time.sleep(1.5**k)
    raise RuntimeError(u)
def keys(p):
    x=get(S3+urllib.parse.quote(p)).decode(); return [k for k in re.findall(r"<Key>([^<]+\.zip)</Key>",x) if k[-11:-4]<="2025-06"]
def table(k):
    b=get(BV+urllib.parse.quote(k)); z=zipfile.ZipFile(io.BytesIO(b)); a=pd.read_csv(z.open(z.namelist()[0]),header=None,dtype=str); a=a[a[0].str.isdigit().fillna(False)]; return a
def one(s):
    try:
        K=[table(k)[[0,1,2,3,4,7]] for k in keys(f"data/futures/um/monthly/klines/{s}/1d/")]
        if not K: return None
        a=pd.concat(K).astype(float); a.columns=["t","o","h","l","c","qv"]; a["s"]=s
        F=[table(k).iloc[:,[0,2]] for k in keys(f"data/futures/um/monthly/fundingRate/{s}/")]
        f=None
        if F: f=pd.concat(F).astype(float); f.columns=["t","f"]; f["s"]=s
        return a,f
    except Exception as e: return (s,repr(e))
S=open("/tmp/work/info/syms.txt").read().split(); P=[];Q=[];bad=[]
with ThreadPoolExecutor(24) as ex:
    for i,r in enumerate(ex.map(one,S)):
        if r is None: continue
        if isinstance(r[0],str): bad.append(r); continue
        P.append(r[0]); 
        if r[1] is not None: Q.append(r[1])
        if i%100==0: print(i,len(P),flush=True)
p=pd.concat(P); q=pd.concat(Q)
for x in (p,q): x["date"]=pd.to_datetime(x.t,unit="ms")
p=p[p.date<"2025-07-01"]; q=q[q.date<"2025-07-01"]
p.drop(columns="t").to_parquet(f"{OUT}/perps.parquet"); q.drop(columns="t").to_parquet(f"{OUT}/perp_funding.parquet"); print("done",p.s.nunique(),len(p),q.s.nunique(),len(q),"bad",bad[:10],len(bad))
