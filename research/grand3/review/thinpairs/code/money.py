"""USDC pairs only: income by month and size, crash-gate days, planning figure; and Holm / multiple tests"""
import glob,json,pandas as pd,numpy as np
D="/home/user/w/data/r3/rev_thin/";S=pd.DataFrame([json.load(open(f)) for f in glob.glob(D+"state_*.json")]).set_index("m").sort_index();u=[m for m in S.index if m>="2024-04"];Z=pd.concat([pd.read_parquet(D+f"fills_{m}.parquet") for m in u]);f=Z[Z.delay==2].copy();f["day"]=f.t//86400
print("months",u,"USDC pairs",S.usdc_pairs[u].round().to_dict())
R={}
for W in(1000,2500,10000):
    P=np.minimum(W/20,.5*f.under)/100*f.topu;sc=lambda v,mm=u:v.groupby(f.m).sum().reindex(mm).fillna(0)/S.days[mm]*30.4/W*100
    a=sc(P*f.net);b=sc(P*(f.net-.4));c=sc(P*f.net*~f.gate);e=sc(P*np.where(f.net>0,f.net*.5,f.net));k=sc(P*f.net*(f.topu)*(Z[Z.delay==2].under*.5>=5))
    t=(P*f.net).groupby(f.day).sum();g=lambda x:f"{x.mean():.2f} ({x.std(ddof=1)/len(x)**.5:.2f}) med {x.median():.2f}"
    A=[m for m in u if m<"2024-07"];B=[m for m in u if "2024-07"<=m<"2025"];C=[m for m in u if m>"2025"];n20=[m for m in u if S.usdc_pairs[m]>=20]
    print(f"${W}: all {g(a)} | >=20 pairs {g(a[n20])} | Apr-Jun 24 {g(a[A])} | Jul-Dec 24 {g(a[B])} | Jan-Jun 25 {g(a[C])} | double cost {g(b)} | half of winners missed {g(e)} | gate shut {g(c)}; points a year on the account at 10%: all {a.mean()*1.2:.2f}, since July 24 {a[B+C].mean()*1.2:.2f}, 2025 {a[C].mean()*1.2:.2f}, since July halved winners {e[B+C].mean()*1.2:.2f}, 2025 {e[C].mean()*1.2:.2f}")
    print("   months",a.round(2).to_dict(),"share of best 3 days",round(t.nlargest(3).sum()/t.sum(),2),"fills",int(f.topu.sum()))
d=f[f.topu];dg=set(f[f.gate].day);print("share of the $1,000 income on days with a crash-gate fill",round((np.minimum(50,.5*d.under)*d.net*d.day.isin(dg)).sum()/(np.minimum(50,.5*d.under)*d.net).sum(),2),"in gate minutes",round((np.minimum(50,.5*d.under)*d.net*d.gate).sum()/(np.minimum(50,.5*d.under)*d.net).sum(),2),"days",len(dg))
q=f[f.q=="USDC"];x=q.groupby("m").net.agg(["size","mean","median"]).round(2);print(x.to_string())
