"""why a learner with foreign situations gains: is it cutting after losses (natural persistence)?"""
from lab import *
ready(); P=dict(spread=.02,years=20,nothing=.8,alpha=.01); R=[]
for b in 'BC':
    for s in range(*map(int,sys.argv[1:3])):
        r,rr,ci,pts,ch=world(b,'none',s); g,w,f,u,c,_=r; ge=g-w*f
        eq=lambda x,ge=ge:100*Y*((ge+x).mean()/(ge+x).std()-ge.mean()/ge.std())*ge.std()
        # whole held days of the book shuffled: no persistence left, situations kept
        q=[z.copy() for z in r]; on=np.flatnonzero(w>0); p=np.random.default_rng(s).permutation(on); q[0][on]=(ge[p]/w[p])*w[on]+w[on]*f[on]; g2=q[0]-w*f
        R.append(dict(b=b,own=eq(soft.run(r,**P)[0]),foreign=eq(soft.run(rr,**P)[0]),shuffled=eq(soft.run(q,**P)[0],g2),proof=len(soft.run(r,**P)[3])>0,proof_shuffled=len(soft.run(q,**P)[3])>0,old_proof=(jl0.run(r)[3][:,2]==3).any(),old_proof_sh=(jl0.run(q)[3][:,2]==3).any()))
D=pd.DataFrame(R); print(D.groupby('b').mean().round(3)); print(D.groupby('b').sem().round(3))
