"""D: planted data faults in the prices MINT's rules read; true prices for the profit. Damage in points of the account 90 days later."""
from lib import *
M=real("actual"); c0=mint(M); base=account(M,c0); O={}; p=M.p6.copy(); n4=len(p); rng=np.random.default_rng(3)
lo=int(np.flatnonzero(M.days>="2016-01-01")[0]); hi=M.n-100; dates=rng.integers(lo,hi,400); hrs=rng.integers(0,4,400)
bd=M.days.get_indexer([pd.Timestamp("2015-10-01")])[0]; eb=np.cumprod(1+base.values)
def dmg(p6=None,pg=None,dec=None,k=None):
    m=NS(**vars(M)); 
    if p6 is not None: m.p6=p6
    if pg is not None: m.pg=pg
    if dec is not None: m.dec=dec
    if pg is not None or dec is not None: m.name="real"
    w=dict(wb=btc_hold(m) if p6 is not None else c0["wb"],wg=gold_hold(m) if (pg is not None or dec is not None) else c0["wg"]); r=account(M,w).values; e=np.cumprod(1+r); j0=max(k-bd-1,0); j=min(k-bd+90,len(e)-1); chk=np.allclose(r[:max(k-bd-2,0)],base.values[:max(k-bd-2,0)]); assert chk; return 100*((e[j]/e[j0])/(eb[j]/eb[j0])-1), float(np.abs(w["wb"]-c0["wb"])[4*k:4*k+360].mean()+np.abs(w["wg"]-c0["wg"])[k:k+90].mean())
def summ(x): x=np.array(x); a=np.abs(x[:,0]); return dict(mean_abs=a.mean(),mean=x[:,0].mean(),worst_twentieth=np.sort(a)[-max(1,len(a)//20):].mean(),worst=x[:,0].min(),changed=float((a>1e-6).mean()),size_gap=x[:,1].mean())
def hot(keep):
    """btc: fault as function(q copy, mark i) -> marks touched. keep=False: the bad marks are put right after the event for everything decided later"""
    pass
def run(f,L,keep=True):
    R=[]
    for d_,h in zip(dates,hrs):
        i=4*d_+h; q=p.copy(); f(q,i)
        if not keep:   # decide the marks inside the event from the bad feed, everything after from the repaired one
            m=NS(**vars(M)); m.p6=q; wa=btc_hold(m); w=c0["wb"].copy(); w[i:i+L]=wa[i:i+L]; w=dict(wb=w,wg=c0["wg"]); r=account(M,w).values; e=np.cumprod(1+r); j0=max(d_-bd-1,0); j=min(d_-bd+90,len(e)-1); R.append((100*((e[j]/e[j0])/(eb[j]/eb[j0])-1),0.)); continue
        R.append(dmg(p6=q,k=d_))
    return summ(R)
def frozen(L):
    def f(q,i): q[i:i+L]=q[i-1]
    return f
def false(x):
    def f(q,i): q[i]*=x
    return f
def late(L,lag):
    def f(q,i): z=p[i-lag:i-lag+L].copy(); q[i:i+len(z)]=z
    return f
def venue(L,x):
    def f(q,i): q[i:i+L]*=1+x
    return f
J={"frozen 6 h":(frozen(1),1),"frozen 24 h":(frozen(4),4),"frozen 72 h":(frozen(12),12),**{f"false print x{x}":(false(x),1) for x in (.1,.5,.9,1.1,2,10)},"clock 6 h late, 30 days":(late(120,1),120),"clock 24 h late, 30 days":(late(120,4),120),**{f"venue {100*x:+g}% for {n}":(venue(L,x),L) for x in (-.1,-.03,.03,.1) for L,n in ((4,"24 h"),(28,"7 days"))}}
if __name__=="__main__":
    for k,(f,L) in J.items(): O[k]=dict(kept_in_memory=run(f,L),repaired_after=run(f,L,False)); print(k,clean(O[k]["kept_in_memory"]),"| repaired:",round(O[k]["repaired_after"]["mean_abs"],3),round(O[k]["repaired_after"]["worst"],2),flush=True)
    ses=np.flatnonzero(M.dec); ses=ses[(ses>lo)&(ses<hi)]; gd=rng.choice(ses,400)
    def gold(f): R=[]; [R.append(f(k)) for k in gd]; return summ(R)
    def g_missing(L):
        def f(k): s=M.dec.copy(); j=np.flatnonzero(M.dec); j=j[j>=k][:L]; s[j]=False; pg=M.pg.copy(); b=j[-1]+1; pg[k:b]=M.pg[k-1]; return dmg(pg=pg,dec=s,k=k)
        return f
    def g_frozen(L):
        def f(k): pg=M.pg.copy(); j=np.flatnonzero(M.dec); j=j[j>=k]; pg[k:j[L]]=M.pg[k-1]; return dmg(pg=pg,k=k)
        return f
    def g_false(x):
        def f(k): pg=M.pg.copy(); j=np.flatnonzero(M.dec); j=j[j>k][0]; pg[k:j]*=x; return dmg(pg=pg,k=k)
        return f
    for nm,f in {"gold 1 session missing":g_missing(1),"gold 5 sessions missing":g_missing(5),"gold frozen 1 session":g_frozen(1),"gold frozen 5":g_frozen(5),"gold false x.9":g_false(.9),"gold false x1.1":g_false(1.1),"gold false x10":g_false(10.),"gold false x.1":g_false(.1)}.items(): O[nm]=gold(f); print(nm,clean(O[nm]),flush=True)
    save("d_damage",O)
