"""Account map at the planning level: dollars, monthly reset of sizes, daily marks. All assumptions as in PLAN.md. A calculation, not a test."""
import sys;sys.dont_write_bytecode=True
import numpy as np,pandas as pd,json
from numba import njit,prange,set_num_threads
set_num_threads(2);OUT='/home/user/w/r/research/grand3/smallbook/out/';N=2008;FULL=11756.
S=pd.read_csv(OUT+'series.csv',index_col=0,parse_dates=True);CASH=json.load(open(OUT+'events_cash.json'));U=pd.read_csv(OUT+'thin_usdc_daily.csv',index_col=0,parse_dates=True)['2024-07':];RATIO=.79
_c=np.array([0,250,500,1000,1250,1500,2000,2500,3750,5000.]);_f=np.array([0]+[CASH[f'forecast {int(c)}']['usd'] for c in _c[1:]])/FULL;_r=np.array([0]+[CASH[f'random {int(c)}']['usd'] for c in _c[1:]])/FULL;k=(.80-_r[6])/(_f[6]-_r[6]);GC=k*_f+(1-k)*_r;GC=np.maximum.accumulate(GC)     # share of the full income by cash; .80 at $2,000 (reviewer)
SZ=np.array([5000,10000,25000,50000,100000,250000.]);TH=np.array([.5*U[f'shut_10_{int(a)}'].sum() for a in SZ])     # half of the recorded year, dollars, USDC pairs only, gate shut
def blocks(df,B,rng,seed_months=None):
    """whole months drawn with replacement, joined to N days. returns index array and month starts"""
    m=df.index.to_period('M').astype(str).values;u=pd.unique(m);w=[np.flatnonzero(m==x) for x in u];I=np.empty((B,N),'i4');F=np.zeros((B,N),bool)
    for b in range(B):
        a=[];n=0;st=[]
        while n<N: q=w[rng.integers(len(u))];st.append(n);a.append(q);n+=len(q)
        I[b]=np.concatenate(a)[:N];F[b,st]=True
    return I,F
def draw(B=4000,seed=11):
    g=np.random.default_rng(seed);I,F=blocks(S,B,g);E,_=blocks(S['2024-07':'2025-06'],B,g);Tm,_=blocks(U,B,g);d={}
    lx=np.log1p(S.trend_ex).mean();lf=np.log1p(S.trend_fund).mean();d['ex']=(S.trend_ex.values-lx)[I].astype('f4');d['fund']=(S.trend_fund.values-lf)[I].astype('f4');d['bills']=S.bills.values[I].astype('f4');d['res']=S.reserve.values[I].astype('f4')
    c=S.crash_b.values;d['crash']=(c/(c.mean()*365.25))[I].astype('f4')                       # sums to 1 a year on average
    Y=S['2024-07':'2025-06'];x=Y.ev_5000.values;d['ev']=(x-x.mean())[E].astype('f4');h=Y.held_5000.values;d['held']=h[E].astype('f4');d['ev_mean']=x.mean();d['held_mean']=h.mean()
    t=U['shut_10_25000'].values;d['thin']=(t/(t.mean()*365.25))[Tm].astype('f4');d['new']=F
    d['mu']=g.triangular(4,14,24,B);d['E']=g.triangular(0,1000,5000,B);d['kc']=g.triangular(0,.5,1,B);d['kt']=g.triangular(0,1,2,B);d['bad']=g.random((B,N))<1/(2*365.25);d['fx']=g.random((B,N))<.03/365.25;d['fk']=g.random((B,N))<.01/365.25;return d
@njit(parallel=True,fastmath=True,cache=True)
def sim(A,w,pot,evs,res,mix,out,ex,fund,bills,rs,crash,ev,held,evm,hm,thin,new,mu,E,kc,kt,bad,fx,fk,gx,gy,sz,th,ratio,fail,evcap,stop,evk,potk,muk,extra):
    """returns yearly return %, worst fall with stakes at cost, worst fall with stakes at zero, dollars from events, end equity / A (money taken out counted)"""
    B,n=ex.shape;R=np.empty((B,6))
    for b in prange(B):
        q=A;idx=1.;pk=1.;pkz=1.;fa=0.;fz=0.;evsum=0.;takeout=0.;alive_x=True;alive_k=True;lm=np.log(1+mu[b]*muk/100)/365.25-extra*w*0;wt=we=wf=wp=wr=wb=C=0.;badn=0;badd=0.;s=0.;h=0.;tg=0.;cg=0.;ef=evk[b] if evk.shape[0]==B else evk[0]
        for t in range(n):
            if new[b,t] or t==0:
                if out and t%1==0 and q>A and t>0: takeout+=q-A;q=A
                p=pot if alive_x else 0.;P=p*q;e=min(evs*q,evcap) if alive_k else 0.;T=w*q;r=res*q
                x=min(1.,max(0.,.25-pot)/(.5*w)) if (w>0 and mix) else 0.
                if not alive_x: x=0.
                we=T*x;wf=T-we;wp=P;wr=r;C=e;wb=q-T-P-r-e
                s=E[b]*ef*np.interp(C,gx,gy)/11756. if C>0 else 0.
                cg=(kc[b]+.27)/100*q*(p/.10)*ratio                          # dollars a year from crash orders, idle interest is lost through the pot itself
                lq=np.log(max(min(q,250000.),5000.));tg=np.interp(lq,np.log(sz),th)*kt[b]*(1. if p>=.0999 else 0.52 if p>0 else 0.)*(min(1.,q/5000.))
            live=1. if t<stop else 0.
            pn=we*(ex[b,t]+lm-extra*.0225/365.25)+wf*(fund[b,t]+lm-extra*.0225/365.25)+wb*bills[b,t]+wr*rs[b,t]
            if wp>0: pn+=live*potk*(cg*crash[b,t]*(1-.08*extra)+tg*thin[b,t]*(1-.13*extra))
            h=0.
            if C>0 and s>0:
                rt=np.sqrt(s);L=min(500.,.25*C);sc=min(1.,s/.17)
                if bad[b,t]: badn=5;badd=L*sc/5
                z=s*evm*(1-.05*extra)+rt*ev[b,t]+L*sc/(2*365.25)
                if badn>0: z-=badd;badn-=1
                z*=live;pn+=z;evsum+=z;h=live*min(C,max(0.,s*hm+rt*(held[b,t]-hm)))
            if fail and alive_x and fx[b,t] and (we>0 or wp>0): pn-=.5*we+wp;alive_x=False;wf+=0.;we=.5*we;wp=0.
            if fail and alive_k and fk[b,t] and C>0: pn-=C;alive_k=False;C=0.;s=0.
            idx*=1+pn/q;q+=pn;zz=idx*(1-h/q)
            if idx>pk: pk=idx
            if zz>pkz: pkz=zz
            fa=max(fa,1-idx/pk);fz=max(fz,1-zz/pkz)
        R[b,0]=100*(idx**(365.25/n)-1);R[b,1]=100*fa;R[b,2]=100*fz;R[b,3]=evsum/(n/365.25);R[b,4]=(q+takeout)/A;R[b,5]=100*(q+takeout-A)/A/(n/365.25)
    return R
def run(d,A,w,pot=0.,ev=0.,res=0.,mix=True,out=False,fail=True,evcap=5000.,stop=10**9,evk=None,potk=1.,muk=1.,extra=0.,crowd=1.):
    evk=np.ones(1) if evk is None else np.atleast_1d(np.asarray(evk,float))
    return sim(float(A),w,pot,ev,res,mix,out,d['ex'],d['fund'],d['bills'],d['res'],d['crash'],d['ev'],d['held'],d['ev_mean'],d['held_mean'],d['thin'],d['new'],d['mu'],d['E'],d['kc'],d['kt'],d['bad'],d['fx'],d['fk'],_c*crowd,GC,SZ,TH,RATIO,fail,evcap,stop,evk,potk,muk,extra)
if __name__=='__main__':
    import time
    print('share of income by cash',dict(zip(_c.astype(int),GC.round(2))),'thin dollars a year, half',dict(zip(SZ.astype(int),TH.round())));d=draw();t=time.time()
    for A,a in((10000,dict(w=0.)),(10000,dict(w=1.)),(10000,dict(w=1.,mix=False,fail=False)),(10000,dict(w=0.,ev=.2)),(10000,dict(w=0.,pot=.1)),(10000,dict(w=.4,pot=.1,ev=.2)),(10000,dict(w=.4,pot=.1,ev=.2,out=True)),(100000,dict(w=.4,pot=.1,ev=.05))):
        r=run(d,A,**a);print(A,a,np.median(r,0).round(2),'mean',r.mean(0).round(2))
    print(time.time()-t)
