"""development of design 1: a few settings, all printed"""
from learner1 import *; import time,sys
D=dev(); V=[('mem 5y',5,60,np.ones(len(NAMES)),5),('mem 1y',1,60,np.ones(len(NAMES)),5),('hz 20',5,60,np.ones(len(NAMES)),20),('no range',5,60,np.array([0. if n[0]=='r' else 1. for n in NAMES]),5),('closes only',5,60,np.array([1. if n[0]=='c' or n=='one' else 0. for n in NAMES]),5)]
S={v[0]:{} for v in V}; Q={}; WW={}
for kd in FAM:
    Ms=[prep(M) for M in D.values() if M['kind']==kd]; 
    H0=[{f:hold(M,f,size(M,M['v'])) for f in 'BG'} for M in Ms]; Y_=[years(M) for M in Ms]
    for hz in(5,20):
        cal,X,Y,DN=stack(Ms,hz); X=X.astype(np.float64); ppy=Ms[0]['ppy']
        for nm,my,pr,use,h in V:
            if h!=hz: continue
            t=time.time(); Xu=X*use; Ws,FF=learn(Xu,Y.astype(np.float64),DN,TW,.5**(1/(my*ppy)),float(pr),10.,hz,use); WW[nm,kd]=(cal,Ws)
            for j,M in enumerate(Ms):
                v=swing(M,cal,FF,j); Q.setdefault((nm,kd),[]).append(ql(M,v)); w=size(M,v)
                for f in 'BG': H=hold(M,f,w); S[nm].setdefault(f,[]).append((kd,Y_[j],compare(M,H,H0[j][f]))); S[nm].setdefault(f+' late',[]).append((kd,Y_[j],compare(M,H,H0[j][f],True)))
            print(kd,nm,round(time.time()-t,1),'s; QLIKE gain',np.nanmean(Q[nm,kd]).round(3),'; better on',np.mean(np.array(Q[nm,kd])>0).round(2),'; end weights',dict(zip(NAMES,Ws[-1].round(2))),flush=True)
pickle.dump((S,Q,WW),open(W+'d1b.pkl','wb'))
