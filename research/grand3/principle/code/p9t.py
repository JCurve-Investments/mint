# trade-by-trade look at a random sample of P9 fills: real dollars under the bid, and a bid that is repriced every 2 seconds
import pandas as pd,numpy as np,zipfile,io,subprocess,sys,json
from concurrent.futures import ThreadPoolExecutor
from p9a import load
def ag(sym,day):
    r=subprocess.run(["curl","-s","-m","90","-w","%{http_code}",f"https://data.binance.vision/data/spot/daily/aggTrades/{sym}/{sym}-aggTrades-{day}.zip"],capture_output=True).stdout
    if r[-3:]!=b"200": return None
    z=zipfile.ZipFile(io.BytesIO(r[:-3])); a=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[1,2,5]).values.astype(float); t=a[:,2]; return np.column_stack([t/1e6 if t[0]>1e14 else t/1e3,a[:,0],a[:,1]])
def do(r):
    day=pd.to_datetime(r.t,unit="s").strftime("%Y-%m-%d"); x=ag(r.b+r.q,day); u=ag(r.b+"USDT",day)
    if x is None or u is None: return None
    w=1/(r.fair/ u[max(np.searchsorted(u[:,0],r.t)-1,0),1]) # quote coin in USDT at the start of the minute
    k=(x[:,0]>=r.t)&(x[:,0]<r.t+60); y=x[k]; step=r.step*r.bid; un=y[y[:,1]<r.bid-.99*step]
    if not len(un): return None
    P=lambda t:u[max(np.searchsorted(u[:,0],t)-1,0),1]/w
    t1=un[0,0]; o=dict(q=r.q,net_min=r.net,usd_under=float((un[:,1]*un[:,2]).sum()*w),sec=t1-r.t,n2=100*(P(t1+2)/r.bid-1.003),n10=100*(P(t1+10)/r.bid-1.003),fast=np.nan,move=r.move)
    for t,p,q in y:
        b=.95*P(t-2)
        if p<b-.99*step: o["fast"]=100*(P(t+2)/b-1.003); break
    return o
if __name__=="__main__":
    X=load(sys.argv[2:]); X=X[(X.kind=="real")&(X.d==.05)].sample(int(sys.argv[1]),random_state=7); 
    with ThreadPoolExecutor(3) as ex: R=pd.DataFrame([z for z in ex.map(do,[r for r in X.itertuples()]) if z])
    m=lambda s:[round(float(s.mean()),2),round(float(s.std()/s.notna().sum()**.5),2)]
    O=dict(sample=len(X),found=len(R),usd_under_bid={f"{u}":round(float((R.usd_under>=u).mean()),2) for u in (50,200,1000)},minute_rule=m(R.net_min),sold_after_2s=m(R.n2),sold_after_10s=m(R.n10),filled_with_2s_repricing=round(float(R.fast.notna().mean()),2),net_with_2s_repricing=m(R.fast),usd_weighted=round(float((np.minimum(200,.5*R.usd_under)*R.fast.fillna(0)).sum()/np.minimum(200,.5*R.usd_under)[R.fast.notna()].sum()),2),corr=round(float(R.net_min.corr(R.n2)),2))
    json.dump(O,open("../out/p9_ticks_"+"_".join(sys.argv[2:])+".json","w"),indent=1); print(json.dumps(O))
