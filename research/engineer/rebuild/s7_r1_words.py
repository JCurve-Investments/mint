"""Rule R1 as worded against R1 as coded."""
import sys; sys.path.insert(0,'/home/user/mint/research/engineer/rebuild')
from s4_trace import *
V=variant(("f = min(F, -z); e = -z - f","e = min(-z, max(X - exch * hE, 0.)); f = min(-z - e, F); e = -z - f"))
show('blind'); show('R1 as coded (exchange excess first)',V)
i=W['t'].get_loc(pd.Timestamp('2020-01-01'));k=W['t'].get_loc(pd.Timestamp('2025-06-27'))
for nm,M in (('words',L0),('coded',V)):
    for c in (2,5):
        S=M.simulate(W,c);E=S['E'][i:k];D=S['pl'][i:k,1]/E*100;X=S['pl'][i:k,2]/E*100;q=S['con'][i:k]/E*100
        print(nm,c,'dollars mean %.2f, coins at exch %.2f (max %.1f, min %.1f), one exchange mean %.2f max %.1f; min cover (D+.95X)/|short| %.2f'%(D.mean(),X.mean(),X.max(),X.min(),((X+D.clip(0))/2).mean(),((X+D.clip(0))/2).max(),np.min(((D+.95*X)/np.abs(q))[q<-1])), 'debt low %.1f'%D.min())
# smallest one-hour jump that closes the short, from every past midnight
for nm,M in (('words',L0),('coded',V)):
    S=M.simulate(W,5);t=np.arange(i,k,24);D,X,q=S['pl'][t,1],S['pl'][t,2],S['con'][t]
    with np.errstate(all='ignore'): j=np.where(q<0,(D+.95*X-.01*-q)/(-q*1.01-.95*X),np.inf); j=np.where(j<=0,np.inf,j)
    print(nm,'closing jump: first day %.0f%%, 1%% of days %.0f%%'%(100*j.min(),100*np.quantile(j,.01)), W['t'][t[j.argmin()]])
