"""Sizes by the frozen rule, from data to December 2019 only"""
from lib import *
from scipy.optimize import minimize
from scipy.stats import norm
X0=load(); c=calib(X0); X=X0[:'2019-12-31']; T=.04; ig=X0[['idle_btc','idle_gold']].mean().mean()
K=['mint','crash']+STREAM+FUND+['shares']; D=pd.DataFrame({'mint':.5*(X.g_btc+X.g_gold),'crash':X.crash*10,**{k:X[k] for k in STREAM+FUND+['shares']}}).resample('W-FRI').sum()
S=D.std().values*52**.5; Co=np.maximum(D.corr().values,.1); np.fill_diagonal(Co,1); V=np.outer(S,S)*Co
mean=np.r_[.5*(c['mb']+c['mg'])-(1-ig)*T,(.56/100-.1*T)*10,[VAL[k]/100 for k in STREAM],[VAL[k]/100-RARE[k][0]*RARE[k][1] for k in FUND],.048]
rv=np.r_[0,0,[0]*4,[RARE[k][0]*RARE[k][1]**2 for k in FUND],0]; dv=np.r_[.5*np.hypot(c['eb'],c['eg']),.012,[VSD[k]/100 for k in STREAM+FUND],.03]
cap=np.r_[1,.1,[.6]*4,.1,.1,.2,0]; use=np.r_[.85,1,[.3]*4,1,1,1,1]
def risk(w): return w@V@w+(w**2*rv).sum()
def ch(w): v=risk(w); return norm.cdf(-(T+w@mean-v/2)/np.sqrt(v+(w**2*dv**2).sum()))
def ret(w): return np.expm1(T+w@mean-risk(w)/2)
def best(R,cap):
    B=None
    for cr in(0.,cap[1]):
        lo=np.zeros(len(K)); hi=cap.copy(); lo[1]=hi[1]=cr
        for s in(.3,.6,.9):
            w0=np.minimum(np.r_[s,cr,.1*np.ones(4),.05,.05,.05,.05],hi); o=minimize(lambda w:100*ch(w),w0,bounds=list(zip(lo,hi)),constraints=[dict(type='eq',fun=lambda w:100*(ret(w)-R)),dict(type='ineq',fun=lambda w:.95-w@use)],method='SLSQP',options=dict(maxiter=500))
            if o.success and (B is None or o.fun<B[0]-1e-6): B=(o.fun,o.x)
    return B
if __name__=='__main__':
    print(pd.DataFrame(dict(k=K,swing=100*S,mean=100*mean,doubt=100*dv)).round(2).to_string()); out=[]
    for R in(.06,.08,.10,.12,.14):
        only=cap*0; only[0]=1; b=best(R,cap); a=best(R,only); sh=only.copy(); sh[9]=.6; h=best(R,sh)
        for n,x in(('mix',b),('fused+T-bills',a),('fused+shares',h)):
            if x: out.append(dict(plan=R,form=n,chance=round(x[0],1),swing=round(100*risk(x[1])**.5,1),**dict(zip(K,x[1].round(2))),money=round(x[1]@use,2)))
    d=pd.DataFrame(out); d.to_csv('out_choice.csv',index=False); print(d.to_string())
