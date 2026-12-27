"""One violent rise put into ordinary markets of this bank: worst day of the account with and without the reopening rule. python3 -B hour_test.py -> hour_test.csv"""
from attack import *
from attack import _fin
O=[]
for size in(0,.10,.17,.25,.35,.50):
    for hours in(1,6,24):
        if size==0 and hours>1: continue
        B={}
        for h in range(60):
            s=[BANK,777,h]; g=np.random.default_rng(s); o,l=raw(g,h%2); calm_hours(o); d=W0+100+int(g.integers(0,800)); i=24*d+int(g.integers(0,24)); q=o.r.reshape(-1); q[i:i+hours]+=np.log(1+size)*(g.dirichlet(np.full(hours,1.)) if size else 0)
            x=dict(fund=np.full(DT,np.nan),mult=1.,late=0,bad=None,ev={},hurt=None); crashmodel(o,range(PRE,LT),g); x['fund']=funding(o,g,.06); M=_fin(o,x); c={}; a=d-PRE
            for k,(v,sw) in {'6':('6',{}),'6 shield':('6',SH),'6 reopening rule':('6',dict(refill=1)),'6 size 70':('6',dict(k=.7)),'2':('2',{}),'3':('3',{}),'4':('4',{})}.items(): r=one2(M,x,v,sw,c)[0]; B.setdefault(k,[]).append((np.prod(1+r[a:a+4])-1,fall(r[None,S0:])[0]))
        for k,b in B.items(): b=np.array(b); O.append(dict(rise=size,hours=hours,name=k,four_days_mean=100*b[:,0].mean(),four_days_worst=100*b[:,0].min(),share_losing_20=100*np.mean(b[:,0]<-.2),fall_worst=b[:,1].max()))
D=pd.DataFrame(O); D.to_csv('hour_test.csv',index=False,float_format='%.3g')
for c in('four_days_mean','four_days_worst','share_losing_20'): print(c); print(D.pivot(index=['hours','rise'],columns='name',values=c).round(1).to_string())
