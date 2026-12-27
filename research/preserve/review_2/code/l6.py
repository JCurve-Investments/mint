"""ceiling, own way: on version 6's real book, what a learner who knows every size of lesson could earn: value of cut a = a z - |a| cost - half the lost-diversity term; sizes z drawn from Normal(0, tau)"""
import os,sys; os.environ['NUMBA_CACHE_DIR']='/tmp/rv2/nbl'; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/preserve/learn2')
from two import *
rng=np.random.default_rng(1); a=np.r_[np.linspace(-.3,1,53)]
g,w,f,u=R6[:4]; ge=g-w*f; yrs=len(g)/365; A=ge.sum()/(ge**2).sum()
co=[];V=[]
for k in range(4):
    X=R6[4][:,k]; co.append(-100*aw.follow(np.where(X,.5,1.),w*f,w,f,u).sum()/yrs); V.append(100*A*((.5*ge*X)**2).sum()/yrs)
print('cost of a lasting full cut, points of the book a year',np.round(co,2),'variance term',np.round(V,2))
for tau in (.15,.3,.6,.75,1.2,2.2,2.3):
    t=0
    for k in range(4): z=rng.standard_normal(40000)*tau; t+=np.max(z[:,None]*a-np.abs(a)*co[k]-.5*a*a*V[k],1).mean()
    print('spread',tau,'perfect: book',round(t,2),'account',round(t/2,2))
# size a single lasting lesson needs for +.5 on the account
for k in range(4): print(L.CONDS[k],'full cut pays from',round(co[k]+.5*V[k],2),'; +.5 on the account needs',round(1+co[k]+.5*V[k],2))
