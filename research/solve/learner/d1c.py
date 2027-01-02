from learner2 import *
import time,warnings; warnings.filterwarnings('ignore')
D=dev(); S={};Q={};WW={}
for kd in FAM:
    Ms=[prep(M) for M in D.values() if M['kind']==kd]; H0=[{f:hold(M,f,size(M,M['v'])) for f in 'BG'} for M in Ms]; Y_=[years(M) for M in Ms]; ppy=Ms[0]['ppy']
    for hz in(5,20):
        cal,X,Y,DN=stack2(Ms,hz,0 if kd in('share','coin') else 1); X=X.astype(float); Y=Y.astype(float)
        for nm,use in((f'all hz{hz}',np.ones(len(N2))),(f'common hz{hz}',np.array([0. if n[:3]=='vix' else 1. for n in N2]))):
            Ws,FF=learn(X*use,Y,DN,TW2,.5**(1/(5*ppy)),60.,10.,hz,use); WW[nm,kd]=(cal,Ws)
            for j,M in enumerate(Ms):
                v=swing(M,cal,FF,j); Q.setdefault((nm,kd),[]).append((ql(M,v),ql(M,v,20))); w=size(M,v)
                for f in 'BG': S.setdefault(nm,{}).setdefault(f,[]).append((kd,Y_[j],compare(M,hold(M,f,w),H0[j][f])))
            q=np.array(Q[nm,kd]); print(kd,nm,'QLIKE gain 5d %.3f 20d %.3f'%tuple(np.nanmean(q,0)),'better on',(q>0).mean(0).round(2),{n:float(z) for n,z in zip(N2,Ws[-1].round(2)) if abs(z)>.07},flush=True)
pickle.dump((S,Q,WW),open(W+'d1c.pkl','wb'))
