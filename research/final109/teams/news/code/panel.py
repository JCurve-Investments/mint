from shift import true
import sys,re,numpy as np,pandas as pd,warnings;warnings.filterwarnings("ignore")
D="/tmp/e8/raw/f109_news/";RAW="/tmp/e8/raw/income/"
def prices():
    p=pd.read_parquet(RAW+"perp.parquet");p["date"]=pd.to_datetime(p.date);p=p[p.date<"2025-07-01"].drop_duplicates(["s","date"]);f=pd.read_parquet(RAW+"funding.parquet");f["date"]=pd.to_datetime(f.t,unit="s").dt.floor("D");f=f.groupby(["s","date"]).f.sum().unstack("s")
    O=p.pivot(index="date",columns="s",values="o").asfreq("D");C=p.pivot(index="date",columns="s",values="c").asfreq("D");return O.where(O>0),C.where(C>0),f.reindex(O.index)
def sym(c,cols):
    alt=dict(LUNA="LUNA",LUNC="1000LUNC",PEPE="1000PEPE",SHIB="1000SHIB",FLOKI="1000FLOKI",BONK="1000BONK",TON="TON",BTT="1000BTTC",RNDR="RNDR")
    for k in(alt.get(c,c),c): 
        if k+"USDT" in cols: return k+"USDT"
def make():
    O,C,F=prices();x=pd.read_parquet(D+"scored.parquet");cnt=x.s.value_counts();m={c:sym(c,O.columns) for c in cnt.index};m={c:v for c,v in m.items() if v};x=x[x.s.isin(m)&(x.t.dt.strftime("%H:%M:%S")!="00:00:00")].copy();x["t"]=true(x.t);x=x[x.t.dt.strftime("%H:%M:%S")!="00:00:00"].copy();order=[c for c in cnt.index if c in m];half={c:"AB"[i%2] for i,c in enumerate(order)}
    x["day"]=(x.t+pd.Timedelta(hours=1)).dt.floor("D")            # headlines 23:00 to 23:00; position opens at 00:00 of day+1
    U=[m[c] for c in order];O,C,F=O[U],C[U],F[U].fillna(0.)
    # return from open of day d to open of d+1; last day of a dead coin: its own close
    nx=O.shift(-1);nx=nx.where(nx.notna(),C);R=(nx/O-1).clip(-.95,3);ok=O.notna()&(O.notna().rolling(30).sum()>=30);r=R.where(ok);mk=r.mean(axis=1);ex=r.sub(mk,axis=0);V=((ex.clip(-.5,.5)**2).ewm(halflife=20,min_periods=20).mean()**.5).clip(lower=.01)
    return x,m,half,order,O,C,F,R,ok,ex,V
if __name__=="__main__":
    x,m,h,o,O,C,F,R,ok,ex,V=make();print(len(x),len(m),"missing",[c for c in pd.read_parquet(D+"scored.parquet").s.unique() if c not in m]);print("A",[c for c in o if h[c]=="A"][:60]);print("B",[c for c in o if h[c]=="B"][:60]);d=x.drop_duplicates(["s","day"]);print(d.groupby([d.day.dt.year,d.s.map(h)]).size().unstack());print(ok.sum(axis=1).groupby(ok.index.year).mean())
    y=x.assign(z=(x.t.dt.minute==0)&(x.t.dt.second==0));print("stamps on the full hour",y.z.mean())
