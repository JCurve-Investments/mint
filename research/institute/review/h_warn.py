"""own resampling of E1's days (fixed 60-day blocks, circular), mean moved to ratio .85, T-bills 3%"""
import sys; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/institute'); from rules5 import *
X=dict(mult=1.,late=0,bad=None,ev={},hurt=None); calendar(RD); run.DT=len(RD); r=acc5(REAL,X,{},{})[0]; on=(RD>='2015-10-01')&(RD<='2025-06-26'); x=(r-REAL.ir)[on]; sd=x.std(); print('ratio',x.mean()/sd*365**.5,'swing',sd*365**.5)
z=(x-x.mean())/sd; g=np.random.default_rng(99); n=len(z)
def run_(S,years,B,N=6000,sc=1.):
    L=365*years; k=-(-L//B); st=g.integers(0,n,(N,k)); ix=((st[:,:,None]+np.arange(B))%n).reshape(N,-1)[:,:L]; R=sc*sd*(z[ix]+S/365**.5)+.03/365; W=np.cumsum(np.log1p(R),1); W=np.c_[np.zeros(N),W]; F=(1-np.exp(W-np.maximum.accumulate(W,1))).max(1); return [round(100*(F>f).mean(),1) for f in(.15,.2,.25,.3)]
for S in(.85,0.,1.7):
    for y in(3,10): print(S,y,'blocks 60',run_(S,y,60),'blocks 1',run_(S,y,1),'blocks 180',run_(S,y,180))
print('half size .85 10y falls over 15,20,25,30',run_(.85,10,60,sc=.5))
