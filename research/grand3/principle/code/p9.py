import sys,os,json,re,io,zipfile,subprocess,numpy as np,pandas as pd,shutil
from concurrent.futures import ThreadPoolExecutor
D="/home/user/w/data/r3/principle/"; S=set(json.load(open(D+"list_spot.json"))); Q="BTC ETH BNB BUSD USDC FDUSD TUSD".split()
BAD=re.compile(r"(UP|DOWN|BULL|BEAR)$"); ST=set("USDC BUSD TUSD PAX USDP DAI FDUSD USDS UST USTC SUSD EUR GBP AUD USD1 USDE XUSD AEUR EURI WBTC WBETH BETH BNSOL PAXG USDSB BFUSD".split())
def pairs():
    o=[]
    for s in sorted(S):
        for q in Q:
            if s.endswith(q) and len(s)>len(q):
                b=s[:-len(q)]
                if b+"USDT" in S and b not in ST and not BAD.search(b) : o.append((b,q))
    return o
def one(a):
    sym,m=a; u=f"https://data.binance.vision/data/spot/monthly/klines/{sym}/1m/{sym}-1m-{m}.zip"
    for _ in range(3):
        r=subprocess.run(["curl","-s","-m","60","-w","%{http_code}","-o","-",u],capture_output=True).stdout
        if r[-3:]==b"404": return None
        if r[-3:]==b"200":
            try: z=zipfile.ZipFile(io.BytesIO(r[:-3])); return z.read(z.namelist()[0])
            except Exception: pass
    return None
def parse(b,t0,n):
    x=pd.read_csv(io.BytesIO(b),header=None,usecols=[0,1,3,4,7]).values.astype(float); t=x[:,0]; t=t/1e6 if t[0]>1e14 else t/1e3
    i=((t-t0)/60).round().astype(int); k=(i>=0)&(i<n); g=np.full((4,n),np.nan); g[0,i[k]]=x[k,1]; g[1,i[k]]=x[k,2]; g[2,i[k]]=x[k,3]; g[3,i[k]]=x[k,4]; return g
def step(b):
    dec=0
    for l in b.decode().splitlines()[::7]:
        for w in l.split(",")[1:5]:
            if "." in w: dec=max(dec,len(w.split(".")[1].rstrip("0")))
    return 10.**-dec
def ff(a): return pd.Series(a).ffill().values
def month(m,ds=(.02,.03,.05)):
    out=f"{D}p9_{m}.parquet"
    if os.path.exists(out): return
    t0=pd.Timestamp(m+"-01").timestamp(); n=pd.Timestamp(m+"-01").days_in_month*1440; P=pairs(); base=sorted({b for b,_ in P}); R=[]; info=dict(month=m,pairs=0)
    with ThreadPoolExecutor(12) as ex:
        qd={}
        for q,b in zip(Q,ex.map(one,[(q+"USDT",m) for q in Q])): 
            if b: qd[q]=parse(b,t0,n)
        for k in range(0,len(base),20):
            B=base[k:k+20]; ub=dict(zip(B,ex.map(one,[(b+"USDT",m) for b in B]))); B=[b for b in B if ub[b]]
            pp=[(b,q) for b,q in P if b in B and q in qd]; ra=list(ex.map(one,[(b+q,m) for b,q in pp])); U={b:parse(ub[b],t0,n) for b in B}
            for (b,q),r in zip(pp,ra):
                if not r: continue
                x=parse(r,t0,n); tk=step(r); u=U[b]; w=qd[q]; info["pairs"]+=1
                F=ff(u[2])/ff(w[2]); own=ff(x[2])
                if not tk/np.nanmedian(own)<=.005: info['coarse']=info.get('coarse',0)+1; continue
                 sell=pd.Series(u[0]).bfill(limit=3).values/ff(w[2]); ushare=np.nansum(u[3])/n
                liq=np.nansum(x[3]*ff(w[2]))/(n/1440)
                for lag,tag in ((0,"real"),(1440,"old")):
                    f=F if lag==0 else np.r_[np.full(lag,np.nan),F[:-lag]]
                    for d in (ds if lag==0 else (.03,)):
                        bid=np.floor(np.minimum(f*(1-d),own)/tk+1e-6)*tk; hit=np.flatnonzero(x[1][1:]<np.minimum(bid[:-1]-.99*tk,bid[:-1]*(1-.0002)))+1; last=-99
                        for j in hit:
                            if j+1>=n or j-last<5 or not np.isfinite(sell[j+1]): continue
                            last=j; R.append((b,q,tag,d,int(t0+60*j),bid[j-1],F[j-1],100*(sell[j+1]/bid[j-1]-1-.003),x[3][j]*ff(w[2][:j+1])[-1],100*(own[j-1]/F[j-1]-1),tk/own[j-1],100*(u[2][j]/u[2][j-1]-1),liq,ushare*1440))
    R=pd.DataFrame(R,columns="b q kind d t bid fair net usd gap step move liq uliq".split()); R["m"]=m; R.to_parquet(out); info["fills"]=len(R); json.dump(info,open(out.replace("parquet","json"),"w")); print(info,flush=True)
if __name__=="__main__":
    for m in sys.argv[1:]: month(m)
