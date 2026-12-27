"""Cycle 4: the binding limit is cash that waits, not runaways. Rank bids by expected net profit per waiting dollar and place them until the cash is used.
First-second volume, half of it; the rest of the bid is withdrawn after the first order. Settings chosen on July to December 2024, read on January to June 2025."""
import pandas as pd,numpy as np,json
import eng
T=pd.read_parquet(eng.MY+'cyc3_test.parquet',columns='g h bid fill vs v1 vh pnl fee smv close event cat series t0 pre px r60 p_net_gb p_net_lin p_win_gb p_haz p_usd_gb'.split()).reset_index(drop=True)
T['event']=T.event.astype(str);rng=np.random.default_rng(3);cost=T.bid.values/100
S={'equal order (random)':rng.random(len(T)),'predicted win less bid':(T.p_win_gb-T.bid).values,'predicted net cents':T.p_net_gb.values,'net cents per dollar':(T.p_net_gb/T.bid).values,'chance of a fill':T.p_haz.values,'chance x net':(T.p_haz*T.p_net_gb.clip(0)).values,'chance x net per dollar':(T.p_haz*T.p_net_gb.clip(0)/T.bid).values}
per=np.where(T.h<1735689600,'B','C')
def alloc(score,C,K,risk=.02,abstain=None):
    want=np.minimum(K,risk*C/cost)
    if abstain is not None: want=np.where(abstain,0,want)
    o=np.lexsort((-score,T.h.values));w=want[o]*cost[o];h=T.h.values[o];cs=np.cumsum(w);st=np.r_[True,h[1:]!=h[:-1]];base=np.maximum.accumulate(np.where(st,cs-w,0));before=cs-w-base
    q=np.clip((C-before)/np.maximum(w,1e-9),0,1)*want[o];a=np.empty(len(T));a[o]=q;return a
def book(a,col='vs',mask=None):
    F=T.fill.values==1;s=np.where(F,np.minimum(a,.5*T[col].values),0);s=np.nan_to_num(s);r=T[F].copy();r['s']=s[F];r['usd']=r.s*r.pnl/100;r['per']=per[F];return r
def stat(r,p):
    r=r[(r.per==p)&(r.s>0)];d=r.usd.groupby(r.close.dt.normalize()).sum();yrs=.5;x=r.groupby('event').usd.sum();se=np.sqrt((x**2).sum()+0);wk=r.usd.groupby(r.close.dt.to_period('W')).sum();c=d.cumsum();return dict(fills=len(r),usd_year=round(d.sum()/yrs),se_year=round(se/yrs),less5=round((d.sum()-d.nlargest(5).sum())/yrs),worst_day=round(d.min()),worst_week=round(wk.min()),fall=round((c-np.maximum(c.cummax(),0)).min()))
R=[]
for C in(2000,5000,10000,25000,100000):
    for nm,sc in S.items():
        for K in(100,300,1000,3000):
            a=alloc(sc,C,K);r=book(a);used=np.bincount(((T.h-T.h.min())//3600).astype(int),a*cost)
            for p in 'BC':
                hh=per==p;R.append(dict(cash=C,rank=nm,cap=K,per=p,used=round((a[hh]*cost[hh]).sum()/T.h[hh].nunique())|0)|stat(r,p))
R=pd.DataFrame(R);R.to_csv('out/cyc4.csv',index=False)
for C in(2000,10000,25000,100000):
    x=R[R.cash==C];best=x[x.per=='B'].sort_values('usd_year',ascending=False).drop_duplicates('rank')[['rank','cap']].merge(x[x.per=='C'],on=['rank','cap']).merge(x[x.per=='B'][['rank','cap','usd_year']].rename(columns={'usd_year':'usd_2024H2'}),on=['rank','cap']);print(C);print(best.drop(columns=['cash','per']).to_string(index=False))
