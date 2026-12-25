import sys; sys.argv=["x","plan"]; sys.path.insert(0,"/home/user/mint/research/round4/learn/code")
exec(open("/home/user/mint/research/round4/learn/code/map.py").read().split("if __name__")[0])
s=setup(.12)
f=golddir()
for r in (.1,.3,1.):
    X=[f(s,r,np.random.default_rng([7,i])) for i in range(10)]
    print(r,[np.round(np.mean([s.score(x[j])[:6] for x in X],0),2) for j in range(5)])
s.gsig0=s.gsig
# same with zero gold costs and no fund lag costs
import types
for r in (.1,.3):
    f(s,r,np.random.default_rng(1)); z=[]
    for i in range(10):
        g=np.random.default_rng([7,i]); c=r*s.zg+(1-r*r)**.5*sticky(g,s.n,7); e=r*c*(365/7)**.5
        w=s.gold((s.gsig+e/s.Gon)*.12/(s.sg*252**.5)); z.append([np.abs(np.diff(w)).sum()/(s.n/365), 36500*np.mean(.5*np.r_[0,w[:-1]]*s.rg), 36500*np.mean(.5*np.r_[0,s.wg0[:-1]]*s.rg), w.mean(), s.wg0.mean()])
    print(r,np.round(np.mean(z,0),2))
