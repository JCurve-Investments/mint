from lib import *
for n,s in SPEC.items(): o=plan(s,B=6000,core='CORE' in n); print(n,'ret',np.round(qq(o[:,2]),1),'fall5',np.round(qq(o[:,1]),1),'fall10',np.round(qq(o[:,3]),1))
s=metrics(S['Original Best MINT'][A:Z],TBl[A:Z]); print(s['cagr'],s['maxdd'],BILL)
for n in S: m=metrics(S[n][A:Z],TBl[A:Z]); print(n,round(m['cagr'],2),round(m['maxdd'],2),round(m['sharpe_over_cash'],2))
