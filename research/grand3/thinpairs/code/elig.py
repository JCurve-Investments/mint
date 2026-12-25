"""Which pairs are 'thin with a value read elsewhere': sold in the seven days before for at most MAXR of what the busy pair sold, and listed for at least seven days. Known before the day starts."""
from sim import *
def table(m,quotes,maxr=.03,maxtick=.005):
    t0=pd.Timestamp(m+"-01"); pv=(t0-pd.Timedelta(days=1)).strftime("%Y-%m"); fs=[x for x in (pv,m) if os.path.exists(f"{D}pd_{x}.parquet")]; P=pd.concat([pd.read_parquet(f"{D}pd_{x}.parquet") for x in fs]); P=P[P.q.isin(quotes)]; P["pair"]=P.b+P.q; P["d"]=P.day//86400
    rg=pd.RangeIndex(P.d.min(),P.d.max()+1); V=P.pivot_table(index="d",columns="pair",values="usd").reindex(rg).fillna(0); B=P.pivot_table(index="d",columns="pair",values="busy").reindex(rg).fillna(0)
    tick=P[P.day>=t0.timestamp()].groupby("pair").tick.first(); r=V.shift(1).rolling(7,min_periods=1).sum()/B.shift(1).rolling(7,min_periods=1).sum(); first=(V>0).idxmax(); age=pd.DataFrame({c:rg-first[c] for c in V},index=rg); age.loc[:,first==rg[0]]+=100      # there on the first day we have: old
    ok=(r<=maxr)&(age>=7)&(V.shift(1).rolling(7,min_periods=1).sum()>0); ok=ok&(V.columns.to_series().map(tick)<=maxtick)
    k=rg>=t0.timestamp()//86400; return ok[k],r[k],V.shift(1).rolling(7,min_periods=1).mean()[k]
def mark(z,quotes,maxr=.03):
    """True where the pair was eligible on the day of the fill"""
    o=np.zeros(len(z),bool); z=z.reset_index(drop=True)
    for m,g in z.groupby("m"):
        ok,_,_=table(m,quotes,maxr); s=ok.stack(); s=set(s[s].index); o[g.index]=[(int(d),p) in s for d,p in zip(g.day,g.pair)]
    return o
