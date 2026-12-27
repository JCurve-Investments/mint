from p5 import *
from numba import njit
def coinbase(p):
    h=np.load(f"{D}cb/{p}_1h.npy"); m=np.load(f"{D}cb/{p}_1m.npy")
    # coinbase columns: time, low, high, open, close, volume (coin)
    re_=lambda x:np.column_stack([x[:,0],x[:,3],x[:,2],x[:,1],x[:,4],x[:,5]*x[:,4]])
    h,m=re_(h),re_(m) if len(m) else np.zeros((0,6))
    if not len(m): return h[h[:,0]<1751328000]
    hh=np.unique(m[:,0]//3600); h=h[~np.isin(h[:,0]//3600,hh)]
    # full minute grid inside fetched hours, empty minutes carry the last close
    g=(hh[:,None]*3600+np.arange(60)*60).ravel(); s=pd.DataFrame(m[:,1:],index=m[:,0]).reindex(g); c=s[3].ffill()
    keep=c.notna().values; 
    for k in range(4): s[k]=s[k].fillna(c)
    s[4]=s[4].fillna(0); m=np.column_stack([g,s.values])[keep]
    v=np.concatenate([h,m]); return v[np.argsort(v[:,0],kind="stable")]
A="USDT-USD DAI-USD USDT-USDC DAI-USDC PAX-USD BUSD-USD GUSD-USD TUSD-USD PYUSD-USD USDS-USD EURC-EUR".split()
B="USDCBUSD TUSDBUSD PAXBUSD USDPBUSD FDUSDBUSD BUSDDAI USDTDAI PAXTUSD USDCTUSD USDCPAX USDSTUSD USDSPAX USDSBUSDS FDUSDUSDC".split()
C1="WBTCBTC RENBTCBTC BNSOLSOL WBETHETH".split(); C2="WBTC-BTC CBETH-ETH LSETH-ETH".split()
def beth(p,after=True):
    v=binance(p); k=v[:,0]>=1681862400; return v[k] if after else v[~k]
def have(L): return [p for p in L if os.path.exists(f"{D}cb/{p}_1m.npy")]
def sets(mult=1,cap=False,**k):
    a=tab(have(A),.01*mult,coinbase,cap=cap,**k); b=tab(B,.01*mult,binance,cap=cap,**k); w=[tab(C1,.02*mult,binance,**k),tab(["BETHETH"],.02*mult,beth,**k)]
    if have(C2): w.append(tab(have(C2),.02*mult,coinbase,**k))
    w=pd.concat([z for z in w if len(z)]); return a,b,w
def join(*z):
    x=pd.concat(z).sort_values("t"); x["ep"]=(x.t.diff().fillna(1e9)>7*86400).cumsum(); return x
if __name__=="__main__":
    capd=sys.argv[1:]==["cap"]; tagx="_cap" if capd else ""
    a,b,w=sets(cap=capd); al=join(a,b,w); O={}; al.to_csv("../out/p5_confirm_fills"+tagx+".csv",index=False)
    O["MAIN all"]=summ(al); O["a Coinbase dollars"]=summ(join(a)); O["b Binance crosses"]=summ(join(b)); O["c wrapped"]=summ(join(w))
    ds=pd.read_csv("../out/p5_design_fills.csv"); near=np.array([np.abs(ds.t.values-x).min()<7*86400 for x in al.t]); O["not within 7 days of a design fill"]=summ(join(al[~near]))
    O["double cost"]=summ(al.assign(net=al.net-.2)); O["fill minute turnover over $5,000"]=summ(al[al.turn>5000]) 
    O["from 2020"]=summ(al[al["T"]>="2020"]); O["from 2022"]=summ(al[al["T"]>="2022"])
    O["by pair"]={p:summ(g) for p,g in al.groupby("p")}; O["by year"]={int(y):summ(g) for y,g in al.groupby(al["T"].dt.year)}
    O["beside BETH before hand-back"]=summ(tab(["BETHETH"],.02,lambda p:beth(p,False)))
    json.dump(O,open("../out/p5_confirm"+tagx+".json","w"),indent=1,default=float)
    for k,v in O.items():
        if "by" in k[:3]: 
            for q,z in v.items(): print("   ",q,{i:(float(j) if not isinstance(j,int) else j) for i,j in z.items()})
        else: print(k,{i:(float(j) if not isinstance(j,int) else j) for i,j in v.items()})
