"""Income on waiting dollars. Each day the N pairs with the best past record hold one order of W/N each; nothing about the day itself is used."""
import sys; from sim import *
def pdload(ms): return pd.concat([pd.read_parquet(f"{D}pd_{m}.parquet").assign(m=m) for m in ms if os.path.exists(f"{D}pd_{m}.parquet")],ignore_index=True)
def score(P,quotes,back=14,mode="c3",maxtick=.005,minback=7):
    """score known before each day: sum over the `back` days before it (only days we have)"""
    P=P[P.q.isin(quotes)&(P.tick<=maxtick)].copy(); P["pair"]=P.b+P.q; P["d"]=P.day//86400; P["v"]=P[mode] if mode in P else 0
    X=P.pivot_table(index="d",columns="pair",values="v",aggfunc="sum"); T=P.pivot_table(index="d",columns="pair",values="trades_min",aggfunc="sum"); full=pd.RangeIndex(X.index.min(),X.index.max()+2); X=X.reindex(full); T=T.reindex(full)
    have=X.notna().any(axis=1).astype(float).shift(1).rolling(back,min_periods=1).sum(); S=X.shift(1).rolling(back,min_periods=1).sum(); live=T.shift(1).fillna(0)>0; S=S.where(live); return S[have>=minback]
def run(z,S,N,W,u=None,days=None,part=.5):
    """z fills; S scores; returns daily dollars"""
    z=z.assign(d=z.day.astype(int)); G={k:g for k,g in z.groupby("d")}; out={}; nf=0; size=W/N if u is None else u
    for d in S.index:
        if days is not None and d not in days: continue
        top=S.loc[d].dropna().sort_values(ascending=False,kind="stable"); top=set(top.index[:N]); g=G.get(d); a=0.
        if g is not None:
            g=g[g.pair.isin(top)]; a=float((np.minimum(size,part*g.under)*g.net/100).sum()); nf+=len(g)
        out[d]=a
    return pd.Series(out,dtype=float),nf
def rep(s,nf,W):
    if not len(s): return {}
    m=pd.to_datetime(s.index*86400,unit="s").strftime("%Y-%m"); q=s.groupby(m).mean()*30.4/W*100
    return dict(pct_month=round(100*30.4*s.mean()/W,2),se=round(float(q.std()/max(1,len(q))**.5),2),months=len(q),neg_months=int((q<0).sum()),fills_month=round(nf/len(s)*30.4),worst_day=round(100*s.min()/W,2))
