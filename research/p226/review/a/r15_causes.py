import warnings; warnings.filterwarnings("ignore")
from own import *
MT={os.path.basename(f)[:-4]:pd.read_csv(f,parse_dates=["d"]).drop_duplicates("d").set_index("d") for f in glob.glob(f"{RAW}/early/metrics/*.csv")}; A=pd.read_parquet(f"{RAW}/income/perp.parquet"); A=A.drop_duplicates(["s","date"]).pivot(index="date",columns="s",values="c"); A=A[[k+"USDT" for k in MT if k+"USDT" in A]]; A.columns=[c[:-4] for c in A]; A=A.reindex(pd.date_range("2020-06-01",END-D)); R=A.pct_change(fill_method=None)
z=lambda s:((s-s.rolling(250,min_periods=60).mean())/s.rolling(250,min_periods=60).std()).clip(-4,4); F={}; Y={}; S={}
def feats(mlag=0):
    for s in A:
        m=MT[s]; m=m[(m.index<END)&(m.oi>0)].shift(mlag); r=R[s].loc[R[s].first_valid_index():A[s].last_valid_index()]
        if len(r)<700: continue
        ix=r.index; c=A[s].reindex(ix); sd=np.sqrt((r.fillna(0)**2).ewm(alpha=.06,min_periods=30).mean()).shift(1).replace(0,np.nan); mk=R[[k for k in("BTC","ETH") if k!=s]].mean(axis=1).reindex(ix); oi=np.log(m.oi).diff().reindex(ix); X=np.c_[mk.fillna(0),z(oi).fillna(0),z(np.log(m.taker.where(m.taker>0)).reindex(ix)).fillna(0)]; y=r.fillna(0).values; P=np.zeros_like(X); b=None
        for i in range(250,len(r)):
            if b is None or i%20==0: w=X[i-250:i]; sc=w.std(0)+1e-12; Q=w/sc; b=np.linalg.solve(Q.T@Q+5*np.eye(3),Q.T@y[i-250:i])/sc
            P[i]=X[i]*b
        P=pd.DataFrame(P,ix,["mk","lev","buy"]); P["own"]=r-P.sum(axis=1); l=np.log(c); f=P.div(sd,axis=0).join(P.rolling(5).sum().div(sd*5**.5,axis=0).add_suffix("5")); f["month"]=l.diff(30)/(sd*30**.5); f["forced"]=r/sd*(oi<oi.rolling(250,min_periods=60).quantile(.2)); f["crowd"]=z(np.log(m.crowd.where(m.crowd>0)).reindex(ix)); f["top"]=z(np.log(m.top.where(m.top>0)).reindex(ix)); F[s]=f["2022-02-01":].fillna(0); Y[s]=((l.shift(-5)-l)/(sd.shift(-1)*5**.5))["2022-02-01":]; S[s]=sd
    return [c for c in F if c not in("BTC","ETH")]
def weights(N):
    pr={c:pd.Series(np.nan,F[c].index) for c in N}
    for yr in (2023,2024,2025):
        cut=pd.Timestamp(yr,1,1)-8*D; X=pd.concat([F[c][F[c].index<cut] for c in("BTC","ETH")]); y=pd.concat([Y[c][Y[c].index<cut] for c in("BTC","ETH")]); k=y.notna().values; X,y=X[k],np.clip(y[k],-3,3); mu,sd=X.mean(),X.std()+1e-9; q=np.clip((X-mu)/sd,-4,4).values; b=np.linalg.solve(q.T@q-len(q)*np.outer(q.mean(0),q.mean(0))+30*len(q)/500*np.eye(q.shape[1]),(q-q.mean(0)).T@(y-y.mean())); s0=(q@b).std()
        for c in N: i=F[c].index.year==yr; pr[c][i]=(np.clip((F[c][i]-mu)/sd,-4,4).values-q.mean(0))@b/s0
    O=pd.DataFrame(pr); w=(O.clip(-2,2)/(pd.DataFrame(S)[N].reindex(O.index)*19)).fillna(0)/len(N); return w.rolling(5,min_periods=1).mean()
def money(w,lag=1,cm=1.,short=0.): r=R[w.columns].reindex(w.index).fillna(0); h=w.shift(lag).fillna(0); return ((h*r).sum(axis=1)-.0015*cm*h.diff().abs().sum(axis=1).fillna(0)-h.clip(upper=0).abs().sum(axis=1)*short/365)["2023-01-01":]
N=feats(); w=weights(N); print("coins",len(N),"average net",round(float(w.sum(axis=1).mean()),3),"gross",round(float(w.abs().sum(axis=1).mean()),3))
fu=pd.read_parquet(f"{RAW}/income/funding.parquet"); fu["d"]=pd.to_datetime(fu.t,unit="s").dt.normalize(); fu=fu.groupby(["d","s"]).f.sum().unstack(); fu=fu[[c+"USDT" for c in N]]; fu.columns=N
def rep(lab,s): m,n,_=stream(s); show("CAUSES-COINS "+lab,m,n)
rep("plain",money(w)); rep("doubled cost",money(w,cm=2.)); rep("late",money(w,lag=2)); h=w.shift(1).fillna(0); rep("with the coins' real perpetual funding",money(w)-(h*fu.reindex(w.index).fillna(0)).sum(axis=1)["2023-01-01":]); rep("no net lean (chosen after looking)",money(w.sub(w.mean(axis=1),axis=0)))
F.clear();Y.clear();S.clear(); w=weights(feats(1)); rep("open interest and flow data one day older",money(w))
