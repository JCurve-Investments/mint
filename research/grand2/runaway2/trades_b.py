"""Every trade of the fill minute for the registered fills of B: dollars sold beyond our order, how long the price stayed there, what a buyer got a minute later."""
from thin import *;import urllib.request,urllib.error,zipfile,io,time
from concurrent.futures import ThreadPoolExecutor
r=pd.read_parquet(RUN+'b_look_reg.parquet').reset_index(drop=True);r['net']=net(r);r['day']=pd.to_datetime(r.ts,unit='ms').dt.strftime('%Y-%m-%d')
def get(k):
    s,d=k;assert d<='2025-06-30'
    for i in range(5):
        try: b=urllib.request.urlopen(f'https://data.binance.vision/data/spot/daily/aggTrades/{s}/{s}-aggTrades-{d}.zip',timeout=60).read();break
        except urllib.error.HTTPError as e:
            if e.code==404: return k,None
        except Exception: pass
        time.sleep(1+i)
    else: return k,None
    z=zipfile.ZipFile(io.BytesIO(b));x=pd.read_csv(io.BytesIO(z.read(z.namelist()[0])),header=None,usecols=[1,2,5,6]).values.astype(float)
    if x[0,2]>1e14: x[:,2]//=1000
    q=r[(r.sym==s)&(r.day==d)];R=[]
    for y in q.itertuples():
        w=x[(x[:,2]>=y.ts)&(x[:,2]<y.ts+60000)];P=y.ref*(1-.08);b=w[w[:,0]<P*.999]
        if not len(b): R.append((y.Index,0,0,0,np.nan,0));continue
        a=b[0,2];aft=w[w[:,2]>a];R.append((y.Index,(b[:,0]*b[:,1]).sum(),(w[:,0]*w[:,1]).sum(),(b[-1,2]-a)/1000,w[-1,0]/y.e-1,(a-y.ts)/1000))
    return k,R
K=sorted({(s,d) for s,d in zip(r.sym,r.day)});print(len(K),'pair days')
with ThreadPoolExecutor(8) as ex: G=list(ex.map(get,K))
x=pd.DataFrame([z for k,g in G if g for z in g],columns=['i','beyond','minute','secs','end','at']).set_index('i');r=r.join(x);r.to_csv(OUT+'b_fills.csv',index=False,float_format='%.6g')
c=r[r.beyond.notna()];print('checked',len(c),'of',len(r),'missing files',sum(g is None for k,g in G));print('dollars beyond the order',c.beyond.quantile([.05,.1,.25,.5,.75,.9]).round().to_dict());print('seconds between first and last trade beyond it',c.secs.quantile([.1,.25,.5,.75,.9]).to_dict())
for v in(100,250,1000,2500,5000): print('traded beyond over $',v,'share',round((c.beyond>v).mean(),2))
for acc in(10e3,50e3,250e3,1e6,5e6):
    for w in(.001,.005,.01):
        a=np.minimum(acc*w,c.beyond/2);yr=547/365.25;p=(a*c.net);print(f'account {acc:.0f} order {100*w}%: filled share {a.sum()/(acc*w*len(c)):.2f} $ a year {p.sum()/yr:.0f} points {100*p.sum()/yr/acc:.2f}')
