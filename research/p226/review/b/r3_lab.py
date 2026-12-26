"""Reviewer b, part 2: laboratory realism, planted link, leakage, found calibration. Lab functions are the object under test and are called; the statistics are mine."""
import sys,numpy as np,pandas as pd
sys.path.insert(0,'/home/user/mint/research/p226');import bench as b
from scipy import stats as st
def S(r,ppy,on=None):
    r=np.atleast_2d(r);l=np.log1p(r);o=[]
    for x in l:
        a=np.abs(x)-np.abs(x).mean();ac=lambda k:(a[k:]*a[:-k]).mean()/a.var();c=np.cumsum(x)
        o.append([100*x.std()*ppy**.5,st.kurtosis(x),100*(np.exp(x.mean()*ppy)-1),x.mean()/x.std()*ppy**.5,ac(1),ac(10),ac(50),100*(np.exp((c-np.maximum.accumulate(c)).min())-1),100*(np.abs(x)>4*x.std()).mean(),100*x.min(),100*x.max()])
    return np.median(o,0)
K='vol kurt cagr sharpe acf1 acf10 acf50 maxdd pct>4sd min max'.split()
P=b.rets()['2014-10-01':].fillna(0);g=P.gold[P.gold!=0];T={'real btc':S(P.btc.values,365),'real gold sessions':S(g.values,252),'real gold calendar':S(P.gold.values,365)}
W={}
for gen in ('blocks','wild','shock'):
    rb,rg=b.worlds(gen,60,7000002);W[gen]=(rb,rg);T[gen+' btc']=S(rb[:,260:],365);T[gen+' gold(as calendar)']=S(rg[:,260:],365)
print(pd.DataFrame(T,index=K).T.round(2).to_string())
hb,hg=b.rule(P.btc.values[None],P.gold.values[None]);M=b.mint();print('REAL lab rule: share on btc,gold',(hb[0,260:]>0).mean(),(hg[0,260:]>0).mean(),'avg hold',hb[0,260:].mean(),hg[0,260:].mean(),'| MINT real holdings share on',(M.h_btc>0).mean(),(M.h_gold>0).mean(),'avg',M.h_btc.mean(),M.h_gold.mean())
def acct(rb,rg):
    hb,hg=b.rule(rb,rg);t=lambda h:np.abs(np.diff(h,axis=1,prepend=0));return (.5*(hb*rb-t(hb)*.001)+.5*(hg*rg-t(hg)*.0005))[:,260:],hb[:,260:],hg[:,260:]
x,_,_=acct(P.btc.values[None],P.gold.values[None]);print('real lab-rule account: ret,vol,sharpe',36500*x.mean(),100*x.std()*365**.5,x.mean()/x.std()*365**.5,'real MINT',36500*M.best.mean(),100*M.best.std()*365**.5)
for gen,(rb,rg) in W.items():
    x,h1,h2=acct(rb,rg);s=x.mean(1)/x.std(1)*365**.5;print(gen,'on',(h1>0).mean().round(3),(h2>0).mean().round(3),'avg hold',h1.mean().round(3),h2.mean().round(3),'ret',36500*x.mean(),'vol',100*x.std(1).mean()*365**.5,'sharpe med',np.median(s),'q10,90',np.quantile(s,[.1,.9]).round(2),'corr btc-gold',np.mean([np.corrcoef(a,c)[0,1] for a,c in zip(rb,rg)]).round(3))
print('real corr',np.corrcoef(P.btc,P.gold)[0,1])
# planted link (own planting identical in formula) : correlation x_t with next-h-day return
def plant(r,x,beta,mode='btc'):
    q=pd.DataFrame(r.T).ewm(halflife=20,min_periods=5).std().shift(1).bfill().values.T;y=r.copy();y[:,1:]+=beta*x[:,:-1]*q[:,1:];return np.clip(y,-.6,.6)
for hl,h in((5,5),(1,1),(20,20),(20,5),(2,10)):
  for rho in (0.,.07,.15):
    rb,_=b.worlds('wild',60,99);n,N=rb.shape;x,phi=b._clue(np.random.default_rng(3),n,N,hl,1.);k=h**.5*(1-phi)/(1-phi**h);y=plant(rb,x,rho*k);C=np.cumsum(np.c_[np.zeros(n),y],1);f=C[:,h+1:]-C[:,1:-h];xx=x[:,:N-h];vol=pd.DataFrame(y.T).ewm(halflife=20,min_periods=5).std().values.T[:,:N-h]
    p=np.mean([np.corrcoef(a[260:],c[260:])[0,1] for a,c in zip(xx,f)]);sp=np.mean([st.spearmanr(a[260:],c[260:])[0] for a,c in zip(xx,f)]);pv=np.mean([np.corrcoef(a[260:],(c/v)[260:])[0,1] for a,c,v in zip(xx,f,vol)]);print('hl',hl,'h',h,'stated',rho,'pearson',round(p,3),'rank',round(sp,3),'vol-scaled',round(pv,3))
