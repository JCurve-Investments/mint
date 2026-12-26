"""Component removal under stress: candidate 6 with .30 coins and the reopening rule, less one part at a time, in the lab's worlds."""
import sys; sys.path.insert(0,'/home/user/mint/research/engineer/lab'); sys.dont_write_bytecode=True
import lab,eng
from lab import *
g=int(sys.argv[1]); H=int(sys.argv[2]); WS='sober neutral bear sideways false reversal highvol nowinners noedge0'.split()
def var(M,mult):
    o={}; e=eng.inputs(M,True,True); K=dict(S=.30,mult=mult)
    J=dict(full=(e,{}),no_brake=(eng.inputs(M,True,True,brake=9.),{}),no_200=(eng.inputs(M,False,True),{}),no_200_no_brake=(eng.inputs(M,False,True,brake=9.),{}),no_crash=(e,dict(crash=0)),no_gold=(eng.inputs(M,True,True,nog=True),{}),no_btc_trend=(eng.inputs(M,True,True,nob=True),{}))
    old=eng._v2; eng._v2=lab._v2r
    for n,(i,k) in J.items(): E=eng.v2(M,i,**(K|k)).E.values; o[n]=(E[1:]/E[:-1]-1)[S0:]
    eng._v2=old; return o
rows=[]
for w in WS:
    A={}; F=[]
    for h in range(H):
        o,x=make(w,g,h,1); M=finish(o,x); [A.setdefault(n,[]).append(r) for n,r in var(M,x['mult']).items()]; F.append(M.ir[S0:])
    F=np.array(F); A={n:np.array(v) for n,v in A.items()}; f=A['full']; sw=lambda y:(y-F).std()
    for n,v in A.items():
        s=sw(f)/sw(v); y=lab.scaled(v,F,s); d=lab.cagr(f)-lab.cagr(y); q=lab.fall(f)-lab.fall(y); rows.append((w,g,n,np.median(lab.cagr(v)),np.median(lab.fall(v)),d.mean(),d.std()/H**.5,q.mean()))
pd.DataFrame(rows,columns='world gen without ret fall part_adds_equal_swing err fall_change'.split()).to_csv(f'/tmp/w/stress_parts_{g}.csv',index=False)
