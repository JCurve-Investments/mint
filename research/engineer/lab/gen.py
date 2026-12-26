"""Two generators of histories and the worlds made from them. Paper research; everything real is cut at 30 June 2025 by eng.world().
A raw history: PRE+DT days (Mondays first); r, hh, ll [day, hour] log moves of Bitcoin (close, high, low against the hour's first price); g gold's log move; ses; ir; kd, km (crash book, share of crash dollars); res (fund reserve)."""
import os,sys; sys.dont_write_bytecode=True
CODE='/home/user/mint/research/round4/final/code'; sys.path.insert(0,CODE)
import numpy as np,pandas as pd,eng,cand
from numba import njit
from types import SimpleNamespace as NS
T=pd.Timestamp
REAL=eng.world(); RD=eng.DAYS; RN=eng.ND                                            # the real world, before the calendar is changed
WU,N3,PRE=420,1092,308; DT=WU+N3; LT=PRE+DT; S0=DT-N3
CAL=pd.date_range(end='2025-06-29',periods=DT); assert CAL[0].weekday()==0
a0=RD.get_loc(T('2020-01-06')); WK=(RN-a0)//7                                        # whole weeks of the pool
hR=np.diff(np.log(REAL.p)).reshape(RN,24); hH=np.log(REAL.H/REAL.p[:-1]).reshape(RN,24); hL=np.log(REAL.L/REAL.p[:-1]).reshape(RN,24)
_g=REAL.g.reindex(pd.date_range(REAL.g.index[0],RD[-1])).ffill().reindex(RD).values; hG=np.r_[0,np.diff(np.log(_g))]; hS=RD.isin(REAL.g.index); RES=REAL.res.copy(); RES[RD<T('2020-01-01')]=REAL.ir[RD<T('2020-01-01')]
def dayset(ix): return NS(r=hR[ix].copy(),hh=hH[ix].copy(),ll=hL[ix].copy(),g=hG[ix].copy(),ses=hS[ix].copy(),ir=REAL.ir[ix].copy(),kd=REAL.kd[ix].copy(),km=REAL.km[ix].copy(),res=RES[ix].copy(),glow=REAL.glow[ix].copy())
def blocks(rng,n,L=13):
    k=n//7//L+1; s=rng.integers(0,WK,k); w=((s[:,None]+np.arange(L))%WK).ravel()[:n//7]; return (a0+7*w[:,None]+np.arange(7)).ravel()
def gen1(rng): ix=blocks(rng,LT,LONG[0]); o=dayset(ix); o.ix=ix; return o
# ---- generator 2
P2=dict(slow=.988,slow_sd=.36,fast=.75,fast_sd=.36,hr=.80,hr_sd=.50,nu=4.0,jumps=7.,jump_sd=.045,jump_mean=-.02,drift_phi=.975,drift_sd=.0042,g_slow=.985,g_sd=.28,g_nu=5.,rho=.24,gd_phi=.992,gd_sd=.00030)
_pool=slice(a0,RN); _r=hR[_pool]; _wk=RD[_pool].weekday.values
DAYV=_r.sum(1).std(); MUB=_r.sum()/len(_r); _s=hS[_pool]; GV=hG[_pool][_s].std(); MUG=hG[_pool].sum()/_s.sum()
WE=np.array([np.abs(_r[_wk==k].sum(1)).mean() for k in range(7)]); WE/=np.sqrt((WE**2).mean()); HF=np.sqrt((_r**2).clip(0,np.quantile(_r**2,.999)).mean(0)); HF/=np.sqrt((HF**2).sum())
@njit(cache=True)
def ar(e,phi):
    o=np.empty_like(e); x=e[0]; s=(1-phi*phi)**.5
    for i in range(len(e)): x=e[i] if i==0 else phi*x+s*e[i]; o[i]=x
    return o
def tt(rng,nu,n): return rng.standard_t(nu,n)*np.sqrt((nu-2)/nu)
def crashmodel(o,days,rng,hostile=False):
    """Modelled crash income. Ordinary: the real day since 2020 nearest in (deepest 4-hour fall, rebound of the next 4 hours). Hostile: book fills with the fall and then falls 1.2 x Bitcoin's further 4-hour fall."""
    c=np.r_[0,np.cumsum(o.r.ravel())]; lo=c[:-1]+o.ll.ravel()
    for d in days:
        i=24*d+np.arange(24); top=np.maximum.reduce([c[np.maximum(i-k,0)] for k in range(4)]); f=1-np.exp(lo[i]-top); h=i[np.argmax(f)]
        if not hostile:
            reb=np.exp(c[min(h+5,len(c)-1)]-lo[h])-1
            if f.max()<.03: j=rng.choice(CALM)
            else: j=TREE[np.argsort(((DROP[TREE]-f.max())/.03)**2+((REB[TREE]-reb)/.03)**2)[:4][rng.integers(4)]]
            o.kd[d]=REAL.kd[a0+j]; o.km[d]=REAL.km[a0+j]
        else:
            hit=np.flatnonzero(f>.08); q=float(np.clip((f.max()-.06)/.14,0,1))
            if len(hit): h=i[hit[0]]; e=c[min(h+5,len(c)-1)]; fall=max(1-np.exp(e-(top[hit[0]]+np.log(.92))),0); o.kd[d]=-1.2*q*fall; o.km[d]=min(o.kd[d]*1.2,-.25*q)
def _feat():
    c=np.log(REAL.p); lo=c[:-1]+hL.ravel(); D=np.zeros(RN-a0); R=np.zeros(RN-a0)
    for d in range(a0,RN):
        i=24*d+np.arange(24); top=np.maximum.reduce([c[np.maximum(i-k,0)] for k in range(4)]); f=1-np.exp(lo[i]-top); h=i[np.argmax(f)]; D[d-a0]=f.max(); R[d-a0]=np.exp(c[min(h+5,len(c)-1)]-lo[h])-1
    return D,R
DROP,REB=_feat(); CALM=np.flatnonzero(DROP<.03); TREE=np.flatnonzero(DROP>=.03)
def gen2(rng,drift=True):
    n=LT; q=P2; wk=np.arange(n)%7; lv=q['slow_sd']*ar(rng.standard_normal(n),q['slow'])+q['fast_sd']*ar(rng.standard_normal(n),q['fast'])
    hv=q['hr_sd']*ar(rng.standard_normal(24*n),q['hr']).reshape(n,24); hv-=q['hr_sd']**2; js=q['jumps']/365*(q['jump_sd']**2+q['jump_mean']**2); base=np.sqrt(max(DAYV**2-js-q['drift_sd']**2,1e-6))*np.exp(-(q['slow_sd']**2+q['fast_sd']**2))
    s=base*np.exp(lv)[:,None]*WE[wk][:,None]*HF[None]*np.exp(hv); z=tt(rng,q['nu'],(n,24)); J=rng.random((n,24))<q['jumps']/365/24; js=rng.normal(q['jump_mean'],q['jump_sd'],(n,24)); m=q['drift_sd']*ar(rng.standard_normal(n),q['drift_phi']); gz=tt(rng,q['g_nu'],n); gl=q['g_sd']*ar(rng.standard_normal(n),q['g_slow']); gd=q['gd_sd']*ar(rng.standard_normal(n),q['gd_phi']); U=rng.random((2,n,24)); ix=blocks(rng,n)
    e=s*z+np.where(J,js,0); mu=(MUB if drift else 0.)+(m if drift else 0*m); r=e+(mu/24)[:,None] if drift else e
    s2=np.maximum(s,1e-5)**2; hh=(r+np.sqrt(r*r-2*s2*np.log(U[0])))/2; ll=(r-np.sqrt(r*r-2*s2*np.log(U[1])))/2
    o=dayset(ix); ses=o.ses; zb=(s*z).sum(1)/np.sqrt((s*s).sum(1)); g=GV*np.exp(gl-q['g_sd']**2)*(q['rho']*zb+np.sqrt(1-q['rho']**2)*gz)+(MUG+gd if drift else 0.); o.r,o.hh,o.ll=r,hh,ll; o.g=np.where(ses,g,0.); o.ix=ix
    if not drift: o.r+=-s*s/2-q['jumps']/365/24*(np.exp(q['jump_mean']+q['jump_sd']**2/2)-1); o.r+=(o.ir/24)[:,None]                              # expected move = T-bills
    if not drift: o.g=np.where(ses,o.g-GV**2/2+o.ir*365/252,0.)
    crashmodel(o,range(PRE,n),rng); o.glow=-np.abs(np.where(ses,GV*rng.exponential(.55,n),0)); return o
GEN={1:gen1,2:gen2}
# ---- the no-edge world of generator 1: each day another real day of like swing inside the day (hourly squares), so the clustering stays and the direction goes
_day=hR.sum(1); _v=(hR**2).sum(1)**.5; _vg=pd.Series(np.where(hS,hG,np.nan)**2).ewm(halflife=10,ignore_na=True).mean().shift(1).values**.5
def _nb(cls,v,K):
    out=np.zeros((RN,K),int); 
    for c in np.unique(cls[a0:]):
        j=a0+np.flatnonzero(cls[a0:]==c); o=j[np.argsort(v[j])]
        for k,d in enumerate(o): s=min(max(k-K//2,0),max(len(o)-K,0)); w=o[s:s+K]; out[d]=np.resize(w,K)
    return out
_we=(RD.weekday.values>=5).astype(int); NBB=_nb(_we,_v,40); NBG=_nb(np.where(hS,1,0),_vg,80)
MEB=np.log(np.exp(_day[NBB]).mean(1)); MEG=np.log(np.exp(hG[NBG]).mean(1))
def noedge(o,gen,rng,seed):
    if gen==2: return gen2(np.random.default_rng(seed),drift=False)
    n=LT; j=NBB[o.ix,rng.integers(0,40,n)]; q=dayset(j); q.ir=o.ir; q.res=o.res; q.r+=((o.ir-MEB[o.ix])/24)[:,None]; jg=NBG[o.ix,rng.integers(0,80,n)]; q.ses=o.ses; q.g=np.where(o.ses,hG[jg]-MEG[o.ix]+o.ir*365/252,0.); q.glow=REAL.glow[jg]; q.ix=o.ix; return q
# ---- shapes
W0=PRE+S0                                                                         # first counted day
def force(o,a,b,x): o.r[a:b]+=(x-o.r[a:b].sum())/(24*(b-a))
def goldto(o,tot,a=W0,b=LT): s=o.ses[a:b]; o.g[a:b]+=np.where(s,(tot-o.g[a:b].sum())/max(s.sum(),1),0.)
def goldflat(o): goldto(o,o.ir[W0:].sum()-.004*3)
def scale(o,k,kg): o.r[W0:]*=k; o.hh[W0:]*=k; o.ll[W0:]*=k; o.g[W0:]*=kg; o.km[W0:]=np.maximum(o.km[W0:]*k,-.9); o.glow[W0:]*=kg
def plunge(o,d,x,hours,h0,rng):
    """add a log fall x over some hours from hour h0 of day d, in lumps"""
    w=rng.dirichlet(np.full(hours,.6)); i=24*d+h0+np.arange(hours); R=o.r.reshape(-1); R[i]+=x*w
def seg(o,rng,pairs):
    a=W0; up=False
    while a<LT:
        (l0,l1),(x0,x1)=pairs[up]; n=int(rng.integers(l0,l1+1)); x=np.log(1+rng.uniform(x0,x1)*(1 if up else -1)); b=min(a+n,LT); force(o,a,b,x*(b-a)/n); a=b; up=not up
WORLDS='bull bear sideways false highvol liquidity reversal whipsaw nowinners funding execution joint failures noedge neutral sober liquidity_b noedge0 squeeze'.split()
def shape(o,w,gen,rng,seed):
    """returns history and extra settings"""
    x=dict(fund=np.full(DT,.03),mult=1.,late=0,bad=None,ev={},hurt=None)
    if w=='bull': force(o,W0,LT,np.log(5))
    elif w=='bear': force(o,W0,W0+728,np.log(.25)); force(o,W0+728,LT,0.); goldflat(o)
    elif w=='sideways': [force(o,a,a+91,0.) for a in range(W0,LT,91)]; goldflat(o)
    elif w=='false': seg(o,rng,{False:((40,70),(.20,.32)),True:((15,35),(.20,.35))}); goldflat(o)
    elif w=='highvol': scale(o,1.7,1.5); force(o,W0,LT,0.); goldflat(o)
    elif w=='whipsaw': seg(o,rng,{False:((16,22),(.107,.153)),True:((16,22),(.12,.18))}); goldflat(o)
    elif w=='sober': force(o,W0,LT,3*np.log(1.12)); goldflat(o)
    elif w=='nowinners':
        d=o.r.sum(1).copy()
        for _ in range(5): c=np.r_[0,np.cumsum(d[W0:])]; a=W0+int(np.argmax(c[28:]-c[:-28])); force(o,a,a+28,0.); d[a:a+28]=-1.
    elif w=='reversal':
        hit=[]
        for a in range(W0,LT,91):
            u=int(rng.integers(60,81)); k=int(rng.integers(1,5)); force(o,a,a+u,np.log(1+rng.uniform(.25,.45))); y=np.log(1-rng.uniform(.25,.45)); before=o.r[a+u:a+u+k].sum(); plunge(o,a+u,y-before,24*k,0,rng); hit+=list(range(a+u,a+u+k)); force(o,a+u+k,a+91,-o.r[a:a+u+k].sum())
        goldflat(o); crashmodel(o,hit,rng,True)
    elif w=='joint':
        b=o.r.sum(1); sb=b[W0:].std(); sg=o.g[W0:][o.ses[W0:]].std(); o.g[W0:]=np.where(o.ses[W0:],.8*o.g[W0:]+.6*sg/sb*b[W0:],0.); hit=[]
        for y in range(3):
            d=W0+240*y+int(rng.integers(30,200)); d+=next(k for k in range(12) if o.ses[d+k]); plunge(o,d,np.log(.75)-o.r[d].sum(),18,2,rng); o.g[d]=np.log(.94); hit.append(d)
        keep=o.r[hit].copy(); kg=o.g[hit].copy(); force(o,W0,W0+728,np.log(.4)); goldto(o,np.log(.65),W0,W0+728); force(o,W0+728,LT,0.); goldto(o,o.ir[W0+728:].sum(),W0+728,LT); crashmodel(o,hit,rng,True)
    elif w=='funding': x['fund'][S0:S0+546]=0.; x['fund'][S0+546:]=-.10; o.res=o.ir.copy()
    elif w=='execution': x['mult']=2.; x['late']=1
    elif w in('noedge','noedge0'):
        o=noedge(o,gen,rng,seed)
        if w=='noedge0': o.kd=np.minimum(o.kd,0)
    elif w=='squeeze': d=W0+int(rng.integers(60,730)); i=24*d+int(rng.integers(1,24)); R=o.r.reshape(-1); R[i]+=np.log(2); R[i+1:i+25]+=np.log(.75)/24
    elif w in('liquidity','liquidity_b'):
        rg=(o.hh.max(1)-o.ll.min(1))[PRE:]; rg=np.maximum.accumulate(o.r.reshape(-1).cumsum().reshape(LT,24),1)[PRE:]; c=o.r.reshape(-1).cumsum(); c=np.r_[0,c[:-1]].reshape(LT,24); rg=((c+o.hh).max(1)-(c+o.ll).min(1))[PRE:]; bad=rg>np.quantile(rg[S0:],.95); bad[:S0]=False; x['bad']=bad; x['hurt']=np.where(bad,rng.uniform(3,10),1.); k=np.flatnonzero(bad)+PRE
        if w=='liquidity': o.kd[k]=np.minimum(o.kd[k],0)+.5*np.where(o.km[k]<0,o.km[k],-.02)
        else: o.kd[k]=np.minimum(o.kd[k],0); k=k[np.argsort(-rg[k-PRE])[:11]]; o.kd[k]+=.5*np.where((o.km[k]<0)&(o.km[k]>-.255),o.km[k],-.047)
    elif w=='failures':
        d=W0+int(rng.integers(60,730)); d+=next(k for k in range(12) if o.ses[d+k]); plunge(o,d,np.log(.65)-o.r[d,6:12].sum(),6,6,rng); o.g[d]=np.log(.92); o.kd[d]=-.35; o.km[d]=-.42; x['ev']=dict(ev=24*(d-PRE)+13,phi=.5,evK=1/3,delay=96); x['hurt']=np.ones(DT); x['hurt'][d-PRE:d-PRE+10]=5.; x['day']=d-PRE-S0
    return o,x
def finish(o,x):
    """to the shape that eng.py expects, on the laboratory's calendar"""
    r=o.r[PRE:]; p=20000*np.exp(np.r_[0,np.cumsum(r.ravel())]); H=p[:-1]*np.exp(o.hh[PRE:].ravel()); L=p[:-1]*np.exp(o.ll[PRE:].ravel()); H=np.maximum(H,np.maximum(p[1:],p[:-1])); L=np.minimum(L,np.minimum(p[1:],p[:-1]))
    full=pd.date_range(CAL[0]-pd.Timedelta(days=PRE),CAL[-1]); g=pd.Series(180*np.exp(np.cumsum(o.g)),full)[o.ses]
    return NS(p=p,H=H,L=L,g=g,ir=o.ir[PRE:],fund=x['fund'],kd=o.kd[PRE:],km=np.minimum(o.km[PRE:],0),sh=np.zeros(DT),res=o.res[PRE:],cat=o.ir[PRE:],glow=o.glow[PRE:],x=None)
LONG=[13]
def make(w,gen,h,seed=1):
    s=[seed,gen,h]; o=GEN[gen](np.random.default_rng(s)); return shape(o,w,gen,np.random.default_rng(s+[1]),s)
# ---- check table
def stats(b,g,ses):
    """b daily log moves of Bitcoin, g gold's, ses sessions"""
    x=np.expm1(b); c=np.r_[0,np.cumsum(b)]; ac=lambda y,k:np.corrcoef(y[:-k],y[k:])[0,1]; u=np.abs(b); q=np.minimum(b*b,np.quantile(b*b,.995)); s=(c[30:-1]>c[:-31]).astype(float); y=x[30:]; m=s*y; wk=np.arange(len(b))//7; B=np.bincount(wk,b)[:-1]; G=np.bincount(wk,g)[:-1]
    gs=g[ses]; G2=np.cumsum(g); sg=pd.Series(G2); on=(sg.rolling(50).mean()>sg.rolling(200).mean()).shift(1,fill_value=False).values
    return {'swing % a year':100*x.std()*365**.5,'link of squares, lag 1':ac(q,1),'link of |moves|, lags 1-20':np.mean([ac(u,k) for k in range(1,21)]),'link of |moves|, lags 40-60':np.mean([ac(u,k) for k in range(40,61,4)]),'excess tails (kurtosis)':((b-b.mean())**4).mean()/b.var()**2-3,'worst day %':100*x.min(),'best day %':100*x.max(),'link of moves, lag 1':ac(b,1),'Bitcoin-gold link, weekly':np.corrcoef(B,G)[0,1],'gold swing %':100*gs.std()*252**.5,'Sharpe holding':x.mean()/x.std()*365**.5,'Sharpe 30-day trend':m.mean()/m.std()*365**.5,'timing: on less off, % a day':100*(y[s>0].mean()-y[s==0].mean()),'gold trend Sharpe':np.expm1(g[on]).sum()/len(g)/np.where(on,g,0).std()*365**.5 if on.sum()>50 else 0.}
def check(n=200,worlds=('neutral','noedge')):
    b=_day[a0:]; R={}; R['real 2020-25']=stats(b,hG[a0:],hS[a0:]); rr=pd.DataFrame([stats(_day[a:a+N3],hG[a:a+N3],hS[a:a+N3]) for a in range(a0,RN-N3,30)]); R['real, 3-year spans low']=rr.min(); R['real, 3-year spans high']=rr.max()
    i=RD.get_loc(T('2015-10-01')); R['real 2015-19']=stats(_day[i:a0],hG[i:a0],hS[i:a0])
    for w in worlds:
        for k in(1,2):
            z=pd.DataFrame([(lambda o:stats(o.r[W0:].sum(1),o.g[W0:],o.ses[W0:]))(make(w,k,h)[0]) for h in range(n)]); R[f'{w} G{k} median']=z.median(); R[f'{w} G{k} 1 in 10']=z.quantile(.1); R[f'{w} G{k} 9 in 10']=z.quantile(.9)
    return pd.DataFrame(R)
if __name__=='__main__':
    pd.set_option('display.width',260,'display.max_columns',30); print(check(int(sys.argv[1]) if len(sys.argv)>1 else 200).round(2).to_string())
