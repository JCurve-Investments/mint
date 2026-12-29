"""New histories (never run by the project) of the hidden worlds, h 90 to 90+n, and the 2^3 factorial of D2's three changes. python3 -B fresh.py <n>"""
import sys,time; sys.path.insert(0,'/home/user/mint/research/fusion'); sys.path.insert(0,'/home/user/exam3')
from fbank import *; import exam3,itertools
n=int(sys.argv[1]); N={'X0':dict(G=0.),'X1':{}}|{f'{b}k{int(100*k)}':dict(CANDS[b],k=k) for b in('X0','X1') for k in(.85,.7,.55,.4,.25)}
for l,s,r in itertools.product((0,1),repeat=3):
    if l+s+r: N[f'c{l}{s}{r}']=(dict(looks=L5) if l else {})|(dict(NS=1.) if s else {})|(dict(rest=5) if r else {})
O=[]; t0=time.time()
import scen
for w in scen.WORLDS:
    for h in range(200,200+n):
        M,x=scen.make(w,h,32001); c={}; ir=M.ir[S0:]; O.append((w,h,'T-bills',float(cagr(ir)),0.,0.,0.))
        for q,s in N.items():
            r,low,e=account(M,x,s,c); r=r[S0:]; low=low[S0:]; f=float(fall(r)); W0_=np.r_[1,np.cumprod(1+r)]; pk=np.maximum.accumulate(W0_)[:-1]; O.append((w,h,q,float(cagr(r)),f,max(f,100*float(np.max(1-W0_[:-1]*(1+low)/pk))),float(100*(r-ir).std()*365**.5)))
    print(w,round(time.time()-t0),flush=True)
pd.DataFrame(O,columns='world h name ret fall infall sw'.split()).to_pickle('/tmp/fu_review_freshdev.pkl')
