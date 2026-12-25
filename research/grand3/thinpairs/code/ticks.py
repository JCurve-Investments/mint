"""Step 2: exact trades. For every pair and day with a candidate minute, read all trades of the thin pair (aggTrades) and the busy pair and the quote
second by second (1s bars), and keep each trade that printed more than 3% under fair, with what was known 1, 2, 5, 10 or 60 seconds before and what the busy pair paid afterwards."""
import sys,os,io,zipfile,subprocess,numpy as np,pandas as pd
import pyarrow as pa,pyarrow.csv as pc
from concurrent.futures import ThreadPoolExecutor
D="/home/user/w/data/r3/thinpairs/"; INV={"TRY":"USDTTRY","BRL":"USDTBRL"}; DL=(1,2,5,10,60); N=86400
def get(kind,sym,day):
    p=f"klines/{sym}/1s/{sym}-1s-{day}" if kind=="k" else f"aggTrades/{sym}/{sym}-aggTrades-{day}"
    for _ in range(4):
        r=subprocess.run(["curl","-s","-m","90","-w","%{http_code}",f"https://data.binance.vision/data/spot/daily/{p}.zip"],capture_output=True).stdout
        if r[-3:]==b"404": return None
        if r[-3:]==b"200":
            try: z=zipfile.ZipFile(io.BytesIO(r[:-3])); c=[0,3,4,5] if kind=="k" else [1,2,5,6]; b=z.read(z.namelist()[0]); T=pc.read_csv(pa.py_buffer(b),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=[f"f{i}" for i in c])); return {i:T[f"f{i}"].to_numpy(zero_copy_only=False) for i in c}
            except Exception: pass
    print("LOST",kind,sym,day,flush=True); return None
def sec(sym,day,inv=False):
    x=get("k",sym,day)
    if x is None: return None
    x=np.column_stack([x[i].astype(float) for i in (0,3,4,5)]); t=x[:,0]/(1e6 if x[0,0]>1e14 else 1e3); i=np.round(t-pd.Timestamp(day).timestamp()).astype(int); k=(i>=0)&(i<N); c=np.full(N,np.nan); l=c.copy(); c[i[k]]=x[k,2]; l[i[k]]=np.where(x[k,3]>0,x[k,1],x[k,2]); c=pd.Series(c).ffill().values; l=np.where(np.isfinite(l),l,c)
    if inv: return 1/c,1/c
    return c,l
def bday(b,day,g,W,BTC):
    """g: candidate minutes of coin b on this day, all quotes"""
    u=sec(b+"USDT",day)
    if u is None: return []
    uc,ul=u; T0=pd.Timestamp(day).timestamp(); out=[]; bc=BTC[0]
    for q,h in g.groupby("q"):
        if W.get(q) is None: continue
        w=W[q][0]; a=get("a",b+q,day)
        if a is None: continue
        px=a[1].astype(float); qy=a[2].astype(float); t=a[5].astype(float); t=t/(1e6 if t[0]>1e14 else 1e3)-T0; sell=np.array([str(v).lower()=="true" for v in a[6]]) if a[6].dtype!=bool else a[6]; F=uc/w; o=np.argsort(t,kind="stable"); px,qy,t,sell=px[o],qy[o],t[o],sell[o]
        s=np.floor(t).astype(int).clip(0,N-1); mins=np.isin(s//60,((h.t.values-T0)//60).astype(int)); ref=np.fmax.reduce([F[np.maximum(s-1-d,0)] for d in DL]); k=np.flatnonzero(mins&(px<.97*ref)&(t>70))
        if not len(k): continue
        z=dict(b=b,q=q,t=T0+t[k],p=px[k],usd=(px*qy)[k]*w[s[k]],sell=sell[k],tick=h.tick.iloc[0],step=h.step.iloc[0])
        for d in DL:
            i=s[k]-1-d if d<60 else (s[k]//60)*60-1; z[f"F{d}"]=F[i]; e=np.minimum(s[k]+d,N-1); e2=np.minimum(e+1,N-1); z[f"x{d}"]=np.fmin(ul[e],ul[e2])/w[e]; z[f"c{d}"]=uc[e]/w[e]
            j=np.searchsorted(t,t[k]-d if d<60 else (s[k]//60)*60,"left")-1; z[f"own{d}"]=np.where(j>=0,px[np.maximum(j,0)],np.nan)
        for hz in (300,900,3600): e=np.minimum(s[k]+hz,N-1); z[f"c{hz}"]=uc[e]/w[e]
        i2=s[k]-3; z["wt"]=w[s[k]]; z["F0"]=F[s[k]]
        I,ri=np.unique(np.maximum(i2,0),return_inverse=True); mx=lambda x,n,f=np.max:np.array([f(x[max(i-n,0):i+1]) for i in I])[ri]; at=np.maximum(i2,0)
        for n in (10,60,300): z[f"dn{n}"]=uc[at]/mx(uc,n)-1; z[f"bdn{n}"]=bc[at]/mx(bc,n)-1
        z["rng"]=mx(uc,3599)/mx(uc,3599,np.min)-1
        # thin pair afterwards: the price at which others BUY there (our sale as a waiting order would be hit)
        for hz in (60,600): 
            j=np.minimum(np.searchsorted(t,t[k]+hz,"left"),len(t)-1); z[f"thin{hz}"]=px[j]
        z["thinvol"]=float((px*qy*w[s]).sum()); z["ntr"]=len(px); out.append(pd.DataFrame(z))
    return out
def month(m,lim=.95,qs0=None,tag="tk",maxr=None):
    out=f"{D}{tag}_{m}.parquet"
    if os.path.exists(out): return
    C=pd.read_parquet(f"{D}scan_{m}.parquet"); C=C[(C.r<lim)&(C.tick<=.01)]; C=C[C.q.isin(qs0)] if qs0 else C; C["day"]=C.t//86400*86400; R=[]
    if maxr:      # only pairs that can be eligible that day (twice the limit, so that the exact rule is applied later)
        import elig; ok,r,_=elig.table(m,qs0,maxr); s=(r<=maxr).stack(); s=set(s[s].index); C=C[[(int(d//86400),b+q) in s for d,b,q in zip(C.day,C.b,C.q)]]
    with ThreadPoolExecutor(8) as ex:
        for day,g in C.groupby("day"):
            ds=pd.to_datetime(day,unit="s").strftime("%Y-%m-%d"); qs=sorted(set(g.q)|{"BTC"}); W=dict(zip(qs,ex.map(lambda q:sec(INV.get(q,q+"USDT"),ds,q in INV),qs)))
            if W["BTC"] is None: continue
            for r in ex.map(lambda a:bday(a[0],ds,a[1],W,W["BTC"]),list(g.groupby("b"))): R+=r
    R=pd.concat(R,ignore_index=True); f=R.select_dtypes("float64").columns.difference(["t"]); R.to_parquet(out); print(m,"trades",len(R),"pairs",R.groupby(["b","q"]).ngroups,flush=True)
if __name__=="__main__":
    if sys.argv[1]=="stable": [month(m,.97,["USDC","FDUSD","TUSD","BUSD"],"ts") for m in sys.argv[2:]]      # dollar quotes, down to 3%
    elif sys.argv[1]=="conf": [month(m,.95,["USDC","FDUSD","TUSD","BUSD"],"tc",.06) for m in sys.argv[2:]]      # confirm part, dollar quotes
    elif sys.argv[1]=="confcoin": [month(m,.95,["BTC","ETH","BNB"],"tb",.06) for m in sys.argv[2:]]
    elif sys.argv[1]=="hard": [month(m,.95,["BTC","ETH","BNB","EUR"],"th") for m in sys.argv[2:]]
    else: [month(m) for m in sys.argv[1:]]
