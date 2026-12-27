import sys; sys.dont_write_bytecode=True
sys.path[:0]=['/home/user/mint/research/academy','/home/user/mint/research/academy/hidden_bank']
import pandas as pd,numpy as np
D='/home/user/mint/research/academy/out/'
SH=dict(hidden_1='corrected_rise false_breakouts v_w_rebounds renewed_crash gradual_fall orbit_200 predator brake_trap quiet_stagnation costly_range wild_range'.split(),dev_8001='bull_corrections bear_rallies false_breakouts false_recoveries short_trends v_shape w_shape signal_dies passing_break weaker_trend false_dawn endless_false_trends no_warning'.split())
for f,s in SH.items():
    d=pd.read_csv(D+f+'.csv'); d['name']=d.name.astype(str); d['short']=d.world.isin(s); w=d.groupby(['name','short','world']).eq.mean(); print(f,'mean over worlds with / without scripted short legs (se by world)')
    for n in('GC','G1','G3','N2','E1'): print(n,*[f'{w[n][b].mean():+.2f} ({w[n][b].std()/len(w[n][b])**.5:.2f}, n{len(w[n][b])})' for b in(True,False)])
l=pd.read_csv(D+'level1_7001.csv'); l['name']=l.name.astype(str); t=l[l.name=='6'].groupby(['family','world'])[['ret','fall_med']].mean().sort_values('ret'); print(t.tail(12).round(1)); print(t.head(6).round(1))
# real: signal on under / above the 200-day average, 60-day block bootstrap; funding and gold levels
import base,gen; from gen import hR,hG,hS,RD,REAL,W0
b=hR.sum(1); c=np.r_[0,np.cumsum(b)]; P=np.exp(c); i=np.arange(200,len(b)); m=np.array([P[k-199:k+1].mean() for k in i]); on=c[i]>c[i-30]; ab=P[i]>=m; x=np.expm1(b[i]); n=len(x); g=np.random.default_rng(1)
def f(ix): X,O,A=x[ix],on[ix],ab[ix]; u,v=X[O&~A].mean()*36500,X[O&A].mean()*36500; return u,v,u-v
B=np.array([f(((g.integers(0,n,n//60+1)[:,None]+np.arange(60))%n).ravel()[:n]) for _ in range(2000)]); print('real under, above, difference',np.round(f(np.arange(n))),'se',B.std(0).round())
print('real gold %/yr 2015-10+',36500*hG[RD>='2015-10-01'].mean(),'2020+',36500*hG[RD>='2020-01-01'].mean(),'T-bill 2020+',36500*REAL.ir[RD>='2020-01-01'].mean())
import eng; base.calendar(RD); f_=eng.world('real').fund; base.calendar(gen.CAL); q=RD>=pd.Timestamp('2020-01-01'); print('real funding 2020+ mean %',100*f_[q].mean(),'sd',100*f_[q].std(),'share of days <0',(f_[q]<0).mean(),'10/90',np.quantile(f_[q],[.1,.9])*100)
import worlds,bank
for w in('neutral','bull_explosive','bear_gradual','funding_gone','funding_reversal'):
    z=np.concatenate([worlds.make(w,g_,h)[1]['fund'][gen.S0:] for g_ in(1,2) for h in range(8)]); print('train funding',w,round(100*z.mean(),1),round(100*z.std(),1),'share<0',round((z<0).mean(),2))
z=np.concatenate([bank.make('neutral',h)[1]['fund'][gen.S0:] for h in range(16)]); print('hidden funding neutral',round(100*z.mean(),1),round(100*z.std(),1),'share<0',round((z<0).mean(),2))
G=[36500*bank.history(w,h)[0].g[W0:].mean() for w in('neutral','crash','explosive') for h in range(16)]; print('hidden gold %/yr',np.mean(G))
print('training worlds holding gold at the T-bill total:',sum('gflat(o,a,b)' in __import__('inspect').getsource(worlds.P[w][1]) for w in worlds.ALL),'of',len(worlds.ALL))
