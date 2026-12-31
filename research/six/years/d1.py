from sim import *
from scipy.stats import norm
X=load(); W=World(X); c=W.c; R=[]
def add(n,r): R.append(dict(cause=n,**show(stats(r))))
add('full case, fused 100%, T-bills 4%',W.run(full=True)); add('without Bitcoin crashes',W.run(full=True,crashes=False)); add('without company failures',W.run(full=True,fails=False)); add('level known (14% for sure)',W.run(full=True,known=True)); add('T-bills 0%',W.run(full=True,T=0.)); add('T-bills 2%',W.run(full=True,T=.02))
for f in(.01,.02,.05): add(f'fixed bills {100*f:.0f} points',W.run(full=True,fee=f))
# more bets: k independent copies of the same two halves at the same total size and same expected income (level error kept once, or also spread)
def copies(k,known,spread=False):
    r=0
    for j in range(k):
        V=World(X,N=8000,seed=100+j); 
        if spread: r=r+V.run(known=known)/k
        else: V.z.update({a:Z0.z[a][:8000] for a in('btc','gold')}); r=r+V.run(known=known)/k
    return r
Z0=W
for k in(1,2,4,8): add(f'{k} x as many bets, one shared doubt',copies(k,False))
for k in(2,4,8): add(f'{k} x as many bets, separate doubts',copies(k,False,True))
D=pd.DataFrame(R).round(1); D.to_csv('out_decompose.csv',index=False); print(D[['cause','ret','lose','any10','avgloss','bad20','fall','fall20']].to_string())
# formula: chance = Phi(-(growth)/sqrt(swing^2+doubt^2))
f=[]
ac=np.array([ (lambda s:np.log1p(s['y']).std())(stats(W.run(known=True))) ])[0]; dsd=(.5*X.g_btc+.5*X.g_gold).std()*365**.5; print('yearly swing from daily',dsd,'from years',ac)
for T in(.02,.04,.05):
    for s in(1,.7,.4,.25):
        v=.5*s*np.array([c['sb'],c['sg']]); sw=ac*s; g=.5*s*(c['mb']+c['mg'])+T*(1-s+.5*s*(X.idle_btc.mean()+X.idle_gold.mean()))-sw**2/2; t=.5*s*np.hypot(c['eb'],c['eg']); f.append((T,s,round(100*g,1),round(100*norm.cdf(-g/np.hypot(sw,t)),1),round(100*(stats(W.run(.5*s,.5*s,T=T))['y']<0).mean(),1)))
print(pd.DataFrame(f,columns=['T','size','growth','formula','histories']).to_string())
# how many incomes
Q=[]
for T in(.02,.04):
  for Rp in(.08,.10,.14):
    for p in(.10,.05,.01):
      z=-norm.ppf(p); mu=np.log1p(Rp)
      for S in(.3,.5):
        for rho in(0,.1):
          for doubt in(0,.2):
            ans=None
            for n in range(1,3001):
                sp=S*(n/(1+(n-1)*rho))**.5; b=sp; disc=b*b-2*(mu-np.log1p(T))   # sigma solving mu = T + sigma*S - sigma^2/2
                if disc<0: continue
                sg=b-disc**.5; tau=doubt*sg*((1+(n-1)*.25)/(1+(n-1)*rho))**.5 if doubt else 0        # value errors linked .25: shared doubt
                if z*np.hypot(sg,tau)<=mu: ans=(n,round(100*sg,1),round(sp,2),round(100*sg/(n*(1+(n-1)*rho))**.5,1)); break
            Q.append(dict(T=T,plan=Rp,chance=p,S=S,link=rho,doubt=doubt,n=ans and ans[0],swing=ans and ans[1],reward=ans and ans[2],each=ans and ans[3]))
q=pd.DataFrame(Q); q.to_csv('out_howmany.csv',index=False); print(q[(q['T']==.04)].pivot_table(index=['plan','chance'],columns=['S','link','doubt'],values='n').to_string()); print(q[(q['T']==.04)&(q.S==.3)&(q.link==0)&(q.doubt==0)].to_string())
