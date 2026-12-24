"""Devil's Advocate: funding pair, own code. Reads raw candles; only the resize dates come from sleeve.py's idea, rebuilt here."""
import sys, numpy as np, pandas as pd
W="/tmp/w/d/"; END=1751328000
def ser(f):
    x=pd.read_parquet(W+f+".parquet").drop_duplicates("t").set_index("t").sort_index(); return x[x.index<END]
C=ser("cb_BTC-USD"); P=pd.concat([ser("trade_PI_XBTUSD").loc[:1651363199], ser("trade_PF_XBTUSD").loc[1651363200:]])
BK=ser("book_PF_XBTUSD"); MID=((BK.bid+BK.ask)/2)
sys.path.insert(0,"/tmp/w/hc"); import carry2 as c2; c2.STORE="/tmp/w/hc/store"; D=c2.load()
S=pd.Series(D[0],pd.to_datetime(c2.DAYS)).ffill(); Q=pd.Series(D[1],S.index).ffill(); F=pd.Series(D[4],S.index).fillna(0)*.3541951600275804
sys.path.insert(0,"/home/user/wt/me/research/p226"); import bench as b
A=b.mint().best["2020-07-01":]
def sleeve(equity=None,band=.10):
    """own rebuild. equity None: the pair's own money; else a given account path (start 1)."""
    E=1.;q=0.;O=[]
    for d in A.index:
        y=d-pd.Timedelta(days=1); s=S[y]; V=E if equity is None else equity[y] if y in equity.index else 1.
        tr=0.
        if q==0 or abs(q*s/(.75*V)-1)>band: nq=.75*V/s; tr=(nq-q)*s/V; q=nq
        E+=q*((S[d]-s)-(Q[d]-Q[y]))+q*Q[y]*F[d]-abs(tr)*V*.0054; O.append(tr)
    return pd.Series(O,A.index)
def event(t,g,wait=60,beyond=0.,lag=0,perp="close"):
    """g=1 buy coins/sell perp. returns cost in bp of notional, filled, minute"""
    c=C.reindex(np.arange(t,t+(wait+lag+3)*60,60)); p=P.reindex(c.index).c.ffill()
    if perp=="mid": p=MID.reindex(c.index+60); p.index=c.index
    cc=c.c.ffill(); c0,p0=cc.iloc[0],p.iloc[0]
    if not (c0>0 and p0>0): return None
    w=c.iloc[1:wait+1]; hit=(w.l<c0*(1-beyond/1e4)) if g>0 else (w.h>c0*(1+beyond/1e4)); f=bool(hit.any()); k=int(np.argmax(hit.values))+1 if f else wait
    co=c0 if f else cc.iloc[k]; pe=p.iloc[min(k+lag,len(p)-1)]
    if not pe>0: return None
    return 1e4*g*((co/c0-1)-(pe/p0-1)),f,k
def table(ev,**k):
    r=[(t,g,z)+x for t,g,z in ev if (x:=event(t,g,**k))]; return pd.DataFrame(r,columns="t g z cost f k".split())
if __name__=="__main__":
    T=sleeve(); print("turnover/yr",T.abs().sum()/5,"first entry",T.iloc[0],"resizes",(T!=0).sum())
    V=(1+A).cumprod(); T2=sleeve(V); print("turnover/yr if sized on the whole account's growth",T2.abs().sum()/5,(T2!=0).sum())
    own=[(int(d.timestamp()),int(np.sign(z)),abs(z)) for d,z in T.items() if z and d>pd.Timestamp("2020-07-01")]
    alld=[]
    for d in pd.date_range("2020-07-08","2025-06-29"):
        t=int(d.timestamp())
        try: alld.append((t,-1 if C.c.asof(t)>C.c.asof(t-7*86400) else 1,1.))
        except KeyError: pass
    for nm,ev in (("own",own),("all",alld)):
        for k in (dict(),dict(lag=1),dict(beyond=1),dict(beyond=3),dict(beyond=5),dict(beyond=10),dict(beyond=20),dict(beyond=5,lag=1)):
            X=table(ev,**k); m=X.cost.mean(); print(nm,k,"n",len(X),"cost %.2f se %.2f size-weighted %.2f median %.2f without worst %.2f fill %.3f"%(m,X.cost.std()/len(X)**.5,np.average(X.cost,weights=X.z),X.cost.median(),X.cost.sort_values()[:-1].mean(),X.f.mean()))
        X=table(ev); w=X.nlargest(3,"cost"); print(w.assign(d=pd.to_datetime(w.t,unit="s")).to_string())
        n=[e for e in ev if e[0]>=1685577600]; print(nm,"since Jun 2023: last trades",table(n).cost.mean(),"book mid",table(n,perp="mid").cost.mean(), "mid,lag1",table(n,perp="mid",lag=1).cost.mean(),"n",len(n))
    def acct(c,tr=T.abs()): return A+.5*(.01/365-tr*c/100)
    g=lambda x,y:round(b.gain(x,y)["gain"],3)
    mk=.54
    for bad,fl in ((.0305,.991),(.0115,.986),(.061,.991),(.0915,.75),(.02,.95)):
        rs=fl*.25+(1-fl)*.45+.05+.04+bad; rs0=rs; print("bad",bad,"fill",fl,"rest",round(rs,3),"yr",round(rs*T.abs().sum()/5,3),"vs market",g(acct(mk),acct(rs)),"vs recorded",g(A,acct(rs)),"| coin slippage 1bp not 5:",g(acct(mk-.04),acct(rs-(1-fl)*.04)),"| other sizing vs mkt, recorded",g(acct(mk,T2.abs()),acct(rs,T2.abs())),g(A,acct(rs,T2.abs())))
    print("raw arithmetic",.5*T.abs().sum()/5*(mk-.3722),.5*(1-T.abs().sum()/5*.3722))
    T3=T.copy();T3.iloc[0]=0;print("without first purchase",g(acct(mk,T3.abs()),acct(.3722,T3.abs())),g(A,acct(.3722,T3.abs())))
