# P8 with UST put back in on the three markets where it traded beside the sample (Binance USDT, Binance BUSD, Coinbase)
import json,numpy as np,pandas as pd,io,sys
import contextlib
with contextlib.redirect_stdout(io.StringIO()): import p5x
from collect import fetch
O={}; L=[]
for m in ("2022-01","2022-02","2022-03","2022-04","2022-05"):
    r=fetch("USTBUSD",m); 
    if r: a=pd.read_csv(io.BytesIO(r),header=None,usecols=[0,1,2,3,4,7]).to_numpy(float); a[:,0]/=1e3; L.append(a)
v=np.concatenate(L); z=p5x.rule(v); O["USTBUSD"]=[len(z),round(float(z.net.sum()),1),round(float(z.net.min()),1)]
u=p5x.rule(np.load(p5x.D+"USTUSDT.npy")); c=p5x.rule(np.load(p5x.Y+"UST-USD_h.npy"),step=300); c=c[c.t<=pd.Timestamp("2022-05-14").timestamp()]
O["USTUSDT"]=[len(u),round(float(u.net.sum()),1)]; O["UST-USD first week"]=[len(c),round(float(c.net.sum()),1)]
x=p5x.x; e=pd.concat([x[["t","net"]],z[["t","net"]],u[["t","net"]],c[["t","net"]]],ignore_index=True); e["e"]=p5x.ev(e); g=e.groupby("e").net.agg(["sum","count"]); m=g["sum"].sum()/g["count"].sum(); O["P8 with UST in three markets: fills, net, error"]=[len(e),round(float(m),2),round(float(((g["sum"]-m*g["count"])**2).sum()**.5/g["count"].sum()),2)]
O["P8 fills needed to pay for one UST fill"]=round(75.3/float(x.net.mean())); a=json.load(open(p5x.B+"p5_money.json")); y=a["account 100000 depth 0.01 2022 on"]["points_a_year"]; O["years of income (10% ready, since 2022) one broken coin with a fifth of the ready money costs"]=round(.753*.10/5*100/y,1)
json.dump(O,open("../out/p5_ust.json","w"),indent=1); [print(k,w) for k,w in O.items()]
