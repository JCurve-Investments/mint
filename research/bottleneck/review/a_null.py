from own import *
w=sys.argv[1];P=load(w);sk=0 if w=='b' else 1;real=pool(P,skip=sk)
rg=np.random.default_rng(5);import time;t0=time.time();N=[]
while time.time()-t0<50 and len(N)<1500: N.append(pool(P,skip=sk,flip=rg.choice([-1.,1.],25000)))
N=np.array(N);print(w,'real',real,'null n',len(N),'mean',N.mean(),'sd',N.std(),'p',(N>=real).mean(),'z',(real-N.mean())/N.std())
