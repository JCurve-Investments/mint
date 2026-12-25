"""True-clock news trades with own netting book. Every idea gets its original use (team's trade engine, checked) and its separate 24-hour book; links of side with next hours."""
import sys,os;os.environ.setdefault("E8_RAW","/tmp/e8/raw");os.environ.setdefault("ENGINE_ROOT","/home/user/wt/ll06yn");sys.path[:0]=["/home/user/mint/research/resolve153"];import res;from res import np,pd,b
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
SETS={"all calls, with veto":(R,"side"),"all calls, AI alone":(R,"ai"),"alerts, with veto":(R[R.al],"side"),"alerts, AI alone":(R[R.al],"ai"),"65% or more, veto":(R[R.al&(R.prob>=.65)],"side"),"65% or more, AI alone":(R[R.al&(R.prob>=.65)],"ai"),"word rule":(R,"kw")}
for n,(q,s) in SETS.items():
    q=q[q[s].fillna(0)!=0];S=q[s].values.astype(float);w=q.w.values;I=q.i.values;o=[]
    for h in(15,60,240,720,1440,2880,10080):o.append("%dh %+.3f (%.3f)"%((h/60,)+link(S,fwd(I,h),w,I)) if h>=60 else "15m %+.3f (%.3f)"%link(S,fwd(I,h),w,I))
    print(f"{n:24s} n {len(q)}",o)
print("--- from the headline's own minute +1 (no delay), gross % a trade in the side, needed .20")
for n,(q,s) in SETS.items():
    q=q[q[s].fillna(0)!=0];S=q[s].values.astype(float);w=q.w.values;I=q.t0i.values+1;o=[]
    for h in(5,15,60,210,240,1440):
        y=100*S*fwd(I,h);v=np.average(y,weights=w);g=pd.Series(w*(y-v)).groupby(I//7200).sum();o.append(f"{h}m {v:+.3f} ({(g**2).sum()**.5/w.sum():.3f})")
    print(f"{n:24s}",o)
def bk(q,side,cost=.001,late=0,hold=24,start="t"):
    """Hourly netted book: enter at the first full hour after the call, average side of calls alive, size to 10% yearly swing."""
    c=P[::60];n=len(c);e=np.ceil((q.i.values+1)/60).astype(int)+late;S=np.zeros(n+400);W=np.zeros(n+400)
    for a,s,w in zip(e,side,q.w.values):
        if a+hold<n:S[a:a+hold]+=s*w;W[a:a+hold]+=w
    x=np.divide(S,W,out=np.zeros_like(S),where=W>0)[:n];lr=np.r_[0,c[1:]/c[:-1]-1];v=pd.Series(lr**2).ewm(halflife=480,min_periods=240).mean().values**.5;h=np.nan_to_num(np.clip(x*.10/8760**.5/v,-1.5,1.5));h=np.r_[0,h[:-1]];d=pd.to_datetime((np.arange(n)*60+LO)*60,unit="s").floor("D");t=np.abs(np.diff(h,prepend=0));return [pd.Series(h*lr-k*cost*t).groupby(d).sum()["2020-06-01":"2025-02-06"] for k in(0,1,2)]
def J(n,q,side,**k):
    g,a,a2=bk(q,side,**k);j=res.judge(g,a,a2);print(f"{n:42s} n {len(q):4d} gross {j['gross_pp']:+.2f} net {j['eq_pp']:+.2f} ({j['se']:.2f}) [{j['lo']:+.2f},{j['hi']:+.2f}] doubled {j['x2cost_pp']:+.2f}",flush=True);return j
B=lambda q,s="side":(q[q[s].fillna(0)!=0],q[q[s].fillna(0)!=0][s].values.astype(float))
print("--- separate 24-hour books, true clock");J("all calls (FOLLOW-0,R2,R3,R5,NEWS-DIR)",*B(R));J("  AI alone",*B(R,"ai"));q=R[R.age<=60];J("  within the hour (R3)",*B(q));J("alerts (LIVE-A,B,D)",*B(R[R.al]));J("  AI alone",*B(R[R.al],"ai"))
q=R[R.al&(R.prob>=.65)];J("C65",*B(q));J("  AI alone",*B(q,"ai"));q=R[R.al&(R.prob+1/12>=.65)];J("  C65, order book always agrees",*B(q));q=R[R.al&(R.prob-1/12>=.65)];J("  C65, order book always disagrees",*B(q))
x=R[(R.side!=0)&(R.react.abs()>.25*R.sigma)&(np.sign(R.react)!=R.side)];J("against the first move (NEWS-FADE71)",*B(x))
x=R[R.al&(R.side!=0)&(R.side*R.react/R.mid>=1.5)];J("fade overdone move (LIVE-C)",x,-x.side.values.astype(float));print("LIVE-C link of fading",link(-x.side.values.astype(float),fwd(x.i.values,1440),x.w.values,x.i.values),"NEWS-FADE71 link",(lambda x:link(x.side.values.astype(float),fwd(x.i.values,1440),x.w.values,x.i.values))(R[(R.side!=0)&(R.react.abs()>.25*R.sigma)&(np.sign(R.react)!=R.side)]))
print("--- exploratory: short holds, .10% and .05% a side")
for h in(1,2,4,8,12):
    for n,s in(("all, AI alone","ai"),("alerts, AI alone","ai")):q=R if n[1]=="l" and n[2]=="l" and n[3]=="," else R[R.al];J(f"{n}, hold {h}h, .05%",*B(q,s),hold=h,cost=.0005)
