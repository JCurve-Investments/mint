"""Level 3: ten-year futures. AC_N3=3640 python3 -B future.py <job> <histories> <part> <parts>. Kinds: AP's seven long futures, and random sequences of pieces under three beliefs."""
import os; os.environ.setdefault('AC_N3','3640')
from run import *; import worlds; from worlds import P,FAM,R,funding
BAD={'late_and_dear','cost_heavy','no_information'}
MIX={'like the past':dict(neutral=5,rising=3,falling=1,recovery=1,regime=1,cross=1,sideways=1,operations=.3,adversarial=0,extreme=0),
     'balanced':dict(neutral=1,rising=1,falling=1,sideways=1,recovery=1,regime=1,cross=1,operations=.3,adversarial=.3,extreme=0),
     'harsh':dict(neutral=.5,rising=.5,falling=2,sideways=3,recovery=.5,regime=1,cross=1,operations=.5,adversarial=1,extreme=0)}
LONG_=[w for w in worlds.ALL if FAM[w]=='extreme']; KINDS=list(MIX)+LONG_+['no edge at all']
def make(kind,g,h,bank=9001):
    s=[bank,g,h]; o=worlds.GEN[g](np.random.default_rng(s)); r=R(np.random.default_rng(s+[1]),True); x=dict(fund=np.full(DT,.03),mult=1.,late=0,bad=None,ev={},hurt=None); names=[]
    if kind=='no edge at all': o=worlds.noedge(o,g,r.g,s); o.kd=np.minimum(o.kd,0)
    elif kind in LONG_: P[kind][1](o,x,W0,LT,r)
    else:
        W=MIX[kind]; f=list(W); q=np.array([W[k] for k in f]); q=q/q.sum(); a=W0
        while a<LT:
            b=min(a+int(r.g.integers(365,731)),LT); b=LT if LT-b<365 else b; k=f[r.g.choice(len(f),p=q)]; w=r.g.choice([w for w in worlds.ALL if FAM[w]==k and w not in BAD]); names.append(w); P[w][1](o,x,a,b,r); a=b
    fu=funding(o,np.random.default_rng(s+[2])); x['fund']=np.where(x['fund']!=.03,x['fund'],fu); return finish(o,x),x
if __name__=='__main__':
    job,n,p,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); O=[]
    for w,g in [(w,g) for w in KINDS for g in(1,2)][p::k]:
        O+=[dict(family=w,world=w,gen=g)|q for q in world(make,w,g,n,job)]
    pd.DataFrame(O).to_csv(f'/tmp/w/raw_{job}_9001_{p}.csv',index=False)
