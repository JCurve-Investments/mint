# aligned world: same skeleton as sim.py, files' bill convention, own storm law and random-length blocks kept
import numpy as np,pandas as pd
from numba import njit,prange
import numba;numba.set_num_threads(3)
from sim import load,bonds,ev
TB=.04
@njit(parallel=True)
def gen(rb,rg,rh,bm,N,seed,L,mub,mug,eb,eg,sbd,sgd,mud,sdd,rs,ms,r8,lo,hi,rew,bear,joint,jd,jrec,mark,mubear,ex,lk,drop,bdb,bdg,ff):
    T=3650;n=len(rb);K=4+len(ex);X=np.zeros((N,T,K),np.float32);mb=rb.mean();mg=rg.mean();mk=bm.mean();sk=bm.std()*12**.5;nm=len(bm)
    eld=rs*ms+r8*(lo+hi)/2;c=(1-.45**2)**.5
    share=(bear*400/365)/(1+bear*400/365) if bear>0 else 0.
    for i in prange(N):
        np.random.seed(seed*100003+i);z=np.zeros(4+len(ex))
        for k in range(len(z)): z[k]=min(2.5,max(-2.5,np.random.normal()))
        lb=(mub+z[0]*eb)/365;lg=(mug+z[1]*eg)/365;md=(mud+(sdd*z[2] if mud>0 else 0.)+(joint*jd if jrec else 0.))/365;lkm=(rew*.05+z[3]*.0075)/12
        st=np.zeros(T,np.bool_);left=int(np.random.exponential(400.)) if np.random.random()<share else 0
        for t in range(T):
            if left>0: st[t]=True;left-=1
            elif np.random.random()<bear/365: left=int(np.random.exponential(400.))
        up=lb/(1-share) if mubear else lb
        p=np.random.randint(n);rem=np.zeros(T,np.float32)
        for t in range(T):
            if np.random.random()<1./L: p=np.random.randint(n)
            b=rb[p]-mb;g=rg[p]-mg;h=rh[p];p=p+1 if p+1<n else 0
            if st[t]:
                f=np.random.normal();b=c*b+.45*f*sbd;g=c*g+.45*f*sgd
            b+=0. if (st[t] and mubear) else up
            b+=(-bdb if st[t] else bdb*share/(1-share))/365;g+=(-bdg if st[t] else bdg*share/(1-share))/365
            g+=lg;q=.8/78 if 226<=t%365<304 else .2/287
            fm=.5*(b+g);sf=.5*(sbd**2+sgd**2)**.5
            d=np.random.normal()*.02/365**.5+md+eld/365
            if np.random.random()<rs*q: d-=min(.6,np.random.exponential(ms))
            if np.random.random()<r8*q:
                d-=lo+np.random.random()*(hi-lo)+mark
                for u in range(t+1,min(T,t+366)): rem[u]+=mark/365
            if np.random.random()<.3/365:
                d-=.04
                for u in range(t+1,min(T,t+61)): rem[u]+=.04/60
            d+=rem[t]
            cm=np.random.normal()
            for k in range(len(ex)):
                # link lk with fused MINT, lk with each other
                e=lk*(fm-.5*(lb+lg))/sf+(lk*(1-lk))**.5*cm+(1-lk*lk-lk*(1-lk))**.5*np.random.normal()
                X[i,t,4+k]=e*.10/365**.5+(ex[k]*.10+.015*z[4+k])/365
            if np.random.random()<.05/365: b-=.35*h
            if ff==0:
                if np.random.random()<.0068/365: b-=.5
                if np.random.random()<.0068/365: b-=.5
                if np.random.random()<.004/365: g-=.44
            elif ff==1:  # as in the files: every dollar of MINT, gold too, sits partly on coin exchanges
                if np.random.random()<.02/365: b-=.17;g-=.17
                if np.random.random()<.004/365: b-=.22;g-=.22
            if np.random.random()<joint/365:
                b-=.15;g-=.05;d-=jd
                for k in range(len(ex)): X[i,t,4+k]-=drop[k]
            X[i,t,0]=b;X[i,t,1]=g;X[i,t,2]=d
        p=np.random.randint(nm)
        for m in range(120):
            if np.random.random()<1/24.: p=np.random.randint(nm)
            v=(bm[p]-mk)*.05/sk+lkm;p=(p+1)%nm;a=m*3650//120;e=(m+1)*3650//120
            for t in range(a,e): X[i,t,3]=v/(e-a)
    return X
LAW=dict(main=(.7,.028,1/35.,.20,.52,.05),mild=(.7,.028,1/100.,.20,.52,.05),harsh=(.7,.028,1/20.,.2,.52,.05))
class W:
    def __init__(s,plan,seed=1,L=180,gold=.06,mud=.02,law='main',rec=None,N=4000,conv='total',jd=.04,jrec=False,rew=.20,ex=(),drop=(),joint=.1,both_scaled=False,bear=1/7.,bills=.04,bd=(0.,0.),ff=0,rl=.15,N2=0):
        d=load() if rec is None else rec;s.bills=bills
        v=lambda x:x.var()*365;f=(d.b+d.g)/2;hb,hg=d.hm_b,d.hm_g
        if both_scaled: # the cut from 14 to 10 falls on both halves alike (in points above bills)
            k=(np.log1p(plan)-np.log(1.02))/(np.log(1.14)-np.log(1.02));gold=np.exp(np.log(1.02)+k*(np.log(1.06)-np.log(1.02)))-1
        # planned arithmetic excess over bills at T0=2%; 'total': money held in the asset loses the rise of bills
        mg=np.log1p(gold)+v(d.g)/2-np.log(1.02);mf=np.log1p(plan)+v(f)/2-np.log(1.02);mb=2*mf-mg
        if conv=='total': mg-=hg*(bills-.02);mb-=hb*(bills-.02)
        s.mu=np.array([mb,mg]);sb,sg=v(d.b)**.5,v(d.g)**.5;k=(.058/1.14)/np.hypot(.5*sb*.31,.5*sg*.17)
        rs,ms,r8,lo,hi,mk=LAW[law]
        s.X=gen(d.b.values,d.g.values,d.h.values,bonds().values,N,seed,float(L),mb,mg,k*.31*sb,k*.17*sg,sb/365**.5,sg/365**.5,mud,.015,rs,ms,r8,lo,hi,rew,bear,joint,jd,jrec,mk,True,np.array(ex,float),.1,np.array(drop,float),bd[0]*sb,bd[1]*sg,ff)
        F=.5*(s.X[:,:,0]+s.X[:,:,1]);B=s.X[:,:,3];m3=B.mean();mf_=F.mean();B-=m3;B*=np.float32((1-rl**2)**.5);F-=mf_;F*=np.float32(rl*.05/(F.std()*365**.5));B+=F;B+=m3;del F
        Y=s.X[:,:3600].reshape(N,120,30,-1).sum(2).reshape(-1,s.X.shape[2]).astype(float);s.V=np.cov(Y.T)*365/30;s.m=Y.mean(0)*365/30
        s.m[2:4]=[mud,rew*.05];s.m[4:]=.10*np.array(ex) if len(ex) else s.m[4:]
        s.grid={};s.ref=s.st(s.vec([.26,.26]))
    def vec(s,w): x=np.zeros(s.X.shape[2]);x[:len(w)]=w;return x
    def st(s,w):
        G,F,Y=ev(s.X,s.vec(w),np.log1p(s.bills));return np.array([np.median(G),G.mean(),np.median(F),Y.mean()*100,np.quantile(F,.95)])
    def money(s,w): return w[:4].sum()+.3*w[4:].sum()
    def size(s,use,cap=.2,key=0,sizeV=None):
        "formula; disaster bonds capped; scaled to growth of fused .52; bonds cut until money is 1"
        V=s.V if sizeV is None else sizeV;n=len(s.m);B=np.zeros((n,0))
        fused=use[0]=='f'
        cols=[]
        if fused: e=np.zeros(n);e[:2]=.5;cols.append(e)
        for c in use.replace('f',''): e=np.zeros(n);e['bgdrxyz'.index(c)]=1;cols.append(e)
        B=np.array(cols).T;w=B@np.maximum(np.linalg.solve(B.T@V@B,B.T@s.m),0)
        def book(k,w):
            q=k*w;q[2]=min(q[2],cap);return q
        for it in range(8):
            lo,hi=0.,3./max(w.sum(),1e-9)
            for _ in range(12):
                m=(lo+hi)/2
                if s.st(book(m,w))[key]<s.ref[key]: lo=m
                else: hi=m
            q=book(hi,w);M=s.money(q)
            if M<=1.003 or q[3]<=0: break
            w=w.copy();w[3]=max(0,w[3]-1.15*(M-1)/hi)
        return q
    def curve(s,dr):
        dr=tuple(np.round(dr,6))
        if dr not in s.grid:
            g=np.linspace(.1,1.1,11);s.grid[dr]=(g,np.array([s.st(x*np.array(dr)) for x in g]))
        return s.grid[dr]
    def vs(s,w,dr=(.5,.5)):
        "change of typical fall (%) and losing years (points) against the rival of direction dr, by median and by mean growth"
        a=s.st(w);g,C=s.curve(dr);o=[]
        for k in(0,1):
            m=int(np.argmax(C[:,k]));r=[np.interp(a[k],C[:m+1,k],C[:m+1,j]) for j in(2,3)];o+=[100*(a[2]/r[0]-1),a[3]-r[1]]
        return np.array(o)
def rec(a=None,z=None):
    d=load();d=d[a:z].copy() if a else d
    class R: pass
    g=pd.read_csv('/home/user/mint/research/bottle2/base_gold.csv',index_col=0,parse_dates=True).held.reindex(load().index).ffill().bfill()
    r=R();r.b,r.g,r.h=d.b,d.g,d.h;r.hm_b,r.hm_g=d.h.clip(0,1).mean(),g.reindex(d.index).clip(0,1).mean();return r
