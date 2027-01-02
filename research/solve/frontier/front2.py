"""Barrier 15: best planned return for each typical ten-year fall. Simulation, never evidence of profit.
Parts: F funding (planned .52 a year on idle money, swing .55), C crash orders (.5 a year on the account with .10 of the money; that money stands at three exchanges, each fails 1.9% a year), D disaster bonds (<= .2)"""
import sys; sys.path.insert(0,'/home/user/mint/research/solve/payer'); sys.dont_write_bytecode=True
from d3 import *
import time
TG=(.01,.02,.03,.05,.075,.10); plan=float(sys.argv[1]); W=W3(plan); E0=W.H; g=np.random.default_rng(9)
A,sc,_=cats(W.S,W.ev,W.S['f']); 
if len(sys.argv)>2 and sys.argv[2]=='storm': A,sc,_=cats(W.S,W.ev,W.S['f'],force=.40)
nz=(.0055/365**.5*g.standard_normal(A.shape,dtype=np.float32)); cr=np.zeros_like(A)+np.float32(.005/365); cr[g.random(A.shape,dtype=np.float32)<3*.019/365]-=.0333
SL=.0080-.0028      # part 1: since 2022 less one error, on the sleeve
def book(b,r,fund,crash,c,mu):
    idle=max(.95-(.57/.5)*(b+r*b)/2-c-.1*crash,0)    # idle money on pair days, MINT halves b and r*b of the account
    x=np.float32(b)*E0[0]+np.float32(b*r)*E0[1]+np.float32(T/365)
    if fund: x=x+np.float32(idle)*(nz+np.float32(SL/365))
    if crash: x=x+cr
    if c: x=x+np.float32(c)*(A+lev(mu))
    return x
def m_(x): o=outcome(x); return dict(ret=100*(np.exp(np.median(o[0]))-1),avg=100*(np.exp(o[0].mean())-1),fall=np.median(o[1]),fall95=100*np.quantile(o[1],.95),lose=100*o[2].mean())
def fit(L,r,fund,crash,c,mu):
    lo,hi=0.,1.0/(1+r)*1.0 if r<9 else .5; hi=min((1-c-.1*crash)/(1+r),1.); best=None
    f=lambda b:m_(book(b,r,fund,crash,c,mu))
    z=f(0.); 
    if z['fall']>L: return None
    for _ in range(6):
        m=(lo+hi)/2; x=f(m); 
        if x['fall']<=L: lo=m; best=(m,x)
        else: hi=m
    return best or (0.,z)
rows=[]; t0=time.time()
def line(nm,rs,fund,crash,cs,mu):
    for L in TG:
        bb=None
        for r in rs:
            for c in cs:
                q=fit(L,r,fund,crash,c,mu)
                if q and (bb is None or q[1]['ret']>bb[1]['ret']): bb=(q[0],q[1],r,c)
        if bb is None: print(nm,L,'cannot'); continue
        d=dict(plan=plan,mix=nm,fall=100*L,ret=round(bb[1]['ret'],2),avg=round(bb[1]['avg'],2),btc=round(bb[0],3),gold=round(bb[0]*bb[2],3),disaster=bb[3],got=round(100*bb[1]['fall'],2),bad20=round(bb[1]['fall95'],1),lose=round(bb[1]['lose'],1)); rows.append(d); print(d,round(time.time()-t0),flush=True)
if __name__=='__main__':
    line('a MINT + bills',(1,),0,0,(0,),0); line('b + funding',(1,),1,0,(0,),0); line('c + crash orders',(1,),1,1,(0,),0)
    line('free halves only',(3,),0,0,(0,),0)
    line('d D3b at 2.0',(1,3),0,0,(.1,.2),2.0); line('d D3b at 1.2',(1,3),0,0,(.1,.2),1.2)
    line('e all, bonds 2.0',(1,3),1,1,(.1,.2),2.0); line('e all, listed 1.2',(1,3),1,1,(.1,.2),1.2)
    pd.DataFrame(rows).to_csv(f'/home/user/mint/research/solve/frontier/front_{plan}.csv',index=False)
