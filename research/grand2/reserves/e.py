"""Part E: what moved with the basis. Descriptive. Monthly, Newey-West errors."""
from d_util import *; from real import panel
p=panel("BTC"); a=(p.b*365/p.dte.where(p.dte>=5)-p.rf); M=lambda s:s.groupby(s.index.to_period("M")).median(); y=100*M(a.dropna())
f=pd.read_parquet("/tmp/e8/raw/mind/funding.parquet"); f=f[f.s=="BTCUSDT"]; f=pd.Series(f.f.astype(float).values,pd.to_datetime(f.t,unit="s")); f=f[f.index<"2025-07-01"].resample("D").sum()*36500; fu=f.groupby(f.index.to_period("M")).mean()
lp=np.log(p.S); d=pd.DataFrame({"y":y}); ld=lp.reindex(pd.date_range(lp.index[0],lp.index[-1])).ffill(); d["r30"]=ld.diff(30).groupby(ld.index.to_period("M")).mean()*100; d["r90"]=ld.diff(90).groupby(ld.index.to_period("M")).mean()*100
u=pd.read_csv(DD+"stable_146.csv",index_col=0,parse_dates=True).usd; d["usde_bn"]=(u.groupby(u.index.to_period("M")).mean()/1e9).reindex(d.index).fillna(0)
c=pd.read_csv("/home/user/w/data/p226/cot_btc.csv"); c=c[c.cftc_contract_market_code.astype(str).str.strip()=="133741"]; c.index=pd.to_datetime(c.report_date_as_yyyy_mm_dd); c=c[c.index<"2025-07-01"].sort_index(); s=(c.lev_money_positions_short-c.lev_money_positions_long)*5*p.S.reindex(c.index,method="ffill")/1e9; d["fund_short_bn"]=s.groupby(s.index.to_period("M")).mean(); d["fund_short_kbtc"]=((c.lev_money_positions_short-c.lev_money_positions_long)*5/1e3).groupby(c.index.to_period("M")).mean()
d["etf"]=(d.index>=pd.Period("2024-01")).astype(float); d["years"]=np.arange(len(d))/12; d["funding"]=(fu-100*M(p.rf)).reindex(d.index); O={}
def ols(y,X,L=6):
    k=pd.concat([y,X],axis=1).dropna(); Y=k.iloc[:,0].values; Z=np.c_[np.ones(len(k)),k.iloc[:,1:].values]; Q=np.linalg.inv(Z.T@Z); b=Q@Z.T@Y; e=Y-Z@b; G=Z*e[:,None]; S=G.T@G
    for l in range(1,L+1): w=1-l/(L+1); q=G[l:].T@G[:-l]; S+=w*(q+q.T)
    V=Q@S@Q; return {n:[round(float(v),3),round(float(V[i,i]**.5),3)] for i,(n,v) in enumerate(zip(["const",*X.columns],b))}|dict(n=len(k),r2=round(float(1-e.var()/Y.var()),2))
for nm in ("y","funding"):
    Y=d[nm]; q=O["basis above bills" if nm=="y" else "perpetual funding above bills"]={}
    for t,cols in {"rise only":["r30","r90"],"+ time":["r30","r90","years"],"+ hedged-dollar coins (bn)":["r30","r90","usde_bn"],"+ funds' short (bn)":["r30","r90","fund_short_bn"],"+ funds after Jan 2024":["r30","r90","etf"],"all":["r30","r90","years","usde_bn","fund_short_bn"]}.items(): q[t]=ols(Y,d[cols]); print(nm,t,q[t])
    D=d.diff(); q["changes"]=ols(D[nm],D[["r30","r90","usde_bn","fund_short_bn"]]); print(nm,"changes",q["changes"]); L=d.shift(1); q["next month's change on last month's size"]=ols(D[nm],pd.concat([D[["r30","r90"]],L[["usde_bn","fund_short_bn",nm]].rename(columns={nm:"level"})],axis=1)); print(nm,"next",q["next month's change on last month's size"])
O["by year"]=d.groupby(d.index.year)[["y","funding","r90","usde_bn","fund_short_bn"]].mean().round(1).T.to_dict(); print(d.groupby(d.index.year)[["y","funding","r90","usde_bn","fund_short_bn","fund_short_kbtc"]].mean().round(1)); json.dump(O,open(OUT+"e.json","w"),indent=1,default=str)
