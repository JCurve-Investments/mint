"""Fair comparison at the same swing and at the same typical fall; planning level."""
from base4 import *; O={}
D=pd.read_csv(OUT4+'daily.csv',index_col=0,parse_dates=True)[A:Z]; C=pd.read_csv(R0+'final/out/candidates_daily.csv',index_col=0,parse_dates=True)[A:Z]; t=D['T-bills'].values; me='candidate corrected, 3% funding'; x=D[me].values
X={k:C[k].values for k in('Original Best MINT','Refined Best MINT','Original CORE','Refined CORE','Refined CORE, no insurance fund','Original GROWTH','Refined GROWTH')}|{'refined MINT, version 2':D['without both (refined Best MINT, version 2)'].values}
X|={'refined MINT at 90%, rest T-bills':t+.9*(X['refined MINT, version 2']-t),'candidate without crash orders':D['without crash orders'].values,'candidate without the 200-day rule':D['without 200-day rule'].values,'constant smaller Bitcoin size instead of the rule, with crash orders':D['constant smaller Bitcoin size, no rule, with crash orders'].values,'candidate at 60%, rest T-bills':t+.6*(x-t)}
n=len(x); J=cb(n,2000); typ=lambda y,k=1.:float(np.median(100*mdd((t+k*(y-t))[J]))); T0=typ(x); sx=(x-t).std(); O['typical fall of the candidate in 2,004 days (middle of 2,000 histories; 90% range)']=[T0]+[float(v) for v in np.quantile(100*mdd(x[J]),[.05,.95])]
for nm,y in X.items():
    e,q=x-t,y-t; k=sx/q.std(); d=e-k*q; lo,hi=.2,5.
    for _ in range(18): m=(lo+hi)/2; lo,hi=(m,hi) if typ(y,m)<T0 else (lo,m)
    kf=(lo+hi)/2; b=t+kf*q; J2=J[:1000]; gd=lambda i:100*(cagr(x[i])-cagr(b[i])); z=gd(J2)
    O[nm]=dict(own=[100*float(cagr(y)),100*float(mdd(y)),typ(y),float(q.mean()/q.std()*365**.5)],same_swing_gain=36500*float(d.mean()),same_swing_error=36500*float(d[J].mean(1).std()),size_same_swing=k,fall_same_swing=100*float(mdd(t+k*q)),same_typical_fall_gain=100*float(cagr(x)-cagr(b)),same_typical_fall_error=float(z.std()),size_same_typical_fall=kf,plain=36500*float((e-q).mean())); print(nm,clean(O[nm]))
print(O['typical fall of the candidate in 2,004 days (middle of 2,000 histories; 90% range)'])
# planning level with the final team's simulator (its logic was checked by review B)
import lib as F
for nm,s in {'refined MINT':(1.,'M',0,0,0,.5),'candidate as the old report plans it (rule keeps MINT return)':(1.,'L',.1,0,0,.5),'candidate if the rule is only a smaller size':(.9,'M',.1,0,0,.5),'candidate, crash orders earn nothing':(.9,'M',0,0,0,.5)}.items():
    z=F.plan(s,B=6000); O['planned: '+nm]=dict(ret=[float(np.quantile(z[:,2],a)) for a in(.5,.05,.95)],fall_5y=float(np.median(z[:,1])),fall_10y=[float(np.quantile(z[:,3],a)) for a in(.5,.05,.95)],chance_30_and_1=float(np.mean((z[:,2]>=30)&(z[:,3]<1)))); print(nm,clean(O['planned: '+nm]))
save4('a7_compare',O)
# early hourly low without the one-hour print of 1 March 2017 (890 to 1360 dollars in one hour after a halt)
M=world(.03); i=int((pd.Timestamp('2017-03-01')-M.days[0]).days*24); p,h,l=M.h1; l=l.copy(); l[i]=min(p[i],p[i+1]); w2=W(M); R,hh_=go(M,w2,hours=True); q=hh_[LG:]; n0=q.index[0]; lo=pd.Series(l,pd.date_range(M.days[0],periods=24*M.n,freq='h'))[LG:]; pc=pd.Series(p[:-1],lo.index if len(lo)==24*M.n else pd.date_range(M.days[0],periods=24*M.n,freq='h'))[LG:]; net=q.coins_ex+q.coins_keep+q.contract; e=q.E*(1+net*(lo/pc-1)); f=(1-e/q.E.cummax()); print('2015 on, Bitcoin at hourly lows, without that print',100*f.max(),f.idxmax())
