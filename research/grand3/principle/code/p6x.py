import p1; from p1 import *; import p6 as X6; from p1b import book2
p1.MU=list(dict.fromkeys(MU+X6.FUND["MU"])); p1.BO=list(dict.fromkeys(BO+X6.FUND["BO"])); p1.EQ=list(dict.fromkeys([x for x in EQ+X6.FUND["EQ"]]))
new=set(sum(X6.FUND.values(),[])); O={}
cl,nv,q,ret,T,miss,vol=frames("2025-06-30"); z=zed(q); O["funds"]=len(T)
ix=ret.index; wk=pd.Series(range(len(ix)),ix).groupby(ix.to_period("W-FRI")).last().values; R=ret.values; LR=np.log1p(ret).cumsum().ffill().values; C=list(ret.columns); g=np.array([T[c] for c in C]); isn=np.array([c in new for c in C]); Z=z.values
# second way: weekly regression inside each group: excess return of the following week (next close to next close) on z and on the last week's own excess return
def fm(mask,start="1999",end="2025-06-30"):
    b=[]; 
    for m in range(2,len(wk)-2):
        i=wk[m]
        if not (pd.Timestamp(start)<=ix[i]<=pd.Timestamp(end)): continue
        fut=LR[wk[m+1]+1]-LR[i+1]; past=LR[i]-LR[wk[m-1]]; X=[];Y=[]
        for G in ("mu","bo","eq"):
            k=(g==G)&mask&np.isfinite(Z[i])&np.isfinite(fut)&np.isfinite(past)
            if k.sum()<8: continue
            A=np.column_stack([np.clip(Z[i][k],-4,4),past[k]]); X.append(A-A.mean(0)); Y.append(np.clip(fut[k],-.3,.3)-np.clip(fut[k],-.3,.3).mean())
        if X: X=np.vstack(X); Y=np.concatenate(Y); s1=(X[:,0]@Y)/(X[:,0]@X[:,0]); b.append([s1,*np.linalg.lstsq(X,Y,rcond=None)[0]])
    b=np.array(b); return {n:[round(float(b[:,j].mean()*u),2),round(float(b[:,j].std()/len(b)**.5*u),2)] for j,(n,u) in enumerate((("z alone, bp a week per point",1e4),("z beside last week's return, bp",1e4),("last week's return, % of it taken back",-100)))}
O["weekly regression, new funds"]=fm(isn); O["weekly regression, old funds"]=fm(~isn); O["new funds since 2016"]=fm(isn,"2016")
o,w=book2(z,ret,T,-1,0,cost=.001,a="1999"); O["all funds net .1%"]=st(o.ex); O["all, net .2%"]=st(o.gross-2*o.cost); O["since 2016"]=st(o.ex["2016":]); O["mean number held"]=round(float((w>0).sum(1)[-2500:].mean()),1)
# when it pays: fear (VIX of the evening before), December-January
vix=pd.read_csv("/home/user/w/data/rest/y_VIX.csv"); vix.index=pd.to_datetime(vix.iloc[:,0]); v=vix[[c for c in vix.columns if "lose" in c][0]].reindex(o.index).ffill().shift(); a=lambda k:[round(float(o.ex[k].mean()*25200),2),round(float(o.ex[k].std()/k.sum()**.5*25200),2),int(k.sum())]
O["VIX under 15 / 15-20 / 20-30 / over 30"]=[a(v<15),a((v>=15)&(v<20)),a((v>=20)&(v<30)),a(v>=30)]; mo=o.index.month; O["Dec-Jan / other months"]=[a(pd.Series((mo==12)|(mo==1),o.index)),a(pd.Series(~((mo==12)|(mo==1)),o.index))]
# size of fund traded: small and large
dv=(cl*vol).rolling(60).median().shift(); med=dv.median(axis=1)
for n,k in (("less traded half",dv.lt(med,axis=0)),("more traded half",dv.ge(med,axis=0))): O["only the "+n+", net .1%"]=st(book2(z.where(k),ret,T,-1,0,a="1999")[0].ex)
# order at the next close but worse price: 1 cent each side
tick=(0.01/cl).clip(upper=.01); tc=(np.abs(np.diff(w,axis=0,prepend=w[:1]))*tick.reindex(columns=ret.columns).fillna(.001).values).sum(1); oo=pd.Series(o.gross.values-tc[-len(o):]-.0003*o.cost.values/.001,o.index); O["net of one whole cent a side + .03%"]=st(oo); O["the same since 2016"]=st(oo["2016":])
# a version that can be held: long the cheap funds, short exchange funds by 252-day regression of the BOOK's holdings, checked weekly
import warnings; warnings.filterwarnings("ignore")
et=pd.DataFrame({s:pd.read_csv(D+s+".csv",parse_dates=["date"]).drop_duplicates("date").set_index("date").adj.pct_change() for s in ("MUB","HYG","SPY","IEF","TLT")}).reindex(ix)
bill=pd.read_csv(D+"../DTB3.csv",na_values=".",index_col=0,parse_dates=True).iloc[:,0].ffill().reindex(ix,method="ffill").shift()/100/252
W=pd.DataFrame(w,ix,C); W=W.div(W.sum(axis=1).clip(lower=1e-9),axis=0).where(W.sum(axis=1)>.2,0) # fully invested in what is cheap
r=(W*ret.fillna(0)).sum(1); ow=W[["%s"%c for c in C]]; tr=W.diff().abs().sum(1)
def hedged(a,cost=.001,rebate=1.,W=W,r=r,tr=tr):
    H=pd.DataFrame(0.,ix,et.columns); per=ix.to_period("W-FRI"); last=None; RF=ret.fillna(0).values; E=et.values
    for i in wk:
        if i<700 or i+1>=len(ix) or ix[i]<pd.Timestamp("2008-03-01"): continue
        # what today's holdings would have done over the last 252 sessions against the exchange funds
        hh=RF[i-251:i+1]@W.values[min(i+1,len(ix)-1)]; A=np.nan_to_num(E[i-251:i+1]); y=hh; A2=np.array([A[k:k+3].sum(0) for k in range(0,250,3)]); y2=np.array([y[k:k+3].sum() for k in range(0,250,3)])
        lam=1e-4*np.eye(5)*len(y2)*.1; b=np.linalg.solve(A2.T@A2+lam*np.trace(A2.T@A2),A2.T@y2); b=np.clip(b,0,1.5); H.iloc[i+1:i+6+1]=b
    h=-(H.shift(0)*et.fillna(0)).sum(1); ht=H.diff().abs().sum(1); inv=(W.sum(1)>0)
    x=r-tr*cost+h-ht*.0002-H.sum(1)*.003/252-bill*inv+H.sum(1)*bill*rebate; return x[a:],H
x,H=hedged("2009")
def desc(x): c=(1+x).cumprod(); return dict(extra=st(x),vol=round(float(x.std()*252**.5*100),1),worst_fall=round(float((c/c.cummax()-1).min()*100),1),sharpe=round(float(x.mean()/x.std()*252**.5),2),years={int(y):round(float(k.sum()*100),1) for y,k in x.groupby(x.index.year)})
O["held: long cheap funds, short exchange funds, above T-bills"]=desc(x); O["the same without interest on the short proceeds"]=desc(hedged("2009",rebate=0.)[0]); O["held, unhedged, above T-bills"]=desc((r-tr*.001-bill)["2009":]); O["mean short"]=H["2009":].mean().round(2).to_dict()

# remedy tried on used data: be in only when the whole group is cheap (most holders frightened), as in the crash orders
gz=pd.DataFrame({G:zed(q[[c for c in C if T[c]==G]].mean(axis=1).to_frame("x")).x for G in ("mu","bo","eq")})
for lim in (0.,-1.):
    on=pd.DataFrame({c:(gz[T[c]].shift(1).ffill()<=lim) for c in C}); on=on.iloc[wk].reindex(ix,method="ffill").shift(1).fillna(False).astype(bool)
    W2=pd.DataFrame(w,ix,C).where(on,0); W2=W2.div(W2.sum(axis=1).clip(lower=.33),axis=0); r2=(W2*ret.fillna(0)).sum(1); t2=W2.diff().abs().sum(1); y,_=hedged("2009",W=W2,r=r2,tr=t2); inv2=W2.sum(1); 
    b2=y+bill.reindex(y.index)*0; O[f"held only when the group's own z is under {lim}, hedged"]=dict(desc(y),share_in=round(float(inv2["2009":].mean()),2))
    if lim==-1.: cond=y
gmw=pd.DataFrame({c:1. for c in C},ix).where(z.notna(),0); gmw=gmw.div(gmw.sum(axis=1),axis=0); ym,_=hedged("2009",W=gmw,r=(gmw*ret.fillna(0)).sum(1),tr=gmw.diff().abs().sum(1)*0); O["all funds equally, hedged the same way"]=desc(ym)
grp=pd.DataFrame({c:1. for c in C},ix).where(z.notna(),0); gm=grp.div(grp.sum(axis=1),axis=0); 
pd.DataFrame(dict(cond=cond,hedged=x,raw=(r-tr*.001-bill)["2009":],ex=o.ex["2009":])).to_csv("../out/p6_daily.csv")
json.dump(O,open("../out/p6x.json","w"),indent=1); [print(k,v) for k,v in O.items()]
