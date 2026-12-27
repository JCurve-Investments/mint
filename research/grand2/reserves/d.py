"""Part D: four incomes with a reason, rules frozen in PLAN.md."""
from real import DD,OUT,RUN,stat; import numpy as np, pandas as pd, json; from scipy.stats import t as tt, norm
T=pd.Timestamp; tb0=pd.read_csv("/tmp/e8/raw/t3/dtb3.csv",index_col=0,parse_dates=True).iloc[:,0]; tb0=pd.to_numeric(tb0,errors="coerce").ffill()/100
def get(s): d=pd.read_csv(DD+s.replace("^","_")+".csv",index_col=0,parse_dates=True); d["r"]=(d.close+d["div"])/d.close.shift(1)-1; return d
def bill(ix): d=np.r_[0,np.diff(ix.values).astype("timedelta64[D]").astype(int)]; return pd.Series(tb0.reindex(ix,method="ffill").shift(1).fillna(0).values*d/365,ix)
O={}; X={}
M=pd.read_csv(RUN+"b_daily.csv",index_col=0,parse_dates=True)["MINT"]
# D1
U="NEA NVG NZF NAD NUV MYI MQY MHD VKQ VGM VMO IIM EIM PML LEO DSM IQI MUA".split(); P={u:get(u) for u in U}; N={u:get(f"X{u}X") for u in U}; ix=P["NUV"].index; bl=bill(ix)
disc=pd.DataFrame({u:(P[u].close/N[u].close-1).reindex(ix) for u in U}); disc=disc.where(disc.abs()<.35); z=disc-disc.rolling(252,min_periods=200).mean(); R=pd.DataFrame({u:P[u].r.reindex(ix) for u in U}); Rn=pd.DataFrame({u:N[u].close.reindex(ix).pct_change() for u in U}); rows=[]; day=pd.Series(0.,ix)
for y in range(1999,2025):
    a=ix[ix>=T(f"{y}-12-15")]; b=ix[ix<=T(f"{y+1}-01-31")]
    if not len(a) or a[0].month!=12 or b[-1]<T(f"{y+1}-01-25"): continue
    a,b=a[0],b[-1]; k=z.loc[:a].iloc[-2].dropna();
    if len(k)<8: continue
    pick=list(k.nsmallest(8).index); w=(ix>a)&(ix<=b); g=(1+R.loc[w,pick].fillna(0)).prod()-1; al=(1+R.loc[w,list(k.index)].fillna(0)).prod()-1; nv=(1+Rn.loc[w,pick].fillna(0)).prod()-1; t=(1+bl[w]).prod()-1; dv=0
    s=R.loc[w,pick].fillna(0).mean(axis=1)-bl[w]; s.iloc[0]-=.002; s.iloc[-1]-=.002; day[w]=s; rows.append(dict(season=y,funds=len(k),extra=100*float(g.mean()-t-.004),all_funds=100*float(al.mean()-t),asset_value_change=100*float(nv.mean()),picks_over_all=100*float(g.mean()-al.mean()),fall=100*float((1-(1+s).cumprod()/np.maximum((1+s).cumprod().cummax(),1)).max())))
D=pd.DataFrame(rows).set_index("season"); print(D.round(2).to_string()); f=lambda x:dict(n=len(x),extra=round(float(x.mean()),2),se=round(float(x.std()/len(x)**.5),2),p=round(float(tt.sf(x.mean()/(x.std()/len(x)**.5),len(x)-1)),4),won=int((x>0).sum()))
O["D1"]={"design":f(D.extra.loc[:2015]),"last":f(D.extra.loc[2016:]),"last at double cost":f(D.extra.loc[2016:]-.4),"all funds, design":f(D.all_funds.loc[:2015]-.4),"all funds, last":f(D.all_funds.loc[2016:]-.4),"picks over all funds, last":f(D.picks_over_all.loc[2016:]),"asset value change, last":f(D.asset_value_change.loc[2016:])}; X["D1"]=day["1999":]
# D2
v,m=get("VIXY").r,get("VIXM").r; ix=v.index.intersection(m.index); v,m=v[ix],m[ix]; bl=bill(ix); on=(get("^VIX").close.reindex(ix)<get("^VIX3M").close.reindex(ix)).astype(int)
def vix(cost=.001,lag=1,a=.15,b=.30,always=False):
    s=on.shift(lag).fillna(0).values if not always else np.ones(len(ix)); r=np.zeros(len(ix)); h=np.zeros(2); V,Mv,B=v.fillna(0).values,m.fillna(0).values,bl.values
    for t in range(1,len(ix)):
        r[t]=-h[0]*V[t]+h[1]*Mv[t]-h[1]*B[t]-h[0]*.03*1.45/365; h=np.array([h[0]*(1+V[t]),h[1]*(1+Mv[t])])/(1+r[t]+B[t]); w=np.array([a,b])*s[t]
        if (w.sum()==0 and h.sum()>0) or (w.sum()>0 and (h.sum()==0 or (np.abs(h/w-1)>.25).any())): r[t]-=np.abs(w-h).sum()*cost; h=w
    return pd.Series(r,ix)
X["D2"]=vix(); two=lambda x:{"design":stat(x,None,"2016-12-31"),"last":stat(x,"2017")}; O["D2"]=two(X["D2"])|{"double cost, last":stat(vix(.002),"2017"),"a day later, last":stat(vix(lag=2),"2017"),"always on, last":stat(vix(always=True),"2017"),"worst day":[str(X["D2"].idxmin().date()),round(100*X["D2"].min(),2)],"share of days on":round(float(on.mean()),2)}
# D3
def curve(cost=.001):
    tot=None
    for sh,lo,bor in (("USO","USL",.02),("UNG","UNL",.04)):
        a,b=get(sh).r,get(lo).r; i=a.index.intersection(b.index); a,b=a[i].fillna(0),b[i].fillna(0); be=(a.rolling(60).cov(b)/b.rolling(60).var()).clip(0,3).shift(1); B=bill(i).values; r=np.zeros(len(i)); h=np.zeros(2); mo=i.month
        for t in range(1,len(i)):
            r[t]=-h[0]*a.iloc[t]+h[1]*b.iloc[t]-h[1]*B[t]-h[0]*bor*1.45/365; h=np.array([h[0]*(1+a.iloc[t]),h[1]*(1+b.iloc[t])])
            if mo[t]!=mo[t-1] and be.iloc[t]==be.iloc[t]: w=np.array([.2,.2*be.iloc[t]]); r[t]-=np.abs(w-h).sum()*cost; h=w
        s=pd.Series(r,i)[be.first_valid_index():]; tot=s if tot is None else tot.add(s,fill_value=0); X["D3 "+sh]=s
    return tot
X["D3"]=curve(); O["D3"]=two(X["D3"])|{"double cost, last":stat(curve(.002),"2017"),"oil, last":stat(X["D3 USO"],"2017"),"gas, last":stat(X["D3 UNG"],"2017"),"worst day":[str(X["D3"].idxmin().date()),round(100*X["D3"].min(),2)]}
# D4
a,b=get("CMNIX").r,get("ADAIX").r; i=a.index[a.index>=b.index[1]]; x=(a[i]+b.reindex(i))/2-bill(i); X["D4"]=x.dropna(); O["D4"]=two(X["D4"])|{"CMNIX, last":stat((a-bill(a.index)).dropna(),"2017"),"ADAIX, last":stat((b-bill(b.index)).dropna(),"2017"),"CMNIX years":{int(y):round(100*float((1+g).prod()-1),1) for y,g in a.fillna(0).groupby(a.index.year)},"ADAIX years":{int(y):round(100*float((1+g).prod()-1),1) for y,g in b.fillna(0).groupby(b.index.year)}}
for k in ("D1","D2","D3","D4"): q=X[k].reindex(M.index).fillna(0); mm=lambda s:(1+s).groupby(s.index.to_period("M")).prod()-1; O[k]["monthly link with MINT 2020-25"]=round(float(mm(q).corr(mm(M))),2); O[k]["years"]={int(y):round(100*float(g.sum()),1) for y,g in X[k].groupby(X[k].index.year)}; print(k,json.dumps(O[k]))
ps=sorted(((k,O[k]["last"]["p"]) for k in ("D1","D2","D3","D4")),key=lambda z:z[1]); q=0; O["Holm"]={}
for j,(k,p_) in enumerate(ps): q=max(q,min(1,p_*(4-j))); O["Holm"][k]=round(q,4)
print(O["Holm"]); json.dump(O,open(OUT+"d.json","w"),indent=1); pd.to_pickle(X,RUN+"d.pkl")
