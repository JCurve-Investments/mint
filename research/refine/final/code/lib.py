"""Shared: candidate series, planning simulator (review B's logic), costs. Cut at 30 June 2025."""
import os,sys,json,warnings; warnings.filterwarnings('ignore'); os.environ.setdefault('E8_RAW','/tmp/e8/raw'); sys.dont_write_bytecode=True; R0='/home/user/mint/research/refine/'
sys.path[:0]=[R0+'alloc/code',R0+'safe/code']
import c6_combos as C6
from base2 import *; from safelib import run
OUT=R0+'final/out/'; A,Z='2020-01-01','2025-06-26'
def save(n,o): json.dump(clean(o),open(OUT+n+'.json','w'),indent=1)
P=pd.read_csv(R0+'safe/out/candidates_safe_daily.csv',index_col=0,parse_dates=True); L_=pd.read_csv(R0+'safe/out/candidates_safe_long_daily.csv',index_col=0,parse_dates=True); AL=pd.read_csv(R0+'alloc/out/candidates_daily.csv',index_col=0,parse_dates=True); assert P.index.max()<END and L_.index.max()<END and AL.index.max()<END
D=P.index; TBl=P['T-bills']; mo,mr='MINT + 200-day original','MINT + 200-day refined'
# one gold price for every candidate: the gold fund's own closes (as the GROWTH and CORE records use), its .40% fee put back so that each form pays its own
_H=FB.mixes()[2]; MF=real(.03); _g=_H.X.gld(); _g=_g*np.exp(.004/365*(_g.index-_g.index[0]).days.values); MF.pg=_g.reindex(MF.days,method='ffill').values; MF.dec=MF.days.isin(_g.index); WF=_H.X.gold_hold().reindex(MF.days).fillna(0).values
SAFE=dict(kap=.16,trig=.05,settle=1,fs=.0005,cfee=.0025,coll=2,every=24,off=0); FO=lambda c:K.ledger(MF,c['wb'],WF,'recorded').total.reindex(D); FR=lambda c:run(MF,c['wb'],WF,**SAFE)[1].reindex(D); M2F=FR(m2)
S={'Original Best MINT':FO(m1),'Refined Best MINT':FR(m1),'Original CORE':P['CORE original'],'Refined CORE':P['CORE refined'],'Original GROWTH':P['GROWTH original'],'Refined GROWTH':P['GROWTH refined'],
 'Full trend + crash orders':P['GROWTH refined']+.1*(M2F-TBl),'Refined CORE, no insurance fund':AL['CORE refined, no insurance fund'],'60% refined MINT + 200-day':.6*M2F+.4*TBl}
# ---- planning simulator: trend excess (belief at full size, income taken off in proportion to risk), side incomes at their levels
_v=lambda M,c:np.nan_to_num(np.hypot(.5*np.asarray(c['wb'])[::4]*btc_vol(M)[::4],.5*np.r_[0,np.asarray(c['wg'])[:-1]]*gold_vol(M)))
RISK={'M':pd.Series(_v(M3,m1),M3.days),'L':pd.Series(_v(M3,m2),M3.days)}
SPEC={ # trend share, which rule, crash dollars, reserve, insurance fund, saving on the account, trend series long, short
 'Original Best MINT':(1.,'M',0,0,0,0.),'Refined Best MINT':(1.,'M',0,0,0,.5),'Original CORE':(.6,'L',.1,.2,.1,0.),'Refined CORE':(.6,'L',.1,.2,.1,.3),'Original GROWTH':(.9,'L',.1,0,0,0.),'Refined GROWTH':(.9,'L',.1,0,0,.45),
 'Full trend + crash orders':(1.,'L',.1,0,0,.5),'Refined CORE, no insurance fund':(.6,'L',.1,.2,0,.3),'60% refined MINT + 200-day':(.6,'L',0,0,0,.3)}
xk=((KC-.1*TB)-(KC-.1*TB)[A:Z].mean())[A:Z].values; xr=(xR-xR[A:Z].mean())[A:Z].values; xc=(xC-xC[A:Z].mean())[A:Z].values; t20=TB[A:Z].values; BILL=100*np.expm1(np.log1p(TB[A:Z]).mean()*365)
COREX=((P['CORE original']-KC-.2*RES-.1*CAT)[A:Z]-.6*TB[A:Z]).values              # CORE's trend part above T-bills
def shapes(spec,core=False):
    w,k,*_=spec; nm={'M':'MINT refined (two funds)','L':mr}[k]; r=rf(M3)['2015-10-01':Z]; x=(L_[nm].reindex(r.index)-r).values*w; q=RISK[k].reindex(r.index).values; a=(x,q/q.mean(),r.values); y=(P[nm][A:Z]-TBl[A:Z]).values*w; q=RISK[k][A:Z].values; b=(y,q/q.mean(),t20)
    if core: c=COREX.std()/y.std(); a=(x*c,a[1],a[2]); b=(COREX,b[1],b[2])
    return a,b
@njit(cache=True)
def _go(J,K,x,q,tr,lvl,kk,rr,sv,cash,wk,wr,wc,hz,sd,sl):
    B,N=J.shape; o=np.empty((B,2*len(hz)))
    for b in range(B):
        e=pk=f=0.; j=0
        for i in range(N):
            d=J[b,i]; s=K[b,i]; e+=np.log1p(cash[d]+x[d]-tr*q[d]+lvl[b]*q[d]+sv[b]+(wk*kk[s,0]+kk[s,3]*0.+rr[b,0]*wk)+wr*(kk[s,1]+rr[b,1])+wc*(kk[s,2]+rr[b,2]))
            for m in range(sd.shape[1]):
                if sd[b,m]==i: e+=np.log(1-sl[m])
            pk=max(pk,e); f=max(f,pk-e)
            while j<len(hz) and i==hz[j]-1: o[b,2*j]=100*(np.exp(e*365/(i+1))-1); o[b,2*j+1]=100*(1-np.exp(-f)); j+=1
    return o
SIDE=np.c_[xk/.1,xr,xc,xc*0]
def plan(spec,B=6000,hz=(2008,3650),fail=None,core=False,seed=5,mid=14.,sd=4.6,crash_lv=(0.,1.)):
    """returns [return, fall] per horizon, stacked over the two record shapes. fail: list of (yearly chance, loss as a share)"""
    w,k,kr,re,ca,sav=spec; O=[]; hz=np.array(hz); N=hz[-1]; 
    for h,(x,q,cash) in enumerate(shapes((w or 1e-9,k),core)):
        g=np.random.default_rng(seed+h); b=B//2; J=((g.integers(0,len(x),(b,N//91+1))[...,None]+np.arange(91))%len(x)).reshape(b,-1)[:,:N]; K=((g.integers(0,len(t20),(b,N//91+1))[...,None]+np.arange(91))%len(t20)).reshape(b,-1)[:,:N] if len(x)!=len(t20) else J
        s2=(x.std()*365**.5/max(w,1e-9))**2; Lv=np.maximum(g.normal(mid,sd,b),-50)/100; lvl=w*(np.log1p(Lv)+s2/2-cash.mean()*365)/365; u=g.uniform(0,1,(b,3)); rr=np.c_[(crash_lv[0]+u[:,0]*(crash_lv[1]-crash_lv[0]))/.1,u[:,1]*1.,u[:,2]*6.]/36500; sv=np.where(sav>0,g.triangular(0,.5,1.2,b)*sav/.566,0.)/36500    # middle about sav, range 0 to 1.2 (times the trend share)
        F=fail or []; dd_=np.full((b,max(len(F),1)),-1,np.int64); sl=np.zeros(max(len(F),1))
        for m,(p,l) in enumerate(F): dd_[:,m]=(g.exponential(1/p,b)*365).astype(np.int64); sl[m]=l
        O.append(_go(J,K,x,q,x.mean(),lvl,SIDE,rr,sv,cash,float(kr),float(re),float(ca),hz,dd_,sl))
    return np.vstack(O)
qq=lambda z,a=(.5,.05,.95):[float(np.quantile(z,p)) for p in a]
