"""floor: same learner, cushion factor .85 and .5; lowest learner/twin wealth over all small coins, unread and development"""
from learner2 import *; import floor,warnings; warnings.filterwarnings('ignore')
from numba import njit
src=open('floor.py').read().replace('*.85','*K').replace('def capped(HT,HL,ex,c)','def capk(HT,HL,ex,c,K)'); exec(src.replace('cache=True',''))
F=pickle.load(open(W+'fresh.pkl','rb')); D=dev()
for kd,A,B in(('coin',[M for M in F.values() if M['kind']=='coin2'],[M for M in D.values() if M['kind']=='coin']),('pre',[M for M in F.values() if M['kind']=='pre'],[])):
    Ms=[prep(M) for M in A+B]; ppy=Ms[0]['ppy']; cal,X,Y,DN=stack2(Ms,5,0 if kd=='coin' else 1); Ws,FF=learn(X.astype(float),Y.astype(float),DN,TW2,.5**(1/(5*ppy)),60.,10.,5,np.ones(len(N2))); L={.85:[],.5:[],.3:[]}; worst=[]
    for j,M in enumerate(Ms):
        for f in 'BG':
            H0=hold(M,f,size(M,M['v'])); H=hold(M,f,size(M,swing(M,cal,FF,j))); [L[k].append(capk(H0,H,M['ex'],M['cost'],k)[1]) for k in L]; worst.append(float(np.min(np.cumprod(np.maximum(1+H*M['ex'],1e-6)/np.maximum(1+H0*M['ex'],1e-6)))))
    print(kd,len(Ms),{k:round(min(v),3) for k,v in L.items()},'without floor',round(min(worst),3))
