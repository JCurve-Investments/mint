"""Everything together with B4R on MINT, payer world. One floor under the whole account."""
import sys; from b4 import *
sys.path.insert(0,'/home/user/mint/research/solve/payer'); import d3
plan=float(sys.argv[1]); n=3000; W=d3.W3(plan); M=(.5*W.H[0]+.5*W.H[1])[:n]; A,sc,_=d3.cats(W.S,W.ev,W.S['f']); A=A[:n]; g=np.random.default_rng(9); F=(np.float32(.0052/365)+.0055/365**.5*g.standard_normal(M.shape,dtype=np.float32)); CR=np.zeros_like(M)+np.float32(.005/365); CR[g.random(M.shape,dtype=np.float32)<3*.019/365]-=.0333; L2,L1=(d3.lev(x)[:n] for x in(2.0,1.2)); del W
def acct(x,dyn,fund,crash,c,lv,k=4,cost=.001,band=.2):
    """x: fixed size, or distance to the floor"""
    X=np.zeros((n,3650),np.float32); w=np.ones(n); Mx=w.copy(); cap=1-c-.1*crash; e=np.full(n,min(k*x,cap) if dyn else min(x,cap)); wait=e.copy()
    for t in range(3650):
        if dyn:
            new=np.where(np.abs(wait-e)>band*np.maximum(e,1e-9),wait,e); ch=cost*np.abs(new-e); e=new; wait=np.clip(k*(1-(1-x)*Mx/w),0,cap)
        else: ch=0.
        r=e*M[:,t]+tb-ch
        if fund: r=r+np.maximum(.95-.57*e-c-.1*crash,0)*F[:,t]
        if crash: r=r+CR[:,t]
        if c: r=r+c*(A[:,t]+lv[:,0])
        X[:,t]=r; w=w*(1+r); Mx=np.maximum(Mx,w)
    return X
rows=[]
for L in(1,2,3,5,7.5,10):
    o=[]
    for nm,kw in {'a fixed MINT':(0,0,0,0,L1),'b + funding':(0,1,0,0,L1),'B4R MINT':(1,0,0,0,L1),'B4R + funding':(1,1,0,0,L1),'B4R + funding + crash':(1,1,1,0,L1),'B4R + funding + crash + bonds .1 at 2.0':(1,1,1,.1,L2),'B4R + funding + crash + bonds .1 at 1.2':(1,1,1,.1,L1)}.items():
        if L not in(2,5,10) and 'bonds' in nm: continue
        a,z=solve(lambda a:acct(a,*kw),L,.35 if kw[0] else 1.); 
        if z['fall']>1.1*L: print(nm,L,'not possible'); continue
        sub=''; rows.append(dict(plan=plan,mix=nm,target=L,size=round(a,3),**{q:round(float(v),2) for q,v in z.items()})); print(rows[-1].__str__().replace("'",''),flush=True)
pd.DataFrame(rows).to_csv(f'combo_{plan}.csv',index=False)
