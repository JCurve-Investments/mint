"""Evolved clone: python3 -B evolve.py <run>. Evolution over the training worlds; mark = mean over families of gain at equal swing against version 6."""
from run import *; import worlds
seed=int(sys.argv[1]); rng=np.random.default_rng([99,seed]); LO=np.array([15,100,.2,.08,0,0,-.5]); HI=np.array([60,300,.8,.40,2,.15,3.5]); NG=7
def sw(t): m=int(np.clip(round(t[6]),0,3)); return dict(look=int(round(t[0])),slow=int(round(t[1])),tgt=float(t[2]),brake=float(t[3]),E=float(t[4]),crash=float(t[5]))|[dict(ma=False),{},dict(T=1),dict(T=2)][m]
H=[]                                                                                     # one generator a history, other histories than cycle 1
for i,w in enumerate(worlds.ALL):
    for h in range(2): g=1+(i+h+seed)%2; M,x=worlds.make(w,g,1000*seed+500+h); H.append((worlds.FAM[w],M,x,one(M,x,'6',{},{})[0][S0:],{}))
FA=[z[0] for z in H]; fams=list(dict.fromkeys(FA)); B=np.array([z[3] for z in H]); F=np.array([z[1].ir[S0:] for z in H]); W=np.array([1/len(fams)/FA.count(f) for f in FA])
def score(t):
    k=sw(t); R=np.array([one(M,x,'6',k,{('g',True,.15,0):c.setdefault('g',goldpart(M,True))} if k['brake']==.15 else {})[0][S0:] for _,M,x,_,c in H]); s=(B-F).std()/(R-F).std(); return float((W*(cagr(scaled(R,F,s))-cagr(B))).sum())
m=np.array([30,200,.4,.15,.3,.10,1.]); sd=(HI-LO)/5; best=(0,m); log=[]
for it in range(int(sys.argv[2]) if len(sys.argv)>2 else 14):
    X=np.clip(m+sd*rng.standard_normal((12,NG)),LO,HI); s=np.array([score(t) for t in X]); o=np.argsort(-s); e=X[o[:4]]; m=.4*m+.6*e.mean(0); sd=np.maximum(.5*sd+.5*e.std(0),(HI-LO)/60); log.append((it,s.max(),s.mean())); 
    if s.max()>best[0]: best=(s.max(),X[o[0]])
    print(it,round(s.max(),2),round(s.mean(),2),np.round(m,2),flush=True)
json.dump(dict(run=seed,mean=m.tolist(),best=best[1].tolist(),best_score=best[0],switches=sw(m),mean_score=score(m)),open(f'out/evolved_{seed}.json','w'),default=float)
