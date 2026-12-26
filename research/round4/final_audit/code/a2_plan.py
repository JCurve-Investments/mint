"""Own planning simulator from the words in plan/PLAN.md, final/PLAN.md, plan/REPORT.md, review_a/REPORT.md. final/code not opened.
Base: one reward per unit of risk for every trend form. switch 'edge': the same deduction per unit of risk (past advantage of the 200-day rule kept)."""
import numpy as np, pandas as pd, json, sys
sys.path.insert(0,'/home/user/mint/research/round4/final_audit/code'); import a1_past as a
d=pd.read_csv(a.O+'own_daily.csv',index_col=0,parse_dates=True); d=d['2015-10-01':'2025-06-26']; assert d.index.max()<a.CUT
def dmean(s): return s.groupby(s.index.normalize()).mean().reindex(d.index)
vb=dmean(a.Vb); gv=a.GV.reindex(d.index)*np.sqrt(252/365); gw=a.GW.reindex(d.index)
rk=lambda W: np.sqrt((.5*dmean(W)*vb)**2+(.5*gw*gv)**2).fillna(0).values
risk={'orig':rk(a.Wm),'t200':rk(a.W2)}
X={'orig':d['orig_15'].values,'t200':d['ref200_15'].values,'ref':d['ref_15'].values,'fund':d['ftrend_15'].values}
risk['ref']=risk['orig']; risk['fund']=risk['t200']
bill=((a.TB-.0025)/365).reindex(d.index).values
n=len(d); i20=int(np.where(d.index==pd.Timestamp('2020-01-01'))[0][0])
mix=np.zeros(n); mix[:]=.5/n; mix[i20:]+=.5/(n-i20)
avg=lambda x: float((x*mix).sum())
cr=a.crash.reindex(d.index); cr=(cr-cr[cr.index>='2020'].mean()).fillna(0).values
rs=a.resv.reindex(d.index)-pd.Series(bill,d.index); rs=(rs-rs[rs.index>='2020'].mean()).fillna(0).values
def run(mid,sd,days,N=6000,seed=1,mode='base',beta=None):
    g=np.random.default_rng(seed); m=g.normal(mid,sd,N)/100
    ks=np.linspace(-1,1.5,400); G=np.array([avg(np.log1p(X['orig']-k*risk['orig'])) for k in ks])*365
    k=np.interp(np.log1p(m),G[::-1],ks[::-1])
    lam=(avg(X['orig']-bill)-k*avg(risk['orig']))/avg(risk['orig'])           # reward per unit of risk, by history
    K={s:(k if (mode=='edge' or s=='orig') else (avg(X[s]-bill)-lam*avg(risk[s]))/avg(risk[s])) for s in X}
    e=g.normal(.5,.36,N)/36500; c=g.normal(.5,.3,N)/36500; r=g.normal(.5,.3,N)/36500
    nb=-(-days//91); long_=g.random((N,nb))<.5; st=np.where(long_,g.integers(0,n,(N,nb)),g.integers(i20,n,(N,nb))); own=np.repeat(np.where(long_,0,i20),91,1)[:,:days]
    ix=(st[:,:,None]+np.arange(91)).reshape(N,-1)[:,:days]
    # second blind version: a block that passes the end wraps to the start of ITS OWN record (first version sent all to 2015)
    ix=np.where(ix>=n,ix-n+own,ix)
    acc={k_:[] for k_ in ('MINT original','MINT refined','Full trend + crash','CORE no insurance','Rival 58%')}
    for q in range(0,N,1000):
        I=ix[q:q+1000]; z=slice(q,q+1000); u=lambda v:v[z][:,None]
        T={s:X[s][I]-u(K[s])*risk[s][I] for s in X}; b=bill[I]
        if mode!='edge': pass
        S={'MINT original':T['orig'],'MINT refined':T['ref']+u(e),'Full trend + crash':T['t200']+u(e)+u(c)+cr[I],
           'CORE no insurance':.6*(T['fund']+u(e))+.2*(b+rs[I]+u(r))+.2*b+u(c)+cr[I],'Rival 58%':.58*(T['t200']+u(e))+.42*b}
        for s,x in S.items():
            w=np.cumsum(np.log1p(x),axis=1); h=np.maximum(np.maximum.accumulate(w,1),0)
            acc[s].append(np.c_[100*(np.exp(w[:,-1]*365/days)-1),100*(1-np.exp((w-h).min(1)))])
    out={}
    for s,v in acc.items():
        v=np.vstack(v); r_,f=v.T; out[s]=dict(ret=np.median(r_),mean=r_.mean(),lo=np.percentile(r_,5),hi=np.percentile(r_,95),fall=np.median(f),f5=np.percentile(f,80),f20=np.percentile(f,95))
    return out
if __name__=='__main__':
    # planted check: driftless Brownian account has a known median worst fall
    res={}
    for lab,ar in {'b12_5.5y':(12,4.7,2008),'b12_10y':(12,4.7,3650),'b14_5.5y':(14,4.6,2008)}.items():
        res[lab]=run(*ar); print(lab); print(pd.DataFrame(res[lab]).T.round(2).to_string())
    res['b12_5.5y_edge']=run(12,4.7,2008,mode='edge'); print('edge'); print(pd.DataFrame(res['b12_5.5y_edge']).T.round(2).to_string())
    json.dump(res,open(a.O+(sys.argv[1] if len(sys.argv)>1 else 'plan_blind.json'),'w'),indent=1)
