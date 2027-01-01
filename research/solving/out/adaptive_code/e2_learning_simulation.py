"""E2. When does learning which source to back pay? Made-up streams only, no market data.
Each decision's outcome = true link rho (0 if false or dead) + noise of size 1. K sources, D independent decisions a year each.
A share `false` never worked. A real one dies in any month with yearly chance h and then pays 0 for good.
Score = yearly reward (Sharpe) at equal risk: sqrt(12)*mean / rms, pooled over histories. +0.10 = +1 point a year at a 10% swing."""
import numpy as np, pandas as pd, itertools
OUT='/home/user/solve/out/'
def sim(K,D,rho,false=.5,h=.15,S=600,Y=10,rc=0.,seed=0,style=0.):
    r=np.random.default_rng([seed,K,int(D),int(rho*1000),int(false*100),int(h*100),int(rc*100),int(style*100)])
    M=Y*12; n=D/12; hm=1-(1-h)**(1/12)
    real=r.random((S,K))>=false
    death=r.geometric(hm,(S,K)) if h>0 else np.full((S,K),10**6)
    if style>0:  # all real ones can also die together
        death=np.minimum(death,r.geometric(1-(1-style)**(1/12),(S,1)))
    t=np.arange(1,M+1)[None,:,None]; alive=real[:,None,:]&(death[:,None,:]>t)
    X=alive*rho*n+np.sqrt(n)*(np.sqrt(1-rc)*r.standard_normal((S,M,K))+np.sqrt(rc)*r.standard_normal((S,M,1)))
    return X,alive,n,hm
L=('ideal','two-state','own','pooled','pooled-share')
def learners(X,n,hm,rho,false):
    """ideal: knows the true link size, false share and death rate, so no learner can do better on average (upper limit).
    two-state: same logic but always ASSUMES link .05, half false, 15% deaths a year.
    own: each source judged on its own fading record, starting from a modest guess (.03 +- .03).
    pooled: the family average is learned too and each source is shrunk toward it. pooled-share: the same, always fully invested."""
    S,M,K=X.shape; W={k:np.zeros((S,M,K)) for k in L}
    p=np.full((S,K),1-false); q=np.full((S,K),.5); h2=1-.85**(1/12); g0,t2=.03,.03**2
    sx=np.zeros((S,K)); sn=0.; ssq=0.; dec=.5**(1/36)     # fading memory, 3-year half life
    def upd(p,x,r,hm):
        lr=np.exp(np.clip(r*x-r*r*n/2,-50,50)); p=p*lr/(p*lr+1-p); return p*(1-hm)
    for m in range(M):
        W['ideal'][:,m]=p; W['two-state'][:,m]=q
        if m==0: W['own'][:,m]=g0; W['pooled'][:,m]=g0; W['pooled-share'][:,m]=1/np.sqrt(K)
        else:
            mean=sx/sn; v=ssq/sn**2
            W['own'][:,m]=np.clip(g0+(mean-g0)*t2/(t2+v),0,None)
            # spread between sources: estimate from the data, blended with the starting guess (weight of 5 sources)
            obs=np.clip(mean.var(1,ddof=1,keepdims=True)-v,0,None) if K>1 else np.full((S,1),t2)
            b2=(5*t2+(K-1)*obs*(1 if K>1 else 0))/(5+K-1)
            vg=(b2+v)/K; gm=mean.mean(1,keepdims=True); gm=g0+(gm-g0)*t2/(t2+vg)
            w=np.clip(gm+(mean-gm)*b2/(b2+v),0,None); W['pooled'][:,m]=w
            z=np.sqrt((w**2).sum(1,keepdims=True)); W['pooled-share'][:,m]=np.where(z>1e-9,w/np.maximum(z,1e-9),1/np.sqrt(K))
        x=X[:,m]; p=upd(p,x,rho,hm); q=upd(q,x,.05,h2)
        sx=sx*dec+x; sn=sn*dec+n; ssq=ssq*dec**2+n
    return W
def score(w,X,a,b,n,rc):
    if rc: ww=np.sqrt((w**2).sum(2)*(1-rc)+rc*w.sum(2)**2)
    else: ww=np.sqrt((w**2).sum(2))
    pnl=(w*X).sum(2)/np.sqrt(n); mu=pnl[:,a:b].mean(); rms=np.sqrt((ww[:,a:b]**2).mean()); return np.sqrt(12)*mu/(rms+1e-12)
def run(**k):
    rho,false=k['rho'],k.get('false',.5); X,al,n,hm=sim(**k); W=learners(X,n,hm,rho,false); K=k['K']; rc=k.get('rc',0)
    # expected (noise-free) payoff: same weights, true means - removes luck from the score
    E=al*rho*n; W['equal']=np.ones_like(X); out=dict(K=K,D=k['D'],rho=rho,false=false,h=k.get('h',.15),rc=rc,style=k.get('style',0))
    for nm,(a,b) in {'y3':(24,36),'y10':(108,120),'c3':(0,36),'c10':(0,120)}.items():
        e=score(W['equal'],E,a,b,n,rc); out['equal_'+nm]=e
        for l in L: out[f'{l}_gain_{nm}']=score(W[l],E,a,b,n,rc)-e
    # one owner lives one history: how often does the pooled learner beat equal in total over 10 years (each history at equal risk)?
    for l in L:
        f=lambda w:(w*X).sum(2)[:, :].sum(1)/np.sqrt((w**2).sum((1,2))+1e-12)
        out[l+'_beats_equal_10y']=(f(W[l])>f(W['equal'])).mean()
    return out
rows=[]
for K,D,rho in itertools.product((1,2,5,10,20,50,100),(12,52,250,1000),(.02,.05,.10)):
    rows.append(run(K=K,D=D,rho=rho,S=800 if K<50 else 300))
base=pd.DataFrame(rows)
sens=[]
for nm,kw in {'no false, no death':dict(false=0.,h=0.),'no false, deaths 15%':dict(false=0.,h=.15),'80% false':dict(false=.8,h=.15),'false but never die':dict(false=.5,h=0.),'shared shocks .2':dict(rc=.2),'whole style can die 10% a year':dict(style=.1)}.items():
    for K,D,rho in itertools.product((2,10,20,50),(52,250),(.05,.10)):
        o=run(K=K,D=D,rho=rho,S=600,**kw); o['case']=nm; sens.append(o)
sens=pd.DataFrame(sens); base.round(3).to_csv(OUT+'adaptive_e2_grid.csv',index=False); sens.round(3).to_csv(OUT+'adaptive_e2_sensitivity.csv',index=False)
pd.set_option('display.width',220,'display.max_rows',500)
for l in L:
    for y in('c3','c10'):
        print(l,y,'gain in yearly reward over equal'); print(base.pivot_table(index=['rho','D'],columns='K',values=f'{l}_gain_{y}').round(2).to_string())
print('equal c10'); print(base.pivot_table(index=['rho','D'],columns='K',values='equal_c10').round(2).to_string())
print('two-state beats equal'); print(base.pivot_table(index=['rho','D'],columns='K',values='two-state_beats_equal_10y').round(2).to_string()); print('pooled beats equal'); print(base.pivot_table(index=['rho','D'],columns='K',values='pooled_beats_equal_10y').round(2).to_string())
print(sens[['case','K','D','rho','equal_c10','ideal_gain_c3','two-state_gain_c3','pooled_gain_c3','ideal_gain_c10','two-state_gain_c10','own_gain_c10','pooled_gain_c10','pooled-share_gain_c10','pooled_beats_equal_10y']].round(2).to_string())
# smallest D per source at which the 10 (3) year cumulative gain reaches +.10, by interpolation on a finer grid
need=[]
Ds=(6,12,25,52,100,250,500,1000,2500,5000)
for rho in(.02,.05,.10):
    for K in(1,2,5,10,20,50):
        g=[run(K=K,D=D,rho=rho,S=800 if K<50 else 300,seed=7) for D in Ds]
        for l in('ideal','two-state','pooled'):
            for y in('c3','c10'):
                v=[q[f'{l}_gain_{y}'] for q in g]; ok=[d for i,d in enumerate(Ds) if all(z>=.1 for z in v[i:])]
                need.append(dict(rho=rho,K=K,learner=l,horizon=y,decisions_needed=ok[0] if ok else np.inf))
need=pd.DataFrame(need); need.to_csv(OUT+'adaptive_e2_needed.csv',index=False); print(need.pivot_table(index=['learner','horizon','rho'],columns='K',values='decisions_needed',aggfunc='first').to_string())
# ---- noticing a dead edge: CUSUM on yearly reward R=rho*sqrt(D) (all that matters); false alarms held to 10% a year
rng=np.random.default_rng(5); st=52*4; det=[]
def paths(R,S,yrs): return R/np.sqrt(st)+rng.standard_normal((S,int(yrs*st)))
def firsthit(x,mu,c):
    s=np.zeros(len(x)); hit=np.full(len(x),10**9)
    for i in range(x.shape[1]):
        s=np.maximum(0,s-mu*(x[:,i]-mu/2)); new=(s>c)&(hit==10**9); hit[new]=i
    return hit
for R in(.3,.5,.8,1,1.5,2,2.5,3,4):
    mu=R/np.sqrt(st); al=paths(R,2500,5); lo,hi=.01,12.   # find alarm bar with 10% false alarms a year over 5 working years
    for _ in range(14):
        c=(lo+hi)/2; f=(firsthit(al,mu,c)<10**9).mean(); lo,hi=(c,hi) if f>1-.9**5 else (lo,c)
    x=np.concatenate([paths(R,2500,2),rng.standard_normal((2500,15*st))],1); hit=firsthit(x,mu,c); ok=hit>=2*st; d=(hit[ok]-2*st)/st
    det.append(dict(yearly_reward=R,noticed_within_1y=round((d<=1).mean(),2),within_3y=round((d<=3).mean(),2),median_years=round(float(np.median(d)),1),decisions_at_02=round((R/.02)**2),decisions_at_05=round((R/.05)**2),decisions_at_10=round((R/.1)**2)))
det=pd.DataFrame(det); det.to_csv(OUT+'adaptive_e2_dead_edge.csv',index=False); print(det.to_string())
# ---- how fast can other things be learned? 80% power, one-sided-free two-sided 5%: n=7.85*(spread/effect)^2
n=lambda sd,e:round(7.85*(sd/e)**2)
f=[('fill rate within 10 points (true 70%)','fills',n((.7*.3)**.5,.1)),('fill rate within 5 points','fills',n((.7*.3)**.5,.05)),
('slippage difference .02% with spread .10%','paired orders',n(.10,.02)),('slippage difference .01% with spread .10%','paired orders',n(.10,.01)),('link .20 with next swing','days',n(1,.2)),
('forecaster 10 points better than market, 50/50 questions','independent questions',round(7.85*4*.25/.1**2)),('forecaster 5 points better','independent questions',round(7.85*4*.25/.05**2)),('forecaster 3 points better','independent questions',round(7.85*4*.25/.03**2)),
('direction link .10','decisions',n(1,.1)),('direction link .05','decisions',n(1,.05)),('direction link .02','decisions',n(1,.02))]
f=pd.DataFrame(f,columns=['question','unit','needed']); f.to_csv(OUT+'adaptive_learning_speed.csv',index=False); print(f.to_string())
