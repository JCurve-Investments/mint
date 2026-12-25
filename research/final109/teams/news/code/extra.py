import sys;sys.path[:0]=["/tmp/work/news","/home/user/mint/research/resolve153"];from trades import *;import res
r=pd.read_parquet(f"{RAW}/f109_news/ev_true.parquet").sort_values("i").reset_index(drop=True);y0=lambda q:(q.d1/q.sigma).clip(-6,6)
r=r[np.isfinite(r.d1)];L=lambda c,q:b.link(np.asarray(c,float),y0(q).values,L=20);f=lambda n,v:print(n,round(v["link"],3),round(v["se"],3),v["n"])
f("all events: against last day's move, no reading",L(-np.sign(r.trend),r));R=r[r.ai.notna()];f("read events: against last day, no reading",L(-np.sign(R.trend),R));m=np.sign(R.trend)!=R.ai;f("AI against last day",L(R.ai[m],R[m]));f("AI with last day",L(R.ai[~m],R[~m]))
al=R[m];f("  before 2023",L(al.ai[al.made<"2023"],al[al.made<"2023"]));f("  2023 on",L(al.ai[al.made>="2023"],al[al.made>="2023"]))
# paired: AI minus keyword
def pair(a,c,q): 
    rk=lambda v:(lambda z:z/z.std())(pd.Series(np.asarray(v,float)).rank()/len(q)-.5);d=(rk(a)-rk(c))*rk(y0(q));k=q.i.values//(1440*28);g=pd.DataFrame(dict(d=d.values,k=k)).groupby("k").d.agg(["sum","size"]);mu=d.mean();return round(mu,4),round(((g["sum"]-mu*g["size"])**2).sum()**.5/len(q),4)
print("AI minus keyword, true times",pair(R.ai,R.kw,R),"AI minus plain reversal",pair(R.ai,-np.sign(R.trend),R))
# combination regression: AI and reversal together
X=np.c_[R.ai,-np.sign(R.trend),np.ones(len(R))];Y=y0(R).values;be=np.linalg.lstsq(X,Y,rcond=None)[0];u=Y-X@be;XI=np.linalg.inv(X.T@X);S=pd.DataFrame(X*u[:,None]).groupby(R.i.values//(1440*28)).sum().values;se=np.sqrt(np.diag(XI@S.T@S@XI));print("together: AI",be[0].round(3),se[0].round(3),"reversal",be[1].round(3),se[1].round(3))
print("events a day",len(r)/((r.i.max()-r.i.min())/1440))
