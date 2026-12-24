"""Own rebuild of FG-XFUND (Deribit against Binance), written without the team's code."""
import os,sys
os.environ.setdefault("E8_RAW","/tmp/e8/raw");os.environ.setdefault("ENGINE_ROOT","/home/user/wt/ll06yn");sys.path.insert(0,"/home/user/mint/research/resolve153")
import res;from res import np,pd,b
R="/tmp/e8/raw/";IX=pd.date_range("2022-03-01","2025-06-30");DAY=pd.Timedelta(days=1)
def dayfund(d,least):
    d=d.drop_duplicates(["s","t"]);day=pd.to_datetime(d.t-60,unit="s").dt.floor("D");g=d.groupby([day,d.s]).f;return g.sum().where(g.size()>=least).unstack().reindex(IX)
bf=pd.read_parquet(R+"income/funding.parquet");BF=dayfund(bf[bf.s.str.endswith("USDT")],1);BF.columns=[c[:-4] for c in BF]
bp=pd.read_parquet(R+"income/perp.parquet");bp["date"]=pd.to_datetime(bp.date);BP=bp.drop_duplicates(["s","date"]).pivot(index="date",columns="s",values="c").reindex(IX);BP.columns=[c[:-4] if c.endswith("USDT") else c for c in BP];BP=BP.loc[:,~BP.columns.duplicated()]
def deribit():
    f=dayfund(pd.read_parquet(R+"f109_deriv/deribit_usdc.parquet"),20);p=pd.read_parquet(R+"f109_deriv/deribit_px.parquet").drop_duplicates(["s","t"]).sort_values("t");d=pd.to_datetime(p.t,unit="s").dt.floor("D");return f,p.groupby([d,p.s]).c.last().unstack().reindex(IX),p.groupby([d,p.s]).v.sum().unstack().reindex(IX).fillna(0)
import importlib.util
def bills():
    t=b.tbill() if hasattr(b,"tbill") else None;return t
def signal(gap,vol,lim=5e5,hi=.1,lo=.02,look=7):
    """Side held at the END of each day: +1 = Binance pays more, so sell Binance and buy the other place."""
    q=gap.rolling(look).mean()*365;out=[];s=0
    for x,v in zip(q.values,vol.reindex(q.index).values):
        if x==x:
            if s and (abs(x)<lo or x*s<0):s=0
            elif not s and abs(x)>hi and v>=lim:s=int(np.sign(x))
        out.append(s)
    return pd.Series(out,q.index,dtype=float)
def pairs(F,P,V,T,coins,cost=.0012,late=0,bill=.4,G=None,GP=None,clip=.2,**k):
    """Per coin: daily net return on one unit each side, in-market flag, and the trades."""
    G=BF if G is None else G;GP=BP if GP is None else GP;med=V.rolling(30,min_periods=20).median().shift(1);X,I,L={},{},[]
    for c in coins:
        if c not in F or c not in G:continue
        z=pd.DataFrame(dict(u=G[c],d=F[c],rp=(GP[c].pct_change(fill_method=None)-P[c].pct_change(fill_method=None)).clip(-clip,clip))).dropna(subset=["u","d"])
        if len(z)<60:continue
        gap=z.u-z.d;s=signal(gap,med[c],**k);p=s.shift(1+late).fillna(0);g=p*(gap-z.rp.fillna(0));y=g-(p!=0)*T.reindex(p.index)*bill;tr=p.diff().abs().fillna(p.abs());X[c]=y-cost*tr;I[c]=(p!=0)*1.
        e=(p!=p.shift()).cumsum();q=pd.DataFrame(dict(y=y,fund=p*gap,gap=-p*z.rp.fillna(0),p=p,e=e,t=p.index)).groupby("e").agg(y=("y","sum"),fund=("fund","sum"),gap=("gap","sum"),p=("p","first"),n=("y","size"),t=("t","first"));L.append(q[q.p!=0].assign(c=c))
    return pd.DataFrame(X).reindex(IX),pd.DataFrame(I).reindex(IX),pd.concat(L)
def book(X,I,cap=.2):n=I.sum(axis=1);return X.sum(axis=1)*np.minimum(cap,1/n.clip(lower=1))
def tq(x,t):
    """Mean with error from quarters as blocks."""
    x=np.asarray(x,float);q=pd.PeriodIndex(t,freq="Q");e=pd.Series(x-x.mean()).groupby(np.asarray(q.astype(str))).sum();n=len(e);se=(e**2).sum()**.5*(n/(n-1))**.5/len(x);return dict(mean=100*x.mean(),se=100*se,n=len(x),blocks=n,p=float(res.st.t.sf(x.mean()/se,n-1)),hi=100*(x.mean()+1.645*se))
M=b.mint()["best"]
def mint(y,w=.2):y=y.dropna();m=M.reindex(y.index).dropna();y=y[m.index];g=b.gain(m,m+w*y);n=max(1,len(y));return {**{k:round(g[k],3) for k in("gain","se","p")},"own % a year":round(36500*y.mean(),2),"own sr":round(y.mean()/y.std()*365**.5,2)}
