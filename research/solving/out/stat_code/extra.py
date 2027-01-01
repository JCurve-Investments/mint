import warnings;warnings.filterwarnings('ignore')
import numpy as np,pandas as pd
from prep import P
import analyse as A, events as E
from statsmodels.stats.multitest import multipletests
D=P.diff()
print('---- extra')
for a,s in(('GOLD','2008-06-03'),('BTC','2020-01-02')):
    r=D[a].loc[s:].dropna(); v=(r-r.mean())**2; ev=v.index.isin(E.allE)
    for nm,X in list(E.ev.items())+[('any',E.allE)]:
        m=v.index.isin(X); wd=v.index.dayofweek; exp=v[~ev].groupby(wd[~ev]).mean(); e=exp.reindex(wd[m]).values
        o=[]; g=np.random.default_rng(3)
        for _ in range(1000):
            i=g.integers(0,m.sum(),m.sum()); o.append(v[m].values[i].sum()/e[i].sum())
        print(a,nm,'variance ratio vs same weekday',round(v[m].sum()/e.sum(),2),np.quantile(o,[.05,.95]).round(2),'excess share of all variance %',round(100*(v[m].sum()-e.sum())/v.sum(),2))
for k in(-3,-2,-1,0,1,2): print('dBTC(t) with dFunding(t+%d)'%-k,round(D.BTC.corr(D.funding.shift(k)),3))
b=P.BTC.loc['2020':].dropna(); print('BTC event-time: n halvings 4')
# robustness of lag: both assets, full-year halves for best 3
for a,x,h in(('GOLD','y2',5),('GOLD','real10',5),('GOLD','fear_vix',1)):
    y=P[a].shift(-h)-P[a]; z=P[x].diff(h)
    print(a,x,h,[round(y.loc[s:e].corr(z.loc[s:e]),3) for s,e in(('2007-02','2012'),('2013','2018'),('2019','2025'))])
# Holm over predictive + reverse + event follow-through
p=np.r_[A.TT.p,A.rev.price_leads_p,.50,.036]; print('tests',len(p),'smallest Holm',multipletests(p,method='holm')[1].min())
print(A.TT.shape,(A.TT.p<.05).sum(),'under .05; expected by luck',len(A.TT)*.05)
# stability of the split: LMG weekly by period
for a in('GOLD','BTC'):
    dr=A.S[a]['dr']
    for s,e in((('2008-06','2014'),('2015','2021'),('2022','2025')) if a=='GOLD' else (('2020','2022'),('2023','2025'))):
        W=P.loc[s:e,[a]+dr].ffill(limit=2).resample('W-WED').last().diff().dropna()[dr+[a]]; _,sh,_,R=A.lmg(W.values); print(a,s,round(R,2),pd.Series(sh*100,dr).sort_values(ascending=False).head(5).round(1).to_dict())
