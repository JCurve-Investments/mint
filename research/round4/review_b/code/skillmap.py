# Claim 5: own map of needed accuracy, 5-day Bitcoin forecast. MINT's prices, costs and account from the bench; forecast, sizing and scoring are mine.
import os,sys,json; os.environ['E8_RAW']='/tmp/e8/raw'; sys.path.insert(0,'/home/user/mint/research/refine/bench'); from dd import *
from types import SimpleNamespace as NSx
M=real(); n6=len(M.r6); sig=btc_sig(M); vol6=np.maximum(np.nan_to_num(btc_vol(M),nan=.04),.008); s6=vol6/2; c=rf(M); st=np.repeat(M.days>=START,4)
r0=M.r6.copy(); mu_out=r0[(sig==0)&st].mean()
def world(k,flat=True):
    r=r0-k*s6*sig; 
    if flat: r=r-np.where(sig==0,mu_out,0)   # no reward outside the signals
    N=NSx(**vars(M)); N.r6=r; return N
W0=mint(M); lo,hi=-.05,.3
for _ in range(30):
    k=(lo+hi)/2; a=account(world(k),W0); lo,hi=(k,hi) if cagr(a)>.12 else (lo,k)
P=world(k); base=account(P,W0); on=(sig>0)&st; ST=(P.r6[on]/s6[on]).mean()*1460**.5; J=boot(len(base),1200,91,5)[:,:22*91]
F0=np.median(mdd(base.values[J])); print('MINT plan %.1f%%, typical fall %.1f in %.1f years, reward believed in a trend (Sharpe) %.2f'%(100*cagr(base),100*F0,J.shape[1]/365,ST))
def fut(h): # sum of the next h 6-hour returns in units of their swing
    q=np.r_[0,np.cumsum(P.r6)]; i=np.minimum(np.arange(n6)+h,n6); y=(q[i]-q[:n6])/(vol6*(h/4)**.5); return y/y[st].std()
def clue(y,h,r,seed): e=np.convolve(np.random.default_rng(seed).standard_normal(n6+h),np.ones(h),'valid')[:n6]; e/=e.std(); return r*y+(1-r*r)**.5*e
def hold(y,h,r,seed,conf=1.,short=False):
    z=clue(y,h,r,seed) if r<1 else y; risk=.4*(ST*sig+conf*r*z*(1460/h)**.5)/ST      # yearly swing wanted; .4 when only the trend speaks
    size=np.minimum(np.maximum(risk,0)/(vol6*365**.5),1); return btc_hold(M,sig=np.ones(n6),size=size)
def score(wb): 
    x=account(P,dict(wb=wb,wg=W0['wg'])); return x
J=J[:500]
@njit(cache=True)
def _med(x,c,k,J,want):
    B,n=J.shape; o=np.empty(B); sp=max(k-1,0)*.015/365
    for b in range(B):
        e=pk=1.;d=0.
        for i in range(n):
            q=J[b,i]; e*=1+c[q]+k*(x[q]-c[q])-sp
            if e>pk: pk=e
            elif 1-e/pk>d: d=1-e/pk
        o[b]=d if want==0 else e**(365/n)-1
    return np.median(o)
def atfall(x,F,kmax=3.):
    a,b=np.asarray(x,float),np.asarray(c,float); lo,hi=.005,kmax
    if _med(a,b,kmax,J,0)<=F: k=kmax
    else:
        for _ in range(14): k=(lo+hi)/2; lo,hi=(k,hi) if _med(a,b,k,J,0)<F else (lo,k)
    return 100*_med(a,b,k,J,1),k
B0,_=atfall(base,F0); out={}
for nm,h,G in (('5 days',20,(0,.04,.06,.08,.10,.12,.15,.2,.25,.3,.4,.5,.6,.8,1)),('1 day',4,(0,.02,.04,.06,.08,.12,.2,.3,.4,.5,.6,.8,1))):
    y=fut(h); T=[]
    for r in G:
        q=[]
        for sd in range(1 if r in(0,1) else 8):
            wb=W0['wb'] if r==0 else hold(y,h,r,sd); x=score(wb); q.append([atfall(x,F0)[0]-B0]+[atfall(x,f)[0] for f in (F0,.10,.05,.01)])
        T.append([r]+list(np.mean(q,0).round(2))); print(nm,'link',r,'gain at same fall %.2f | return at own fall %.1f, at 10: %.1f, 5: %.1f, 1: %.1f'%tuple(T[-1][1:]),flush=True)
    T=np.array(T); out[nm]=T.tolist(); need=lambda col,v: float(np.interp(v,np.maximum.accumulate(T[:,col]),T[:,0])) if T[:,col].max()>=v else None
    print(nm,'needed link for +1/+2/+5:',[need(1,v) for v in (1,2,5)],'30%% at own fall/10/5/1:',[need(k,30) for k in (2,3,4,5)])
# a perfect 5-day SUM, updated every 6 hours, is a perfect 6-hour forecast after five days: F(t)-F(t-1)=r(t+5d)-r(t)
R5=np.convolve(P.r6,np.ones(20),'valid'); rec=np.full(n6,np.nan); rec[:20]=P.r6[:20]
for t in range(1,len(R5)): rec[t+19]=R5[t]-R5[t-1]+P.r6[t-1]
print('largest error of the decoded 6-hour returns',np.nanmax(np.abs(rec-P.r6)))
wd=np.repeat(np.add.reduceat(rec,np.arange(0,n6,4))>2*.0016+0,4)*1.*.85; x=score(wd); print('perfect 5-day forecast decoded into daily moves, long or out: return at typical fall 1%%: %.1f (size %.2f), at own fall %.0f'%(*atfall(x,.01),atfall(x,F0)[0]))
# gold half at plan keeps its fall; Bitcoin half only
json.dump(out,open('/home/user/mint/research/round4/review_b/out/skillmap.json','w'))
# formula
print('formula: years = (1.645+.842)^2/(N r^2) = %.2f/(N r^2)'%((1.645+.8416)**2)); g=np.random.default_rng(1)
for N,r in ((13,.1),(50,.05),(244,.05),(73,.12)):
    Y=6.18/(N*r*r); m=int(round(N*Y)); f=0
    for _ in range(4000): a=g.standard_normal(m); b=r*a+(1-r*r)**.5*g.standard_normal(m); q=a*b; f+=q.mean()/q.std()*m**.5>1.645
    print('N',N,'link',r,'years %.0f'%Y,'found',f/4000,end=' | ')
for df in (4,3): # fat-tailed, clustered swings
    N,r=73,.12; m=int(6.18/r**2); f=0
    for _ in range(4000): v=np.exp(np.repeat(g.standard_normal(m//20+1)*.5,20)[:m]); a=g.standard_normal(m); b=(r*a+(1-r*r)**.5*g.standard_t(df,m)/(df/(df-2))**.5)*v; q=a*b; f+=q.mean()/q.std()*m**.5>1.645
    print('fat tails, moving swing, t',df,'found',f/4000)
for S,v in ((.32,1),(.78,5)): print('Sharpe',S,'-> N r^2',round(S*S,3))
