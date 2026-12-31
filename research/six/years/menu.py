from sim import *
from scipy.stats import norm
from scipy.optimize import minimize
X=load(); W=World(X); W8=W; R=[]
def row(n,**k):
    a=show(stats(W.run(**k))); b=show(stats(W.run(full=True,**k))); t=show(stats(W.run(T=.02,**k))); R.append(dict(form=n,plan=a['ret'],lose=a['lose'],any10=a['any10'],avgloss=a['avgloss'],fall=a['fall'],fall20=a['fall20'],plan_full=b['ret'],lose_full=b['lose'],fall_full=b['fall'],fall20_full=b['fall20'],plan_T2=t['ret'],lose_T2=t['lose']))
for s in(.10,.25,.40,.52,.70,.85,1.): row(f'fused {s:.2f}',wb=s/2,wg=s/2)
for k in(.5,.75,1.,1.3): row(f'SPLIT {.23*k:.2f}/{.41*k:.2f} + crash .10',wb=.23*k,wg=.41*k,crash=.1)
row('SPLIT .23/.41, no crash',wb=.23,wg=.41)
row('MIX',wb=.23,wg=.23,crash=.1,inc=dict(dips=.1,carry=.1,merger=.1,float=.2))
D=pd.DataFrame(R).round(1); D.to_csv('out_menu.csv',index=False); print(D.to_string())
# what income would do it: planned return 10%, T-bills 4%
c=W.c; ig=.5*(X.idle_btc.mean()+X.idle_gold.mean()); ex=.5*(c['mb']+c['mg'])-(1-ig)*.04; sw=.165; dv=.5*np.hypot(c['eb'],c['eg']); Q=[]
def ch(w,S,rho,dbt): v=(w[0]*sw)**2+w[1]**2+2*rho*w[0]*sw*w[1]; mu=.04+w[0]*ex+w[1]*S-v/2; return norm.cdf(-mu/np.sqrt(v+(w[0]*dv)**2+(w[1]*dbt)**2)),np.expm1(mu)
for S in(0,.2,.3,.5,.75,1.,1.5):
    for rho in(0,.3):
        best=min(((ch((a,b),S,rho,.2),a,b) for a in np.arange(0,.9,.01) for b in np.arange(0,.2 if S else .001,.002) if abs(ch((a,b),S,rho,.2)[1]-.10)<.0008),key=lambda z:z[0][0]); Q.append(dict(S=S,link=rho,chance=round(100*best[0][0],1),mint=round(best[1],2),swing=round(100*best[2],1),adds=round(100*best[2]*S,1)))
q=pd.DataFrame(Q); q.to_csv('out_need.csv',index=False); print(q.to_string())
for n in(1,2,4,6,8,12,20): S=.3*n**.5; print(n,'incomes of .3',min(ch((a,b),S,0,.2)[0] for a in np.arange(0,.9,.01) for b in np.arange(0,.2,.002) if abs(ch((a,b),S,0,.2)[1]-.10)<.0008).round(3), 'of .5',min(ch((a,b),S/.3*.5,0,.2)[0] for a in np.arange(0,.9,.01) for b in np.arange(0,.2,.002) if abs(ch((a,b),S/.3*.5,0,.2)[1]-.10)<.0008).round(3))
