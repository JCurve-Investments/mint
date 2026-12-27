"""E1: does news add to a volatility forecast that already holds the price reaction? E2: do equal moves go on differently with news?"""
from lib import *; import scipy.sparse as sp
import re
STOP=set("a an the of to in on for and or is are was were be been by with from at as it its this that these those has have had will would can could may not no but if than then so such into over after before about up down out off more most other some any all new says said how why what when where who which you your they their he she his her we our us i my do does did".split())
def words(T):
    """binary word matrix, one row a headline (small stand-in for sklearn's CountVectorizer)"""
    V={}; I=[]; J=[]
    for i,t in enumerate(T):
        for w in set(re.findall(r"\w[\w\.]*\w",str(t).lower()))-STOP: I.append(i); J.append(V.setdefault(w,len(V)))
    return sp.csr_matrix((np.ones(len(I),np.float32),(I,J)),shape=(len(T),len(V)))
def stories():
    """first report (likeness to the previous 48 h below .4, words weighted by earlier months) confirmed by another source within 60 min, not price talk: grand/news/heads.py in short. Returns N with prev, t_conf (time of second source or NaT), price"""
    fn=D+"stories.parquet"
    if os.path.exists(fn): return pd.read_parquet(fn)
    x=heads(); src=open("/home/user/mint/research/grand/news/heads.py").read(); PR=src.split("PR=r'")[1].split("'\n")[0]; MK=src.split("MK=r'")[1].split("'\n")[0]; x["price"]=x.title.str.contains(PR); x["mkt"]=x.title.str.contains(MK)
    Mx=words(x.title.fillna("").values); T=x.t.values.astype("datetime64[s]").astype("int64"); so=pd.factorize(x.source)[0]; mon=x.t.dt.to_period("M").values; prev=np.zeros(len(x),np.float32); cf=np.full(len(x),-1,np.int64); df=np.zeros(Mx.shape[1]); Nn=0
    for k,m in enumerate(sorted(set(mon))):
        ix=np.flatnonzero(mon==m)
        if k==0: Nn+=len(ix); df+=np.asarray(Mx[ix].sum(0)).ravel()
        idf=np.log((1+Nn)/(1+df))+1; o=max(0,np.searchsorted(T,T[ix[0]]-172800)); X=Mx[o:np.searchsorted(T,T[ix[-1]]+3600)]@sp.diags(idf.astype(np.float32)); nr=np.sqrt(X.multiply(X).sum(1)).A1; X=sp.diags(1/np.maximum(nr,1e-9))@X
        for ch in np.array_split(ix,max(1,len(ix)//2000)):
            SS=(X[ch-o]@X.T).tocsr()
            for q,i in enumerate(ch):
                j=SS.indices[SS.indptr[q]:SS.indptr[q+1]]+o; s=SS.data[SS.indptr[q]:SS.indptr[q+1]]; dd=T[j]-T[i]; a=(dd<=0)&(dd>=-172800)&(j<i)
                if a.any(): prev[i]=s[a].max()
                g=(j>i)&(dd<=3600)&(so[j]!=so[i])&(s>=.4)
                if g.any(): cf[i]=T[j[g].min()]
        if k: Nn+=len(ix); df+=np.asarray(Mx[ix].sum(0)).ravel()
    x["prev"]=prev; x["conf"]=pd.to_datetime(np.where(cf>0,cf,np.iinfo("int64").min//10**9*0-1),unit="s"); x.loc[cf<0,"conf"]=pd.NaT; x.to_parquet(fn); return x
NAMES=dict(BTC=r"bitcoin|\bbtc\b",ETH=r"ethereum|\beth\b|\bether\b",BNB=r"\bbnb\b|binance coin",XRP=r"\bxrp\b|ripple",ADA=r"cardano|\bada\b",LTC=r"litecoin|\bltc\b",LINK=r"chainlink",DOGE=r"dogecoin|\bdoge\b",SOL=r"solana|\bsol\b")
def bars(s):
    m=pd.read_parquet(f"{RAW}/trend/m_{s}USDT.parquet",columns=["t","c"]).drop_duplicates("t"); t0=int(pd.Timestamp("2019-09-01").timestamp()//60); t1=int(END.timestamp()//60); assert m.t.max()<t1; c=m.set_index("t").c.astype(float).reindex(np.arange(t0,t1)).ffill(limit=60).values
    c5=c[4::5]; r=np.r_[np.nan,np.diff(np.log(c5))]; H=pd.date_range("2019-09-01 01:00",periods=len(c5)//12,freq="h"); r=r[:len(H)*12]; rv=np.nansum(r.reshape(-1,12)**2,1); rv[np.isnan(c5[:len(H)*12]).reshape(-1,12).any(1)]=np.nan; return H,c5[11::12][:len(H)],rv
def fsum(x,h): v=pd.Series(x[::-1]).rolling(h,min_periods=h).sum().values[::-1]; o=np.full(len(x),np.nan); o[:-1]=v[1:]; return o
def news_table(H,x,name=None):
    """known at the hour mark"""
    y=x if name is None else x[x.title.str.contains("(?i)"+name)]; hr=lambda t:t.dt.ceil("h"); cnt=y.groupby(hr(y.t)).size().reindex(H,fill_value=0).astype(float); base=cnt.rolling(720,min_periods=240).mean().shift(); al=y[y.title.str.contains(ALARM)]; a=al.groupby(hr(al.t)).size().reindex(H,fill_value=0).astype(float); s=y[(y.prev<.4)&~y.price&y.conf.notna()&(y.mkt if name is None else True)]; s=s.groupby(hr(s.conf)).size().reindex(H,fill_value=0)
    two=y.groupby(hr(y.t)).source.nunique().reindex(H,fill_value=0)
    return pd.DataFrame(dict(conf=((s>0) if name is None else (two>=2)).astype(float),burst=np.log((cnt+.5)/(base+.5)),alarm=np.log1p(a)),H)
HV=[1,4,24,168,720]
def design(H,c,rv):
    X={}; e=1e-9
    for h in HV: X[f"v{h}"]=np.log(pd.Series(rv).rolling(h,min_periods=int(.9*h)).mean().values+e)
    r=np.r_[np.nan,np.diff(np.log(c))]; X["absr"]=np.abs(r)/np.sqrt(np.exp(X["v168"])); X=pd.DataFrame(X,H); how=pd.get_dummies(H.dayofweek*24+H.hour,dtype=float).iloc[:,1:]; how.index=H; return pd.concat([X,how.add_prefix("h")],axis=1),r
def e1(H,X,N,rv,h,y0=2021,last="2025-01-26",adds=("conf","burst","alarm"),B=800):
    y=np.log(fsum(rv,h)/h+1e-9); yr=H.year.values; ok=np.isfinite(X).all(axis=1).values&np.isfinite(N).all(axis=1).values&np.isfinite(y)&(H<last); a=X.values; b=np.c_[a,N[list(adds)].values]; e0=np.full(len(y),np.nan); e1_=e0.copy()
    for Q in range(y0,2026):
        tr=ok&(H<pd.Timestamp(Q,1,1)-pd.Timedelta(h,"h")); te=ok&(yr==Q)
        if te.any(): e0[te]=(y[te]-ols(a[tr],y[tr])(a[te]))**2; e1_[te]=(y[te]-ols(b[tr],y[tr])(b[te]))**2
    k=np.isfinite(e0); d_=pd.Series((e0-e1_)[k]).groupby(H[k].normalize()).agg(["sum","size"]); ix=bidx(len(d_),28,B); g=d_["sum"].values[ix].sum(1)/d_["size"].values[ix].sum(1); st=k&(N.conf.values>0); return dict(error=float(e0[k].mean()),gain=float((e0-e1_)[k].mean()),pct=float(100*(e0-e1_)[k].mean()/e0[k].mean()),se_pct=float(100*g.std()/e0[k].mean()),p=float((g<=0).mean()),n=int(k.sum()),story_hours=int(st.sum()),pct_in_story_hours=float(100*(e0-e1_)[st].mean()/e0[st].mean()) if st.any() else None)
POOL={}
def e2(H,c,r,rv,N,h,z0=2.,last="2025-01-26",B=1000):
    s=np.sqrt(pd.Series(rv).rolling(168,min_periods=150).mean().shift().values); z=r/s; f=np.full(len(c),np.nan); f[:-h]=np.log(c[h:]/c[:-h]); g=(np.abs(z)>=z0)&np.isfinite(f)&(H<last)&(H>="2019-11-15"); n=N.conf.values[g]>0; x=np.clip(z[g],-10,10); y=f[g]/(s[g]*h**.5); sg=np.sign(x)*f[g]*100; w=(H[g].normalize()-H[0]).days.values; POOL.setdefault(h,[]).append((x,n,y,sg,w))
    def fit(i): X_=np.c_[np.ones(len(i)),x[i],n[i],x[i]*n[i],x[i]*np.abs(x[i])]; b=np.linalg.lstsq(X_,y[i],rcond=None)[0]; return b[3],sg[i][n[i]].mean()-sg[i][~n[i]].mean(),sg[i][n[i]].mean()
    a=fit(np.arange(len(x))); D_=pd.Series(np.arange(len(x))).groupby(w//14).apply(np.array).values; rg=np.random.default_rng(2); bs=np.array([fit(np.concatenate([D_[k] for k in rg.integers(0,len(D_),len(D_))])) for _ in range(B)]); return dict(events=len(x),with_news=int(n.sum()),slope_news_extra=a[0],slope_se=bs[:,0].std(),continuation_diff_pct=a[1],diff_se=bs[:,1].std(),after_news_move_pct=a[2],after_se=bs[:,2].std(),after_cost=a[2]-.2,size_with=float(np.abs(x[n]).mean()),size_without=float(np.abs(x[~n]).mean()))
if __name__=="__main__":
    x=stories(); O={}; print("first reports confirmed",int(((x.prev<.4)&~x.price&x.mkt&x.conf.notna()).sum()))
    for s,nm in NAMES.items():
        H,c,rv=bars(s); X,r=design(H,c,rv); N=news_table(H,x,None if s=="BTC" else nm); O[s]=dict(e1={h:e1(H,X,N,rv,h) for h in (1,4,24)},e2={h:e2(H,c,r,rv,N,h) for h in (1,4,24)}); print(s,"E1",{h:(round(v["pct"],2),round(v["se_pct"],2),round(v["p"],3),v["story_hours"],round(v["pct_in_story_hours"] or 0,2)) for h,v in O[s]["e1"].items()},"\n   E2",{h:{k:round(q,3) for k,q in v.items()} for h,v in O[s]["e2"].items()},flush=True)
        if s=="BTC":
            for ad in ("conf","burst","alarm"): O["BTC only "+ad]=e1(H,X,N,rv,4,adds=(ad,)); print("  only",ad,clean(O["BTC only "+ad]))
            rng=np.random.default_rng(4); P=N.copy(); pv=np.roll(N.values,24*98,0); P[:]=pv; O["BTC news moved 98 days"]=e1(H,X,P,rv,4); print("  moved",clean(O["BTC news moved 98 days"]))
            q=rv.copy(); st=np.flatnonzero(N.conf.values>0); 
            for k in (1,2,3,4): q[np.minimum(st+k,len(q)-1)]*=1.3
            X2,_=design(H,c,q); O["BTC planted +30%"]=e1(H,X2,N,q,4); print("  planted",clean(O["BTC planted +30%"]))
    def pool(P,B=1000):
        x,n,y,sg,w=(np.concatenate(z) for z in zip(*P)); 
        def fit(i): X_=np.c_[np.ones(len(i)),x[i],n[i],x[i]*n[i],x[i]*np.abs(x[i])]; b=np.linalg.lstsq(X_,y[i],rcond=None)[0]; return b[3],sg[i][n[i]].mean()-sg[i][~n[i]].mean(),sg[i][n[i]].mean()
        a=fit(np.arange(len(x))); D_=pd.Series(np.arange(len(x))).groupby(w//14).apply(np.array).values; rg=np.random.default_rng(2); bs=np.array([fit(np.concatenate([D_[k] for k in rg.integers(0,len(D_),len(D_))])) for _ in range(B)]); return dict(events=len(x),with_news=int(n.sum()),slope_news_extra=a[0],slope_se=bs[:,0].std(),continuation_diff_pct=a[1],diff_se=bs[:,1].std(),after_news_move_pct=a[2],after_se=bs[:,2].std())
    for h in POOL: O[f"pooled 8 coins E2 {h}h"]=pool(POOL[h][1:]); print("POOLED",h,clean(O[f"pooled 8 coins E2 {h}h"]))
    g=[O[s]["e1"][4]["pct"] for s in list(NAMES)[1:]]; print("E1 4h, 8 coins, mean % gain",np.mean(g),"coins better",sum(v>0 for v in g)); O["E1 8 coins mean pct"]=float(np.mean(g))
    save("e",O)
