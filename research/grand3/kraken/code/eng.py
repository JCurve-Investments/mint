"""One engine for both venues, rules of PLAN.md. A Tape gives last prices by minute, first fill and sale; Kraken from single trades, Binance from minute bars."""
import json,calendar,os,numpy as np,pandas as pd
D='/home/user/w/data/r3/kraken/';W='/home/user/w/run/r3/rev_crash/work/';F2='/home/user/w/data/r2/forced2/';BB='/home/user/w/data/r3/crash/bars/';H=240
# name: legs of (depth, share of the fall regained, weight of an order, money limit)
FORMS=dict(base=[(.08,.5,.001,.10)],C=[(.08,1.,.005,.05),(.16,1.,.005,.05)],R1=[(.08,.5,.01,.10)],R1f=[(.08,1.,.01,.10)])
def carry(c):
    ix=np.where(np.isfinite(c),np.arange(c.shape[1]),-1);ix=np.maximum.accumulate(ix,1);age=np.where(ix>=0,np.arange(c.shape[1])-ix,10**6);return np.where(ix>=0,np.take_along_axis(c,np.maximum(ix,0),1),np.nan),age
class Tape:
    def finish(s,C):
        s.V=np.isfinite(C);s.L,s.age=carry(C);r=np.zeros_like(s.L);r[:,1:]=np.log(s.L[:,1:]/s.L[:,:-1]);s.sq=np.cumsum(np.nan_to_num(r)**2,1);s.n,s.T=C.shape
    def quote(s,t):
        """as known one full minute before t: reference, reference / last price, movement, usable"""
        j=((t-1)//5)*5-1;ref=s.L[:,j];return ref,ref/s.L[:,t-2],np.sqrt((s.sq[:,t-2]-s.sq[:,t-62])/60)+1e-5,(s.age[:,j]<=15)&(s.age[:,t-2]<=14)
class Bars(Tape):
    thr=.001;extra=0.
    def __init__(s,Z,b0): s.Z=Z;s.b0=b0;s.dead=np.zeros(Z.shape[1],bool);s.finish(Z[:,:,3].astype('f8'))
    def fill(s,i,t,P,new):
        o,l=s.Z[i,t,0],s.Z[i,t,2]
        if not np.isfinite(l) or not l<P*(1-s.thr): return None
        tk=new and o<P;return t*60.,float(o) if tk else P,tk,(np.inf,)
    def sell(s,i,t):
        if np.isfinite(s.Z[i,t,0]): return t*60.,float(s.Z[i,t,0]),float(s.Z[i,t,4])
        k=np.flatnonzero(np.isfinite(s.Z[i,t:,0]));
        return ((t+k[0])*60.,float(s.Z[i,t+k[0],0]),0.) if len(k) else (t*60.,float(s.L[i,-1]),0.)
class Trades(Tape):
    """x: list of (t seconds from b0, p, q, seller is taker) by coin"""
    def __init__(s,x,T,b0,btc,usedead=True,have=None,other=None):
        """have: coin x minute, Kraken's trades were fetched. other: the same coins on Binance (Bars, same minutes), for the movement and for the place of pairs not fetched"""
        s.x=x;s.b0=b0;s.have=have;s.o=other;C=np.full((len(x),T),np.nan)
        for i,(t,p,q,a) in enumerate(x):
            m=(t//60).astype(int);last=np.r_[m[1:]!=m[:-1],True] if len(m) else m.astype(bool);C[i,m[last]]=p[last]
        s.finish(C);v=np.zeros(T,bool)
        if btc is not None: v[np.unique((btc//60).astype(int))]=1
        s.novol=~v;s.dead=np.r_[False,~v[:-1]] if usedead else np.zeros(T,bool)
    def quote(s,t):
        ref,rq,sd,ok=Tape.quote(s,t)
        if s.o is None: return ref,rq,sd,ok
        r2,q2,sd,ok2=s.o.quote(t);sd=np.where(ok2,sd,np.nan);sd=np.where(ok2,sd,np.nanmedian(sd) if ok2.any() else .002);h=s.have[:,t];return np.where(h,ref,np.nan),np.where(h,rq,q2),sd,np.where(h,ok,ok2)
    def fill(s,i,t,P,new):
        T,p,q,a=s.x[i];b=np.searchsorted(T,(t+1)*60.);j=np.searchsorted(T,t*60.+(2. if new else 0.))
        if j>=b: return None
        end=t+1
        while (end-1)%5: end+=1
        e=np.searchsorted(T,end*60.)
        if new and j>0 and p[j-1]<P and p[j]<P: k=j;pr=p[j];tk=True
        else:
            z=np.flatnonzero(p[j:b]<P)
            if not len(z): return None
            k=j+z[0];pr=P;tk=False
        w=p[k:e]<P;return float(T[k]),float(pr),tk,(float((p[k:e]*q[k:e])[w].sum()),)
    def sell(s,i,t):
        T,p,q,a=s.x[i];j=np.searchsorted(T,t*60.+1);e=np.searchsorted(T,t*60.+600);z=np.flatnonzero(a[j:e])
        k=j+z[0] if len(z) else e
        if k>=len(T): return (t*60.,float(p[-1]),-1.)
        u=np.searchsorted(T,T[k]+60);v=a[k:u];return float(T[k]),float(p[k]),float((p[k:u]*q[k:u])[v].sum())
def run(tp,gate,down,forms=FORMS,shift=None):
    """gate, by minute t: order may stand. down: coin x minute, down over 40% in 24 hours as known at t. returns list of fills"""
    out=[]
    for f,legs in forms.items():
        for lg,(dep,reg,w,cap) in enumerate(legs):
            held={};st=np.full(tp.n,np.nan);refs=np.full(tp.n,np.nan);rk=np.zeros(tp.n,int);g=np.flatnonzero(gate)
            if not len(g): continue
            t=int(g[0])
            while t<tp.T-1:
                if not held and not gate[t] and not np.isfinite(st).any():
                    k=np.searchsorted(g,t)
                    if k>=len(g): break
                    t=int(g[k])
                for i in list(held):
                    r=held[i]
                    if r['free'] is not None:
                        if t>=r['free']: del held[i]
                    elif r['sig'] or t-r['m']-1>=H:
                        ts,px,ex=tp.sell(i,t)
                        if shift is not None: px*=1+shift
                        r.update(tx=ts,px=px,exusd=ex,free=int(ts//60)+1);
                new=np.zeros(tp.n,bool)
                if not tp.dead[t]:
                    P=np.full(tp.n,np.nan)
                    if gate[t] and t>65:
                        slots=int(np.floor((cap-w*len(held))/w+1e-6));ref,rq,sd,ok=tp.quote(t);ok=ok&~down[:,t]
                        for i in held: ok[i]=False
                        N=np.where(ok,(rq*(1-dep)-1)/sd,np.nan);z=np.flatnonzero(ok&np.isfinite(N));R=(N[z][:,None]<=N[z][None]).sum(1);keep=z[R<=slots];P[keep]=ref[keep]*(1-dep);rk[z]=R;refs=np.where(np.isfinite(P),ref,refs)
                    new=np.isfinite(P)&~(P==st);st=P
                for i in np.flatnonzero(np.isfinite(st)):
                    if not tp.V[i,t]: continue
                    y=tp.fill(i,t,st[i],new[i])
                    if y is None: continue
                    r=dict(form=f,leg=lg,i=int(i),m=t,te=y[0],e=y[1],P=float(st[i]),ref=float(refs[i]),taker=bool(y[2]),below=y[3][0],rank=int(rk[i]),w=w,depth=dep,sig=False,free=None,goal=y[1]+reg*(refs[i]-y[1]),low=0.,tx=np.nan,px=np.nan,exusd=np.nan,standing=bool(tp.dead[t]),path=[]);held[i]=r;out.append(r);st[i]=np.nan
                for i,r in held.items():
                    if r['free'] is None: r['path'].append(round(float(tp.L[i,t]/r['e']-1),5))
                    if tp.V[i,t] and r['free'] is None:
                        c=tp.L[i,t];r['low']=min(r['low'],c/r['e']-1)
                        if t>r['m'] and c>=r['goal']: r['sig']=True
                t+=1
            for r in held.values():
                if r['free'] is None: r['px']=float(tp.L[r['i'],-1]);r['tx']=(tp.T-1)*60.;r['cut']=True
    return out
# ---- Binance side
def bin_name(ws,when):
    c=ws.split('/')[0];c={'XBT':'BTC','XDG':'DOGE'}.get(c,c)
    if c=='LUNA' and when>='2022-05-28': c='LUNC'
    if c=='LUNA2': c='LUNA'
    return c+'USDT'
def month0(m): y,q=map(int,m.split('-'));return calendar.timegm((y,q,1,0,0,0))//60,calendar.monthrange(y,q)[1]*1440
def bin_month(m,names,pre=2880,post=1440):
    """minute bars o h l c dollars of the names, from 2 days before the month to 1 after"""
    t0,T=month0(m);Z=np.full((len(names),pre+T+post,5),np.nan,'f4');src=['']*len(names)
    for d in(0,-1,1):
        q=str(pd.Period(m)+d)
        if q>'2025-06': continue
        if os.path.exists(F2+f'b_{q}.npy'):
            S=json.load(open(F2+f'b_{q}.json'))['syms'];X=np.load(F2+f'b_{q}.npy',mmap_mode='r');a=month0(q)[0]-t0+pre;lo=max(a,0);hi=min(a+X.shape[1],Z.shape[1])
            for i,s in enumerate(names):
                if s in S: Z[i,lo:hi]=X[S.index(s),lo-a:hi-a,:5];src[i]=src[i] or 'b'
        if os.path.exists(BB+f'c_{q}.npz'):
            z=np.load(BB+f'c_{q}.npz');S=z['syms'].tolist();ix=[i for i,s in enumerate(names) if s in S and not src[i]=='b'];A=z['A'] if ix else None
            for i in ix:
                for k,dd in enumerate(z['days']):
                    a=int(dd)*1440-t0+pre
                    if 0<=a<Z.shape[1]:
                        u=A[S.index(names[i]),k*1440:k*1440+1440,:5];y=Z[i,a:a+1440];Z[i,a:a+1440]=np.where(np.isfinite(y),y,u)
                src[i]=src[i] or 'c'
    return Z,t0-pre,src
def downscreen(Z):
    L,_=carry(Z[:,:,3].astype('f8'));d=np.zeros(L.shape,bool);d[:,1442:]=L[:,1440:-2]/L[:,:-1442]-1<-.4;return d
def gate_month(m):
    b=np.load(W+f'br_b_{m}.npy');g=np.r_[False,False,b[:-2]>=.25];T=month0(m)[1];g[:2880]=0;g[2880+T:]=0;return g
