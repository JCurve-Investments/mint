"""Account simulation: fills in time order, stake limits, cash limit, profit booked on the closing day."""
import heapq,math,numpy as np,pandas as pd
def run(f,A0,ev=.01,dc=.05,fee='maker',shrink=1.,compound=True,feemult=1.):
    """f: ts, close, event, cat, stake (cents), g (cents before fee), size, c (price paid or received, cents)"""
    f=f.sort_values('ts'); eq=A0;tied=0.;Q=[];E={};C={};pl={};n=0;used=0.;tiedsum=0.;last=None;bets=set();stk=0.
    mk=pd.Timestamp('2025-04-01',tz='UTC').value; ts=f.ts.dt.as_unit('ns').astype('int64').values; cl=f.close.dt.as_unit('ns').astype('int64').values
    for t,x,e,c,s,g,sz,p in zip(ts,cl,f.event.astype(str).values,f.cat.astype(str).values,f.stake.values/100,f.g.values/100,f['size'].values,f.c.values/100):
        while Q and Q[0][0]<=t:
            u,k,a,b=heapq.heappop(Q); tied-=a; eq+=b if compound else 0; d=u//86400_000_000_000; pl[d]=pl.get(d,0)+b
        if last is not None: tiedsum+=tied*(t-last)
        last=t; B=eq if compound else A0; d=(x//86400_000_000_000,c)
        room=min(ev*B-E.get(e,0),dc*B-C.get(d,0),B-tied); k=int(min(sz,room/s))
        if k<1: continue
        ff=(0 if fee=='maker' and t<mk else (1.75 if fee[:5]=='maker' else 7))*feemult*p*(1-p)*k/100
        if fee=='maker!': ff=1.75*feemult*p*(1-p)*k/100
        ff=math.ceil(ff*100-1e-9)/100; a=k*s; E[e]=E.get(e,0)+a;C[d]=C.get(d,0)+a;tied+=a;n+=1;stk+=a;bets.add(e)
        heapq.heappush(Q,(x,n,a,k*g-ff))
    while Q:
        u,k,a,b=heapq.heappop(Q); eq+=b if compound else 0; d=u//86400_000_000_000; pl[d]=pl.get(d,0)+b
    s=pd.Series(pl).sort_index(); s.index=pd.to_datetime(s.index,unit='D'); return s,dict(fills=n,events=len(bets),staked=stk,avg_tied=tiedsum/max(1,(last-ts[0])) if len(ts) else 0)
def summary(s,A0,start,end,info,compound=True):
    s=s.reindex(pd.date_range(start,end),fill_value=0.); e=A0+s.cumsum(); r=s/e.shift(1).fillna(A0); y=len(s)/365.25
    dd=(e/np.maximum.accumulate(np.r_[A0,e.values])[1:]-1).min(); sd=r.std()*365**.5; tr=e.iloc[-1]/A0
    b=s.sort_values(ascending=False)
    return dict(yearly=(tr**(1/y)-1)*100 if tr>0 else -100,swing=sd*100,sharpe=r.mean()*365/sd if sd else 0,worst_fall=dd*100,profit=s.sum(),without_best5=b.iloc[5:].sum(),worst_day=r.min()*100,t_day=r.mean()/(r.std()/len(r)**.5) if sd else 0,**info)
