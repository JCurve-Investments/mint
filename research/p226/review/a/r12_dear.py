"""DEAR-OPTIONS own build: one-day at-the-money pair sold, wings 10% away bought, whenever implied is above an own forecast."""
import warnings; warnings.filterwarnings("ignore")
from own import *
from scipy.stats import norm
V=f"{RAW}/volopt"; SP={"BTC":(.92,.95),"ETH":(1.44,.73)}
def bs(F,K,T,s,c): sd=s*np.sqrt(T); d=np.log(F/K)/sd+sd/2; w=np.where(c,1.,-1.); return w*(F*norm.cdf(w*d)-K*norm.cdf(w*(d-sd))), F*norm.pdf(d)*np.sqrt(T)/100
def iv(p,F,K,T,c):
    a,b=np.full(len(p),.02),np.full(len(p),6.); bad=(p<=bs(F,K,T,a,c)[0])|(p>=bs(F,K,T,b,c)[0])
    for _ in range(45): m=(a+b)/2; u=bs(F,K,T,m,c)[0]<p; a=np.where(u,m,a); b=np.where(u,b,m)
    return np.where(bad,np.nan,(a+b)/2)
def table(A):
    h=pd.read_pickle(f"{V}/h_{A}.pkl").c; Z=pd.read_csv(f"{V}/mi1/{A}_delivery.csv",index_col=0,parse_dates=True).delivery_price; R=[]; L=[]
    for g in sorted(glob.glob(f"{V}/day/opt_{A}_*.json")):
        for n,t,tr in json.load(open(g)):
            if not tr or tr=="failed": continue
            _,e,k,cp=n.split("-"); L.append((pd.to_datetime(e,format="%d%b%y")+pd.Timedelta(hours=8)-pd.Timestamp(t,unit="ms"))/pd.Timedelta(hours=1)); q=[x for x in tr if x[0]+3600000<=t]
            if q: R.append((pd.Timestamp(t,unit="ms"),cp=="C",float(k),pd.Timestamp(q[-1][0],unit="ms")+pd.Timedelta(hours=1),q[-1][1]))
    x=pd.DataFrame(R,columns="d c K u px".split()).drop_duplicates(["d","c","K"]); print(A,"hours to expiry at entry",sorted(set(L))[:3],"entry hours",x.d.dt.hour.unique(),"median age of the price used, hours",float(((x.d-x.u)/pd.Timedelta(hours=1)).median()),"mean",round(float(((x.d-x.u)/pd.Timedelta(hours=1)).mean()),1))
    x["S"]=h.reindex(x.d).values; x["Su"]=h.reindex(x.u).values; x["Z"]=Z.reindex(x.d+D).values; x=x.dropna(); x["v"]=iv((x.px*x.Su).values,x.Su.values,x.K.values,((32+(x.d-x.u)/pd.Timedelta(hours=1))/8760).values,x.c.values); x["age"]=(x.d-x.u)/pd.Timedelta(hours=1); x=x.dropna(); p,g=bs(x.S.values,x.K.values,32/8760,x.v.values,x.c.values); x["p"]=p/x.S; x["vg"]=g/x.S; return x,h
def fore(h):
    v=np.log(h).diff()**2; X=pd.DataFrame({n:v.rolling(n).mean() for n in(6,24,120,480)}); y=v[::-1].rolling(32).mean()[::-1].shift(-1); X["y"]=y; X=np.log(X[X.index.hour==0]+1e-9); o=pd.Series(np.nan,X.index)
    for yr in range(2020,2026):
        c=pd.Timestamp(yr,1,1); tr=X[X.index<c-3*D].dropna(); te=X[X.index.year==yr].iloc[:,:4].dropna(); B=np.c_[np.ones(len(tr)),tr.iloc[:,:4]]; q=np.linalg.lstsq(B,tr.y,rcond=None)[0]; o[te.index]=np.exp((np.c_[np.ones(len(te)),te]@q)/2+(tr.y-B@q).var()/8)
    return o*8760**.5
def trades(A,x,h,maxage=99,wing=.1):
    f=fore(h); O=[]
    for d,g in x[x.age<=maxage].groupby("d"):
        S,Z=g.S.iloc[0],g.Z.iloc[0]; C=g[g.c].set_index("K"); P=g[~g.c].set_index("K"); k=C.index.intersection(P.index)
        if not len(k): continue
        k=k[np.abs(k/S-1).argmin()]
        if abs(k/S-1)>.025: continue
        cu=C.index[C.index>k*(1+wing/2)]; pd_=P.index[P.index<k*(1-wing/2)]
        if not len(cu) or not len(pd_): continue
        u=cu[np.abs(cu/S-1-wing).argmin()]; l=pd_[np.abs(1-pd_/S-wing).argmin()]; a,w=SP[A]; f_=lambda p:min(.0003,.125*p)
        gross=C.p[k]+P.p[k]-C.p[u]-P.p[l]-(abs(Z-k)-max(Z-u,0)-max(l-Z,0))/S; cost=a*(C.vg[k]+P.vg[k])+w*(C.vg[u]+P.vg[l])+f_(C.p[k])+f_(P.p[k])+f_(C.p[u])+f_(P.p[l]); O.append((d+D,gross,cost,(C.v[k]+P.v[k])/2,f.get(d,np.nan)))
    return pd.DataFrame(O,columns="d gross cost iv f".split()).set_index("d")
X={A:table(A) for A in SP}
def ser(cm=1.,maxage=99,always=False,late=0):
    o=[]
    for A in SP: t=trades(A,*X[A],maxage); on=(t.iv/t.f>1).shift(late).fillna(False) if not always else t.iv>0; o.append(((t.gross-cm*t.cost)*on).reindex(pd.date_range("2020-01-03",END-D)).fillna(0))
    return pd.concat(o,axis=1).mean(axis=1)
for lab,kw in (("plain",{}),("doubled cost",dict(cm=2.)),("1.5x cost",dict(cm=1.5)),("only prices under 3 hours old",dict(maxage=3)),("every day",dict(always=True))):
    s=ser(**kw); m,n,w=stream(s); show(f"DEAR-OPTIONS {lab}",m,n); print("   %/yr",round(36500*s.mean(),1),"by year",(100*s.groupby(s.index.year).sum()).round(0).to_dict())
for A in SP: t=trades(A,*X[A]); on=t.iv>t.f; print(A,"trades",int(on.sum()),"gross %.3f%% cost %.3f%%"%(100*t.gross[on].mean(),100*t.cost[on].mean()))
