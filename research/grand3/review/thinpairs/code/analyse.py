"""My rebuild against theirs, and the attacks on fills, sale, neighbours, money"""
import glob,json,sys,pandas as pd,numpy as np
D="/home/user/w/data/r3/rev_thin/";R="/home/user/w/r/research/grand3/"
DRAWN="2024-05 2023-05 2023-12 2023-08 2024-01 2025-03 2025-05 2024-04".split()
S=pd.DataFrame([json.load(open(f)) for f in glob.glob(D+"state_*.json")]).set_index("m").sort_index();Z=pd.concat([pd.read_parquet(D+f"fills_{m}.parquet") for m in S.index]);Z=Z[Z.delay.notna()];Z["day"]=Z.t//86400;Z["pair"]=Z.b+Z.q
T=pd.read_parquet(R+"thinpairs/out/fills_confirm.parquet");T["pair"]=T.b+T.q
def cl(z,c="net",by="day"):
    z=z[z[c].notna()];g=z.groupby(by)[c].agg(["sum","count"]);k=len(g)
    if k<3: return (len(z),)
    m=g["sum"].sum()/len(z);return round(m,2),round((((g["sum"]-m*g["count"])**2).sum()*k/(k-1))**.5/len(z),2),len(z),k
TB=pd.read_csv("/home/user/w/data/r3/principle/DTB3.csv",index_col=0,parse_dates=True).iloc[:,0];TB=pd.to_numeric(TB,errors="coerce");TB=TB.groupby(TB.index.strftime("%Y-%m")).mean()/12
print(S[["pairs","usdc_pairs","places_changed_a_day","places_changing_quote_a_day","cand","units","lost"]].round(1).to_string())
for nm,ms in(("DRAWN",[m for m in DRAWN if m in S.index]),("ALL READ",list(S.index)),("2025",[m for m in S.index if m>"2025"])):
    z=Z[Z.m.isin(ms)];f=z[z.delay==2];t=T[T.m.isin(ms)];print("\n==",nm,len(ms),"months")
    a=f.assign(k=(f.t).round(0));mt=[((t.pair==p)&(abs(t.t-x)<1.5)).any() for p,x in zip(f.pair,f.t)];bt=[((f.pair==p)&(abs(f.t-x)<1.5)).any() for p,x in zip(t.pair,t.t)]
    print("H1 mine",cl(f),"by month",cl(f,by="m"),"theirs",cl(t),"| mine found in theirs",sum(mt),"theirs in mine",sum(bt),"; mine only",cl(f[~np.array(mt)]) ,"theirs only",cl(t[~np.array(bt)]))
    print("10 s",cl(z[z.delay==10]),"60 s",cl(z[z.delay==60]))
    for d in(50,500,5000): x=f[f[f"sale{d}_done"]>.99];w=np.minimum(d,.5*f.under);print(f"sold into buyers, a quarter of the flow, order ${d}:",cl(f,f"sale{d}"),"money weighted",round((f[f'sale{d}']*w).sum()/w.sum(),2),"done",round((f[f'sale{d}_done']>.99).mean(),2),"seconds median/90%",f[f"sale{d}_s"].quantile([.5,.9]).round(1).tolist())
    print("dollars traded in busy 2-4 s: quantiles",f.busy_dollars_2to4s.quantile([.05,.1,.25,.5]).round().tolist(),"no trade in those 2 s",round((f.n_busy==0).mean(),2),"net there",cl(f[f.n_busy==0]),"age of busy price s 50/90/99",f.age.quantile([.5,.9,.99]).round(1).tolist())
    dp=[c for c in f if c.startswith("dep")];w=f[dp].sum(1);print("where sellers' dollars of the sweep cleared (share of fills' mean):",(f[dp].div(w.replace(0,np.nan),axis=0)).mean().round(3).to_dict(),"no print between 1 and 5% under",round((f[["dep1_2","dep2_3","dep3_4","dep4_5"]].sum(1)==0).mean(),2),"lowest print median",round(f.lowest.median(),3),"under median",round(f.under.median()))
    print("busy fell 2 s before to fill, share over 2%",round((f.still<-.02).mean(),2),cl(f[f.still<-.02]),"flat",cl(f[f.still.abs()<.002]))
    u=[m for m in ms if S.pairs[m]>=20];uu=[m for m in ms if S.usdc_pairs[m]>=20]
    for W in(1000,2500,10000):
        P=np.minimum(W/20,.5*f.under)/100;f_=f.assign(v=P*f.net*f.top,v2=P*(f.net-.4)*f.top,x=P*f.sale500.fillna(f.net)*f.top,u=P*f.net*f.topu,u2=P*(f.net-.4)*f.topu);sc=lambda c,mm:f_.groupby("m")[c].sum().reindex(mm).fillna(0)/S.days[mm]*30.4/W*100
        mv=S.places_changing_quote_a_day[u]*30.4*(W/20)/W*100;g=lambda x:f"{x.mean():.2f} ({x.std(ddof=1)/len(x)**.5:.2f}) med {x.median():.2f}" if len(x)>1 else x.round(2).tolist()
        tb=TB.reindex(u)
        print(f"H2 ${W}: mine",g(sc('v',u)),"| sold into buyers",g(sc('x',u)),"| money that changes its coin, turns a month",round(mv.mean()/100,1),"-> after .01%",g(sc('v',u)-mv*.0001),"after .10%",g(sc('v',u)-mv*.001),"| USDC only",len(uu),"months",g(sc('u',uu)),"double cost",g(sc('u2',uu)))
        if W!=2500: print("   by month v:",sc('v',u).round(2).to_dict()," usdc:",sc('u',uu).round(2).to_dict())
    print("theirs H2 months",{m:json.load(open(R+'thinpairs/out/binance_confirm.json'))['H2 months'].get(m) for m in u})
