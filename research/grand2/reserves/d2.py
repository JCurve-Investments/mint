"""Part D: why the four failed (after the test; exploratory)."""
from d_util import *; X=pd.read_pickle(RUN+"d.pkl"); O={}
sp=pd.read_csv("/home/user/w/data/p226c2/mind/etf22.csv",index_col=0,parse_dates=True).SPY; sp=sp[sp.index<"2025-07-01"].pct_change(); hy=get("HYG").r; mu=get("MUB").r
def beta(x,B,a=None):
    k=pd.concat([x,*B],axis=1).dropna()[a:]; w=k.groupby((k.index-k.index[0]).days//7).sum(); Z=np.c_[np.ones(len(w)),w.iloc[:,1:].values]; Q=np.linalg.inv(Z.T@Z); b=Q@Z.T@w.iloc[:,0].values; e=w.iloc[:,0].values-Z@b; r=k.iloc[:,0]-k.iloc[:,1:].values@b[1:]; return dict(link=[round(float(v),2) for v in b[1:]],left=stat(r))
O["D4 less shares and junk bonds, last"]=beta(X["D4"],[sp-bill(sp.index),hy-bill(hy.index)],"2017"); O["D4 without 2020, last"]=stat(X["D4"]["2017":][lambda s:s.index.year!=2020])
s=X["D1"]; s=s[s!=0]; k=pd.concat([s,(mu-bill(mu.index)).rename("m")],axis=1).dropna()["2016-12":]; b=np.polyfit(k.m,k.iloc[:,0],1)[0]; g=k.iloc[:,0]-b*k.m; se=g.groupby([(i.year if i.month==12 else i.year-1) for i in g.index]).sum()*100; O["D1 less municipal market, last"]=dict(link=round(float(b),2),extra=round(float(se.mean()),2),se=round(float(se.std()/len(se)**.5),2),seasons=se.round(1).to_dict())
for k,v in O.items(): print(k,v)
json.dump(O,open(OUT+"d_causes.json","w"),indent=1)
