"""Second engine: real holding. Coins fixed from entry/roll to the next roll (contract hedges coin for coin), cash account
carries the futures loss, T-bill interest only on the cash that is really there, resizing to w at each roll is charged.
margin: if cash/short value < need at a close, coins are sold (and shorts bought back) to restore w; charged cost on the amount."""
from engine import *
def real(p,held,w=.7,cost=.0015,roll=.0005,fee=.0025,need=None,free=False,unhedged=False,refill_lag=0):
    n=len(p); F,S,dte,rf=(p[c].values for c in ['F','S','dte','rf'])
    days=np.diff(p.index.values).astype('timedelta64[D]').astype(int)
    E=1.; q=0.; tot=np.zeros(n); minr=9.; calls=0; bust=0; sold=0.; ratio=np.full(n,np.nan); pend=0
    for t in range(n):
        E0=E
        if t>0:
            a=t-1; d=days[a]
            if q>0:
                if dte[a]==0: # gap between expiry and the next close
                    pn=q*(S[t]-S[a]) if unhedged else 0.
                    if not unhedged: q=q*S[a]/S[t]           # same money, no price for the pair
                elif dte[t]==0: pn=q*(F[a]-S[a])
                else: pn=q*((S[t]-S[a])-(F[t]-F[a]))
                cash=E-qv
                E+=pn+cash*rf[a]*d/365-(0 if free else qv*fee*d/365)   # negative cash pays the bill rate
            else: E+=E*rf[a]*d/365
        h=held[t] if t<n-1 else (1 if q>0 else 0)
        c=0.
        if h and q==0: q=w*E/S[t]; c=cost*w*E
        elif not h and q>0: c=cost*q*S[t]; q=0.
        elif h and dte[t]==0:
            c=roll*w*E+cost*abs(w*E-q*S[t]); q=w*E/S[t]
        elif h:
            r=(E-q*S[t])/(q*S[t]); ratio[t]=r; minr=min(minr,r)
            if r<=0: bust+=1
            if need is not None and r<need:
                pend+=1
                if pend>refill_lag:
                    calls+=1; x=q*S[t]-w*E; c=cost*x; sold+=x/E; q=w*E/S[t]; pend=0
        if not free: E-=c
        qv=q*S[t]
        tot[t]=E/E0-1
    r=pd.DataFrame({'tot':tot},index=p.index); r['ex']=r.tot-np.r_[0,rf[:-1]*days/365]; r['held']=held; r['ratio']=ratio
    r.attrs=dict(calls=calls,below0=bust,minratio=round(minr,3),sold_pct_of_account=round(100*sold))
    return r
def heldof(p,st,lag=1): return st.shift(lag).fillna(0).values.astype(int)
def theirs(p,held,w=.7,cost=.0015,roll=.0005,fee=.0025,free=False):
    """their arithmetic, my data: basis ratio differences"""
    n=len(p); b,dte,rf=(p[c].values for c in ['b','dte','rf']); days=np.diff(p.index.values).astype('timedelta64[D]').astype(int); ex=np.zeros(n)
    for t in range(1,n):
        a=t-1
        if held[a]:
            g=0. if dte[a]==0 else (b[a]-roll if dte[t]==0 else b[a]-b[t]); ex[t]=w*(g-(fee+rf[a])*days[a]/365)
        if held[t]!=held[a]: ex[t]-=w*cost
    r=pd.DataFrame({'ex':ex},index=p.index); r['tot']=ex+np.r_[0,rf[:-1]*days/365]; r['held']=held; return r
