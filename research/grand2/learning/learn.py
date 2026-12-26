"""Round II C1/C2. Experts = 32 intraday signals, both signs. Uses nothing after June 2025."""
import numpy as np, json, glob, sys, os
from scipy.stats import norm
F='/home/user/w/data/r2/intraday/feat/'; C='/home/user/w/run/r2/experts.npz'
R=np.random.default_rng(20261224)
def build():
    G=[];T=[];DAY=[];XT=[];YT=[]
    months=sorted(f for f in os.listdir(F) if len(f)==11 and f>='2020-07')
    for f in months:
        z=np.load(F+f,allow_pickle=True); X=np.nan_to_num(z['X']); can=z['can']; ret=np.nan_to_num(z['ret']); ts=z['ts']
        X=X*can[:,:,None]; X=X-X.sum(1,keepdims=True)/np.maximum(can.sum(1),1)[:,None,None]*can[:,:,None]
        W=X/np.maximum(np.abs(X).sum(1,keepdims=True),1e-9)
        cs=np.cumsum(W,0); P=cs.copy(); P[8:]-=cs[:-8]; P/=8.                  # held 8 hours, opened in eighths
        g=np.einsum('tnf,tn->tf',P,ret); d=np.abs(np.diff(P,axis=0,prepend=P[:1]*0)).sum(1)
        d[:8]=np.minimum(d[:8],d[8:200].mean(0))
        dy=ts//86400; u,ix=np.unique(dy,return_inverse=True)
        gg=np.zeros((len(u),32));tt=np.zeros((len(u),32));np.add.at(gg,ix,g);np.add.at(tt,ix,d);G.append(gg);T.append(tt);DAY.append(u)
    G=np.concatenate(G);T=np.concatenate(T);DAY=np.concatenate(DAY)
    u,ix=np.unique(DAY,return_inverse=True);g=np.zeros((len(u),32));t=np.zeros((len(u),32));np.add.at(g,ix,G);np.add.at(t,ix,T)
    np.savez(C,g=g,t=t,day=u)
if not os.path.exists(C): build()
z=np.load(C);day=z['day'].astype('datetime64[D]');G0=z['g'];T0=z['t'];D0=int((day<np.datetime64('2023-01-01')).sum());L0=int((day<np.datetime64('2024-01-01')).sum())
print('days',len(day),'design',D0,'later from',L0,'turn a day',T0.mean().round(2))
def experts(g,t,c): return np.concatenate([g-c*t,-g-c*t],1)
def shr(m,s,n):                                             # shrink averages towards zero by their proof
    se=s/np.sqrt(np.maximum(n,1)); tau=np.maximum((m**2-se**2).mean(-1,keepdims=True),0); return m*tau/(tau+se**2+1e-18)
def norm1(w): s=w.sum(-1,keepdims=True); return np.where(s>0,w/np.maximum(s,1e-12),0)
def learners(E,D):
    """returns dict of day x expert weights; row t uses days < t"""
    n,k=E.shape;out={};c1=np.cumsum(E,0);c2=np.cumsum(E**2,0)
    m=c1[D-1]/D;s=np.sqrt(c2[D-1]/D-m**2);w=norm1(np.maximum(shr(m,s,D),0));out['FROZEN']=np.tile(w,(n,1))
    i=np.arange(1,n+1)[:,None];M=c1/i;S=np.sqrt(np.maximum(c2/i-M**2,1e-12));w=norm1(np.maximum(shr(M,S,i),0));out['EXPANDING']=np.vstack([w[:1]*0,w[:-1]])
    L=180;r1=c1.copy();r2=c2.copy();r1[L:]-=c1[:-L];r2[L:]-=c2[:-L];q=np.minimum(i,L);M=r1/q;S=np.sqrt(np.maximum(r2/q-M**2,1e-12));w=norm1(np.maximum(shr(M,S,q),0));out['ROLL']=np.vstack([w[:1]*0,w[:-1]])
    # BAYES: mean follows a slow random walk; yearly drift of the daily mean equal to .1 daily swings per root year
    v=E[:D].var(0);Q=v*(.1**2)/365;mu=np.zeros(k);P=v*(.1**2);W=np.zeros((n,k))
    for t in range(n):
        ok=mu/np.sqrt(P)>1.645;W[t]=np.where(ok,mu,0);P=P+Q;K=P/(P+v);mu=mu+K*(E[t]-mu);P=(1-K)*P
    out['BAYES']=norm1(W)
    lw=np.zeros(k+1);lw[-1]=np.log(k);W=np.zeros((n,k));sd=np.sqrt(v)
    for t in range(n):
        p=np.exp(lw-lw.max());p/=p.sum();W[t]=p[:k];lw[:k]+=.05*np.clip(E[t]/sd,-4,4);lw=np.log(.999*np.exp(lw-lw.max())/np.exp(lw-lw.max()).sum()+.001/(k+1))
    out['HEDGE']=W
    x=(out['FROZEN']*E).sum(1);mu0=max(x[:D].mean()*.5,1e-9);sg=x[:D].std();b=cus(mu0/sg);s=0;alive=np.ones(n);
    for t in range(D,n):
        alive[t]=s<b
        s=max(0,s+(mu0/2-x[t])/sg)
    a=np.minimum.accumulate(alive);out['KILL']=out['FROZEN']*a[:,None];return out
_c={}
def cus(d):
    d=round(float(d),3)
    if d in _c:return _c[d]
    r=np.random.default_rng(5);z=r.standard_normal((4000,1825));s=np.zeros(4000);mx=np.zeros(4000)
    for t in range(1825): s=np.maximum(0,s+d/2-(d+z[:,t]));mx=np.maximum(mx,s)
    _c[d]=np.quantile(mx,1-.632);return _c[d]
def score(x): return x.mean()/max(x.std(),1e-9)*np.sqrt(365) if x.std()>0 else 0.
def block(x,B=30,n=4000):
    T=len(x);k=T//B+1;ix=(R.integers(0,T,(n,k))[:,:,None]+np.arange(B)).reshape(n,-1)[:,:T]%T;return x[ix].mean(1)
res={}
cost=3e-4
# ---- clone worlds
raw=G0-G0[:].mean(0); K8=np.argsort(-np.abs(G0[:D0].mean(0)/G0[:D0].std(0)))[:8]; sd=G0[:D0].std(0)
worlds={}
N=len(day)
for name in ['steady','none','dying','reversing','on and off','false burst','double costs']:
    acc={}
    for r in range(30):
        k=N//30+1;ix=(R.integers(0,N,k)[:,None]+np.arange(30)).ravel()[:N]%N;g=raw[ix].copy();t=T0[ix];pl=np.zeros(N)
        a=.12                                            # planted daily average in units of the signal's daily swing
        if name in('steady','double costs'):pl[:]=a
        if name=='dying':pl[:]=a;pl[L0-180:]=0
        if name=='reversing':pl[:]=a;pl[L0-180:]=-a
        if name=='on and off':pl=a*((np.arange(N)//270)%2==0)
        if name=='false burst':pl[D0-150:D0]=2*a
        g[:,K8]+=pl[:,None]*sd[K8]+ cost*t[:,K8]*np.sign(1)*(np.abs(pl)[:,None]>0)
        cc=np.where(np.arange(N)>=L0,2*cost,cost)[:,None] if name=='double costs' else cost
        E=experts(g,t,cc);E=E/E[:D0].std(0);
        for q,w in learners(E,D0).items(): x=(w*E).sum(1)[L0:];acc.setdefault(q,[]).append((score(x),x.mean()*365,w[L0:].sum(1).mean()))
    worlds[name]={q:dict(sharpe=round(float(np.mean([a[0] for a in v])),2),active=round(float(np.mean([a[2] for a in v])),2)) for q,v in acc.items()}
    print(name,worlds[name],flush=True)
res['worlds']=worlds
# ---- real
for lab,c in [('cost .03% a side',cost),('double cost',2*cost),('no cost',0.)]:
    E=experts(G0,T0,c);E=E/E[:D0].std(0);W=learners(E,D0);o={}
    X={q:(w*E).sum(1) for q,w in W.items()}
    for q,x in X.items():
        s0=x[D0:].std() or 1
        o[q]={'2023':round(score(x[D0:L0]),2),'2024 to June 2025':round(score(x[L0:]),2),'2024':round(score(x[L0:L0+366]),2),'2025':round(score(x[L0+366:]),2),'active':round(float(W[q][L0:].sum(1).mean()),2)}
    # same swing: scale both by FROZEN's design swing of the portfolio
    s=X['FROZEN'][:D0].std();d=(X['BAYES']-X['FROZEN'])[L0:]/s*.10/np.sqrt(365);b=block(d);bb=(X['BAYES'][L0:])/s*.10/np.sqrt(365);b2=block(bb)
    o['test']=dict(diff_points_a_year_at_10pct_swing=round(d.mean()*36500,2),se=round(b.std()*36500,2),p=round(float(1-norm.cdf(d.mean()/b.std())),4),bayes_itself=round(bb.mean()*36500,2),bayes_se=round(b2.std()*36500,2))
    res[lab]=o;print(lab,json.dumps(o),flush=True)
# ---- stop rules on MINT's own incomes
import pandas as pd
a=pd.read_csv('/home/user/w/run/front/candidate_daily.csv',index_col=0,parse_dates=True);g=pd.read_csv('/home/user/w/run/front/regulated_daily.csv',index_col=0,parse_dates=True);f=pd.read_csv('forced/out/daily.csv',index_col=0,parse_dates=True)
ser={'funding book':a['income book']-a['T-bills'],'regulated reserve':g['regulated reserve']-a['T-bills'],'crash buying F':f['net']}
o={}
for nme,x in ser.items():
    x=x.dropna();x=x[x.index<'2025-07-01'];D=int((x.index<'2022-01-01').sum());e=x.values[:,None]/x.values[:D].std();W=learners(e,D);y=x.values
    o[nme]={'keep points a year since 2022':round(y[D:].mean()*36500,2),**{q:dict(points=round(float((W[q][D:,0]*y[D:]).mean()*36500),2),active=round(float(W[q][D:].mean()),2)) for q in('BAYES','KILL','ROLL')}}
res['stop rules on own incomes']=o;print(json.dumps(o,indent=0))
json.dump(res,open('learning/out/learn.json','w'),indent=1)
