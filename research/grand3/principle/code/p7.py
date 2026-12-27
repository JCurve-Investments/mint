import sys; part=sys.argv[1]
from p5 import binance,D
import p5,numpy as np,pandas as pd,json,glob,zipfile,os
def load(p):
    c=f"{D}{p}_bt.npy"
    if not os.path.exists(c):
        o=[]
        for f in sorted(glob.glob(f"{D}bt/{p}-1m-*.zip")):
            z=zipfile.ZipFile(f); x=pd.read_csv(z.open(z.namelist()[0]),header=None,usecols=[0,1],dtype=str); x=x[x[0].str.isdigit()].astype(float).values; x[:,0]=np.where(x[:,0]>1e14,x[:,0]/1e6,x[:,0]/1e3); o.append(x)
        np.save(c,np.concatenate(o))
    v=np.load(c); s=pd.Series(v[:,1],pd.to_datetime(v[:,0],unit="s",utc=True)); return s[~s.index.duplicated()]
a,b=dict(design=("2020-01-01","2022-12-31"),confirm=("2023-01-01","2025-06-29"))[part]
def win(s,days,tz,h0,h1,hold=60):
    d=pd.DatetimeIndex(days); f=lambda h,m=0:(d+pd.Timedelta(hours=h)+pd.Timedelta(minutes=m)).tz_localize(tz).tz_convert("UTC")
    p=lambda i:s.reindex(i).values
    return pd.DataFrame(dict(mv=p(f(h1))/p(f(h0))-1,ret=p(f(h1,1+hold))/p(f(h1,1))-1),d)
def cl(x,c=.001):
    x=x-c; g=x.groupby(x.index).mean().dropna()*100
    return dict(n=int(x.notna().sum()),days=len(g),pct=round(float(g.mean()),3),se=round(float(g.std()/len(g)**.5),3)) if len(g)>2 else dict(n=len(g))
S={p:load(p)[:pd.Timestamp(b,tz="UTC")+pd.Timedelta(days=1)] for p in ("BTCUSDT","ETHUSDT")}; al=pd.date_range("2019-10-05",b)
def sig(tz,h0,h1,pick):
    o=[]
    for p,s in S.items():
        w=win(s,al,tz,h0,h1); sd=w.mv.rolling(60).std().shift(); w["x"]=(-np.sign(w.mv)*w.ret).where(w.mv.abs()>=sd); w["p"]=p; o.append(w[a:b][pick(w[a:b].index)])
    return pd.concat(o)
fri=lambda i:i.weekday==4; last=lambda i:(i.weekday==4)&((i+pd.Timedelta(days=7)).month!=i.month); non=lambda i:(i.weekday!=4)&(i.weekday<5)
A=sig("UTC",7.5,8,fri); B=sig("Europe/London",15,16,last); O={}
O["MAIN net"]=cl(pd.concat([A.x,B.x])); O["planted .2"]=cl(pd.concat([A.x,B.x])+.002); O["Deribit Fridays gross"]=cl(A.x,0); O["Deribit month end gross"]=cl(A.x[last(A.index)],0); O["CME gross"]=cl(B.x,0)
O["placebo 07:30 other weekdays gross"]=cl(sig("UTC",7.5,8,non).x,0); O["placebo London 15-16 other weekdays gross"]=cl(sig("Europe/London",15,16,non).x,0)
if part=="confirm": E=sig("America/New_York",15,16,lambda i:(i.weekday<5)&(i>="2024-01-11")); O["funds 15-16 New York since 2024 gross"]=cl(E.x,0); E=sig("America/New_York",15,16,lambda i:(i.weekday<5)&(i<"2024-01-11")); O["same 2023 (before the funds) gross"]=cl(E.x,0)
json.dump(O,open(f"../out/p7_{part}.json","w"),indent=1); [print(k,v) for k,v in O.items()]
