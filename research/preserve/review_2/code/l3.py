"""shuffles: old (move kept, foreign size), whole day (result, size, cost together), whole trades reordered with their own days, situations rotated against the book"""
import os,sys; os.environ['NUMBA_CACHE_DIR']='/tmp/rv2/nbl'; sys.dont_write_bytecode=True; sys.path.insert(0,'/home/user/mint/research/preserve/learn2')
from two import *
lab.ready(); S=P1|dict(dl=1); b=sys.argv[1]; R=[]
def eq(x,ge): t=ge+x; return 100*365*(t.mean()/t.std()-ge.mean()/ge.std())*ge.std()
for s in range(63000,63000+int(sys.argv[2])):
    r=lab.world(b,'none',s)[0]; g,w,f,u,c,pc=r; ge=g-w*f; on=np.flatnonzero(w>0); rng=np.random.default_rng([s,3]); p=rng.permutation(on); V={'as is':r}
    V['old']=[ge.copy(),w,f,u,c,pc]; V['old'][0][on]=ge[p]/w[p]*w[on]; V['old'][0]=V['old'][0]+w*f
    a=[x.copy() for x in (ge,w,u)]; 
    for y,z in zip(a,(ge,w,u)): y[on]=z[p]
    V['whole day']=[a[0]+a[1]*f,a[1],f,a[2],c,pc]
    k=30; nb=int(np.ceil(len(on)/k)); o=np.concatenate([on[i*k:(i+1)*k] for i in rng.permutation(nb)]); a=[x.copy() for x in (ge,w,u)]          # 30 held days in a row stay together
    for y,z in zip(a,(ge,w,u)): y[on]=z[o]
    V['30-day blocks']=[a[0]+a[1]*f,a[1],f,a[2],c,pc]
    j=int(rng.integers(500,n-500)); c2=np.roll(c,j,0); V['situations rotated']=[g,w,f,u,c2,np.r_[c2[:1],c2[:-1]]]
    for nm,q in V.items():
        e=q[0]-q[1]*q[2]; on2=q[1]>0; ku=((e[on2]-e[on2].mean())**4).mean()/e[on2].var()**2
        for rl,z in (('P1',soft.run(q,**P1)),('D',soft2.run(q,**S)),('today',jl0.run(q))): R.append((nm,rl,-eq(z[0],e),ku,(z[1][on2]!=1).mean(),-eq(aw.follow(z[1],q[0],q[1],q[2],0*q[3]),e)))
D=pd.DataFrame(R,columns='test rule harm kurt cutdays harm_nocost'.split()); o=D.groupby(['test','rule'],sort=False).agg(harm=('harm','mean'),err=('harm','sem'),kurt=('kurt','median'),cut=('cutdays','mean'),nocost=('harm_nocost','mean')); print(b); print(o.round(3).to_string())
