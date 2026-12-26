"""Step 1: from 1-minute bars of every thin pair and its busy pair, list the minutes in which a bid 3% or more under the fair price COULD have been
touched (superset for any repricing speed). No outcome (what happened afterwards) is computed or stored here."""
import sys,os,json,re,io,zipfile,subprocess,numpy as np,pandas as pd
import pyarrow as pa,pyarrow.csv as pc
from concurrent.futures import ThreadPoolExecutor
D="/home/user/w/data/r3/thinpairs/"; S=set(json.load(open("/home/user/w/data/r3/principle/list_spot.json")))
Q="BTC ETH BNB BUSD USDC FDUSD TUSD EUR TRY BRL".split(); INV={"TRY":"USDTTRY","BRL":"USDTBRL"}
BAD=re.compile(r"(UP|DOWN|BULL|BEAR)$"); ST=set("USDC BUSD TUSD PAX USDP DAI FDUSD USDS UST USTC SUSD EUR GBP AUD USD1 USDE XUSD AEUR EURI WBTC WBETH BETH BNSOL PAXG USDSB BFUSD".split())
def pairs(): return [(s[:-len(q)],q) for s in sorted(S) for q in Q if s.endswith(q) and len(s)>len(q) and s[:-len(q)]+"USDT" in S and s[:-len(q)] not in ST and not BAD.search(s[:-len(q)])]
def one(sym,m):
    u=f"https://data.binance.vision/data/spot/monthly/klines/{sym}/1m/{sym}-1m-{m}.zip"
    for _ in range(4):
        r=subprocess.run(["curl","-s","-m","60","-w","%{http_code}",u],capture_output=True).stdout
        if r[-3:]==b"404": return None
        if r[-3:]==b"200":
            try: z=zipfile.ZipFile(io.BytesIO(r[:-3])); return z.read(z.namelist()[0])
            except Exception: pass
    print("LOST",sym,m,flush=True); return None
def parse(b,t0,n):
    T=pc.read_csv(pa.py_buffer(b),read_options=pc.ReadOptions(autogenerate_column_names=True,use_threads=False),convert_options=pc.ConvertOptions(include_columns=[f'f{i}' for i in (0,1,2,3,4,7)])); x=np.column_stack([T[f'f{i}'].to_numpy(zero_copy_only=False).astype(float) for i in (0,1,2,3,4,7)]); t=x[:,0]; t=t/1e6 if t[0]>1e14 else t/1e3
    i=((t-t0)/60).round().astype(int); k=(i>=0)&(i<n); g=np.full((5,n),np.nan)
    for c in range(5): g[c,i[k]]=x[k,c+1]
    return g      # open high low close quotevol
def step(b):
    dec=0
    for l in b.decode().splitlines()[::23]:
        for w in l.split(",")[1:5]:
            if "." in w: dec=max(dec,len(w.split(".")[1].rstrip("0")))
    return 10.**-dec
DQ=("BUSD","USDC","FDUSD","TUSD")
def keepmin(m,X):
    """1-minute matrices of the dollar pairs, for the money that moves between pairs: last busy price known, thin close (gaps empty), thin low"""
    np.savez_compressed(f"{D}min_{m}.npz",names=np.array([k for k,_ in X]),fair=np.array([v[0] for _,v in X],np.float32),close=np.array([v[1] for _,v in X],np.float32),busyhigh=np.array([v[2] for _,v in X],np.float32),busylow=np.array([v[3] for _,v in X],np.float32),usd=np.array([v[4] for _,v in X],np.float32),tick=np.array([v[5] for _,v in X],np.float32))
ff=lambda a:pd.Series(a).ffill().values
pm=lambda a,f:f(np.nan_to_num(a,nan=-np.inf if f is np.fmax else np.inf),np.r_[np.nan,a[:-1]])      # over this minute and the one before
def month(m,only=False):
    out=f"{D}scan_{m}.parquet"
    if os.path.exists(f"{D}min_{m}.npz" if only else out): return
    XM=[]
    t0=pd.Timestamp(m+"-01").timestamp(); nd=pd.Timestamp(m+"-01").days_in_month; n=nd*1440; P=[p for p in pairs() if not only or p[1] in DQ]; base=sorted({b for b,_ in P}); R=[]; PD=[]; CL=[]; VV=[]
    with ThreadPoolExecutor(10) as ex:
        qd={}
        for q,b in zip(Q,ex.map(lambda q:one(INV.get(q,q+"USDT"),m),Q)):
            if b:
                g=parse(b,t0,n)
                if q in INV: g=np.vstack([1/g[0],1/g[2],1/g[1],1/g[3],g[4]])
                qd[q]=g
        for k in range(0,len(base),20):
            B=base[k:k+20]; ub=dict(zip(B,ex.map(lambda b:one(b+"USDT",m),B))); B=[b for b in B if ub[b]]
            pp=[(b,q) for b,q in P if b in B and q in qd]; ra=list(ex.map(lambda a:one(a[0]+a[1],m),pp)); U={b:parse(ub[b],t0,n) for b in B}
            for b in B: CL.append(ff(U[b][3]).astype(np.float32)); VV.append(np.nansum(U[b][4]))
            for (b,q),r in zip(pp,ra):
                if not r: continue
                x=parse(r,t0,n); tk=step(r); u=U[b]; w=qd[q]; own=ff(x[3]); med=np.nanmedian(own); F=ff(u[3])/ff(w[3])
                G=pm(np.where(np.isfinite(u[1]),u[1],ff(u[3])),np.fmax)/pm(np.where(np.isfinite(w[2]),w[2],ff(w[3])),np.fmin); rr=x[2]/G
                v=np.nansum((x[4]*ff(w[3])).reshape(nd,1440),1); c3=(rr<.97).reshape(nd,1440).sum(1); c5=(rr<.95).reshape(nd,1440).sum(1)
                PD.append(pd.DataFrame(dict(b=b,q=q,day=(t0+86400*np.arange(nd)).astype(int),usd=v.astype(np.float32),c3=c3,c5=c5,tick=tk/med,trades_min=np.isfinite(x[3]).reshape(nd,1440).sum(1),busy=np.nansum(u[4].reshape(nd,1440),1).astype(np.float32))))
                if q in DQ and tk/med<=.005: XM.append((b+"_"+q,(F,x[3]/F,u[1]/w[3],u[2]/w[3],x[4]*ff(w[3]),tk/med)))
                if only: continue
                j=np.flatnonzero(rr<.97)
                R.append(pd.DataFrame(dict(b=b,q=q,t=(t0+60*j).astype(int),r=rr[j].astype(np.float32),usd=(x[4][j]*ff(w[3])[j]).astype(np.float32),tick=tk/med,step=tk)))
    keepmin(m,XM)
    if only: print(m,'minutes of',len(XM),'dollar pairs',flush=True); return
    R=pd.concat(R); PD=pd.concat(PD); C=np.array(CL)[np.argsort(VV)[::-1][:100]]; dn=np.full(C.shape,np.nan); dn[:,15:]=C[:,15:]/C[:,:-15]-1
    np.savez_compressed(f"{D}state_{m}.npz",breadth=np.nanmean(np.where(np.isfinite(dn),dn<-.02,np.nan),0).astype(np.float32),btc=ff(qd["BTC"][3]))
    PD.to_parquet(f"{D}pd_{m}.parquet"); R.to_parquet(out); print(m,"pairs",PD.groupby(["b","q"]).ngroups,"cand3",len(R),"cand5",int((R.r<.95).sum()),"coin-days5",R[R.r<.95].assign(d=lambda x:x.t//86400).groupby(["b","d"]).ngroups,flush=True)
if __name__=="__main__":
    if sys.argv[1]=="minutes": [month(m,True) for m in sys.argv[2:]]
    else: [month(m) for m in sys.argv[1:]]
