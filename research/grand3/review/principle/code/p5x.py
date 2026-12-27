# P5/P8: how many events, and what broken coins cost. Own loop, not the team's engine
import sys,os,json,time,subprocess,numpy as np,pandas as pd
D="/home/user/w/data/r3/principle/"; B="/home/user/w/r/research/grand3/principle/out/"; Y="/home/user/w/data/r3/rev_principle/y/"; os.makedirs(Y,exist_ok=True); O={}
x=pd.read_csv(B+"p5_confirm_fills_cap.csv"); d=pd.read_csv(B+"p5_design_fills.csv"); a=pd.concat([x.assign(k="c"),d.assign(k="d")]).sort_values("t"); 
def ev(z,gap=7): z=z.sort_values("t"); return (z.t.diff().fillna(1e9)>gap*86400).cumsum()
x["e"]=ev(x); a["e"]=ev(a); g=x.groupby("e").agg(n=("net","size"),s=("net","sum"),p=("p","nunique"),usd=("turn","sum"),T=("t","min")); O["P8 fills, episodes"]=[len(x),len(g)]
O["share of all gain in best 1, 3, 5 episodes"]=[round(float(g.s.nlargest(k).sum()/g.s.sum()),2) for k in (1,3,5)]; O["effective number of episodes (sum squared over sum of squares)"]=round(float(g.s.sum()**2/(g.s**2).sum()),1)
O["episodes with 3 or more pairs (a market-wide event)"]=int((g.p>=3).sum()); O["their fills and share of gain"]=[int(g.n[g.p>=3].sum()),round(float(g.s[g.p>=3].sum()/g.s.sum()),2)]; O["dates of these"]=[str(pd.Timestamp(t,unit="s").date()) for t in g["T"][g.p>=3]]
day=x.assign(day=x.t//86400).groupby("day").p.nunique(); O["calendar days with a fill; with 3 or more pairs"]=[len(day),int((day>=3).sum())]
O["fills per pair-day; fills back at target inside one minute bar"]=[round(len(x)/len(x.groupby(["p",x.t//86400])),2),round(float((x.hours<=1/60+1e-6).mean()),2)]
t2=x.groupby("p").turn.median(); O["share of fills whose fill minute traded under $1,000 / $100"]=[round(float((x.turn<1000).mean()),2),round(float((x.turn<100).mean()),2)]
def rule(v,d=.01,cap=True,cost=.002,every=7*86400,step=60):
    t,h,l,c=v[:,0],v[:,2],v[:,3],v[:,4]; s=pd.Series(c,pd.to_datetime(t,unit="s")).rolling("24h",min_periods=int(43200/step)).median().to_numpy(); L=[]; pos=None
    for j in range(1,len(v)):
        if pos:
            if h[j]>pos[1]*1.0002: L.append((pos[2],pos[0],pos[1])); pos=None
            elif t[j]>=pos[2]+every or j==len(v)-1: L.append((pos[2],pos[0],c[j])); pos=None
        elif s[j-1]==s[j-1] and t[j]-t[j-1]<=3600:
            V=min(s[j-1],1) if cap else s[j-1]; b=min(V*(1-d),c[j-1])
            if l[j]<b*.9998: pos=(b,V*(1-.2*d),t[j])
    z=pd.DataFrame(L,columns=["t","bid","out"]); z["net"]=100*(z.out/z.bid-1-cost); return z
v=np.load(D+"USTUSDT.npy"); z=rule(v[v[:,0]<1751328000]); O["UST on Binance to its delisting, rule as frozen"]=dict(fills=len(z),sum=round(float(z.net.sum()),1),worst=round(float(z.net.min()),1),list=[(str(pd.Timestamp(t,unit="s")),round(b,3),round(o,3),round(n,1)) for t,b,o,n in z.values.tolist()][-6:])
def coinbase(p,a,b):
    f=Y+p+"_h.npy"
    if not os.path.exists(f):
        o=[]; q=a
        while q<b:
            u=f"https://api.exchange.coinbase.com/products/{p}/candles?granularity=300&start={int(q)}&end={int(min(q+299*300,b))}"
            r=subprocess.run(["curl","-s","-m","30","-A","Mozilla/5.0",u],capture_output=True,text=True).stdout
            try: j=json.loads(r)
            except Exception: time.sleep(2); continue
            if isinstance(j,dict): print(p,j); break
            o+=j; q+=300*300; time.sleep(.15)
        w=np.array(o,float); w=w[np.unique(w[:,0],return_index=True)[1]]; np.save(f,np.column_stack([w[:,0],w[:,3],w[:,2],w[:,1],w[:,4],w[:,5]*w[:,4]]))
    return np.load(f)
T=lambda s:pd.Timestamp(s).timestamp()
v=coinbase("UST-USD",T("2022-04-01"),T("2022-06-30")); z=rule(v,step=300); O["UST-USD on Coinbase, 5-minute bars, April-June 2022"]=dict(fills=len(z),sum=round(float(z.net.sum()),1),worst=round(float(z.net.min()),1),list=[(str(pd.Timestamp(t,unit="s")),round(b,3),round(o,3),round(n,1)) for t,b,o,n in z.values.tolist()][:12])
json.dump(O,open("../out/p5_review.json","w"),indent=1,default=str); [print(k,":",w) for k,w in O.items()]
