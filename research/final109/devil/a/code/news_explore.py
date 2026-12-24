"""True-clock news trades with own netting book. Every idea gets its original use (team's trade engine, checked) and its separate 24-hour book; links of side with next hours."""
import sys,os;sys.path.insert(0,"/home/user/mint/research/final109");os.environ.setdefault("E8_RAW","/tmp/e8/raw");os.environ.setdefault("ENGINE_ROOT","/home/user/wt/ll06yn");sys.path[:0]=["/home/user/mint/research/resolve153"];import res;from res import np,pd,b
m=pd.read_parquet("/tmp/e8/raw/t3/btc1m.parquet");LO=int(m.t.min());P=np.full(int(m.t.max())-LO+1,np.nan);P[m.t.values-LO]=m.c.values;P=pd.Series(P).ffill().values
r=pd.read_parquet("/tmp/e8/raw/f109_news/ev_true.parquet").sort_values("i").reset_index(drop=True);assert r.made.max()<pd.Timestamp("2025-07-01")
i2=((r.made.astype("datetime64[s]").astype("int64")//60)-LO).values;print("index check",np.abs(i2-r.i.values).max(),"events",len(r),"read",r.ai.notna().sum(),r.made.min(),r.made.max())
r["al"]=(r.f!="B4")&~r.old&(r.prob>=.55)&(r.side!=0);R=r[r.ai.notna()].copy();WT=float((~r.alert0).sum()/(R.alert0==False).sum());R["w"]=np.where(R.alert0,1.,WT)
print("weight of the sampled calls",WT)
i=R.i.values;t0=((R.t0.astype("datetime64[s]").astype("int64")//60)-LO).values
fwd=lambda a,h:P[np.minimum(a+h,len(P)-1)]/P[a]-1
R["t0i"]=t0
def link(s,y,w,t):
    """Weighted link (normal scores of the side) with error from 5-day blocks."""
    s=s-np.average(s,weights=w);y=np.clip(y,*np.quantile(y,[.01,.99]));y=y-np.average(y,weights=w);v=np.average(s*y,weights=w)/(np.average(s*s,weights=w)*np.average(y*y,weights=w))**.5;e=w*(s*y/(np.average(s*s,weights=w)*np.average(y*y,weights=w))**.5-v*(s*s/np.average(s*s,weights=w)+y*y/np.average(y*y,weights=w))/2);g=pd.Series(e).groupby(t//7200).sum();return float(v),float((g**2).sum()**.5/w.sum())

def bk(q,side,cost=.001,late=0,hold=24,start="t"):
    """Hourly netted book: enter at the first full hour after the call, average side of calls alive, size to 10% yearly swing."""
    c=P[::60];n=len(c);e=np.ceil((q.i.values+1)/60).astype(int)+late;S=np.zeros(n+400);W=np.zeros(n+400)
    for a,s,w in zip(e,side,q.w.values):
        if a+hold<n:S[a:a+hold]+=s*w;W[a:a+hold]+=w
    x=np.divide(S,W,out=np.zeros_like(S),where=W>0)[:n];lr=np.r_[0,c[1:]/c[:-1]-1];v=pd.Series(lr**2).ewm(halflife=480,min_periods=240).mean().values**.5;h=np.nan_to_num(np.clip(x*.10/8760**.5/v,-1.5,1.5));h=np.r_[0,h[:-1]];d=pd.to_datetime((np.arange(n)*60+LO)*60,unit="s").floor("D");t=np.abs(np.diff(h,prepend=0));return [pd.Series(h*lr-k*cost*t).groupby(d).sum()["2020-06-01":"2025-02-06"] for k in(0,1,2)]
def J(n,q,side,**k):
    g,a,a2=bk(q,side,**k);j=res.judge(g,a,a2);print(f"{n:42s} n {len(q):4d} gross {j['gross_pp']:+.2f} net {j['eq_pp']:+.2f} ({j['se']:.2f}) [{j['lo']:+.2f},{j['hi']:+.2f}] doubled {j['x2cost_pp']:+.2f}",flush=True);return j
B=lambda q,s="side":(q[q[s].fillna(0)!=0],q[q[s].fillna(0)!=0][s].values.astype(float))



A=R[R.al]
for l in (3,6,12,24):J(f"alerts AI alone 48h, {l}h late",*B(A,"ai"),hold=48,late=l)
for h in (36,72,96,120):J(f"alerts AI alone hold {h}h",*B(A,"ai"),hold=h)
j=J("48h",*B(A,"ai"),hold=48);print(j["by_year"],j["without_best_year_pp"],j["own"])
x=A.copy();x["flat"]=-1.;J("always short on the same alerts",x,x.flat.values,hold=48);x["m"]=x.ai-x.ai.expanding(50).mean().shift(1).fillna(0);J("AI side less its own past lean",x,x.m.values,hold=48)
o=pd.read_parquet("/tmp/e8/raw/r153_news/ev_ai.parquet").sort_values("i").reset_index(drop=True);o["al"]=(o.f!="B4")&~o.old&(o.prob>=.55)&(o.side!=0);o=o[o.ai.notna()].copy();o["w"]=np.where(o.alert0,1.,WT);J("same on the OLD late clock, 48h",*B(o[o.al],"ai"),hold=48)
nb=A[A.ai!=0];print("not alerts, AI alone link 48h",link(R[~R.al].ai.values.astype(float),fwd(R[~R.al].i.values,2880),R[~R.al].w.values,R[~R.al].i.values))
import os
sys.path[:0]=["/tmp/work/news","/tmp/work/f109_news"];sys.modules.pop("bench",None) if False else None
import tone as TT
a=TT.pred(TT.fit(np.arange(len(TT.q))),TT.V.transform(r.title.map(TT.norm).values));r["nw"]=a[0]-pd.Series(a[0]).expanding(200).median().shift(1).values;r["w"]=1.
for n,q in (("all unread",r[r.ai.isna()]),("all alerts",r[r.al]),("all events",r),("company or rule stories (not B4), unread",r[r.ai.isna()&(r.f!="B4")])):
    q=q[q.nw.notna()]
    print("memory-free reader",n,len(q),{h:[round(v,3) for v in link(np.sign(q.nw.values),fwd(q.i.values,h*60),q.w.values,q.i.values)] for h in (1,4,24,48,168)});J("  its book 48h",q,np.sign(q.nw.values),hold=48)
