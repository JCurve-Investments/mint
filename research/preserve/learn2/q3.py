"""3: the missed shuffled-data mark. Same test as playground/learn/diag2.py on fresh histories. python3 -B q3.py from to"""
from two import *
lab.ready(); R=[]; a,z=map(int,sys.argv[1:3])
E=lambda x,ge:100*Y*((ge+x).mean()/(ge+x).std()-ge.mean()/ge.std())*ge.std()
for b in 'BC':
    for s in range(a,z):
        r=lab.world(b,'none',s)[0]; g,w,f,u,c,_=r; ge=g-w*f; on=np.flatnonzero(w>0); p=np.random.default_rng(s).permutation(on)
        q=[x.copy() for x in r]; q[0][on]=(ge[p]/w[p])*w[on]+w[on]*f[on]; g2=q[0]-w*f; y=soft.run(q,**P1)                    # as diag2
        d=dict(b=b,old=E(y[0],g2),old_nocost=E(aw.follow(y[1],q[0],w,f,0*u),g2),proof=len(y[3])>0,cutdays=(y[1][w>0]!=1).mean(),kurt=((g2[on]-g2[on].mean())**4).mean()/g2[on].var()**2,kurt0=((ge[on]-ge[on].mean())**4).mean()/ge[on].var()**2,sharpe=g2.mean()/g2.std()*365**.5)
        d['today']=E(jl0.run(q)[0],g2)
        # day's result, size and cost stay together (move, size); only the situations keep their place
        q2=[x.copy() for x in r]; q2[0][on]=ge[p]+w[p]*f[on]; q2[1][on]=w[p]; q2[3][on]=u[p]; y=soft.run(q2,**P1); g3=q2[0]-q2[1]*f; d['whole']=E(y[0],g3)
        R.append(d)
D=pd.DataFrame(R); D.to_pickle(f'/tmp/pr_learn2/q3_{a}.pkl'); print(D.groupby('b').mean().round(4).to_string()); print(D.groupby('b').sem().round(4).to_string())
