from load import *
H=16
def panel(coin,h=H):
    f=fut(coin); s=spot(coin); d=f.index
    p=pd.DataFrame({'F':f.close,'S':spot_at(s,d,h),'vol':f.volume})
    E=[]
    for x in d:
        e=lastfri(x.year,x.month)
        if x>e:
            y,m=(x.year,x.month+1) if x.month<12 else (x.year+1,1); e=lastfri(y,m)
        E.append(e)
    p['exp']=E; p['dte']=[(e-x).days for e,x in zip(E,d)]
    p['b']=p.F/p.S-1
    p['rf']=tb().reindex(d,method='ffill').values
    return p
def signal(p,enter=.10,mindte=5,n=5,leave=None,always=False):
    """state wanted, known at the close of each session"""
    a=(p.b*365/p.dte.where(p.dte>=mindte)).dropna().rolling(n).median()
    a=a.reindex(p.index,method='ffill')
    st=0; out=[]
    for x,r in zip(a,p.rf):
        if always: st=1
        elif np.isfinite(x):
            if st==0 and x>enter: st=1
            elif st==1 and x<(r if leave is None else leave): st=0
        out.append(st)
    return pd.Series(out,index=p.index)
def run(p,st,lag=1,w=.7,cost=.0015,roll=.0005,fee=.0025,avoid=0,rawexp=False,costw=None):
    """held[t]=1: pair held from close t to close t+1. lag=1 : signal at close t-1 traded at close t."""
    held=st.shift(lag).fillna(0).values.astype(int)
    if avoid: # flat for the last `avoid` sessions before expiry
        g=p.groupby('exp').cumcount(ascending=False).values   # 0 = expiry day
        held=held*(g>avoid)
    n=len(p); F,S,b,dte,rf=(p[c].values for c in ['F','S','b','dte','rf'])
    days=np.diff(p.index.values).astype('timedelta64[D]').astype(int)
    ex=np.zeros(n); gross=np.zeros(n); costs=np.zeros(n)
    cw=w if costw is None else costw
    prev=0
    for t in range(n):
        h=held[t] if t<n-1 else held[t-1]
        if h!=prev: costs[t]+=cost*cw
        elif h and dte[t]==0: costs[t]+=roll*cw
        prev=h
        if t==n-1 or not h: continue
        if rawexp: # naive: treats the file's expiry-day close as a price of old AND next contract
            pr=((S[t+1]-S[t])-(F[t+1]-F[t]))/S[t]
        elif dte[t]==0: pr=0.                       # no price for the new contract until next close
        elif dte[t+1]==0: pr=(F[t]-S[t])/S[t]      # settles at spot
        else: pr=((S[t+1]-S[t])-(F[t+1]-F[t]))/S[t]
        gross[t+1]+=w*pr
        costs[t+1]+=w*(fee+rf[t])*days[t]/365      # fund fee and T-bill interest given up on the coin money
    r=pd.DataFrame({'ex':gross-costs,'gross':gross,'costs':costs,'held':held},index=p.index)
    r['tot']=r.ex+np.r_[0,rf[:-1]*days/365]
    return r
def stat(x,a='2017-12-18',z='2025-07-01'):
    x=x[(x.index>=a)&(x.index<z)]; yrs=(x.index[-1]-x.index[0]).days/365.25
    k=((x.index-x.index[0]).days//91); B=x.groupby(k).sum()
    full=B.iloc[:-1] if len(B)>3 else B
    m=100*x.sum()/yrs; se=100*full.std(ddof=1)/np.sqrt(len(full))*(365.25/91)
    return round(m,2),round(se,2)
def dd(x):
    c=np.cumprod(1+x.values); return round(100*(1-c/np.maximum.accumulate(np.r_[1,c])[1:]).max(),2)
def summ(r,a='2017-12-18'):
    o={'all':stat(r.ex,a),'2022+':stat(r.ex,'2022-01-01'),'2023+':stat(r.ex,'2023-01-01'),'fall_total':dd(r.tot),'fall_extra':dd(r.ex),'held':round(r.held.mean(),2),'switches':int(np.abs(np.diff(r.held)).sum())}
    return o
