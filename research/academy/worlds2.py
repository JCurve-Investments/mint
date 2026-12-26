"""Repaired worlds after review B (26 Dec 2026). Changes to worlds.py, nothing else: seeds hold the world's name; gold earns a random pace each year
(-6 to +20%, mean 7) instead of T-bills; operations and flash_crash lose the kind 2020-25 drift (Bitcoin +12% a year); many_cycles and v_shape get
irregular legs; brake_edge is left out (the hidden bank's brake_trap does that job); two missing worlds added.
python3 -B worlds2.py repair <histories> <part> <parts>   |   AC_N3=3640 python3 -B worlds2.py future2 <histories> <part> <parts>"""
import sys,os,zlib
from run import *
import worlds; from worlds import P,FAM,ALL,R,go,hit,vol,legs,yrs,ln,funding
def gold_paced(o,a,b):
    g=np.random.default_rng([77,abs(int(1e9*o.g[a:b].sum()))%2**31])
    for t in range(a,b,365): e=min(t+365,b); gen.goldto(o,yrs(t,e)*ln(1+g.uniform(-.06,.20)),t,e)
worlds.gflat=gold_paced
def after(name):                                                                     # keep the event, replace the drift
    f=P[name][1]
    def h(o,x,a,b,r): f(o,x,a,b,r); go(o,a,b,yrs(a,b)*ln(1.12)); gold_paced(o,a,b)
    P[name]=(P[name][0],h)
for w in('late_and_dear','thin_markets','flash_crash','exchange_fails','squeeze'): after(w)
def many_cycles(o,x,a,b,r): legs(o,a,b,r,((30,300),(.3,.75)),((40,320),(.4,3.)),True); gold_paced(o,a,b)
def v_shape(o,x,a,b,r):
    t=a
    while t<b: n,m,k=r.n(20,150),r.n(20,150),r.n(20,120); f=ln(1-r.u(.3,.6)); c=[min(t+q,b) for q in(0,n,n+m,n+m+k)]; go(o,c[0],c[1],f); go(o,c[1],c[2],-f); go(o,c[2],c[3],0.); t=c[3]
    gold_paced(o,a,b)
def storm_to_calm(o,x,a,b,r): m=a+r.n(.3*(b-a),.6*(b-a)); vol(o,a,m,1.7); go(o,a,m,ln(r.u(.6,1.6))); vol(o,m,b,.45); go(o,m,b,ln(r.u(.8,1.6))); gold_paced(o,a,b)
def link_changes(o,x,a,b,r):
    """the Bitcoin-gold link jumps between -.5, 0 and +.8 every half year"""
    q=o.r.sum(1); s=q[a:b].std(); z=o.ses[a:b]; sg=o.g[a:b][z].std(); c=np.zeros(b-a)
    for t in range(0,b-a,180): c[t:t+180]=r.g.choice([-.5,0.,.8])
    o.g[a:b]=np.where(z,(1-c*c)**.5*o.g[a:b]+c*sg/s*q[a:b],0.); go(o,a,b,yrs(a,b)*ln(r.u(.9,1.3))); gold_paced(o,a,b)
P['many_cycles']=('extreme',many_cycles); P['v_shape']=('recovery',v_shape); P['storm_to_calm']=('regime',storm_to_calm); P['link_changes']=('cross',link_changes); del P['brake_edge']
ALL.remove('brake_edge'); ALL+=['storm_to_calm','link_changes']; FAM|={w:P[w][0] for w in ALL}
def make(w,g,h,bank=7501):
    s=[bank,zlib.crc32(w.encode()),g,h]; o=worlds.GEN[g](np.random.default_rng(s)); r=R(np.random.default_rng(s+[1]),True); x=dict(fund=np.full(DT,.03),mult=1.,late=0,bad=None,ev={},hurt=None)
    if w=='no_information': o=worlds.noedge(o,g,r.g,s); o.kd=np.minimum(o.kd,0)
    P[w][1](o,x,W0,LT,r); f=funding(o,np.random.default_rng(s+[2])); x['fund']=np.where(x['fund']!=.03,x['fund'],f); return finish(o,x),x
if __name__=='__main__':
    job,n,p,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); O=[]
    if job=='repair':
        for w,g in [(w,g) for w in ALL for g in(1,2)][p::k]: O+=[dict(family=FAM[w],world=w,gen=g)|q for q in world(make,w,g,n,job)]
    else:
        import future as fu
        def mk(kind,g,h):
            s0=zlib.crc32(kind.encode())%10**6; return fu.make(kind,g,h,9501+s0)
        for w,g in [(w,g) for w in fu.KINDS for g in(1,2)][p::k]: O+=[dict(family=w,world=w,gen=g)|q for q in world(mk,w,g,n,job)]
    pd.DataFrame(O).to_csv(f'/tmp/w/raw_{job}_9_{p}.csv',index=False)
