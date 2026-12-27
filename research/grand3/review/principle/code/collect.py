# Own rebuild of P9, step 1: raw minute bars -> table of every minute whose low is 2.5% or more under fair, with the minutes around it
import sys,os,re,io,json,zipfile,time,requests,numpy as np,pandas as pd
from concurrent.futures import ThreadPoolExecutor
OUT="/home/user/w/data/r3/rev_principle/"; SYM=json.load(open("/home/user/w/data/r3/principle/list_spot.json")); SS=set(SYM)
QUOTES=["BTC","ETH","BNB","BUSD","USDC","FDUSD","TUSD"]
NOCOIN=set("USDC BUSD TUSD PAX USDP DAI FDUSD USDS UST USTC SUSD EUR GBP AUD USD1 USDE XUSD AEUR EURI WBTC WBETH BETH BNSOL PAXG USDSB BFUSD".split())
ses=requests.Session(); ses.mount("https://",requests.adapters.HTTPAdapter(pool_maxsize=16))
def fetch(sym,m):
    u=f"https://data.binance.vision/data/spot/monthly/klines/{sym}/1m/{sym}-1m-{m}.zip"
    for k in range(5):
        try:
            r=ses.get(u,timeout=90)
            if r.status_code==404: return None
            if r.status_code==200: z=zipfile.ZipFile(io.BytesIO(r.content)); return z.read(z.namelist()[0])
        except Exception as e: pass
        time.sleep(1+k)
    print("LOST",sym,m,flush=True); return None
def grid(raw,t0,n):
    # columns: open time,o,h,l,c,vol,close time,quote vol,trades,taker buy base,taker buy quote
    a=pd.read_csv(io.BytesIO(raw),header=None,usecols=[0,1,2,3,4,7,8,10]).to_numpy(float); a[:,0]=np.where(a[:,0]>1e14,a[:,0]/1e6,a[:,0]/1e3)
    i=np.rint((a[:,0]-t0)/60).astype(int); ok=(i>=0)&(i<n); G=np.full((n,7),np.nan); G[i[ok]]=a[ok,1:]; return G   # o h l c qv trades takerbuy_qv
def tick(G):
    v=G[:,:4]; v=np.unique(np.rint(v[np.isfinite(v)]*1e8)); return np.gcd.reduce(v.astype(np.int64))/1e8   # largest number that divides every price seen
def carry(x):
    ok=np.isfinite(x); i=np.where(ok,np.arange(len(x)),0); np.maximum.accumulate(i,out=i); y=x[i]; y[~np.maximum.accumulate(ok)]=np.nan; return y,np.where(np.isfinite(y),np.arange(len(x))-i,9999)
def lagged(x,k): y=np.full(len(x),np.nan); y[k:]=x[:-k]; return y
def month(m):
    f=OUT+m+".parquet"
    if os.path.exists(f): return
    s=time.time(); t0=pd.Timestamp(m+"-01").timestamp(); n=pd.Timestamp(m+"-01").days_in_month*1440; rows=[]; info=dict(pairs=0)
    with ThreadPoolExecutor(12) as ex:
        qg={q:grid(r,t0,n) for q,r in zip(QUOTES,ex.map(lambda q:fetch(q+"USDT",m),QUOTES)) if r}
        coins=sorted({s[:-4] for s in SYM if s.endswith("USDT")}-NOCOIN); coins=[c for c in coins if c not in QUOTES[:3] or c in ("ETH","BNB","BTC")]; coins=[c for c in coins if not re.search("(UP|DOWN|BULL|BEAR)$",c)]
        for a in range(0,len(coins),16):
            C=coins[a:a+16]; job=[(c,q) for c in C for q in qg if c+q in SS]; fu=[ex.submit(fetch,c+q,m) for c,q in job]; uu={c:ex.submit(fetch,c+"USDT",m) for c in C}
            U={c:grid(u.result(),t0,n) for c,u in uu.items() if u.result()}
            for (c,q),z in zip(job,fu):
                z=z.result()
                if not z or c not in U: continue
                X=grid(z,t0,n); u=U[c]; Q=qg[q]; info["pairs"]+=1; tk=tick(X); uc,ua=carry(u[:,3]); qc,_=carry(Q[:,3]); xc,xa=carry(X[:,3]); F=uc/qc
                f1=lagged(F,1); f2=lagged(F,2); hit=np.flatnonzero(X[:,2]<=.975*np.fmax(f1,f2)); hit=hit[(hit>=3)]
                if not len(hit): continue
                d={"b":c,"q":q,"t":(t0+60*hit).astype(np.int64),"tick":tk,"med":np.nanmedian(X[:,3]),"F1":f1[hit],"F2":f2[hit],"F0":F[hit],"xc1":xc[hit-1],"xc2":xc[hit-2],"xage":xa[hit-1],"uage":ua[hit-1],"qc":qc[hit],"xdayusd":np.nansum(X[:,4]*qc)/n*1440,"udayusd":np.nansum(u[:,4])/n*1440,"xmin_share":np.isfinite(X[:,3]).mean()}
                for k,nme in enumerate("o h l c qv nt tb".split()): d["x_"+nme]=X[hit,k]
                for j in range(-1,7):
                    ii=hit+j; g=ii<n; ii=np.where(g,ii,0)
                    for k,nme in enumerate("o h l c qv nt tb".split()):
                        d[f"u{j}_{nme}"]=np.where(g,u[ii,k],np.nan)
                    d[f"q{j}_o"]=np.where(g,Q[ii,0],np.nan); d[f"xo{j}"]=np.where(g,X[ii,0],np.nan)
                rows.append(pd.DataFrame(d))
    R=pd.concat(rows); R["m"]=m; R.to_parquet(f); print(m,info,len(R),round(time.time()-s),"s",flush=True)
if __name__=="__main__":
    for m in sys.argv[1:]: month(m)
