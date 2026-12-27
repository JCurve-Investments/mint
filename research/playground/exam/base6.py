"""Baseline only: version 6 (and the market) in every world. No correction is run here."""
import sys,time; sys.dont_write_bytecode=True
from stats import *; import exam,run; from gen import S0,DT
n=int(sys.argv[1]); t=time.time(); exam.make('plain',0); O=[]; tm=0
for w,i in exam.WORLDS.items():
    q=[]
    for h in range(n):
        t=time.time(); M,x=exam.make(w,h); tm+=time.time()-t; r=run.one(M,x,'6',{},{})[0][S0:]; p=M.p[::24]; d=np.diff(np.log(p))[S0-200:]; g=M.g.reindex(gen.CAL).ffill().bfill().values; s=st(d,np.r_[0,np.diff(np.log(g))][S0-200:],np.ones(len(d),bool)); c=np.r_[0,np.cumsum(d[200:])]
        q.append(dict(v6=base.cagr(r),fall=base.fall(r),worst6=100*r.min(),btc=100*np.expm1(c[-1]/3),btcfall=100*(1-np.exp((c-np.maximum.accumulate(c)).min())),worst=s['worst day %'],swing=s['swing %'],vr=s['variance ratio 30'],on=s['pace on %'],off=s['pace off %'],above=s['on above 200 %'],under=s['on under 200 %'],entries=s['entries a year'],spread=s['leg spread (sd/mean)'],fund=100*x['fund'][S0:].mean()))
    q=pd.DataFrame(q); a=q.mean(); a[['worst','swing','btc','on','off','above','under']]=q[['worst','swing','btc','on','off','above','under']].median(); a['fail']=0; a['worst_shallow']=q.worst.max(); a['v6err']=q.v6.std()/n**.5; O.append(pd.Series(dict(family=i['family']),name=w).to_frame().T.join(a.to_frame(w).T))
print(pd.concat(O).drop(columns='fail').to_string(float_format=lambda v:f'{v:.1f}')); print('ms per history',1000*tm/n/len(exam.WORLDS))
