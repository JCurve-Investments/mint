"""Gated orders, account book with caps, controls. Weights are shares of the account."""
from eng import *
def gate(d,i,p,F,M,g,s=1):
    """boolean per minute t from data to t-1"""
    T=len(p['c']);sh=lambda x:np.r_[np.nan,x[:-1]]
    br=sh(M['dn' if s>0 else 'up']);c60=s*sh(F['c60']);c1d=s*sh(F['c1440']);G=np.ones(T,bool)
    for q in g:
        k,v=q
        G&= dict(br=br>=v,c60=c60<=v,down=c1d<=v,dead=c1d>=v,b60=s*sh(F['b60'])<=v)[k]
    return G
def gated(lv,G): return (np.where(G,lv[0],np.nan),lv[1]|np.r_[True,~G[:-1]],lv[2])
def book(r,n,w=.005,cap=.10,start=None,end=None,daily=True):
    """first come first served within the total cap; returns kept table with day results (booked at exit day)"""
    r=r.assign(n=np.asarray(n)).sort_values(['ts','sym']);import heapq
    op=[];tot=0;keep=[]
    for ts,tx in zip(r.ts.values,r.tx.values):
        while op and op[0][0]<=ts: tot-=heapq.heappop(op)[1]
        ok=tot+w<=cap+1e-12;keep.append(ok)
        if ok: heapq.heappush(op,(tx,w));tot+=w
    k=r[np.array(keep)];s=(k.n*w).groupby(pd.to_datetime(k.tx,unit='ms').dt.floor('D')).sum()
    if start: s=s.reindex(pd.date_range(start,end),fill_value=0.)
    return k,s
def stat(s,k=None):
    yr=len(s)/365.25;ev=s[s!=0];c=(1+s).cumprod();m=s.groupby(s.index.to_period('M')).sum()
    return dict(pts=100*s.sum()/yr,sharpe=s.mean()/s.std()*365.25**.5,t_day=s.mean()/s.std()*len(s)**.5,t_month=m.mean()/m.std()*len(m)**.5,dd=100*(1-c/c.cummax()).max(),worst=100*s.min(),best5=100*s.nlargest(5).sum()/yr,no5=100*(s.sum()-s.nlargest(5).sum())/yr,days=len(ev),idle_m=int((m==0).sum()),fills=None if k is None else len(k),fillavg=None if k is None else 100*k.n.mean())
