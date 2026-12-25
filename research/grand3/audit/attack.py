"""Attacks on the learner claim. `team` = the team's own formulas re-typed after reading learn.py, on the team's expert file (run/r2/experts.npz) or on mine."""
import numpy as np,pandas as pd,json,sys
from own import *
OUT={}
def norm1(w): s=w.sum(-1,keepdims=True); return np.where(s>0,w/np.maximum(s,1e-12),0)
def shr(m,s,n): se=s/np.sqrt(n);tau=max((m**2-se**2).mean(),0);return m*tau/(tau+se**2+1e-18)
def tfroz(x,D,start=0): y=x[start:D];return norm1(np.maximum(shr(y.mean(0),y.std(0),len(y)),0))
def tbayes(x,D,bel=.95,p=.1,q=.1,lagw=0):
    v=x[:D].var(0); T,k=x.shape;mu=np.zeros(k);P=v*p*p;Q=v*q*q/365;W=np.zeros((T+1,k));z=norm.ppf(bel)
    for t in range(T):
        W[t]=np.where(mu/np.sqrt(P)>z,mu,0);P=P+Q;K=P/(P+v);mu=mu+K*(x[t]-mu);P=(1-K)*P
    W[T]=np.where(mu/np.sqrt(P)>z,mu,0); W=norm1(W)
    if lagw==1: return np.vstack([W[:1]*0,W[:T-1]])
    return W[1:] if lagw==-1 else W[:T]
def cusb(d,n=4000,T=1825,q=1-.632,_c={}):
    d=round(float(d),3)
    if d not in _c:
        z=np.random.default_rng(5).standard_normal((n,T));s=np.zeros(n);mx=np.zeros(n)
        for t in range(T): s=np.maximum(0,s+d/2-(d+z[:,t]));mx=np.maximum(mx,s)
        _c[d]=np.quantile(mx,q)
    return _c[d]
def rules(f,D):
    """f = daily FROZEN paper book; on/off for each day t from days < t, live from day D. dict of arrays"""
    T=len(f);r={};c=np.r_[0,np.cumsum(f)];sg=f[:D].std();s10=.10/np.sqrt(Y)/sg
    for L in (60,90,180,365):
        a=np.zeros(T);a[L:]=(c[L:T]-c[:T-L])>0;r[f'mean of last {L} days above 0']=a
    e=c[:-1]*s10                                   # paper wealth in units of a 10% swing, to yesterday
    for X in (.05,.10,.15):
        a=np.ones(T);b=np.ones(T);on=True;pk=e[D];pk2=e[D];on2=True
        for t in range(D,T):
            pk=max(pk,e[t]); 
            if pk-e[t]>X: on=False
            a[t]=on
            pk2=max(pk2,e[t])
            if on2 and pk2-e[t]>X: on2=False;tr=t
            if not on2 and t-tr>=90 and e[t]-e[t-90]>0: on2=True;pk2=e[t]
            b[t]=on2
        r[f'stop for good after a fall of {X:.0%}']=a;r[f'stop after {X:.0%}, back when 90 days are up']=b
    m0=max(f[:D].mean()*.5,1e-9);b=cusb(m0/sg);s=0;a=np.ones(T);on=1
    for t in range(D,T):
        if s>=b:on=0
        a[t]=on;s=max(0,s+(m0/2-f[t])/sg)
    r['CUSUM (team KILL)']=a;return r
z=np.load('/home/user/w/run/r2/experts.npz');dT=pd.to_datetime(z['day'].astype('datetime64[D]'))
def team(c=3e-4): return dT,np.concatenate([z['g']-c*z['t'],-z['g']-c*z['t']],1)
d,E=team();D=int((d<'2023-01-01').sum());L0=int((d<'2024-01-01').sum());SD=E[:D].std(0);x=E/SD;N=len(x)
wF=tfroz(x,D);f=x@wF;U=.10/np.sqrt(Y)/f[:D].std()          # team scaling: one constant from FROZEN's design years
W=tbayes(x,D);b=(W*x).sum(1)
def show(k,a): OUT[k]=a;print(k,json.dumps(a),flush=True)
part=sys.argv[1:] if __name__=='__main__' and sys.argv[1:] else ['none']
if '1' in part:
    show('replica of the team',dict(diff=stat((b-f)[L0:]*U),bayes=stat(b[L0:]*U),frozen=stat(f[L0:]*U),swing_real=[round(float(v[L0:].std()*np.sqrt(Y)*U*100),1) for v in (b,f)]))
    show('cash against FROZEN',stat(-f[L0:]*U)); show('BAYES against cash, 2024 on',stat(b[L0:]*U)); show('BAYES against half FROZEN',stat((b-.5*f)[L0:]*U))
    g=np.concatenate([z['g'],-z['g']],1)/SD; show('FROZEN 2024 on: before costs / cost bill',[stat((g@wF)[L0:]*U),round(float(((g-x)@wF)[L0:].mean()*Y*U*100),1)])
    on=W.sum(1)>0; FN=[l for l in open('/home/user/w/r/research/grand2/intraday/code/feats.py') if l.startswith('FN=')][0]; FN=eval(FN[3:]); nm=[a+'+' for a in FN]+[a+'-' for a in FN]
    show('last day BAYES held anything; share of days 2023, 2024 on',[str(d[on][-1])[:10],round(float(on[D:L0].mean()),2),round(float(on[L0:].mean()),2)])
    show('FROZEN weights',{nm[i]:round(float(wF[i]),3) for i in np.argsort(-wF)[:14] if wF[i]>0})
    show('BAYES average weight 2023',{nm[i]:round(float(W[D:L0,i].mean()),3) for i in np.argsort(-W[D:L0].mean(0))[:8]})
    show('by period, points BAYES / FROZEN',{f'{a}..{e}':[stat(v[(d>=a)&(d<=e)]*U) for v in (b,f)] for a,e in [('2023-01-01','2023-06-30'),('2023-07-01','2023-12-31'),('2024-01-01','2024-12-31'),('2025-01-01','2025-06-30'),('2023-01-01','2025-06-30')]})
    C=np.corrcoef(x[:, np.flatnonzero(wF>0)].T); ev=np.linalg.eigvalsh(C); show('separate bets among FROZEN experts (participation)',[int((wF>0).sum()),round(float(ev.sum()**2/(ev**2).sum()),1)])
if '2' in part:
    r={}
    for bel in (.5,.8,.9,.95,.99): q=(tbayes(x,D,bel)*x).sum(1);r[f'belief {bel}']=[stat((q-f)[L0:]*U),stat(q[L0:]*U),stat(q[D:L0]*U)['pts'],stat(q[D:L0]*U)['sr']]
    for p in (.05,.1,.2,.4): 
        for dr in (0.,.05,.1,.2,.4): q=(tbayes(x,D,.95,p,dr)*x).sum(1);r[f'prior {p} drift {dr}']=[stat((q-f)[L0:]*U),stat(q[L0:]*U),stat(q[D:L0]*U)['pts'],stat(q[D:L0]*U)['sr']]
    for l,n in ((1,'weights one day later'),(-1,'CHEAT weights know the day')): q=(tbayes(x,D,lagw=l)*x).sum(1);r[n]=[stat((q-f)[L0:]*U),stat(q[L0:]*U),stat(q[D:L0]*U)['pts'],stat(q[D:L0]*U)['sr']]
    for k,v in r.items(): show(k,v)
if '3' in part:
    st=pd.date_range('2021-07-01','2024-01-01',freq='6MS')
    for s in st:
        i=int((d<s).sum());e=int((d<s+pd.DateOffset(months=18)).sum());y=E/E[:i].std(0);w=tfroz(y,i);ff=y@w;u=.10/np.sqrt(Y)/ff[:i].std();bb=(tbayes(y,i)*y).sum(1);R=rules(ff,i)
        show('freeze before '+str(s)[:10]+', next 18 months',dict(diff=stat((bb-ff)[i:e]*u),BAYES=stat(bb[i:e]*u)['pts'],FROZEN=stat(ff[i:e]*u)['pts'],**{k:round(float((v*ff)[i:e].mean()*Y*u*100),1) for k,v in R.items()}))
if '4' in part:
    fam={'premium and funding':[17,18,19,20,21,22,23,24,25],'flow':[8,9,10,11,12],'reversal':list(range(8)),'peers':[13,14,15,16],'rest':[26,27,28,29,30,31]}
    for k,v in list(fam.items())+[('PREM1+PREM12',[17,18])]:
        for lab,keep in (('without ',[i for i in range(32) if i not in v]),('only ',v)):
            j=np.r_[keep,np.array(keep)+32];y=x[:,j];w=tfroz(y,D);ff=y@w;u=.10/np.sqrt(Y)/max(ff[:D].std(),1e-9)
            if w.sum()==0: show(lab+k,'FROZEN empty');continue
            bb=(tbayes(y,D)*y).sum(1);show(lab+k,dict(diff=stat((bb-ff)[L0:]*u),BAYES=stat(bb[L0:]*u)['pts'],FROZEN=stat(ff[L0:]*u)['pts'],y2023=[stat(q[D:L0]*u)['pts'] for q in (bb,ff)]))
if '5' in part:
    R=rules(f,D);R['BAYES']=None
    for k,v in R.items():
        q=b if v is None else v*f
        show(k,dict(against_FROZEN_2024on=stat((q-f)[L0:]*U),itself=stat(q[L0:]*U)['pts'],y2023=stat(q[D:L0]*U)['pts'],all_since_2023=stat(q[D:]*U),fall=fall(q[D:]*U),BAYES_less_this_since_2023=stat((b-q)[D:]*U)))
if __name__=='__main__': json.dump(OUT,open('/home/user/w/r/research/grand3/audit/out/attack_'+''.join(part)+'.json','w'),indent=1)
