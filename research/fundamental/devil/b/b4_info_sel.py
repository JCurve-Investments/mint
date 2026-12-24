"""Devil B: Treasury auctions, Fed weeks, and how much of MINT is selection. Own code."""
import json, os, itertools, numpy as np, pandas as pd
from scipy import stats as st
HERE=os.path.dirname(os.path.abspath(__file__)); R="/tmp/e8/raw"; END=pd.Timestamp("2025-07-01"); O={}
def sr(x,ppy=252,L=63,B=3000,seed=3):
    x=np.asarray(x.dropna(),float); n=len(x); k=int(np.ceil(n/L)); g=np.random.default_rng(seed); i=(g.integers(0,n,(B,k))[:,:,None]+np.arange(L)).reshape(B,-1)[:,:n]%n; y=x[i]; s=y.mean(1)/y.std(1)*ppy**.5; v=x.mean()/x.std()*ppy**.5; return dict(sr=round(float(v),3),se=round(float(s.std()),3),p=round(float(st.norm.sf(v/s.std())),4))
def show(k,v): O[k]=v; print(k,v)
rf=pd.read_csv(f"{R}/t3/dtb3.csv"); rf=pd.Series(pd.to_numeric(rf.iloc[:,1],errors="coerce").values,pd.to_datetime(rf.iloc[:,0])).ffill()/100; rf=rf[rf.index<END]
def ex(p): p=p[p.index<END]; return (p.pct_change()-rf.reindex(p.index,method="ffill").shift(1)*p.index.to_series().diff().dt.days/360).dropna()
def y(t): d=pd.read_csv(f"{R}/early/y_{t}.csv",index_col=0,parse_dates=True); d.index=d.index.normalize(); return d[~d.index.duplicated()].adj
A=pd.read_csv(f"{R}/fund1_info/hf/auctions.csv",low_memory=False); A["d"]=pd.to_datetime(A.auction_date); assert A.d.max()<END; A=A[A.security_type.isin(["Note","Bond"])&(A.inflation_index_security!="Yes")&(A.floating_rate!="Yes")]
def leg(r,ds,pre=5,post=5,cost=.0005):
    n=len(r); h=np.zeros(n); pos=[r.index.get_indexer([d],method="bfill")[0] for d in ds if r.index[0]<=d<=r.index[-1]]
    for k in pos: h[max(0,k-pre+1):k+1]=-1
    for k in pos:
        a=h[k+1:k+1+post]; a[:]=1
    v=r.rolling(60,min_periods=40).std().shift(2); w=np.zeros(n); cur=0.; raw=np.minimum(.10/252**.5/v.values,4)
    for t in range(n):
        if t==0 or h[t]!=h[t-1]: cur=0 if not np.isfinite(raw[t]) else raw[t]
        w[t]=h[t]*cur
    w=pd.Series(w,r.index); to=w.diff().abs().fillna(0); return w*r,to
IEF,TLT=ex(y("IEF")),ex(y("TLT")); D10=sorted(A[A.original_security_term=="10-Year"].d.unique()); D30=sorted(A[A.original_security_term=="30-Year"].d.unique()); W=slice("2009-01-01","2025-06-30")
def c1(cost,**k): a,ta=leg(IEF,D10,**k); b_,tb=leg(TLT,D30,**k); return ((a-cost*ta+b_-cost*tb)/2)[W]
show("info C1",dict(auctions=[len([d for d in D if d>=pd.Timestamp("2009-01-01")]) for D in(D10,D30)],gross=sr(c1(0)),net=sr(c1(.0005)),doubled=sr(c1(.001)),at_002=sr(c1(.0002)),first_half=sr(c1(0)[:"2016"])["sr"],second_half=sr(c1(0)["2017":])["sr"]))
g=c1(0); l,h=0,.003
for _ in range(40): m=(l+h)/2; l,h=(m,h) if c1(m).mean()>0 else (l,m)
O["info C1 break-even % a side"]=round(100*l,3); print("break-even",O["info C1 break-even % a side"])
def lo(r,ds,**k): a,t=leg(r,ds,**k); return a
always=pd.DataFrame(dict(a=IEF,b=TLT))[W].mean(axis=1); print("link with plain bonds",round(float(np.corrcoef(g,always.reindex(g.index))[0,1]),3)); 
F=pd.read_csv("/home/user/wt/ll06yn/research/timemachine/data/store/e_fomc_release.csv.gz"); F=pd.to_datetime(F.t.str[:10]); F=sorted(set(F[F<END])|{pd.Timestamp("2020-03-18")})
q=pd.read_parquet(f"{R}/tech1/yahoo.parquet",columns=["date","m","c"],filters=[("m","==","^GSPC")]); q["date"]=pd.to_datetime(q.date); q=q[q.date<END].drop_duplicates("date").set_index("date").sort_index(); S=ex(q.c.astype(float).dropna())
k=S.index.get_indexer(pd.DatetimeIndex([f for f in F if f>=S.index[0]]),method="bfill"); day=np.full(len(S),999)
for a in k: day[max(a-1,0):]=np.arange(max(a-1,0),len(S))-a
wk=np.where((day>=-1)&(day<33+1),(day+1)//5,99); ev=np.isin(wk,(0,2,4,6)); hh=pd.Series(np.where(ev,1.,-1.),S.index); n3=hh*S-hh.diff().abs().fillna(0)*.0003
show("info C3",dict(net=sr(n3["2017":]),gross=sr((hh*S)["2017":]),before=sr(n3["2000-09":"2016"]),even_only=sr((S*ev)["2017":])))
O["weeks_2017_on_pct_a_year"]={int(w):round(float(S["2017":][wk[S.index>="2017"]==w].mean()*25200),1) for w in range(7)}; print(O["weeks_2017_on_pct_a_year"])
# ---- selection
M=pd.read_parquet(f"{R}/t3/best.parquet").fillna(0).best; px=pd.read_parquet(f"{R}/t3/px.parquet"); bt=px.btc["2014":].fillna(0); gd=px.gold.dropna(); gd=gd[gd!=0]; rd=rf.reindex(pd.date_range("2013-12-01","2025-06-30"),method="ffill")/365; ix=pd.date_range("2020-01-01","2025-06-26"); s_=lambda v:v.mean(0)/v.std(0)*365**.5
def trend(r,on,tgt,ppy,cost,lag): v=np.sqrt((r**2).ewm(halflife=20,min_periods=20).mean()*ppy); w=(on*((tgt/v).clip(upper=.85) if tgt else .85)).shift(lag).fillna(0); return (w*(r-rd.reindex(r.index).fillna(0)*365/ppy)-w.diff().abs().fillna(0)*cost).reindex(ix).fillna(0).values
LB=(10,15,20,30,45,60,90,120,150,200); FS=[(a,b_) for a in(20,30,50,70,100) for b_ in(100,150,200,250,300) if a<b_]
def grid(bt,gd): lp=np.log1p(bt).cumsum(); p=(1+gd).cumprod(); Bk=[trend(bt,(lp>lp.shift(L)).astype(float),t,365,.001,1) for L in LB for t in(.25,.4,None)]; Gk=[trend(gd,(p.rolling(a).mean()>p.rolling(b_).mean()).astype(float),.12,252,.0005,2) for a,b_ in FS]; return np.array(Bk),np.array(Gk)
Bk,Gk=grid(bt,gd); V=(.5*Bk[:,None]+.5*Gk[None]).reshape(-1,len(ix)).T; m=(M.reindex(ix).fillna(0)-rd.reindex(ix)).values; sv=s_(V); parts=np.array_split(np.arange(len(ix)),10); I_,U_,Md=[],[],[]
for c in itertools.combinations(range(10),5):
    a=np.concatenate([parts[i] for i in c]); z=np.concatenate([parts[i] for i in range(10) if i not in c]); sa,sz=s_(V[a]),s_(V[z]); j=sa.argmax(); I_.append(sa[j]); U_.append(sz[j]); Md.append(np.median(sz))
g_=np.random.default_rng(12); sh=[];dm=[]
for _ in range(40):
    a=pd.Series(g_.permutation(bt.values),bt.index); c=pd.Series(g_.permutation(gd.values),gd.index); q1,q2=grid(a,c); sh.append(np.median(s_((.5*q1[:,None]+.5*q2[None]).reshape(-1,len(ix)).T)))
    a0=pd.Series(g_.permutation(bt.values-bt.mean()),bt.index); c0=pd.Series(g_.permutation(gd.values-gd.mean()),gd.index); q1,q2=grid(a0,c0); dm.append(np.median(s_((.5*q1[:,None]+.5*q2[None]).reshape(-1,len(ix)).T)))
home=V[:,(LB.index(30)*3+1)*len(FS)+FS.index((50,200))]
show("selection",dict(mint=float(s_(m)),home=float(s_(home)),median=float(np.median(sv)),best=float(sv.max()),worst=float(sv.min()),variants=len(sv),share_beaten_by_home=float((sv<s_(home)).mean()),best_in=float(np.mean(I_)),best_out=float(np.mean(U_)),median_out=float(np.mean(Md)),shuffled_middle=float(np.mean(sh)),shuffled_middle_sd=float(np.std(sh)),shuffled_and_no_drift=float(np.mean(dm))))
xb,xg=bt.reindex(ix).fillna(0)-rd.reindex(ix),gd.reindex(ix).fillna(0)-rd.reindex(ix); show("held",dict(btc=float(s_(xb.values)),gold=float(s_(xg.values)),const_34_53=float(s_((.34*xb+.53*xg).values))))
json.dump(O,open(f"/tmp/work/devil_b/part_info_sel.json","w"),indent=1)
