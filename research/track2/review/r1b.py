"""Item 1, second pass: copies in which every idea is at or below zero as the real pool suggests; and why redrawn copies score higher than sign-flipped ones."""
src=open("/home/user/mint/research/track2/review/r1.py").read().split("out={}")[0]; exec(src)
sd=np.sqrt((R**2).sum(0)/n); k=T//91; gb=R[:k*91].reshape(k,91,-1).sum(1); se=np.maximum(np.sqrt((gb**2).sum(0))/n/sd*Y,np.sqrt(365/n)); a=al/sd*Y; w=.46**2/(.46**2+se**2); pm=-.25+w*(a+.25); ps=np.sqrt(w)*se
def rep(nm,O,H): O=np.array(O); print(nm,"mean %.2f sd %.2f q95 %.2f as good as 29 %.3f as same rule %.3f ideas in 0-3 points %.1f"%(O.mean(),O.std(),np.quantile(O,.95),(O>=real).mean(),(O>=rr).mean(),np.mean(H)),flush=True)
for nm in ("no idea above zero: true value = min(0, normal(-.25,.46))","no idea above zero: true value = min(0, each idea's own posterior draw)","as the prior says: normal(-.25,.46)"):
    O=[];H=[]
    for _ in range(300):
        q=(np.arange(T)+rng.integers(91))//91; e=rng.choice([-1.,1.],q.max()+1)[q]; t=pm+ps*rng.standard_normal(P) if "own" in nm else -.25+.46*rng.standard_normal(P); t=np.minimum(t,0) if "no idea" in nm else t; W=base+R*e[:,None]+t*sd/Y*S; jj,g=pick(W); O.append(mix(W,jj)); H.append(((g>0)&(g<=3)).sum())
    rep(nm,O,H)
b0=b.copy(); Z0=base+R; O=[];H=[]                    # redraw everything together, days before an idea existed become zero days
for _ in range(300):
    q=np.concatenate([np.arange(s,s+91) for s in rng.integers(0,T-91,T//91+1)])[:T]; b=b0[q]; B=S*b[:,None]; mb=B.sum(0)/n; vb=np.array([b[S[:,j]].std() for j in range(P)]); W=np.where(S&S[q],Z0[q],0.); jj,g=pick(W); O.append(mix(W,jj)); H.append(((g>0)&(g<=3)).sum())
rep("redrawn blocks, their way",O,H); print("average share of an idea's days that become zero in the redrawn copies",round(float(1-(S&S[q]).sum()/S.sum()),2))
