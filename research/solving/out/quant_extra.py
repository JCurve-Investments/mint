"""Extra generic arithmetic (no market data). Reuses quant_mc functions by exec of its definitions."""
src=open('/home/user/solve/out/quant_mc.py').read().split("X=shape('normal')")[0]; exec(src); X=shape('normal')
def J(m,r):
    m=np.array(m); C=np.full((len(m),)*2,r); np.fill_diagonal(C,1); return float(np.sqrt(m@np.linalg.solve(C,m)))
sets={'now':[.8],'cautious 3 (.2 each)':[.8,.2,.2,.2],'central 4 (.25-.35)':[.8,.3,.3,.25,.35],'good 5 (.5 each)':[.8]+[.5]*5,'central + costs':[.875,.3,.3,.25,.35]}
for k,m in sets.items():
  for r in ((0,.1) if len(m)>1 else (0,)):
    j=J(m,r); print(k,r,'Sharpe',round(j,2),{d:round(100*ret_at(X,j,d)[0],1) for d in (.05,.07,.10,.15,.19)},'P lose yr',round(100*run(X,j,.10)[3],1))
for k in ('rare big wins','rare big losses'):
  x=shape(k); print(k,'return at 7/10/19 for Sharpe .8',[round(100*ret_at(x,.8,d)[0],1) for d in (.07,.10,.19)])
print('normal',[round(100*ret_at(X,.8,d)[0],1) for d in (.07,.10,.19)])
print('cost: Sharpe .875 v .8 at 10/19',[round(100*(ret_at(X,.875,d)[0]-ret_at(X,.8,d)[0]),2) for d in (.10,.19)])
print('min Sharpe for 30% growth at any leverage',round(np.sqrt(2*(np.log(1.3)-RF)),2))
print('power, one-sided 5%, given past error'); 
for n,se in (('58 futures',.28),('macro factors',.29),('put spreads',.17),('cat fund',.50)): print(n,{s:round(float(1-norm.cdf(1.645-s/se)),2) for s in (.2,.3,.5,.7)},'95%% upper limit seen')
print('shrink trend: prior .30(.20), data .11(.28) ->',round((.30/.04+.11/.0784)/(1/.04+1/.0784),2))
print('listing shorts power at half size',round(float(1-norm.cdf(1.645-5/4.9)),2))
for n in (3,5,8):
  for r in (0,.1): j=J([.3]*n,r); print('basket of',n,'at .3 corr',r,'Sharpe',round(j,2),'years to prove',round(6.18/j**2,1))
print('rebalancing: 50/50, vol 30 and 15, corr .1: gain',round(100*(.5*(.5*.09+.5*.0225)-.5*(.25*(.09+.0225+2*.1*.045))),2))
