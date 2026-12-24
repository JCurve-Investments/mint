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


import status as ST
for h in (24,48,168):
    for n,q,c in (("alerts AI alone",R[R.al],"ai"),("alerts veto",R[R.al],"side"),("all AI alone",R,"ai"),("C65 veto",R[R.al&(R.prob>=.65)],"side")):
        J(f"EXPLORATORY {n} hold {h}h",*B(q,c),hold=h)
q=R[(R.age<=60)&(R.side!=0)];print("R3 link",link(q.side.values.astype(float),fwd(q.i.values,1440),q.w.values,q.i.values))
z=r[r.lib!=0];print("NEWS-LIB side, all events, link 24h",link(z.lib.values.astype(float),fwd(z.i.values,1440),np.ones(len(z)),z.i.values),len(z))
al=R[R.al&(R.ai!=0)]
for y,g in al.groupby(al.made.dt.year):print(y,len(g),"48h",[round(x,3) for x in link(g.ai.values.astype(float),fwd(g.i.values,2880),g.w.values,g.i.values)] if len(g)>40 else "")
print("alerts side share up",(al.ai>0).mean())
for n,v in dict(LIVE_A=(-1.89,1.25),LIVE_A_book=(-1.41,1.24),LIVE_B=(-1.75,1.0),LIVE_D=(-2.55,1.25),C65=(-.56,1.08),C65_book=(.77,1.06),R3_book=(-1.98,1.27),FADE71_book=(-.74,.84),LIVE_C_book=(-1.40,.90),R3=(-3.36,1.4)).items():print(n,[round(x,3) for x in ST.shrink(*v)],{k:round(w,2) for k,w in ST.settle(*v,4.7,5).items()})
pl=lambda own,sh,bt=.15/365**.5:(lambda w1,w2:((w1*own[0]+w2*sh[0])/(w1+w2),(w1+w2)**-.5,(w1*own[0]+w2*sh[0])/(w1+w2)+1.645*(w1+w2)**-.5))(1/own[1]**2,1/(sh[1]**2+bt**2))
print("pooled link, error, upper end; needed .060:",dict(alerts=pl((.022,.052),(-.0005,.0358)),C65=pl((.031,.074),(-.0005,.0358)),FADE71=pl((.049,.087),(.01998,.01484)),LIVE_C=pl((-.087,.141),(.01313,.01036))))

