"""H1 and H2 as frozen. usage: confirm.py design | confirm"""
import sys,json; from dyn import *; from scipy.stats import t as T
DES="2023-04 2023-10 2024-03 2024-08 2025-02".split(); CON=[str(p) for p in pd.period_range("2023-02","2025-06",freq="M") if str(p) not in DES]
tb=pd.read_csv("/home/user/w/data/r3/principle/DTB3.csv",index_col=0,parse_dates=True).iloc[:,0]; tb=pd.to_numeric(tb,errors="coerce"); TB=(tb.groupby(tb.index.strftime("%Y-%m")).mean()/12)
def trades(m): 
    f=f"{D}tc_{m}.parquet"; f=f if os.path.exists(f) else f"{D}ts_{m}.parquet"; return pd.read_parquet(f).assign(m=m)
def el(z,m): ok,_,_=table(m,QD); s=ok.stack(); s=set(s[s].index); return z[[(int(d),p) in s for d,p in zip(z.day,z.pair)]].copy() if len(z) else z
MONEY=[(1000,10),(1000,20),(1000,40),(2500,20),(10000,20),(10000,40)]
def month(m):
    R=trades(m); Z={}
    for d,D_ in ((.05,2),(.05,1),(.05,5),(.05,10),(.05,60),(.08,2),(.08,60)): Z[d,D_]=el(fills(R,d=d,D=D_),m)
    nm,X,live,br=feats(m); S=np.where(live,X["r60"]*X["dev1d"],-np.inf); days=S.shape[1]/1440-1; n=float(live[:,1440:].sum(0).mean()); out=dict(m=m,pairs=n,days=days); cuts={N:np.maximum(np.partition(S,-N,axis=0)[-N],1e-12) if S.shape[0]>=N else np.full(S.shape[1],1e-12) for N in(10,20,40)}
    ix={a:i for i,a in enumerate(nm)}; t0=pd.Timestamp(m+"-01").timestamp()
    for k,z in Z.items():
        i=np.array([ix.get(p,-1) for p in z.pair],int); j=((z.t.values-t0)//60).astype(int)-1; g=(i>=0)&(j>=1440)&(j<S.shape[1])
        for N,c in cuts.items(): a=np.zeros(len(z),bool); a[g]=S[i[g],j[g]]>=c[j[g]]; z[f"top{N}"]=a
        gate=np.zeros(len(z),bool); q=j>=1; gate[q]=br[np.minimum(j[q],len(br)-1)-1]>=.25; z["gate"]=gate
    out["gate_share"]=float((br>=.25).mean()); return out,Z
def pay(z,W,N,part=.5,cost=0.): return np.minimum(W/N,part*z.under)*(z.net-cost)/100*z[f"top{N}"]
def main(ms,tag):
    O={}; I=[]; A={}
    for m in ms:
        if not all(os.path.exists(f"{D}{x}_{m}.{y}") for x,y in(("min","npz"),)) or not any(os.path.exists(f"{D}{x}_{m}.parquet") for x in("tc","ts")): print("missing",m); continue
        i,Z=month(m); I.append(i); [A.setdefault(k,[]).append(z) for k,z in Z.items()]; print(m,round(i["pairs"]),len(Z[.05,2]),flush=True)
    I=pd.DataFrame(I).set_index("m"); A={k:pd.concat(v,ignore_index=True) for k,v in A.items()}; z=A[.05,2]; z.to_parquet(f"{D}fills_{tag}.parquet"); A[.05,60].to_parquet(f"{D}fills60_{tag}.parquet"); A[.08,2].to_parquet(f"{D}fills8_{tag}.parquet"); I.to_csv(f"../out/months_{tag}.csv")
    h=cl(z); O["H1"]=dict(h,p=float(T.sf(h["net"]/h["se"],h["days"]-1)),mean_of_months=round(float(z.groupby("m").net.mean().mean()),2))
    for k,v in A.items(): O[f"depth {k[0]}, {k[1]} s"]=cl(v)
    O["H1 at .80 cost"]=round(h["net"]-.4,2); O["by month"]={m:cl(g) for m,g in z.groupby("m")}; O["by quote"]={m:cl(g) for m,g in z.groupby("q")}; O["gate open"]=cl(z[z.gate]); O["gate shut"]=cl(z[~z.gate]); d=z.groupby("day").net.agg(["sum","count"]); O["without the best 5 days (by sum)"]=round(float(d.drop(d["sum"].nlargest(5).index)["sum"].sum()/d.drop(d["sum"].nlargest(5).index)["count"].sum()),2)
    use=I.index[I.pairs>=20]; mon=lambda v,z:v.groupby(z.m).sum().reindex(use).fillna(0)/I.days[use]*30.4; t_=np.array([TB.get(m,0) for m in use])
    def st(x): se=x.std(ddof=1)/len(x)**.5; return dict(mean=round(float(x.mean()),2),se=round(float(se),2),median=round(float(x.median()),2),months=len(x),negative=int((x<0).sum()),worst=round(float(x.min()),2),above_tbill=round(float((x-t_).mean()),2),p_above_tbill=float(T.sf(((x-t_).mean())/((x-t_).std(ddof=1)/len(x)**.5),len(x)-1)),p_above_0=float(T.sf(x.mean()/se,len(x)-1)))
    for W,N in MONEY: O[f"money W={W} N={N}"]=st(mon(pay(z,W,N),z)/W*100)
    O["H2"]=O["money W=1000 N=20"]; O["H2 months"]=(mon(pay(z,1000,20),z)/10).round(2).to_dict(); O["pairs by month"]=I.pairs.round().to_dict(); O["fills in the 20 pairs a month"]=round(float(z.top20.sum()/len(use)),1); O["their net"]=cl(z[z.top20])
    O["money W=1000 N=20, double cost"]=st(mon(pay(z,1000,20,cost=.4),z)/10); O["money W=1000 N=20, no orders while gate open"]=st(mon(pay(z,1000,20)*~z.gate,z)/10); y=A[.08,2]; O["money W=1000 N=20, 8% deep"]=st(mon(pay(y,1000,20),y)/10); y=A[.05,10]; O["money W=1000 N=20, 10 s"]=st(mon(pay(y,1000,20),y)/10); y=A[.05,60]; O["money W=1000 N=20, 60 s"]=st(mon(pay(y,1000,20),y)/10)
    rg=np.random.default_rng(3); r=[]; s=A[.05,60]
    for _ in range(200): x=mon(pay(z,1000,20)*(rg.random(len(z))>.03),z)+mon(pay(s,1000,20)*(rg.random(len(s))<.02),s); r.append(x.mean()/10)
    O["money W=1000 N=20, bad connection (2% a minute late, 1% dead)"]=round(float(np.mean(r)),2)
    pos=z.net>0
    for q in (.3,.5,.7): O[f"money W=1000 N=20, {int(q*100)}% of winners missed"]=st(mon(pay(z,1000,20)*np.where(pos,1-q,1),z)/10)
    # every eligible pair, $200 each
    a=np.minimum(200,.5*z.under)*z.net/100; O["all eligible pairs, $200 each"]=st(mon(a,z)/(200*I.pairs[use])*100)
    json.dump(O,open(f"../out/binance_{tag}.json","w"),indent=1,default=float); [print(k,json.dumps(v,default=float)) for k,v in O.items()]
if __name__=="__main__": main(DES if sys.argv[1]=="design" else CON,sys.argv[1])
