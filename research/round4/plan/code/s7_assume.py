"""How far each assumption moves the planned return and the typical fall. Base = traced form: blocks wrap, level set per record shape, 14% at full size for every trend form."""
from sim import *; import sim
from scipy.optimize import minimize
X0=load(); N=len(X0['m']); I=X0['i20']; NL=['MINT refined','GROWTH refined','CORE refined']; KEY=dict(zip(NL,'mlf'))
# ---- low inside the day, relative to the account at the day's start (Bitcoin hourly lows with the size held; gold at closes)
P=btc6(); h=hourly().low.reindex(pd.date_range(D0,END-pd.Timedelta('1h'),freq='h')); hc=hourly().close.reindex(h.index).ffill(); h=np.where(h.values<.6*hc.shift(1).fillna(hc).values,np.nan,h.values); h=np.where(np.isnan(h),hc.values,h); q=P.values
def low(w):
    r=.5*w*(q[1:]/q[:-1]-1); c=np.c_[np.zeros(len(r)//4),np.cumsum(r.reshape(-1,4),1)[:,:3]].ravel(); l=np.nanmin((h/np.repeat(q[:-1],6)-1).reshape(-1,6),1); return np.minimum((c+.5*w*l).reshape(-1,4).min(1),0)
K0=DAYS>=T('2015-10-01'); LOW={'m':low(books(P)[0].mean(0))[K0],'l':low(books(P,True)[0].mean(0))[K0]}; 
_y=pd.read_parquet(RAW+'tech1/yahoo.parquet',columns=['date','m','l','c']); _y=_y[_y.m=='GC=F']; _y.index=pd.DatetimeIndex(pd.to_datetime(_y.date.values)); _y=_y[_y.index<END]; GL=(_y.l/_y.c.shift(1)-1).clip(upper=0,lower=-.12).reindex(X0['days']).fillna(0).values; _G=gold_size(gold('fund'))[0].values
for _k in 'ml': LOW[_k]=LOW[_k]+.5*np.r_[0,_G[:-1]][K0]*GL
LOW['f']=LOW['l']*np.std(X0['f'])/np.std(X0['l'])
def level(x,cash,m,w,rk=None,how='risk'):
    """price (per risk, or per day) that sets the arithmetic mean so that log growth is log(1+m) with the shape's own swing"""
    s2=((w*(x-cash)**2).sum()-(w*(x-cash)).sum()**2)*365; want=(np.log1p(np.maximum(m,-50)/100)+s2/2)/365; return (w*x).sum()-want
def go(mid=14.,sd=4.6,L=91,how='risk',share20=.5,B=3000,seed=1,X=X0,intraday=False,crash=None,dead=None,syn=None,noise=None,cheap=.5,horizons=(2008,3650),NLs=NL,vol=1.,chunk=500):
    rng=np.random.default_rng(seed); out={k:[] for k in NLs}; Nn=len(X['m']); i20=X['i20']; ws=[np.full(Nn,1/Nn),np.r_[np.zeros(i20),np.full(Nn-i20,1/(Nn-i20))]]; H=max(horizons)
    for i in range(0,B,chunk):
        b=beliefs(rng,chunk,mid,sd); b['cheap']=cheap+.36*(b['cheap']-.5)/.36; late=rng.random(chunk)<share20; nb=-(-H//L); a=(rng.integers(0,10**9,(chunk,nb))[...,None]+np.arange(L)).reshape(chunk,-1)[:,:H]; ix=np.where(late[:,None],i20+a%(Nn-i20),a%Nn)
        dd=np.ceil(rng.exponential(365/crash[0],chunk)).astype(int) if crash else None; dt=(np.zeros(chunk) if dead=='start' else rng.exponential(365/dead,chunk)) if dead else None; z=rng.standard_t(3,(chunk,H))/3**.5 if noise else None
        for k in NLs:
            c=CAND[k]; kk=KEY[k]; s,ch,cr,re,ins=c[1:]; x=X[kk]; tb=X['tb']; rk=X['r'+kk]; xx=np.empty((chunk,H)); 
            for t in(0,1):
                j=np.flatnonzero(late==t); w=ws[t]; 
                if not len(j): continue
                e=x-tb; mu=(w*e).sum(); s2=((w*e*e).sum()-mu**2)*365*vol**2; want=(np.log1p(np.maximum(b['m'][j],-50)/100)+s2/2)/365-(w*tb).sum(); q_=rk/(w*rk).sum()
                if syn is not None: n0=syn(rng,len(j),H); xx[j]=n0*s2**.5/365**.5+want[:,None]; continue
                e1=e[ix[j]]*vol; mu_=mu*vol
                if how=='risk': xx[j]=e1-(mu_-want)[:,None]*q_[ix[j]]
                elif how=='even': xx[j]=e1-(mu_-want)[:,None]
                elif how=='scale': xx[j]=e1*np.clip(want/mu_,0,2)[:,None]
                elif how=='winners': g=np.maximum(e,0); g=g/(w*g).sum(); xx[j]=e1-(mu_-want)[:,None]*g[ix[j]]
                if dead: off=np.arange(H)[None]>=dt[j][:,None]; xx[j]=xx[j]-off*want[:,None]*q_[ix[j]]+off*(.7/36500)  # the pair's own income of about .7 stays
            if noise: xx=xx+noise*np.std(x)*np.clip(z,-12,12)*(rk[ix]>0)
            t_=tb[ix]; y=s*xx+s*ch*b['cheap'][:,None]/36500+t_
            if cr: y=y+(cr/.1)*(X['crash'][ix]+b['crash'][:,None]/36500)
            if re: y=y+re*(X['res'][ix]+b['res'][:,None]/36500)
            if ins: y=y+ins*(X['ins'][ix]+b['ins'][:,None]/36500)
            if crash: j=np.flatnonzero(dd<H); y[j,dd[j]]=(1+y[j,dd[j]])*(1-crash[1]*s)-1
            e=np.cumsum(np.log1p(y),1); u=np.maximum(np.maximum.accumulate(e,1),0); lowp=e
            if intraday: lo_=s*LOW[kk][ix]; lowp=np.minimum(e,np.c_[np.zeros(chunk),e[:,:-1]]+np.log1p(np.minimum(lo_,0))); u=np.c_[np.zeros(chunk),u[:,:-1]]; u=np.maximum(u,0)
            f=np.maximum.accumulate(u-lowp if intraday else u-e,1); out[k].append(np.concatenate([np.c_[100*np.expm1(e[:,d-1]*365/d),100*-np.expm1(-f[:,d-1])] for d in horizons],1))
    return {k:np.concatenate(v) for k,v in out.items()}
def line(t,R):
    r={'assumption':t}
    for k,o in R.items(): n=k.split()[0]; q=lambda c,a=.5:float(np.quantile(o[:,c],a)); r|={n+' ret':q(0),n+' lo':q(0,.05),n+' hi':q(0,.95),n+' f5':q(1),n+' f5hi':q(1,.95),n+' f10':q(3),n+' f10 1in5':q(3,.8)}
    ROW.append(r); print(f"{t:58s}",' '.join(f"{r[n+' ret']:5.1f} ({r[n+' lo']:5.1f} to {r[n+' hi']:4.1f}) fall {r[n+' f5']:4.1f}/{r[n+' f10']:4.1f}/{r[n+' f10 1in5']:4.1f}|" for n in('MINT','GROWTH','CORE')),flush=True)
ROW=[]
def garch():
    """GARCH(1,1) with t noise on MINT's own daily excess returns; days of no holding included"""
    e=(X0['m']-X0['tb'])*100; e=e-e.mean()
    from math import lgamma,log,pi
    @njit
    def ll(a,b,w,nu,e):
        h=np.var(e); s=0.; c=lgamma((nu+1)/2)-lgamma(nu/2)-.5*log(pi*(nu-2))
        for x in e: s+=c-.5*log(h)-(nu+1)/2*log(1+x*x/(h*(nu-2))); h=w+a*x*x+b*h
        return -s
    f=lambda p:(lambda a,b,nu:ll(a,b,np.var(e)*(1-a-b),nu,e) if 0<a and 0<b and a+b<.9995 and 2.1<nu<60 else 1e9)(*p); r=minimize(f,[.06,.9,4.],method='Nelder-Mead',options=dict(maxiter=4000)); return r.x
if __name__=='__main__':
    part=sys.argv[1]
    if part=='1':
        line('BASE 14 (4.6), 91-day blocks, by risk, half and half',go(B=6000))
        for m in(5,8,10,12,16,18): line(f'middle {m}',go(mid=m))
        for s in(.01,3,7): line(f'spread {s:g}',go(sd=s))
        for L in(1,30,182,365): line(f'blocks {L} days',go(L=L))
        for w in('even','scale','winners'): line('lower income taken: '+w,go(how=w))
        line('shape since 2015 only',go(share20=0.)); line('shape since 2020 only',go(share20=1.))
        line('inside the day (hourly Bitcoin lows, gold day lows)',go(intraday=True))
    else:
        a,b,nu=garch(); print('GARCH a, b, nu',a,b,nu)
        def syn(clust):
            def f(rng,n,H):
                z=rng.standard_t(nu,(n,H+200))*((nu-2)/nu)**.5
                z=np.clip(z,-12,12)
                if not clust: return z[:,200:]/z[:,200:].std()
                @njit
                def r(z,a,b):
                    o=np.empty_like(z)
                    for i in range(len(z)):
                        h=1.
                        for t in range(z.shape[1]): o[i,t]=z[i,t]*h**.5; h=min(1-a-b+a*o[i,t]**2+b*h,9.)
                    return o
                o=np.clip(r(z,a,b)[:,200:],-20,20); return o/o.std()
            return f
        def gauss(rng,n,H): return rng.standard_normal((n,H))
        line('model: normal independent days',go(syn=gauss)); line('model: t days, no clustering',go(syn=syn(False))); line('model: clustering and t days (fitted)',go(syn=syn(True)))
        line('t noise added, +25% variance',go(noise=.5)); line('swing 15% higher, same income',go(vol=1.15)); line('swing 15% lower, same income',go(vol=.85))
        for p in(.01,.03): line(f'Bitcoin -50% day at {100*p:g}% a year, average size',go(crash=(p,.139)))
        line('trend dead from the start',go(dead='start')); 
        for p in(.05,.1): line(f'trend dies for ever at {100*p:g}% a year',go(dead=p))
        # estimation error: redraw the record, then plan from it
        rng=np.random.default_rng(9); Q=[]
        for i in range(120):
            def red(lo,hi): n=hi-lo; return lo+((rng.integers(0,n,n//91+1)[:,None]+np.arange(91))%n).ravel()[:n]
            j=np.r_[red(0,I),red(I,N)]; X={k:(v[j] if isinstance(v,np.ndarray) and k!='days' else v) for k,v in X0.items() if k!='days'}; R=go(B=500,X=X,seed=i); Q.append([np.median(R[k][:,c]) for k in NL for c in(0,1,3)])
        Q=np.array(Q); print('planned values over redrawn records: 5%, middle, 95%\n',pd.DataFrame(np.quantile(Q,[.05,.5,.95],0).T,index=[f'{k} {c}' for k in NL for c in('ret','f5','f10')]).round(1)); pd.DataFrame(Q).describe().to_csv(OUT+'redrawn_record.csv')
    pd.DataFrame(ROW).round(2).to_csv(OUT+f'assumptions_{part}.csv',index=False)
