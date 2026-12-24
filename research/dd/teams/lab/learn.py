"""LEARNED: random search on practice seeds, frozen before any exam. See PLAN.md."""
import sys;sys.path.insert(0,"/home/user/mint/research/dd/teams/lab")
from lab import *;import cands
CO=[c for c in WORLDS if c.split()[0] in ("0","2","3","4","5","6","7","8","11")]
def goal(v,seeds):
    f=cands.param(v);a=[];e=[]
    for c in CO: t=paths(f,c,seeds);a.append(np.clip(t.d_rpf,-5,5).mean());e.append(t.evol.mean())
    return float(np.mean(a)),float(np.mean(e))
if __name__ == "__main__":
    g=np.random.default_rng(424242);lo=np.array([.05,0,.25,0,0]);hi=np.array([.30,1,.60,1,.8]);V=[[.15,.5,.4,0.,0.]]+(lo+(hi-lo)*g.random((160,5))).round(3).tolist()
    A=[(*goal(v,range(2000000,2000008)),v) for v in V];top=sorted(A,key=lambda a:-a[0])[:10];B=sorted([(*goal(v,range(2000000,2000040)),v) for *_,v in top],key=lambda a:-a[0])
    json.dump(dict(names=["brake_depth","brake_size","btc_risk","lookback_spread","trim"],best=B[0][2],practice=clean(dict(first_round_best=top[0][:2],second_round=B,mint_check=A[0][:2])),seeds="2000000+",frozen="before exam"),open(cands.HL+"/learned.json","w"),indent=1);print(B[:4],top[0],A[0])
