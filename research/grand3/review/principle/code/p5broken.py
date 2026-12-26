# coins outside the team's list that somebody promised to take back at par: the capped rule on daily bars (Yahoo), coarse
import json,time,numpy as np,pandas as pd
Y="/home/user/w/data/r3/rev_principle/y/"; O={}
def rd(s):
    r=json.load(open(Y+s+"-USD.json"))["chart"]["result"][0]; q=r["indicators"]["quote"][0]; return pd.DataFrame({k:q[k] for k in ("open","high","low","close")},index=pd.to_datetime(r["timestamp"],unit="s").normalize()).astype(float).dropna().loc[:"2025-06-30"]
b=pd.read_csv("/home/user/w/data/r3/rev_principle/y/btc.csv",index_col=0,parse_dates=True).c
def go(x,d):
    L=[]; pos=None; c=x.close.values
    for j in range(1,len(x)):
        if pos:
            if x.high.iloc[j]>pos[1]: L.append((pos[2],pos[1]/pos[0]-1.002)); pos=None
            elif j-pos[3]>=7: L.append((pos[2],c[j]/pos[0]-1.002)); pos=None
        else:
            V=min(c[j-1],1.); p=V*(1-d)
            if x.low.iloc[j]<p*.9998: 
                if c[j]>V*(1-.2*d): L.append((x.index[j],V*(1-.2*d)/p-1.002))
                else: pos=(p,V*(1-.2*d),x.index[j],j)
    z=pd.Series([n for _,n in L],[t for t,_ in L]).sort_index()*100; return dict(coin_years=round(len(x)/365,1),fills=len(z),mean=round(z.mean(),2),sum=round(z.sum(),1),worst=round(z.min(),1),when=str(z.idxmin().date()),losses_over_5=int((z<-5).sum()))
for s,why in (("USDP","in the sample"),("GUSD","in the sample"),("USDK","trust coin of OKLink, par by the issuer"),("USDN","backed by WAVES"),("FEI","reserve"),("LUSD","par in ether"),("MIM","loans"),("SUSD","loans, on Binance"),("USDD","reserve"),("USTC","LUNA")): O[s+" ("+why+")"]=go(rd(s),.01)
r=rd("RENBTC"); i=r.index.intersection(b.index); r=r.loc[i].div(b.loc[i],axis=0); r["high"]=r[["open","close"]].max(axis=1); r["low"]=r[["open","close"]].min(axis=1); O["renBTC against BTC, 2%, closes only (par in bitcoin until Dec 2022)"]=go(r,.02); O["renBTC ratio at year ends"]={str(y):round(float(r.close[:f"{y}-12-31"].iloc[-1]),3) for y in (2021,2022,2023,2024)}
json.dump(O,open("../out/p5_broken.json","w"),indent=1); [print(k,v) for k,v in O.items()]
