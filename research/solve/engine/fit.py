"""Last description: month-end bonds on top of MINT; why the funds miss the styles; chances."""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/engine'); from d1lib import *; from scipy.stats import norm
E0='/home/user/mint/research/solve/engine/'; R='/home/user/mint/research/bottle2/'
rd=lambda f:pd.read_csv(f,index_col=0,parse_dates=True)
a,b=rd(R+'base_btc.csv'),rd(R+'base_gold.csv'); t=rd(E0+'daily_TLT_monthend.csv').iloc[:,0]; ix=a.index[a.index>='2015-10-01']
gi=b.held.reindex(ix).ffill(); idle=1-(a.held.reindex(ix)+gi)/2; on=t.reindex(ix).fillna(0)!=0
print('idle money on holding days: median %.2f, share of days under .5: %.2f, under .25: %.2f'%(idle[on].median(),(idle[on]<.5).mean(),(idle[on]<.25).mean()))
m=(a.e1.reindex(ix).fillna(0)+b.e1.reindex(ix).fillna(0))/2; d=t.reindex(ix).fillna(0); Y=len(ix)/365.25
def st(x): c=(1+x).cumprod(); return c.iloc[-1]**(1/Y)-1,x.std()*365.25**.5,1-(c/c.cummax()).min()
for w in(0,.25,.5,1): print('MINT + %d%% of the account in TLT for three sessions: a year %.1f%%, swing %.1f%%, worst fall %.1f%%'%((100*w,)+tuple(100*q for q in st(m+w*d))))
md=m.groupby(pd.Grouper(freq='ME')).sum(); dd=d.groupby(pd.Grouper(freq='ME')).sum()
for p,q in(('2002','2014'),('2015','2025'),('2019-09','2025')): x=t[p:q].dropna(); mm=x.groupby(x.index.to_period('M')).sum(); print('TLT rule %s-%s reward %.2f (%.2f), a year %.1f%%'%(p,q,mm.mean()/mm.std()*12**.5,err(mm,6),1200*mm.mean()))
print('by year %',(100*t.groupby(t.index.year).sum()).round(1).to_dict())
g=rd(E0+'monthly_T1.csv').gross
for n in('daily_T2','daily_T4'): x=rd(E0+n+'.csv').iloc[:,0].resample('ME').sum(); print(n,'link with the style book before cost %.2f'%x.corr(g))
P=dict(T1=(.20,.26),T2=(-.42,.27),T3=(-.04,.16),T4=(-.61,.27)); ps={k:norm.sf(v/e) for k,(v,e) in P.items()}; s=sorted(ps.values()); print('one-sided p',{k:round(v,3) for k,v in ps.items()},'smallest after Holm',min(1,4*s[0])); print('largest reward not excluded (95%)',{k:round(v+1.645*e,2) for k,(v,e) in P.items()})
for v,e,n in((.32,.36,'US old mended'),(.56,.24,'US 1986-2025'),(.17,.20,'abroad')): print(n,'Bayes plan %.2f'%(v*.09/(.09+e*e)),'half rule %.2f'%(v/2))
