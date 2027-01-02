"""Sections 2 and 3: E1's parts and four ideas on the panel, against random sizes of the same average, spread and stickiness. python3 parts.py run|show"""
import sys,pickle,numpy as np,pandas as pd; from numba import njit
@njit(cache=True)
def book(p,f,w0,m,brake,mem,fs,pp,line):
    """f signal factor (0 out), w0 size by swing, m 200-day average (nan: off), mem days of the brake's memory (0 all), fs>0: half size for a spell after a lost spell of at most fs sessions"""
    n=len(p); H=np.zeros(n); E=np.ones(n); e=k=1.; h=0.; pb=pl=False; q=1.; e0=1.; t0=0; on=False
    for i in range(n):
        if i: e*=1+h*(p[i]/p[i-1]-1)
        E[i]=e; k=max(k,e) if mem==0 else E[max(i-mem,0):i+1].max()
        b=e<(1-brake)*k; lo=bool(m[i]==m[i] and p[i]<m[i]); w=0.
        if fs>0:
            if f[i]>0 and not on: on=True; t0=i; e0=p[i]
            elif f[i]<=0 and on: on=False; q=.5 if (i-t0<=fs and p[i]<e0) else 1.
        if f[i]>0 and w0[i]==w0[i]: w=min(w0[i]*f[i]*(.5 if b else 1.)*(.5 if lo else 1.)*q,.85)
        if abs(w-h)>line or (w==0 and h>0) or (lo!=pl and w!=h) or (w>0 and (h==0 or b!=pb)): h=w
        pb=b; pl=lo; H[i]=h
    return H
@njit(cache=True)
def ew(r,L):
    o=np.full(len(r),np.nan); v=np.nan
    for i in range(1,len(r)): v=r[i]**2 if v!=v else L*v+(1-L)*r[i]**2; o[i]=v**.5
    return o
def roll(x,n): return pd.Series(x).rolling(int(n)).mean().values
def raw(p,v,L): y=np.zeros(len(p)); y[L:]=(p[L:]/p[:-L]-1)/(np.fmax(v[L:],1e-5)*L**.5); return np.nan_to_num(y)
soft=lambda y:np.where(y>0,(1+np.clip(y,0,1))/2,0.); hard=lambda y:np.where(y>0,1.,0.)
L5=(20,25,30,35,40); G5=((35,140),(42,170),(50,200),(60,240),(70,280))
def paths(p,ppy):
    n=len(p); r=np.r_[np.nan,p[1:]/p[:-1]-1]; v=ew(r,.5**(1/20)); vy=np.fmax(v*ppy**.5,1e-4); tg=.7*pd.Series(vy).expanding(60).median().values; w0=np.where(tg==tg,np.minimum(tg/vy,1.),np.nan); k=ppy/365; ma=roll(p,int(200*k)); no=np.full(n,np.nan); c7=np.where(tg==tg,.7,np.nan); d=int(ppy)
    v1=pd.Series(r*r).rolling(d,min_periods=60).mean().values**.5*ppy**.5; w1=np.where(tg==tg,np.minimum(tg/np.fmax(vy,np.nan_to_num(v1)),1.),np.nan)
    B=lambda s=soft,w=w0,m=ma,b=.15,mem=0,fs=0:np.mean([book(p,s(raw(p,v,max(2,int(round(L*k))))),w,m,b,mem,fs,0.,.2) for L in L5],0)
    def G(pairs,mem=0): return np.mean([book(p,np.where(roll(p,a)>roll(p,b),1.,0.),w0,no,.15,mem,0,0.,.2) for a,b in pairs],0)
    e=B(); on=B(hard,w0,no,9.); g=book(p,np.where(roll(p,50)>roll(p,200),1.,0.),w0,no,9.,0,0,0.,.2); hold=book(p,np.ones(n),w0,no,9.,0,0,0.,.2)
    return tg,v,{'P1 gentler start':(e,B(hard)),'P2 size by swing':(e,B(w=c7)),'P3 200-day halving':(e,B(m=no)),'P4 brake':(e,B(b=9.)),'P5 trend in or out':(on,hold),'P6 gold form in or out':(g,hold),'S1 larger swing':(B(w=w1),e),'S2 brake forgets':(B(mem=d),e),'S3 five gold pairs':(G(G5),G(G5[2:3])),'S4 half after false start':(B(fs=int(round(20*k))),e)}
@njit(cache=True)
def twins(H,H0,u,fr,per,nh,sp,ns,ix):
    """for each draw: multiplier H/H0 rotated along the days in position; returns mean standardised half-year sums, spell sums, and each draw's spell-loss figure inputs"""
    n=len(H); k=len(ix); g=np.empty(k); K=len(fr); S=np.zeros(nh); Z=np.zeros(ns); ZZ=np.zeros((K,ns)); R=np.zeros(K)
    for j in range(k): g[j]=H[ix[j]]/H0[ix[j]]
    for a in range(K):
        s=fr[a]; m=0.; q=0.; t=np.zeros(nh); z=np.zeros(ns)
        for j in range(k): i=ix[j]; x=H0[i]*g[(j+s)%k]*u[i]; m+=x; q+=x*x; t[per[i]]+=x; z[sp[i]]+=x if sp[i]>=0 else 0.
        sd=(q/n-(m/n)**2)**.5
        if sd<=0: sd=1.
        R[a]=m/n/sd; S+=t/sd/K; Z+=z/sd/K; ZZ[a]=z/sd
    return S,Z,ZZ,R
def spells(H0):
    on=H0>0; st=on&~np.r_[False,on[:-1]]; s=np.where(on,np.cumsum(st)-1,-1); return s,int(st.sum())
FR=np.random.default_rng(11).uniform(0,1,100)
def one(a):
    m,(fam,ppy,idx,p,ex,c),plc=a; tg,v,P=paths(p,ppy); u=np.clip(ex,-8*np.nan_to_num(v,nan=.02),8*np.nan_to_num(v,nan=.02))/np.nan_to_num(tg,nan=9.)
    s0=int(ppy)+20; n=len(p)-1; per=((idx.year-1985)*2+(idx.month>6)).values.astype(np.int64); nh=82; O={}; yrs=np.bincount(per[s0:n],minlength=nh)/ppy; cs=c/np.nan_to_num(tg,nan=9.)
    for k,(H,H0) in P.items():
        H=H[s0:n]; H0=H0[s0:n]; U=u[s0:n]; pr=per[s0:n]; ix=np.flatnonzero(H0>1e-9)
        if len(ix)<300 or H.std()==0: continue
        if plc: z=H/np.where(H0>0,H0,1); z2=z.copy(); z2[ix]=np.roll(z[ix],int(plc*len(ix))); H=np.where(H0>0,H0*z2,H)
        k_=len(ix); lo=int(min(260,.35*k_)); sh=(lo+FR*(k_-lo-30)).astype(np.int64)       # never near the true place: sizes of the near future know the returns of today
        if plc:
            z0=int(plc*k_); q=(sh+z0)%k_; sh=np.where((q<lo)|(q>k_-30),(sh+lo+35)%k_,sh); sh=sh[(sh>=lo)&(sh<=k_-30)|True]
        sp,ns=spells(H0); a_,b_=H*U,H0*U; sa,sb=a_.std(),b_.std()
        if sa==0 or sb==0: continue
        f=10/ppy**.5; hs=lambda x,sd:np.bincount(pr,x,minlength=nh)/sd*f; t=lambda Q:np.abs(np.diff(Q,prepend=0))*cs[s0:n]; S,Z,ZZ,R=twins(H,H0,U,sh,pr,nh,sp,ns,ix)
        d=dict(a=hs(a_,sa),b=hs(b_,sb),r=S*f); 
        for q in(1,2): x=a_-q*t(H); y=b_-q*t(H0); d[f'n{q}']=hs(x,x.std())-hs(y,y.std())
        zb=np.bincount(sp[sp>=0],b_[sp>=0],minlength=ns)/sb; za=np.bincount(sp[sp>=0],a_[sp>=0],minlength=ns)/sa; fa=zb<0; top=np.argsort(-zb)[:10]; first=pr[np.searchsorted(np.maximum.accumulate(np.where(sp>=0,sp,-1)),np.arange(ns))]
        d.update(F=np.array([np.bincount(first[fa],x[fa],minlength=nh) for x in(zb,za,Z)])*f*ppy**0,K=np.array([zb[top].sum(),za[top].sum(),Z[top].sum()]),FR=ZZ[:,fa].sum(1)*f,RR=R*ppy**.5*10,ra=a_.mean()/sa*ppy**.5*10)
        dd=lambda x:(lambda c:(np.maximum.accumulate(np.r_[0,c])[1:]-c).max())(np.cumsum(x)); d['dd']=(dd(a_/sa)/ppy**.5*10,dd(b_/sb)/ppy**.5*10); O[k]=d
    return m,fam,yrs,O
if __name__=='__main__':
    A=pickle.load(open('/tmp/panel_O.pkl','rb')); plc=float(sys.argv[2]) if len(sys.argv)>2 else 0.; names=list(A); names=names[::6] if plc else names; R=[]
    import time; t=time.time()
    for i,m in enumerate(names): R.append(one((m,A.pop(m),plc))); i%100==0 and print(i,round(time.time()-t),flush=True)
    pickle.dump(R,open('/tmp/panel_'+(f'plc{plc}' if plc else 'res')+'.pkl','wb')); print('done',round(time.time()-t))
