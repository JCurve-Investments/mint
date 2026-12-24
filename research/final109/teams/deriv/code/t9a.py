"""Real quotes: sell tomorrow's at-the-money pair at the bid, buy cover 10% away at the ask, hold to expiry (08:00 UTC)."""
from cm import *;import zipfile
def hourly(c):
    L=[]
    for f in sorted(glob.glob(f"{RAW}/{'spot' if c=='BTC' else 'coins/ETH'}/*2023-*.zip")):
        z=zipfile.ZipFile(f);a=pd.read_csv(z.open(z.namelist()[0]),header=None,dtype=str,usecols=[0,1]);L.append(a[a[0].str.isdigit()].astype(float))
    a=pd.concat(L);a.index=pd.to_datetime(a[0]/1e3,unit="s");return a[1]
d=pd.read_parquet(f"{NEW}/eoh.parquet");print("hours",sorted(d.hour.unique())[:4],len(d));d["hour"]=d.hour.astype(int);p=d.symbol.str.split("-",expand=True);d["c"],d["ex"],d["k"],d["cp"]=p[0],pd.to_datetime("20"+p[1],format="%Y%m%d"),p[2].astype(float),p[3];d["date"]=pd.to_datetime(d.date)
for c in d.columns:
    if c in("best_bid_price","best_ask_price","mark_price","mark_iv","best_bid_qty","best_ask_qty"):d[c]=pd.to_numeric(d[c],errors="coerce")
R=[];TC=[]
for c in("BTC","ETH"):
    h=hourly(c);dr=np.log(h[h.index.hour==9]).diff();fv=(sum((dr**2).rolling(n).mean() for n in(1,5,22))/3)**.5
    # file hour h: take 09 (one hour after the old expiry); expiry next day 08:00
    for hr in(9,10,11,12):
        q=d[(d.c==c)&(d.hour==hr)&((d.ex-d.date).dt.days==1)]
        for t,g in q.groupby("date"):
            if any(x["c"]==c and x["t"]==t for x in R):continue
            s=float(h.get(t+pd.Timedelta(hours=hr),np.nan));e=float(h.get(t+pd.Timedelta(hours=32),np.nan));C_,P_=[g[g.cp==u].drop_duplicates("k").set_index("k") for u in"CP"]
            ks=C_.index.intersection(P_.index)
            if not len(ks) or not np.isfinite(s*e):continue
            ks=[k for k in ks if min(C_.best_bid_price[k],P_.best_bid_price[k])>0]
            if not ks:continue
            k=min(ks,key=lambda x:abs(x/s-1))
            if abs(k/s-1)>.015:continue
            def cover(X,side):
                w=X[(X.index/s>=1.05) if side>0 else (X.index/s<=.95)];w=w[w.best_ask_price>0]
                if not len(w):return None
                j=min(w.index,key=lambda x:abs(x/s-1-side*.10));return j,w.best_ask_price[j],w.mark_price[j]
            u,v=cover(C_,1),cover(P_,-1);prem=C_.best_bid_price[k]+P_.best_bid_price[k];mk=C_.mark_price[k]+P_.mark_price[k];cv=(u[1] if u else 0)+(v[1] if v else 0);cm_=(u[2] if u else 0)+(v[2] if v else 0)
            pay=abs(e-k)-(max(e-u[0],0) if u else 0)-(max(v[0]-e,0) if v else 0);fee=.0003*s*2+min(.0003*s,.1*(u[1] if u else 0))+min(.0003*s,.1*(v[1] if v else 0))
            iv=float(np.nanmean([C_.mark_iv[k],P_.mark_iv[k]]));fc=float(fv.asof(t+pd.Timedelta(hours=hr)))*365**.5
            R.append(dict(c=c,t=t,hr=hr,covered=int(u is not None)+int(v is not None),mid=100*(mk-cm_-pay)/s,net=100*(prem-cv-pay-fee)/s,cost=100*((mk-prem)+(cv-cm_)+fee)/s,quoted=100*(mk-prem)/s,dear=iv>fc,iv=iv,fc=fc,bidq=float(min(C_.best_bid_qty[k],P_.best_bid_qty[k]))))
T=pd.DataFrame(R);T.to_parquet("out/t9a.parquet");f=lambda k,c:r4(tstat(T[c][k],T.t[k].dt.to_period("W")));a=T.net<9e9
print(T.groupby("c")[["covered","mid","net","cost","quoted","iv","fc","dear","bidq"]].mean().round(3),T.groupby("c").size(),T.hr.value_counts())
print(T.groupby("c")[["cost","quoted"]].median())
x=T.dear;T["net2"]=T.mid-2*T.cost
for n,k in dict(all=a,dear=x,BTC_dear=x&(T.c=="BTC"),ETH_dear=x&(T.c=="ETH")).items():print(n,"PRIMARY" if n=="dear" else"","mid",f(k,"mid"),"\n   net",f(k,"net"),"x2",f(k,"net2")["value"],"cost",round(T.cost[k].mean(),3))
