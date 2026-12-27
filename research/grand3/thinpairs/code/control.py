"""Negative control on two design months: the same bids 5% under the fair price of 24 hours before, against the fair price of the minute before; same pairs, same trades, sale at the next minute's value.
Positive control: 2% added to every sale must come out as +2."""
import io,zipfile,subprocess,json; from dyn import *; from concurrent.futures import ThreadPoolExecutor
def agg(sym,m):
    r=subprocess.run(["curl","-s","-m","120","-w","%{http_code}",f"https://data.binance.vision/data/spot/monthly/aggTrades/{sym}/{sym}-aggTrades-{m}.zip"],capture_output=True).stdout
    if r[-3:]!=b"200": return None
    z=zipfile.ZipFile(io.BytesIO(r[:-3])); a=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[1,5,6],dtype={1:'float32',5:'int64'},true_values=['True','true'],false_values=['False','false']); t=a[5].values; return t/(1e6 if t[0]>1e14 else 1e3),a[1].values,None,a[6].values.astype(bool)
def pair(m,p,F,ok,tick):
    r=agg(p,m)
    if r is None: return []
    t,px,qy,sell=r; t0=pd.Timestamp(m+"-01").timestamp(); i=((t-t0)//60).astype(int); n=len(F); med=np.nanmedian(px); first=np.searchsorted(i,i,"left"); own=np.where(first>0,px[np.maximum(first-1,0)],np.nan); out=[]
    for tag,lag in (("now",1),("day before",1441)):
        j=i-lag; f=np.where(j>=0,F[np.maximum(j,0)],np.nan); bid=np.fmin(.95*f,own); k=np.flatnonzero(sell&(px<bid-1.99*tick*med)&(i<n-2)&ok[np.minimum((t-t0)//86400,len(ok)-1).astype(int)]); last=-1e9
        for a in k:
            if t[a]-last<300: continue
            last=t[a]; out.append((tag,p,m,t[a],100*(F[i[a]+1]/bid[a]-1)-.4))
    return out
R=[]
for m in ("2024-08","2025-02"):
    Z=np.load(f"{D}min_{m}.npz"); fr=Z["fair"]; tks=Z["tick"]; nm=[a.replace("_","") for a in Z["names"]]; ok,_,_=table(m,QD); T_=[(p,fr[a],ok[p].values,float(tks[a])) for a,p in enumerate(nm) if p in ok and ok[p].any()]

    with ThreadPoolExecutor(2) as ex:
        for o in ex.map(lambda x:pair(m,*x),T_): R+=o
R=pd.DataFrame(R,columns="kind pair m t net".split()); R["day"]=R.t//86400; R["under"]=400.; O={k:cl(g) for k,g in R.groupby("kind")}; a=R[R.kind=="day before"]; O["day before, planted +2"]=cl(a.assign(net=a.net+2)); json.dump(O,open("../out/control.json","w"),indent=1,default=float); print(json.dumps(O,default=float,indent=1))
