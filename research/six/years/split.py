from sim import *
from scipy.stats import norm
X=load(); c=calib(X); g=pd.read_csv(H+'bottle2/base_gold.csv',index_col=0,parse_dates=True)[:'2019']; sg=(g.e1-g.tb).std()*252**.5; sb=X.g_btc[:'2019'].std()*365**.5; T=.04; ib,ig=X.idle_btc.mean(),X.idle_gold.mean(); print(sb,sg)
def f(a,b):
    v=(a*sb)**2+(b*sg)**2+.2*a*b*sb*sg; mu=a*c['mb']+b*c['mg']+T*(1-a-b+a*ib+b*ig)-v/2; return np.expm1(mu),norm.cdf(-mu/np.sqrt(v+(a*c['eb'])**2+(b*c['eg'])**2)),v**.5
L=[(a,b,*f(a,b)) for a in np.arange(.05,.6,.01) for b in np.arange(0,.96,.01) if a+b<=1 and abs(f(a,b)[0]-.10)<.0006]; L.sort(key=lambda x:x[3]); print(np.round(L[:4],3)); a,b=L[0][:2]
W=World(X); R=[]; s1=.52
def row(n,**k): z=stats(W.run(**k)); R.append(dict(form=n,**show(z)))
row(f'SPLIT {a:.2f}/{b:.2f}',wb=a,wg=b)
for s in(.50,.52,.54): row(f'fused {s}',wb=s/2,wg=s/2)
row('SPLIT full case',wb=a,wg=b,full=True); row('fused .52 full case',wb=.26,wg=.26,full=True); row('fused .52 + crash',wb=.26,wg=.26,crash=.1)
for x,y in((.35,.1),(.15,.6),(.10,.8)): row(f'{x}/{y}',wb=x,wg=y)
D=pd.DataFrame(R).round(1);D.to_csv('out_split.csv',index=False);print(D.to_string())
