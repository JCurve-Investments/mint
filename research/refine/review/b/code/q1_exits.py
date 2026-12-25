"""Q1: two exits written from scratch. (a) worlds; (b) the full rule with brake and re-entry on old and new markets."""
from lib import *
import pickle
@njit(cache=True)
def rule(r,coin,ex,re,fix,brake,cost,fund,warm=200):
    """MINT's rule on daily returns r (above cash). ex 0 none, 1 trailing stop 2 x 10-day move, 2 new 20-day low. re 0: wait for the next signal; 1: back in at a new 20-day high while the signal holds. Returns profit, holding."""
    T=len(r); p=np.empty(T); q=1.
    for t in range(T): q*=1+r[t]; p[t]=q
    l=.5**(1/20); v=np.nan; o=np.zeros(T); W=np.zeros(T+2); lag=0 if coin else 1; ppy=365. if coin else 252.; tg=(.4 if coin else .12)/ppy**.5
    c=np.zeros(T+1); 
    for t in range(T): c[t+1]=c[t]+p[t]
    h=0.; eq=pk=1.; out=False; inn=False; mx=0.; ev=0.
    for t in range(T):
        x=r[t]*r[t]; v=x if v!=v else l*v+(1-l)*x; s=max(v**.5,1e-6); eq*=1+W[t]*r[t]; pk=max(pk,eq); o[t]+=W[t]*(r[t]-fund)
        if t<warm or t+1+lag>=T: 
            if t+1+lag<T: W[t+1+lag]=0.
            continue
        on=p[t]>p[t-30] if coin else (c[t+1]-c[t-34])/35>(c[t+1]-c[t-139])/140
        if not on: out=False; inn=False
        elif not inn and not out: inn=True; mx=p[t]; ev=s
        if on and ex>0:
            if inn:
                mx=max(mx,p[t]); go=(p[t]<mx*(1-2*ev*10**.5)) if ex==1 else (p[t]<=p[t-20:t].min())
                if go: inn=False; out=True
            elif out and re==1 and p[t]>=p[t-20:t].max(): out=False; inn=True; mx=p[t]; ev=s
        w=0.
        if on and inn: w=min(min(tg/s,1.)*(.5 if brake and eq<.85*pk else 1.),.85)
        if abs(w-h)>.2 or (w==0 and h>0) or (fix and h==0 and w>0): o[t+1+lag]-=abs(w-h)*cost; h=w
        W[t+1+lag]=h
    return o,W[:T]
@njit(cache=True)
def rates(r,coin,ex,fund):
    """per trade, fixed size at entry: saved and lost by the exit against the signal's own end; second pair in units held at entry-day volatility"""
    T=len(r); p=np.empty(T); q=1.
    for t in range(T): q*=1+r[t]; p[t]=q
    o1,W=rule(r,coin,0,0,True,False,0.,0.); o2,X=rule(r,coin,ex,0,True,False,0.,0.); l=.5**(1/20); v=0.; sv=ls=base=0.; days=cut=0; ev=1.; d=0.
    for t in range(T):
        if W[t]>0:
            if W[t-1]==0: ev=max(v**.5,1e-6); d=0.; days=days
            g=(r[t]-fund)/ev; base+=g; days+=1
            if X[t]==0: d+=g; cut+=1
            if t==T-1 or W[t+1]==0:
                if d>0: ls+=d
                else: sv-=d
        v=r[t]**2 if t==0 else l*v+(1-l)*r[t]**2
    return np.array([sv,ls,base,days,cut])
def sharpe(x,ppy): x=np.asarray(x); s=x.std(); return float(x.mean()/s*ppy**.5) if s>1e-9 else 0.
def boot2(D,B=2000,L=91,seed=2):
    """D: list of (Series of daily difference in risk units, group). Average Sharpe difference, coins and others half and half; calendar blocks over all markets together"""
    cal=pd.date_range('1985-01-01','2025-06-30'); S={}
    for g,ppy in(('coin',365),('other',252)):
        a=np.zeros(len(cal)); k=0
        for d,h in D:
            if h==g: a[cal.get_indexer(d.index)]+=d.values*ppy**.5/len(d); k+=1
        if k: S[g]=a/k
    G=np.random.default_rng(seed); o={}; Z={}
    n=len(cal); st=np.random.default_rng(seed).integers(0,n-L,(B,n//L))
    for g,a in S.items():
        f=np.flatnonzero(a)[0]; m=n-f; st=G.integers(f,n-L+1,(B,m//L)); C=np.r_[0,np.cumsum(a)]; o[g]=[float(a.sum()),float((C[st+L]-C[st]).sum(1).std())]
    if len(S)==2:
        f=np.flatnonzero(S['coin'])[0]; k=(n-f)//L; b=[S[g][f:f+k*L].reshape(k,L).sum(1) for g in('coin','other')]; cv=float(((b[0]-b[0].mean())*(b[1]-b[1].mean())).sum()); d=.5*(o['coin'][0]+o['other'][0]); e=(.25*o['coin'][1]**2+.25*o['other'][1]**2+.5*cv)**.5; o['both']=[d,e]
    from math import erf
    return {g:[a,b,.5*(1-erf(a/max(b,1e-12)/2**.5))] for g,(a,b) in o.items()}
def markets(): return pickle.load(open('/tmp/e8/raw/refine_review_b/markets.pkl','rb'))
def worlds(kind,n=300,T=365*20,seed=1):
    g=np.random.default_rng(seed); R=np.zeros((T,n)); lv=np.zeros(n); pv=.5**(1/60); sv=.45; s0=.6/365**.5; h=np.zeros(n)
    for t in range(T):
        e=g.standard_t(4,n)/2**.5; m=0.
        if kind=='constant drift': m=.9*.6/365
        if kind=='drift only when calm': m=np.where(h<0,1.8,-.4)*.6/365
        R[t]=np.clip(m+s0*np.exp(h-sv*sv)*e,-.9,2)
        z=g.standard_normal(n); 
        if kind=='swing rises after losses': z=(-.7*np.clip(e,-3,3)+(1-.49)**.5*z)
        h=pv*h+sv*(1-pv*pv)**.5*z
    return R
if __name__=='__main__':
    O={'worlds':{},'markets':{}}; EX={1:'trailing stop, 2 x 10-day move',2:'new 20-day low'}
    for k in('no drift, swing clustered','swing rises after losses','constant drift','drift only when calm'):
        R=worlds(k); F=0.
        for ex in(1,2):
            Q=np.array([rates(R[:,i],True,ex,F) for i in range(R.shape[1])]); s=Q.sum(0); g=np.random.default_rng(1).integers(0,len(Q),(1000,len(Q))); rb=Q[g].sum(1); o=dict(rate=s[1]/s[0],se=float((rb[:,1]/rb[:,0]).std()),breakeven=1+s[2]/s[3]*s[4]/s[0])
            for br in(False,True):
                for re in(0,1):
                    A=[rule(R[:,i],True,0,0,True,br,.0015,F)[0][250:] for i in range(200)]; B=[rule(R[:,i],True,ex,re,True,br,.0015,F)[0][250:] for i in range(200)]; d=np.array([sharpe(b,365)-sharpe(a,365) for a,b in zip(A,B)]); f=lambda X:np.median([mdd(x/x.std()*.1/365**.5+0) for x in X]); o[f'Sharpe gain, brake {int(br)}, re-entry {re}']=[float(d.mean()),float(d.std()/len(d)**.5)]; o[f'fall at equal risk, brake {int(br)}, re-entry {re}']=[100*float(f(B)),100*float(f(A))]
            O['worlds'][f'{k} | {EX[ex]}']=o; print(k,EX[ex],clean(o),flush=True)
    M=markets(); SETS={'old':M['old'],'new':{**M['unused'],**{'f:'+k:x for k,x in M['fresh'].items()}}}; P=[]
    for nm,MK in SETS.items():
        for ex in(1,2):
            Z={'coin':np.zeros(5),'other':np.zeros(5)}
            for s,g,_ in MK.values(): Z[g]+=rates(s.values.astype(float),g=='coin',ex,.03/365 if g=='coin' else 0.)
            o={g:dict(rate=z[1]/z[0],breakeven=1+z[2]/z[3]*z[4]/z[0]) for g,z in Z.items()}
            for re in(0,1):
                D_=[]; FL=[]
                for s,g,_ in MK.values():
                    r=s.values.astype(float); c=g=='coin'; a=rule(r,c,0,0,True,True,.0015 if c else .0005,.03/365 if c else 0.)[0][250:]; b=rule(r,c,ex,re,True,True,.0015 if c else .0005,.03/365 if c else 0.)[0][250:]
                    if a.std()<1e-9 or b.std()<1e-9: continue
                    D_.append((pd.Series(b/b.std()-a/a.std(),s.index[250:]),g)); q=.1/(365 if c else 252)**.5; FL.append((mdd(b/b.std()*q),mdd(a/a.std()*q)))
                o[f're-entry {re}']=boot2(D_)|dict(fall_equal_risk=(100*np.mean(FL,0)).tolist()); P.append((o[f're-entry {re}']['both'][2],f'{nm} {EX[ex]} {re}'))
            O['markets'][f'{nm} | {EX[ex]}']=o; print(nm,EX[ex],clean(o),flush=True)
    # Bitcoin's own trades, description
    px=D.real().p6[:-1:4]; r=np.r_[0,px[1:]/px[:-1]-1]
    for ex in(1,2):
        z=rates(r,True,ex,.03/365); a=rule(r,True,0,0,True,True,.0012,.03/365)[0][250:]; O['markets'][f'Bitcoin (used) | {EX[ex]}']=dict(rate=z[1]/z[0],breakeven=1+z[2]/z[3]*z[4]/z[0],sharpe_base=sharpe(a,365),**{f'sharpe re-entry {re}':sharpe(rule(r,True,ex,re,True,True,.0012,.03/365)[0][250:],365) for re in(0,1)}); print('BTC',clean(O['markets'][f'Bitcoin (used) | {EX[ex]}']))
    save('q1_exits',O)
